"""Purpose-first entry to a store's SQLite file.

An existing file is identified read-only, and only then opened for writing:
purpose, supported schema, table shape and the caller's expected workspace are
read before any rw connection, DDL, write PRAGMA, chmod, checkpoint or
journal-mode change. A hot rollback journal or WAL sidecar is detected before
SQLite opens the file (a read-only open could still roll back or create
`-shm`) and refused with a content-free code. Readers never create or recover;
only `create` makes a store, and only `recover` (an owner's explicit entry)
lets SQLite roll back the store's own journal, after identity is confirmed on
a disposable copy. A writer re-checks identity, file identity and the state
gate right before every commit.
"""

from typing import Any
import contextlib
import os
import re
import secrets
import shutil
import sqlite3
import stat
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

try:
    import fcntl
except ImportError:  # no POSIX locks: a journal is then never judged live
    fcntl = None
try:
    from . import workspace_platform as platform
    from . import workspace_state as state
except ImportError:  # loaded by path: the adapters sit beside this file
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import workspace_platform as platform
    import workspace_state as state

BUSY = "BUSY"
RECOVERY_REQUIRED = "RECOVERY_REQUIRED"
UNSUPPORTED_SCHEMA = "UNSUPPORTED_SCHEMA"
PURPOSE_MISMATCH = "PURPOSE_MISMATCH"
WORKSPACE_MISMATCH = "WORKSPACE_MISMATCH"
MISSING = "MISSING"
MAGIC = b"SQLite format 3\x00"
HOT_RETRIES = 5  # a live writer's journal is gone within this bounded wait
COPY_LIMIT = 256 << 20
RESERVED_BYTE = 0x40000001  # SQLite's POSIX RESERVED lock byte (PENDING_BYTE + 1)


class EntryError(Exception):
    """A refused entry; `code` is content-free and the file is unchanged."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def refusal_code(error: Any, prefix: str) -> str:
    """A store's own error code for an entry or state refusal."""
    code = error.code
    if code in (UNSUPPORTED_SCHEMA, PURPOSE_MISMATCH, WORKSPACE_MISMATCH):
        return f"{prefix}_PURPOSE_MISMATCH"
    return f"{prefix}_{'UNAVAILABLE' if code == MISSING else code}"


def code_of(error: Exception, prefix: str, default: str) -> str:
    """The content-free code of any error a store entry or commit can raise."""
    if isinstance(error, (EntryError, state.StateError)):
        return refusal_code(error, prefix)
    return getattr(error, "code", default)


def tables_of(ddl: str) -> frozenset[str]:
    return frozenset(re.findall(r"CREATE TABLE (?:IF NOT EXISTS )?(\w+)", ddl))


@dataclass(frozen=True)
class Contract:
    purpose: str
    tables: frozenset[str]  # every table a store of this purpose may hold
    required: frozenset[str]  # tables a complete store holds
    schemas: tuple[str, ...]
    schema_key: str  # the `meta` key of the application schema (not PRAGMA)
    root_required: bool = False  # legacy files without a root are adopted

    def check(self, names: set[str], meta: dict[str, str], root: str) -> None:
        if not names <= self.tables:
            raise EntryError(PURPOSE_MISMATCH)
        if not self.required <= names or meta.get(self.schema_key) not in self.schemas:
            raise EntryError(UNSUPPORTED_SCHEMA)
        if meta.get("purpose", self.purpose) != self.purpose:
            raise EntryError(PURPOSE_MISMATCH)
        found = meta.get("root")
        if (found is None and self.root_required) or found not in (None, root):
            raise EntryError(WORKSPACE_MISMATCH)

    def stamp(self, db: sqlite3.Connection, root: str) -> None:
        rows = [("purpose", self.purpose), ("root", root)]
        identity = state.read_identity(Path(root))  # a store made after publication
        if identity is not None:
            rows += [
                (k, str(identity[k]))
                for k in ("workspace_id", "generation", "contract_version")
                if identity.get(k) is not None
            ]
        db.executemany("INSERT OR IGNORE INTO meta VALUES(?, ?)", rows)


