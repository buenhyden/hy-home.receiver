"""Outstanding plaintext copies a layout migration leaves behind (content-free ids).

A candidate folder under the contract's temporary root and the memory pre-backup are
untracked copies of erasable data; an erase, a withdrawal or an expiry must not run
while one exists, or it would miss that copy.
"""

import contextlib
import json
import os
import shutil
import stat
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

try:
    from . import workspace_platform as platform
except ImportError:  # loaded by path beside the adapter
    import workspace_platform as platform

CODE = "MIGRATION_COPIES_PRESENT"
_CONTRACT = (
    Path(__file__).resolve().parents[2] / ".agents/config/shared-memory-contract.json"
)
try:  # without the contract no migration can have written a copy
    _TEMP: str | None = json.loads(_CONTRACT.read_text())["temporary_root"]
except OSError, ValueError, KeyError:
    _TEMP = None
_PRE, _SUFFIX = "memory.pre-", ".sqlite3"


def _real(path: Path, directory: bool) -> bool:
    """A real (non-symlink) directory or regular file owned by this user; lstat only."""
    try:
        info = path.lstat()
    except OSError:
        return False
    kind = stat.S_ISDIR if directory else stat.S_ISREG
    return kind(info.st_mode) and platform.owned(info, real=True)


def _found(root: Path) -> tuple[dict[str, Path], dict[str, Path]]:
    """Recognised copies by request id: candidate folders (their manifest names the
    folder's own request) and memory pre-backups. Anything else is never touched."""
    folders, backups = {}, {}
    base = root / _TEMP if _TEMP else None
    for d in base.iterdir() if base and _real(base, True) else ():
        manifest = d / "migration" / "manifest.json"
        if not (_real(d, True) and _real(d / "migration", True) and _real(manifest, False)):  # fmt: skip
            continue
        try:
            body = json.loads(manifest.read_text())
        except OSError, ValueError:
            continue
        if isinstance(body, dict) and body.get("request_id") == d.name and {"phase", "sources"} <= body.keys():  # fmt: skip
            folders[d.name] = d / "migration"
    held = root / ".workspace-memory" / "backups"
    for b in held.glob(f"{_PRE}*{_SUFFIX}") if _real(held, True) else ():
        if _real(b, False):
            backups[b.name[len(_PRE) : -len(_SUFFIX)]] = b
    return folders, backups


def outstanding(root: Path) -> list[str]:
    """Request ids owning a recognised candidate folder or memory pre-backup, sorted."""
    return sorted(set().union(*_found(root)))


def unrecognized(root: Path) -> list[str]:
    """Look-alike entries that are not recognised copies: reported, never removed."""
    folders, backups = _found(root)
    known = {*folders.values(), *backups.values()}
    base = root / _TEMP if _TEMP else None
    held = root / ".workspace-memory" / "backups"
    like = [d / "migration" for d in base.iterdir() if os.path.lexists(d / "migration")] if base and base.is_dir() else []  # fmt: skip
    like += held.glob(f"{_PRE}*{_SUFFIX}") if held.is_dir() else []
    return sorted(str(p.relative_to(root)) for p in like if p not in known)


def published(root: Path) -> bool:
    """A migration reached publication: identity.json or its marker exists."""
    memory = root / ".workspace-memory"
    return any(os.path.lexists(memory / n) for n in ("identity.json", "locks/migration.json"))  # fmt: skip


def discard(root: Path, request: str) -> None:
    """Delete one request's recognised candidate folder and memory pre-backup."""
    folders, backups = _found(root)
    if request in folders:
        shutil.rmtree(folders[request], ignore_errors=True)
        with contextlib.suppress(OSError):
            folders[request].parent.rmdir()
    if request in backups:
        backups[request].unlink(missing_ok=True)
        with contextlib.suppress(OSError):
            backups[request].parent.rmdir()


def reclaim(root: Path) -> list[str]:
    """Before publication nothing can install an old candidate: discard every
    outstanding one and return the request ids (content-free). After it, nothing."""
    if published(root):
        return []
    ids = outstanding(root)
    for request in ids:
        discard(root, request)
    return ids


def require(root: Path, error_type) -> list[str]:
    """Reclaim unpublished copies (their ids returned); once published, copies refuse."""
    if published(root) and (ids := outstanding(root)):
        raise error_type(CODE, f"finish or abort migration {', '.join(ids)} first")
    return reclaim(root)


def folder(root: Path, request: str) -> Path:
    if not _TEMP:
        raise FileNotFoundError("the shared memory contract names no temporary root")
    return root / _TEMP / request / "migration"
