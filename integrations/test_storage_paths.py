"""Regression tests for SQLite path traversal and link aliases."""
from __future__ import annotations

import os
import sqlite3
import stat
import tempfile
import unittest
from pathlib import Path

from integrations.event_store import SQLiteEventStore
from integrations.storage_paths import UnsafeSQLitePath, reject_link_components, validate_sqlite_storage
from integrations.store_backup import backup_database, verify_database


class SQLiteStoragePathTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def _symlink(self, target: Path, link: Path, *, directory: bool = False):
        try:
            os.symlink(os.fspath(target), os.fspath(link), target_is_directory=directory)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"symlink creation unavailable: {type(exc).__name__}")

    def _hardlink(self, target: Path, link: Path):
        try:
            os.link(os.fspath(target), os.fspath(link))
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"hard-link creation unavailable: {type(exc).__name__}")

    @unittest.skipUnless(os.name == "posix", "POSIX directory permission semantics required")
    def test_rejects_group_or_world_writable_ancestor_before_creating_database(self):
        for mode in (0o770, 0o707):
            with self.subTest(mode=oct(mode)):
                shared = self.root / f"shared-{mode:o}"
                shared.mkdir()
                shared.chmod(mode)
                private = shared / "private"
                with self.assertRaisesRegex(UnsafeSQLitePath, "group/world-writable"):
                    SQLiteEventStore(str(private / "events.sqlite3"))
                self.assertFalse(private.exists())

    @unittest.skipUnless(os.name == "posix", "POSIX sticky-bit semantics required")
    def test_allows_sticky_shared_ancestor_with_private_database_directory(self):
        shared = self.root / "sticky-shared"
        shared.mkdir()
        shared.chmod(0o1777)
        store = SQLiteEventStore(str(shared / "private" / "events.sqlite3"))
        self.assertEqual(store.count(), 0)
        self.assertEqual(stat.S_IMODE((shared / "private").stat().st_mode), 0o700)

    def test_rejects_parent_traversal_before_normalization(self):
        with self.assertRaisesRegex(UnsafeSQLitePath, "parent traversal"):
            reject_link_components(self.root / "nested" / ".." / "events.sqlite3")

    def test_rejects_symlinked_parent_before_creating_database(self):
        real = self.root / "real"
        real.mkdir(mode=0o700)
        alias = self.root / "alias"
        self._symlink(real, alias, directory=True)
        with self.assertRaisesRegex(UnsafeSQLitePath, "symbolic links"):
            SQLiteEventStore(str(alias / "events.sqlite3"))
        self.assertFalse((real / "events.sqlite3").exists())

    def test_rejects_symlinked_database_without_touching_target(self):
        target = self.root / "target.sqlite3"
        target.write_bytes(b"preserve-target")
        alias = self.root / "alias.sqlite3"
        self._symlink(target, alias)
        with self.assertRaisesRegex(UnsafeSQLitePath, "symbolic links"):
            SQLiteEventStore(str(alias))
        self.assertEqual(target.read_bytes(), b"preserve-target")

    def test_rejects_hard_linked_database_before_chmod_or_sqlite_open(self):
        target = self.root / "target.sqlite3"
        target.write_bytes(b"preserve-target")
        alias = self.root / "alias.sqlite3"
        self._hardlink(target, alias)
        before_mode = target.stat().st_mode
        with self.assertRaisesRegex(UnsafeSQLitePath, "hard-linked"):
            SQLiteEventStore(str(alias))
        self.assertEqual(target.read_bytes(), b"preserve-target")
        self.assertEqual(target.stat().st_mode, before_mode)

    def test_rejects_hard_linked_sidecar_before_sqlite_open(self):
        database = self.root / "events.sqlite3"
        store = SQLiteEventStore(str(database))
        target = self.root / "sidecar-target.bin"
        target.write_bytes(b"preserve-sidecar-target")
        sidecar = Path(store.path + "-wal")
        self._hardlink(target, sidecar)
        with self.assertRaisesRegex(UnsafeSQLitePath, "hard-linked"):
            store.count()
        self.assertEqual(target.read_bytes(), b"preserve-sidecar-target")

    def test_rejects_orphaned_sqlite_sidecars_when_database_is_missing(self):
        for suffix in ("-wal", "-shm", "-journal"):
            with self.subTest(sidecar=suffix):
                database = self.root / f"orphan-{suffix[1:]}.sqlite3"
                sidecar = Path(str(database) + suffix)
                sidecar.write_bytes(b"synthetic-orphan")
                with self.assertRaisesRegex(UnsafeSQLitePath, "orphaned SQLite sidecar"):
                    validate_sqlite_storage(database, allow_missing_database=True)
                with self.assertRaisesRegex(UnsafeSQLitePath, "orphaned SQLite sidecar"):
                    SQLiteEventStore(str(database))
                self.assertFalse(database.exists())
                self.assertEqual(sidecar.read_bytes(), b"synthetic-orphan")

    def test_rejects_fifo_database_path(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("FIFO is unavailable")
        fifo = self.root / "events.sqlite3"
        os.mkfifo(fifo)
        with self.assertRaisesRegex(UnsafeSQLitePath, "regular files"):
            validate_sqlite_storage(fifo)

    def test_backup_rejects_symlinked_source(self):
        real = self.root / "real.sqlite3"
        with sqlite3.connect(real) as db:
            db.execute("CREATE TABLE events (event_id TEXT, kind TEXT, device_id TEXT, event_timestamp TEXT, received_at TEXT, event_json TEXT)")
        alias = self.root / "alias.sqlite3"
        self._symlink(real, alias)
        with self.assertRaisesRegex(UnsafeSQLitePath, "symbolic links"):
            backup_database(alias, self.root / "private-backups" / "backup.sqlite3")

    def test_backup_rejects_hard_linked_source(self):
        real = self.root / "real.sqlite3"
        with sqlite3.connect(real) as db:
            db.execute("CREATE TABLE events (event_id TEXT, kind TEXT, device_id TEXT, event_timestamp TEXT, received_at TEXT, event_json TEXT)")
        alias = self.root / "alias.sqlite3"
        self._hardlink(real, alias)
        with self.assertRaisesRegex(UnsafeSQLitePath, "hard-linked"):
            verify_database(alias)

    def test_backup_rejects_symlinked_destination_parent(self):
        source = self.root / "source.sqlite3"
        with sqlite3.connect(source) as db:
            db.execute("CREATE TABLE events (event_id TEXT, kind TEXT, device_id TEXT, event_timestamp TEXT, received_at TEXT, event_json TEXT)")
        real = self.root / "real-backups"
        real.mkdir(mode=0o700)
        alias = self.root / "alias-backups"
        self._symlink(real, alias, directory=True)
        with self.assertRaisesRegex(UnsafeSQLitePath, "symbolic links"):
            backup_database(source, alias / "backup.sqlite3")
        self.assertFalse((real / "backup.sqlite3").exists())


if __name__ == "__main__":
    unittest.main()