MEMORY = Contract(
    "workspace-memory",
    frozenset(
        [
            "meta",
            "memory",
            "revision",
            "conflict",
            "usage",
            "request_log",
            "tombstone",
            "search_document",
            "search_term",
        ]
    ),
    frozenset(["meta", "memory", "revision", "conflict", "usage"]),
    ("1", "2", "3"),
    "schema_version",
    root_required=True,
)
CAPTURE = Contract(
    "session-capture",
    frozenset(["meta", "event", "session", "fragment", "batch"]),
    frozenset(["meta", "event", "session", "fragment", "batch"]),
    ("1",),
    "schema",
)
ANALYSIS = Contract(
    "session-analysis",
    frozenset(
        [
            "meta",
            "run",
            "analyzed_batch",
            "partial_batch",
            "candidate",
            "promotion_outbox",
        ]
    ),
    frozenset(["meta", "run", "analyzed_batch", "partial_batch", "candidate"]),
    ("1", "2"),
    "schema",
)


def _read(db: sqlite3.Connection) -> tuple[set[str], dict[str, str]]:
    names = {
        row[0]
        for row in db.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
            " AND name NOT LIKE 'sqlite\\_%' ESCAPE '\\'"
        )
    }
    try:
        meta = {k: v for k, v in db.execute("SELECT key, value FROM meta")}
    except sqlite3.OperationalError:
        meta = {}
    return names, meta


def _locked(fd: int) -> bool:
    """Whether another process holds SQLite's RESERVED lock: a live writer."""
    if fcntl is None:
        return False
    try:
        fcntl.lockf(fd, fcntl.LOCK_SH | fcntl.LOCK_NB, 1, RESERVED_BYTE)
    except OSError:
        return True
    fcntl.lockf(fd, fcntl.LOCK_UN, 1, RESERVED_BYTE)
    return False


def _sidecars(directory, name: str) -> dict:
    found = {}
    for suffix in ("-journal", "-wal"):
        try:
            entry = platform.stat_at(directory, name + suffix)
        except FileNotFoundError:
            continue
        if entry.st_size > 0 or not stat.S_ISREG(entry.st_mode):
            found[suffix] = (entry.st_ino, entry.st_size, entry.st_mtime_ns)
    return found


def _hot(fd: int, directory, name: str) -> str | None:
    """None, BUSY (a live writer holds its journal) or RECOVERY_REQUIRED (abandoned)."""
    found = _sidecars(directory, name)
    if not found:
        return None
    if "-journal" in found and _locked(fd):
        return BUSY
    # A writer that committed between the stat and the probe changed or removed
    # its journal: that is no abandoned journal, so the caller looks again.
    return RECOVERY_REQUIRED if _sidecars(directory, name) == found else BUSY


def probe(fd: int, directory, name: str, path: str, contract: Contract, root: str):
    """Identify the open file read-only; return (device, inode) or raise."""
    info = os.fstat(fd)
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise EntryError(WORKSPACE_MISMATCH)
    head = platform.pread(fd, 100, 0)
    if len(head) < 100 or head[:16] != MAGIC:
        raise EntryError(UNSUPPORTED_SCHEMA if not info.st_size else PURPOSE_MISMATCH)
    if head[18] == 2 or head[19] == 2:  # WAL header: never opened unidentified
        raise EntryError(UNSUPPORTED_SCHEMA)
    for _ in range(HOT_RETRIES):
        code = _hot(fd, directory, name)
        if code != BUSY:
            break
        time.sleep(0.05)  # a live writer's journal is gone within this wait
    if code:
        raise EntryError(code)
    try:
        with contextlib.closing(platform.connect(fd, path, "ro", timeout=1)) as db:
            names, meta = _read(db)
    except sqlite3.OperationalError as error:
        code = getattr(error, "sqlite_errorname", "")
        if code == "SQLITE_READONLY_ROLLBACK":
            raise EntryError(RECOVERY_REQUIRED) from None
        if code in ("SQLITE_BUSY", "SQLITE_LOCKED") or "locked" in str(error):
            raise EntryError(BUSY) from None
        raise EntryError(UNSUPPORTED_SCHEMA) from None
    except sqlite3.DatabaseError:
        raise EntryError(PURPOSE_MISMATCH) from None
    contract.check(names, meta, root)
    return info.st_dev, info.st_ino


