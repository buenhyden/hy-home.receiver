#!/usr/bin/env python3
"""Operating-system differences of the shipped runtime, behind one interface.

Memory, capture, brief and identity code opens files beneath a verified
directory, locks them, pins SQLite to the file it checked and ends the
processes it started. Where the operating system has descriptor-relative
calls (`dir_fd` with `O_NOFOLLOW`, Linux and macOS), every function here is
that call, so the accepted POSIX behavior is kept; both branches also refuse a
name that is not one path component. Where it does
not (Windows), the same function walks a verified path instead: it refuses a
symbolic link or reparse point and checks that the file it opened is the one
it inspected. That is weaker than descriptor pinning, and the runtime records
it as such; an operation that cannot be offered raises `Unsupported` with the
missing capability instead of continuing with less.

The branch follows capabilities, never an operating-system name, so a test
can switch `DESCRIPTOR_RELATIVE` and drive both branches on one host.
"""

import os
import signal
import stat
import subprocess
import sys

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

try:
    import fcntl
except ImportError:
    fcntl = None
try:
    import msvcrt
except ImportError:
    msvcrt = None

# Descriptor-relative opening and stat without following links.
DESCRIPTOR_RELATIVE = (
    os.open in os.supports_dir_fd
    and os.stat in os.supports_dir_fd
    and hasattr(os, "O_NOFOLLOW")
    and hasattr(os, "O_DIRECTORY")
)
# A path that reopens an open descriptor's own file, so SQLite is pinned to it.
DESCRIPTOR_PATHS = "/proc/self/fd" if os.path.isdir("/proc/self/fd") else None

NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
DIRECTORY = getattr(os, "O_DIRECTORY", 0)
NONBLOCK = getattr(os, "O_NONBLOCK", 0)
CLOEXEC = getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOINHERIT", 0)
BINARY = getattr(os, "O_BINARY", 0)
_REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)


class Unsupported(OSError):
    """This operating system cannot give the guarantee an operation needs."""

    def __init__(self, capability: str, purpose: str) -> None:
        super().__init__(f"{purpose} needs {capability}, which this system lacks")
        self.capability = capability


class Directory:
    """A verified directory path where descriptor-relative calls are missing."""

    def __init__(self, path: str, identity: tuple[int, int]) -> None:
        self.path = path
        self.identity = identity


def _linked(entry: os.stat_result) -> bool:
    attributes = getattr(entry, "st_file_attributes", 0)
    return stat.S_ISLNK(entry.st_mode) or bool(attributes & _REPARSE)


def _name(name: str) -> str:
    # A drive (`C:x`) or stream (`f:s`) would leave the base on Windows.
    if (
        not name
        or name in (".", "..")
        or "/" in name
        or os.sep in name
        or os.path.splitdrive(name)[0]
        or (os.name == "nt" and ":" in name)
    ):
        raise OSError(f"not a single path component: {name!r}")
    return name


def _verified(directory: Directory) -> str:
    entry = os.lstat(directory.path)
    if _linked(entry) or (entry.st_dev, entry.st_ino) != directory.identity:
        raise OSError(f"directory changed after it was verified: {directory.path}")
    return directory.path


def open_root(path):
    """Open a trusted root directory; a link above the state root is allowed."""
    if DESCRIPTOR_RELATIVE:
        return os.open(path, os.O_RDONLY | DIRECTORY)
    entry = os.stat(path)
    if not stat.S_ISDIR(entry.st_mode):
        raise OSError(f"not a directory: {path}")
    return Directory(os.path.realpath(path), (entry.st_dev, entry.st_ino))


def open_dir(path, parent=None):
    """Open a directory without following a final link."""
    if DESCRIPTOR_RELATIVE:
        name = _name(path) if parent is not None else path
        return os.open(name, os.O_RDONLY | DIRECTORY | NOFOLLOW, dir_fd=parent)
    full = os.path.join(_verified(parent), _name(path)) if parent else str(path)
    entry = os.lstat(full)
    if _linked(entry) or not stat.S_ISDIR(entry.st_mode):
        raise OSError(f"not a plain directory: {full}")
    return Directory(full, (entry.st_dev, entry.st_ino))


