"""One path resolver for the shared stores.

W is the canonical root: the parent of the Git common directory, and only when
that directory is named `.git` (a bare or separate-git-dir checkout stops with
WORKSPACE_ROOT_UNRESOLVED). Layout selection has one rule: when
`W/.workspace-memory/identity.json` exists the migration is published and every
consumer uses the new paths; otherwise the legacy paths. An unreadable identity
raises (no silent fallback) and the two layouts are never both returned as
writable, so a consumer cannot write both.
"""

import subprocess
import sys
from dataclasses import dataclass, replace
from pathlib import Path

try:
    from . import workspace_state as state
except ImportError:  # loaded by path: the adapters sit beside this file
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import workspace_state as state

WORKSPACE_ROOT_UNRESOLVED = "WORKSPACE_ROOT_UNRESOLVED"
MEMORY_DIR = ".workspace-memory"
LEGACY_CAPTURE_DIR = ".workspace-capture"
NEW_SESSIONS_DB = "sessions.sqlite3"
LEGACY_SESSIONS_DB = "capture.sqlite3"
ANALYSIS_DB = "analysis.sqlite3"
MEMORY_DB = "memory.sqlite3"
RUN_EVENTS = "run-events.jsonl"
RUNTIME_REL = Path(MEMORY_DIR) / "runtime"  # coordination state, both layouts
SUBDIRS = ("spool/capture", "runtime", "backups", "logs", "locks", "tmp")


class LayoutError(Exception):
    def __init__(self, code: str, detail: str = "") -> None:
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code


@dataclass(frozen=True)
class Layout:
    mode: str  # "new" once identity.json exists, else "legacy"
    root: Path
    memory_dir: Path
    memory_db: str
    sessions_dir: Path
    sessions_db: str
    analysis_dir: Path
    analysis_db: str
    spool_dir: Path
    run_events: Path

    @property
    def identity(self) -> Path:
        return self.root / state.IDENTITY


def workspace_root(cwd: Path) -> Path:
    """W, or WORKSPACE_ROOT_UNRESOLVED."""
    try:
        out = subprocess.run(
            ["git", "-C", str(cwd), "rev-parse", "--path-format=absolute", "--git-common-dir"],
            capture_output=True, text=True, check=False, timeout=5,
        )  # fmt: skip
    except OSError, subprocess.SubprocessError:
        raise LayoutError(WORKSPACE_ROOT_UNRESOLVED, "git is not available") from None
    common = Path(out.stdout.strip())
    if out.returncode or common.name != ".git":
        raise LayoutError(WORKSPACE_ROOT_UNRESOLVED, f"no canonical root for {cwd}")
    return common.parent


def new_layout(root: Path) -> Layout:
    memory = root / MEMORY_DIR
    return Layout(
        "new", root, memory, MEMORY_DB, memory, NEW_SESSIONS_DB, memory, ANALYSIS_DB,
        memory / "spool" / "capture", memory / "runtime" / RUN_EVENTS,
    )  # fmt: skip


def legacy_layout(root: Path) -> Layout:
    capture = root / LEGACY_CAPTURE_DIR
    return Layout(
        "legacy", root, root / MEMORY_DIR, MEMORY_DB, capture, LEGACY_SESSIONS_DB,
        capture, ANALYSIS_DB, capture, capture / RUN_EVENTS,
    )  # fmt: skip


def layout(root: Path) -> Layout:
    """The one layout consumers use; StateError when identity.json is unreadable.

    No identity and no legacy store is `uninitialized`: the legacy paths, read
    only (the state gate refuses every write until `memory-migrate init`)."""
    root = Path(root)
    if state.read_identity(root) is not None:
        return new_layout(root)
    found = legacy_layout(root)
    return found if state.legacy_present(root) else replace(found, mode="uninitialized")


def layout_for(cwd: Path) -> Layout:
    return layout(workspace_root(cwd))


def is_new(directory: Path) -> bool:
    """True for the directory a new-layout consumer was handed."""
    return Path(directory).name == MEMORY_DIR


def sessions_name(directory: Path) -> str:
    return NEW_SESSIONS_DB if is_new(directory) else LEGACY_SESSIONS_DB


def spool_dir(directory: Path, create: bool = False) -> Path:
    path = (
        Path(directory) / "spool" / "capture" if is_new(directory) else Path(directory)
    )
    if create:
        path.mkdir(parents=True, exist_ok=True, mode=0o700)
    return path


def runtime_dir(root: Path) -> Path:
    """W/.workspace-memory/runtime: dispatch, native-brief and tasks live here in
    legacy and new mode alike; they do not depend on identity.json."""
    return Path(root) / RUNTIME_REL


def not_memory(name: str) -> bool:
    """An entry of the shared directory that belongs to another owner, so memory's
    own usage and safety scan skips it (the store directories, identity, other stores)."""
    return (
        name in ("spool", "runtime", "backups", "logs", "locks", "tmp", "identity.json")
        or name.startswith((".identity-", "sessions.sqlite3", "analysis"))
        or name.startswith((".sessions.sqlite3", ".analysis.sqlite3"))
    )


def memory_dir(directory: Path) -> Path:
    """The memory directory beside a capture or analysis directory."""
    return Path(directory) if is_new(directory) else Path(directory).parent / MEMORY_DIR


if __name__ == "__main__":
    print("workspace_layout: import helper; no command")