def _open_probed(directory: Path, name: str, contract: Contract, root: str):
    """(directory handle, read-only fd, identity) of a confirmed existing file."""
    handle = fd = None
    try:
        handle = platform.open_dir(str(directory))
        fd = platform.open_at(handle, name, os.O_RDONLY | platform.NONBLOCK)
        ident = probe(fd, handle, name, str(directory / name), contract, root)
        return handle, fd, ident
    except FileNotFoundError:
        _release(handle, fd)
        raise EntryError(MISSING) from None
    except BaseException:
        _release(handle, fd)
        raise


def _release(handle, fd) -> None:
    if fd is not None:
        os.close(fd)
    if handle is not None:
        platform.close(handle)


def identify(directory: Path, name: str, contract: Contract, root: str):
    """Confirm an existing file; return its identity for `same_inode`."""
    handle, fd, ident = _open_probed(directory, name, contract, root)
    _release(handle, fd)
    return ident


def same_inode(fd: int, ident) -> None:
    held = os.fstat(fd)
    if (held.st_dev, held.st_ino) != ident:
        raise EntryError(PURPOSE_MISMATCH)


def open_read(
    directory: Path, name: str, contract: Contract, root: str, **options
) -> sqlite3.Connection:
    """A read-only connection to a confirmed store; never creates or recovers."""
    handle, fd, _ = _open_probed(directory, name, contract, root)
    try:
        return platform.connect(fd, str(directory / name), "ro", **options)
    finally:
        _release(handle, fd)


_WRITE = re.compile(
    r"\s*(?:(?:INSERT|UPDATE|DELETE|REPLACE|CREATE|DROP|ALTER)\b"
    r"|WITH\b(?=.*\b(?:INSERT|UPDATE|DELETE|REPLACE)\b))",
    re.IGNORECASE | re.DOTALL,
)
_RAW = sqlite3.Connection


class GuardedConnection(sqlite3.Connection):
    """Runs `check` inside the transaction right before every write commits.

    A write statement outside an explicit transaction would autocommit past
    the gate, so it runs in its own `BEGIN IMMEDIATE`, checked before commit.
    A `ROLLBACK` with nothing to roll back (the gate already did) is a no-op,
    so the original refusal reaches the caller.
    """

    check = None

    def _gate(self) -> None:
        if self.check is None or not self.in_transaction:
            return
        try:
            self.check(self)
        except BaseException:
            _RAW.execute(self, "ROLLBACK")
            raise

    def commit(self) -> None:
        self._gate()
        super().commit()

    def __exit__(self, kind, value, trace):
        if kind is None:
            self._gate()
        return super().__exit__(kind, value, trace)

    def _atomic(self, call):
        _RAW.execute(self, "BEGIN IMMEDIATE")
        try:
            result = call()
            self._gate()
            _RAW.execute(self, "COMMIT")
        except BaseException:
            if self.in_transaction:
                _RAW.execute(self, "ROLLBACK")
            raise
        return result

    def _bare(self, sql) -> bool:
        return (
            self.check is not None
            and self.isolation_level is None
            and not self.in_transaction
            and isinstance(sql, str)
            and bool(_WRITE.match(sql))
        )

    def _gate_vacuum(self) -> None:
        """VACUUM cannot run in a transaction: gate in one that is then dropped."""
        _RAW.execute(self, "BEGIN IMMEDIATE")
        try:
            self._gate()
        finally:
            if self.in_transaction:
                _RAW.execute(self, "ROLLBACK")

    def execute(self, sql, *args):
        if (
            isinstance(sql, str)
            and self.check is not None
            and not self.in_transaction
            and re.match(r"\s*VACUUM\b", sql, re.IGNORECASE)
        ):
            self._gate_vacuum()
        if isinstance(sql, str):
            if (
                re.match(r"\s*ROLLBACK\b", sql, re.IGNORECASE)
                and not self.in_transaction
            ):
                return _RAW.execute(self, "SELECT 1")
            if re.match(r"\s*(COMMIT|END)\b", sql, re.IGNORECASE):
                self._gate()
        if self._bare(sql):
            return self._atomic(lambda: _RAW.execute(self, sql, *args))
        return _RAW.execute(self, sql, *args)

    def executemany(self, sql, rows):
        if self._bare(sql):
            return self._atomic(lambda: _RAW.executemany(self, sql, rows))
        return _RAW.executemany(self, sql, rows)