def open_at(directory, name: str, flags: int, mode: int = 0o777) -> int:
    """Open `name` beneath `directory` without following it."""
    if DESCRIPTOR_RELATIVE:
        return os.open(_name(name), flags | NOFOLLOW, mode, dir_fd=directory)
    full = os.path.join(_verified(directory), _name(name))
    try:
        before = os.lstat(full)
    except FileNotFoundError:
        before = None
    if before is not None and _linked(before):
        raise OSError(f"refusing a link or reparse point: {full}")
    descriptor = os.open(full, flags | BINARY, mode)
    try:
        held = os.fstat(descriptor)
        after = os.lstat(full)
        expected = (after.st_dev, after.st_ino)
        if (
            _linked(after)
            or (held.st_dev, held.st_ino) != expected
            or (before is not None and (before.st_dev, before.st_ino) != expected)
        ):
            raise OSError(f"file changed while it was opened: {full}")
    except BaseException:
        os.close(descriptor)
        raise
    return descriptor


def stat_at(directory, name: str) -> os.stat_result:
    if DESCRIPTOR_RELATIVE:
        return os.stat(_name(name), dir_fd=directory, follow_symlinks=False)
    return os.lstat(os.path.join(_verified(directory), _name(name)))


def replace_at(directory, source: str, target: str) -> None:
    if DESCRIPTOR_RELATIVE:
        os.replace(
            _name(source), _name(target), src_dir_fd=directory, dst_dir_fd=directory
        )
        return
    base = _verified(directory)
    os.replace(os.path.join(base, _name(source)), os.path.join(base, _name(target)))


def unlink_at(directory, name: str) -> None:
    if DESCRIPTOR_RELATIVE:
        os.unlink(_name(name), dir_fd=directory)
        return
    os.unlink(os.path.join(_verified(directory), _name(name)))


def mkdir_at(directory, name: str, mode: int = 0o700) -> None:
    if DESCRIPTOR_RELATIVE:
        os.mkdir(_name(name), mode, dir_fd=directory)
        return
    os.mkdir(os.path.join(_verified(directory), _name(name)), mode)


def listdir(directory) -> list[str]:
    if isinstance(directory, Directory):
        return os.listdir(_verified(directory))
    return os.listdir(directory)


def close(directory) -> None:
    if not isinstance(directory, Directory):
        os.close(directory)


def restrict(descriptor: int, mode: int, required: bool = False) -> None:
    """Set permissions on an open file.

    Without `fchmod` (Windows) the private root's ACL is the boundary; an
    operation whose safety depends on the mode itself passes `required` and
    is refused instead.
    """
    if hasattr(os, "fchmod"):
        os.fchmod(descriptor, mode)
    elif required:
        raise Unsupported("fchmod", "making an open file unreadable")


# Opens a file for its identity alone, even when its mode forbids reading.
PATH = getattr(os, "O_PATH", None)


def owned(entry: os.stat_result, real: bool = False) -> bool:
    """POSIX compares the effective (or `real`) owner; Windows has no user ID."""
    if not hasattr(os, "geteuid"):
        return True
    return entry.st_uid == (os.getuid() if real else os.geteuid())


def private(entry: os.stat_result, mask: int = 0o077, real: bool = False) -> bool:
    """Owned with no `mask` permission bits; Windows relies on the root's ACL."""
    if not hasattr(os, "geteuid"):
        return True
    return owned(entry, real) and not entry.st_mode & mask


def fstat_dir(directory) -> os.stat_result:
    if isinstance(directory, Directory):
        return os.lstat(_verified(directory))
    return os.fstat(directory)


def sync_dir(directory) -> None:
    """Flush a directory entry change; Windows has no directory descriptor."""
    if not isinstance(directory, Directory):
        os.fsync(directory)


def pread(descriptor: int, size: int, offset: int) -> bytes:
    """Read at an offset; without `pread` (Windows) seek, then read."""
    if hasattr(os, "pread"):
        return os.pread(descriptor, size, offset)
    os.lseek(descriptor, offset, os.SEEK_SET)
    return os.read(descriptor, size)


