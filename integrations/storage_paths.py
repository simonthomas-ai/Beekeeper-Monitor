"""Fail-closed lexical path checks for sensitive SQLite event storage.

These checks reject traversal, symlink/junction components, special files and
hard-linked SQLite databases/sidecars. They narrow accidental path-redirection
risk but are not a race-free openat/O_NOFOLLOW guarantee against a concurrent
process that can modify the private storage directory.
"""
from __future__ import annotations

import os
import stat
from pathlib import Path, PurePath


class UnsafeSQLitePath(ValueError):
    """A SQLite path is linked, aliased, special, or cannot be inspected safely."""


_SQLITE_SIDECARS = ("-wal", "-shm", "-journal")


def _is_link_or_junction(path: Path) -> bool:
    try:
        if path.is_symlink():
            return True
        is_junction = getattr(path, "is_junction", None)
        return bool(is_junction()) if callable(is_junction) else False
    except OSError as exc:
        raise UnsafeSQLitePath("SQLite path components could not be inspected") from exc


def reject_link_components(path: str | os.PathLike) -> Path:
    """Return an absolute lexical path after rejecting traversal and linked components."""
    candidate = path.expanduser() if isinstance(path, PurePath) else Path(path).expanduser()
    if ".." in candidate.parts:
        raise UnsafeSQLitePath("SQLite path must not contain parent traversal")
    try:
        absolute = candidate.__class__(os.path.abspath(os.fspath(candidate)))
    except (OSError, TypeError, ValueError) as exc:
        raise UnsafeSQLitePath("SQLite path could not be normalized safely") from exc
    for component in (absolute, *absolute.parents):
        if _is_link_or_junction(component):
            raise UnsafeSQLitePath("SQLite path must not traverse symbolic links or junctions")
    return absolute


def validate_private_directory(path: str | os.PathLike) -> Path:
    """Require a private owned leaf and non-writable ancestors on POSIX."""
    directory = reject_link_components(path)
    if os.name != "posix":
        # Windows ACLs are not interpreted here; the station preflight remains
        # fail-closed until an operator verifies the actual NTFS ACLs.
        return directory
    for index, component in enumerate((directory, *directory.parents)):
        try:
            details = component.lstat()
        except OSError as exc:
            raise UnsafeSQLitePath("SQLite storage directory ancestry could not be inspected") from exc
        if not stat.S_ISDIR(details.st_mode):
            raise UnsafeSQLitePath("SQLite storage ancestry must contain only real directories")
        mode = stat.S_IMODE(details.st_mode)
        if index == 0:
            if details.st_uid != os.getuid():
                raise PermissionError("SQLite directory must be owned by the service account")
            if mode & 0o077:
                raise PermissionError(
                    "SQLite directory must be private (mode 0700); choose a dedicated data directory"
                )
        elif mode & 0o022 and not (mode & stat.S_ISVTX):
            raise PermissionError(
                "SQLite ancestor directories must not be group/world writable unless sticky"
            )
    return directory


def validate_sqlite_storage(
    path: str | os.PathLike,
    *,
    allow_missing_database: bool = False,
) -> Path:
    """Require a regular, single-link database and safe existing SQLite sidecars."""
    database = reject_link_components(path)
    candidates = (database, *(database.with_name(database.name + suffix) for suffix in _SQLITE_SIDECARS))
    for index, candidate in enumerate(candidates):
        candidate = reject_link_components(candidate)
        try:
            details = candidate.lstat()
        except FileNotFoundError:
            if index == 0 and not allow_missing_database:
                raise
            continue
        except OSError as exc:
            raise UnsafeSQLitePath("SQLite files could not be inspected safely") from exc
        if not stat.S_ISREG(details.st_mode):
            raise UnsafeSQLitePath("SQLite database and sidecars must be regular files")
        if details.st_nlink != 1:
            raise UnsafeSQLitePath("SQLite database and sidecars must not be hard-linked")
    return database