def _commit_check(
    directory: Path, name: str, contract: Contract, root: str, ident, admitted
):
    def check(db: sqlite3.Connection) -> None:
        held = os.lstat(directory / name)
        if (held.st_dev, held.st_ino) != ident or held.st_nlink != 1:
            raise EntryError(PURPOSE_MISMATCH)
        contract.check(*_read(db), root)  # identity as of this transaction
        meta = _read(db)[1]
        state.write_gate(
            Path(root),
            workspace_id=meta.get("workspace_id"),
            generation=admitted["generation"],
            purpose=contract.purpose,
            was_legacy=admitted["mode"] == "legacy",
            store_generation=meta.get("generation"),
        )

    return check


def open_write(
    directory: Path,
    name: str,
    contract: Contract,
    root: str,
    *,
    populate=None,
    verify=None,
    **options,
) -> sqlite3.Connection:
    """Identify first, then connect read-write; a missing store is created only
    when `populate` (the explicit create intent) is given. `verify(db)` may
    refuse a store whose schema needs an explicit migration before any write."""
    state.write_gate(Path(root), purpose=contract.purpose)  # a fence creates nothing
    try:
        handle, fd, ident = _open_probed(directory, name, contract, root)
    except EntryError as error:
        if error.code != MISSING or populate is None:
            raise
        create(directory, name, contract, root, populate)
        handle, fd, ident = _open_probed(directory, name, contract, root)
    wfd = None
    try:
        wfd = platform.open_at(handle, name, os.O_RDWR | platform.NONBLOCK)
        same_inode(wfd, ident)
        if code := _hot(wfd, handle, name):
            raise EntryError(code)
        admitted = state.write_gate(Path(root), purpose=contract.purpose)
        db = platform.connect(
            wfd, str(directory / name), "rw", factory=GuardedConnection, **options
        )
        if code := _hot(wfd, handle, name):  # one appeared while connecting
            db.close()
            raise EntryError(code)
    finally:
        if wfd is not None:
            os.close(wfd)
        _release(handle, fd)
    try:
        names, meta = _read(db)
        contract.check(names, meta, root)
        state.write_gate(
            Path(root),
            workspace_id=meta.get("workspace_id"),
            generation=admitted["generation"],
            purpose=contract.purpose,
        )
        db.generation = admitted["generation"]
        db.check = _commit_check(directory, name, contract, root, ident, admitted)
        if verify is not None:
            verify(db)
        if "purpose" not in meta or ("root" not in meta and not contract.root_required):
            db.execute("BEGIN IMMEDIATE")  # adopt a legacy file once, gated
            contract.stamp(db, root)
            db.execute("COMMIT")
        return db
    except BaseException:
        db.close()
        raise


def create(directory: Path, name: str, contract: Contract, root: str, populate) -> None:
    """Publish a complete store atomically; FileExistsError when it exists.

    `populate(db)` writes the tables and the workspace/purpose/schema rows into
    a private temporary file, which is linked into place only once complete,
    so a store is never visible empty or half written.
    """
    temporary = f".{name}.init-{secrets.token_hex(8)}"
    handle = platform.open_dir(str(directory))
    fd = None
    try:
        fd = platform.open_at(
            handle, temporary, os.O_RDWR | os.O_CREAT | os.O_EXCL, 0o600
        )
        db = platform.connect(
            fd, str(directory / temporary), "rwc", isolation_level=None, timeout=5
        )
        try:
            populate(db)
            contract.stamp(db, root)
        finally:
            db.close()
        os.fsync(fd)
        if platform.DESCRIPTOR_RELATIVE:
            os.link(temporary, name, src_dir_fd=handle, dst_dir_fd=handle)
        else:
            os.link(directory / temporary, directory / name)
    finally:
        if fd is not None:
            os.close(fd)
        with contextlib.suppress(OSError):
            platform.unlink_at(handle, temporary)
        platform.close(handle)