def lock(descriptor: int, blocking: bool = True, shared: bool = False) -> None:
    """Take a lock (exclusive unless `shared`); raise BlockingIOError when held."""
    if fcntl is not None:
        flags = (fcntl.LOCK_SH if shared else fcntl.LOCK_EX) | (
            0 if blocking else fcntl.LOCK_NB
        )
        fcntl.flock(descriptor, flags)
        return
    if shared:
        raise Unsupported("a shared file lock", "a shared lock")
    if msvcrt is None:
        raise Unsupported("a file lock", "an exclusive lock")
    os.lseek(descriptor, 0, os.SEEK_SET)
    mode = msvcrt.LK_LOCK if blocking else msvcrt.LK_NBLCK
    try:
        msvcrt.locking(descriptor, mode, 1)
    except OSError as error:
        raise BlockingIOError(str(error)) from error


def unlock(descriptor: int) -> None:
    if fcntl is not None:
        fcntl.flock(descriptor, fcntl.LOCK_UN)
    elif msvcrt is not None:
        os.lseek(descriptor, 0, os.SEEK_SET)
        msvcrt.locking(descriptor, msvcrt.LK_UNLCK, 1)


def database_path(descriptor: int, verified: str) -> tuple[str, bool]:
    """The path SQLite opens, and whether it is pinned to `descriptor`'s file.

    Linux always pins; a Linux host without procfs is refused rather than
    quietly weakened to a path open.
    """
    if DESCRIPTOR_PATHS is not None:
        return f"{DESCRIPTOR_PATHS}/{descriptor}", True
    if sys.platform.startswith("linux"):
        raise Unsupported("/proc/self/fd", "pinning a database to its file")
    return verified, False


def connect(descriptor: int, verified: str, mode: str, **options):
    """Open SQLite on the file `descriptor` holds; refuse a swapped path.

    Pinned hosts open the descriptor's own file. Elsewhere SQLite opens the
    verified path, and the connection is refused unless that path still
    names the descriptor's file after connecting.
    """
    import sqlite3
    from urllib.parse import quote

    location, pinned = database_path(descriptor, verified)
    db = sqlite3.connect(f"file:{quote(location)}?mode={mode}", uri=True, **options)
    if not pinned and not same_file(descriptor, verified):
        db.close()
        raise OSError(f"database changed while it was opened: {verified}")
    return db


def same_file(descriptor: int, path: str) -> bool:
    """Whether `path` still names the file `descriptor` holds."""
    held = os.fstat(descriptor)
    current = os.lstat(path)
    return not _linked(current) and (held.st_dev, held.st_ino) == (
        current.st_dev,
        current.st_ino,
    )


def python() -> str:
    """The running interpreter, so no `python3` lookup depends on PATH."""
    return sys.executable


def group_options() -> dict:
    """Start a child in its own group so its whole tree can be ended."""
    if os.name == "nt":
        return {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    return {"start_new_session": True}


def end_tree(process: subprocess.Popen, grace: float = 2.0) -> None:
    """End a child started with `group_options` and the processes under it."""
    if process.poll() is not None:
        return
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/T", "/F", "/PID", str(process.pid)],
            capture_output=True,
            check=False,
        )
    else:
        try:
            if grace > 0:  # a zero grace ends the tree at once, as SIGKILL did
                os.killpg(process.pid, signal.SIGTERM)
                process.wait(timeout=grace)
                return
        except ProcessLookupError, subprocess.TimeoutExpired:
            pass
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    process.wait()


def text(data: bytes) -> str:
    """Decode UTF-8 input that may carry CRLF line ends; the result uses LF."""
    return data.decode("utf-8").replace("\r\n", "\n")


def capabilities() -> dict[str, object]:
    """What this host offers, reported as observed rather than assumed."""
    return {
        "descriptor_relative": DESCRIPTOR_RELATIVE,
        "descriptor_paths": DESCRIPTOR_PATHS is not None,
        "file_lock": "fcntl" if fcntl else "msvcrt" if msvcrt else None,
        "owner_check": hasattr(os, "geteuid"),
        "process_group": "session" if os.name != "nt" else "process-group",
    }


if __name__ == "__main__":
    import json

    print(json.dumps(capabilities(), indent=2, sort_keys=True))
