"""Small local SQLite event store. Stores validated metadata only; never media or secrets."""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import stat
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

from integrations.event_contracts import HiveEvent
from integrations.storage_paths import reject_link_components, validate_sqlite_storage


class SQLiteEventStore:
    """Durable, idempotent event sink with bounded retention."""

    def __init__(self, path: str, retention_days: int = 90, max_rows: int = 100_000):
        if not isinstance(path, str) or not path.strip():
            raise ValueError("A database path is required")
        if (
            type(retention_days) is not int
            or not 1 <= retention_days <= 3650
            or type(max_rows) is not int
            or not 100 <= max_rows <= 2_000_000
        ):
            raise ValueError("Invalid retention bounds")
        target = reject_link_components(path)
        target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        target = reject_link_components(target)
        self.path = str(target)
        self.retention_days = retention_days
        self.max_rows = max_rows
        self._validate_storage_paths(check_directory=True)
        self._initialize()
        self._secure_files()

    def _validate_storage_paths(self, *, check_directory: bool = False) -> None:
        """Reject linked/special SQLite files before SQLite or chmod can touch them."""
        validate_sqlite_storage(self.path, allow_missing_database=True)
        if check_directory and os.name == "posix":
            parent = Path(self.path).parent
            details = parent.lstat()
            if not stat.S_ISDIR(details.st_mode):
                raise PermissionError("SQLite parent must be a real directory")
            if details.st_uid != os.getuid():
                raise PermissionError("SQLite directory must be owned by the service account")
            if stat.S_IMODE(details.st_mode) & 0o077:
                raise PermissionError(
                    "SQLite directory must be private (mode 0700); choose a dedicated data directory"
                )

    def _secure_files(self):
        """Validate storage paths, then restrict database and SQLite sidecars on POSIX."""
        self._validate_storage_paths()
        if os.name != "posix":
            # Windows permissions must be established with explicit NTFS ACLs.
            return
        for candidate in (
            self.path, self.path + "-wal", self.path + "-shm", self.path + "-journal"
        ):
            try:
                os.chmod(candidate, 0o600)
            except FileNotFoundError:
                continue

    @contextmanager
    def _db(self):
        self._validate_storage_paths()
        db = sqlite3.connect(self.path, timeout=5)
        try:
            self._secure_files()
            db.execute("PRAGMA busy_timeout=5000")
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA secure_delete=ON")
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()
            self._secure_files()

    def _initialize(self):
        with self._db() as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    event_id TEXT PRIMARY KEY,
                    kind TEXT NOT NULL,
                    device_id TEXT NOT NULL,
                    event_timestamp TEXT NOT NULL,
                    received_at TEXT NOT NULL,
                    event_json TEXT NOT NULL
                )
            """)
            db.execute("CREATE INDEX IF NOT EXISTS idx_events_received ON events(received_at)")
            db.execute("CREATE INDEX IF NOT EXISTS idx_events_device ON events(device_id)")

    def __call__(self, event: HiveEvent) -> bool:
        event.validate()
        event_json = event.to_json()
        event_id = hashlib.sha256(event_json.encode("utf-8")).hexdigest()
        now = datetime.now(timezone.utc)
        cutoff = (now - timedelta(days=self.retention_days)).isoformat()
        with self._db() as db:
            # Serialize duplicate detection, cleanup and capacity checks. Do not
            # evict live deduplication records: on capacity, fail closed with 503.
            db.execute("BEGIN IMMEDIATE")
            existing = db.execute(
                "SELECT 1 FROM events WHERE event_id = ?", (event_id,)
            ).fetchone()
            if existing is not None:
                return False

            db.execute("DELETE FROM events WHERE received_at < ?", (cutoff,))
            count = int(db.execute("SELECT COUNT(*) FROM events").fetchone()[0])
            if count >= self.max_rows:
                raise RuntimeError(
                    "Local event store is at capacity; no accepted event was overwritten"
                )

            cursor = db.execute(
                "INSERT INTO events "
                "(event_id, kind, device_id, event_timestamp, received_at, event_json) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (event_id, event.kind, event.device_id, event.timestamp, now.isoformat(), event_json),
            )
            return cursor.rowcount == 1

    def list_events(self, limit: int = 100) -> list[dict]:
        if type(limit) is not int or not 1 <= limit <= 500:
            raise ValueError("limit must be between 1 and 500")
        with self._db() as db:
            rows = db.execute(
                "SELECT event_id, received_at, event_json FROM events "
                "ORDER BY received_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [
            {"event_id": row[0], "received_at": row[1], "event": json.loads(row[2])}
            for row in rows
        ]

    def delete(self, event_id: str) -> bool:
        if not isinstance(event_id, str) or len(event_id) != 64 or any(ch not in "0123456789abcdef" for ch in event_id):
            raise ValueError("Invalid event ID")
        with self._db() as db:
            cursor = db.execute("DELETE FROM events WHERE event_id = ?", (event_id,))
            return cursor.rowcount == 1

    def purge_expired(self) -> int:
        cutoff = (datetime.now(timezone.utc) - timedelta(days=self.retention_days)).isoformat()
        with self._db() as db:
            cursor = db.execute("DELETE FROM events WHERE received_at < ?", (cutoff,))
            return cursor.rowcount

    def count(self) -> int:
        with self._db() as db:
            return int(db.execute("SELECT COUNT(*) FROM events").fetchone()[0])