def _signature(directory, name: str) -> tuple:
    out = []
    for suffix in ("", "-journal", "-wal"):
        try:
            e = platform.stat_at(directory, name + suffix)
        except FileNotFoundError:
            out.append(None)
        else:
            out.append((e.st_ino, e.st_size, e.st_mtime_ns, e.st_mode))
    return tuple(out)


def recover(directory: Path, name: str, contract: Contract, root: str, *, owner: str):
    """An owner's explicit recovery of the store's own hot journal.

    Identity is read on a disposable copy that SQLite may roll back freely; the
    original is touched only when the copy is this store's and the original
    still has the signature that was copied. A journal a live writer holds is
    BUSY, never recovered.
    """
    if not isinstance(owner, str) or not owner.strip():
        raise EntryError(RECOVERY_REQUIRED)
    with state.admission(owner=owner):
        state.write_gate(Path(root), purpose=contract.purpose)
    handle = platform.open_dir(str(directory))
    try:
        before = _signature(handle, name)
        if before[0] is None or sum(s[1] for s in before if s) > COPY_LIMIT:
            raise EntryError(UNSUPPORTED_SCHEMA)
        probe_fd = platform.open_at(handle, name, os.O_RDONLY | platform.NONBLOCK)
        try:
            if _hot(probe_fd, handle, name) == BUSY:
                raise EntryError(BUSY)
        finally:
            os.close(probe_fd)
        with tempfile.TemporaryDirectory(prefix="recover-") as scratch:
            for suffix, entry in zip(("", "-journal", "-wal"), before):
                if entry is not None:
                    fd = platform.open_at(
                        handle, name + suffix, os.O_RDONLY | platform.NONBLOCK
                    )
                    with (
                        os.fdopen(fd, "rb") as source,
                        open(Path(scratch) / (name + suffix), "xb") as target,
                    ):
                        shutil.copyfileobj(source, target)
            try:
                with contextlib.closing(
                    sqlite3.connect(Path(scratch) / name, timeout=1)
                ) as copy:
                    names, meta = _read(copy)
            except sqlite3.DatabaseError:
                raise EntryError(PURPOSE_MISMATCH) from None
            contract.check(names, meta, root)
        if _signature(handle, name) != before:
            raise EntryError(BUSY)
        fd = platform.open_at(handle, name, os.O_RDWR | platform.NONBLOCK)
        try:
            with contextlib.closing(
                platform.connect(fd, str(directory / name), "rw", timeout=5)
            ) as db:
                db.execute("SELECT count(*) FROM sqlite_master").fetchone()
        finally:
            os.close(fd)
    finally:
        platform.close(handle)
    identify(directory, name, contract, root)
    return {"recovered": True}


def owner_recover(
    directory: Path, name: str, contract: Contract, root: str, prefix: str, owner: str
) -> dict:
    """`recover` as a content-free status for a CLI or hook; never raises a refusal."""
    try:
        return recover(directory, name, contract, root, owner=owner)
    except (EntryError, state.StateError) as error:
        return {"recovered": False, "error": refusal_code(error, prefix)}
    except OSError, sqlite3.Error:
        return {"recovered": False, "error": f"{prefix}_UNAVAILABLE"}


def auto_recover(directory: Path, name: str, contract: Contract, prefix: str):
    """Recovery a hook or collector starts on its own: only where a normal writer
    would be admitted (legacy or `active`); a fence or maintenance state refuses."""
    state.write_gate(directory.parent, purpose=contract.purpose)  # no owner path
    return cli_recover(directory, name, contract, prefix)


def cli_recover(directory: Path, name: str, contract: Contract, prefix: str):
    """(exit code, content-free result) of a harness `recover` subcommand."""
    result = owner_recover(
        directory, name, contract, str(directory.parent), prefix, f"{name} recover"
    )
    return (0 if result["recovered"] else 2), result


if __name__ == "__main__":
    print("store_purpose: import helper; no command")
