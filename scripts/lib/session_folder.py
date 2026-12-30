"""One-off files in a registered place, with an owner and an end (`ws tmp`).

`new` makes `.workspace/tmp/<task>/<session>/` with an owner marker, or renews the
session's own. `clean` removes the folder of the session it is given and folders whose
time is over, and only shows them without `--apply`. Whatever it cannot vouch for stays:
files without a marker, a marker of another checkout or name, an unreadable time, a held lock, a link
or a mount. One lock on the area keeps two of these commands apart. All this guards
against mistakes, not against another process of this user that means harm.
"""

import argparse
import contextlib
import math
import os
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validation_env_support import (
    LOCK_FILE,
    EnvError,
    git,
    hold_lock,
    private_dir,
    read_marker,
    remove_owned,
    write_marker,
)

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

AREA = Path(".workspace/tmp")
GOES = ("own", "expired", "empty")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
DEFAULT_HOURS = 72
MAX_HOURS = 24 * 30
MOUNTS = Path("/proc/self/mountinfo")
PATIENCE = 30.0  # seconds to wait for another of these commands


class Refused(Exception):
    """The request, or the folder it names, is not one this command may act on."""


def _area(root: Path) -> Path:
    """The area below `root`, refused when any step of it is a link."""
    path = root
    for part in AREA.parts:
        path = path / part
        if path.is_symlink():
            raise Refused(f"{path} is a link")
    return path


def _checked(task: str, session: str) -> None:
    for kind, name in (("task", task), ("session", session)):
        if not isinstance(name, str) or not NAME.fullmatch(name):
            raise Refused(f"{kind} {name!r} is not a plain name of 1 to 64 characters")
    if task == LOCK_FILE:
        raise Refused(f"task {task!r} is the name of the area's lock file")


def _holds_mount(folder: Path) -> bool:
    """Whether another mount starts at or below `folder`.

    Linux lists every mount. Elsewhere `ismount` is asked, which does not see a folder
    bound from the same file system.
    """
    if not sys.platform.startswith("linux"):
        inside = (
            os.path.join(top, n) for top, names, _ in os.walk(folder) for n in names
        )
        return os.path.ismount(folder) or any(map(os.path.ismount, inside))
    listed = MOUNTS.read_text(encoding="utf-8", errors="surrogateescape")
    # The kernel writes a space, tab, line feed and backslash as octal and every other
    # character as it is, so only a plain space and line feed divide the list.
    for line in filter(None, listed.split("\n")):
        place = re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), line.split(" ")[4])
        if Path(place).is_relative_to(folder):
            return True
    return False


@contextlib.contextmanager
def _alone(area: Path):
    """Hold the area's lock, so no two of these commands change it at once."""
    deadline = time.monotonic() + PATIENCE
    try:
        while (held := hold_lock(area)) is None:
            if time.monotonic() > deadline:
                raise Refused(f"{area} is in use by another of these commands")
            time.sleep(0.05)
    except OSError as error:
        raise Refused(
            f"{area / LOCK_FILE} cannot be the area's lock: {error}"
        ) from error
    try:
        yield
    finally:
        os.close(held)


def _private(path: Path) -> None:
    try:
        private_dir(path)
    except EnvError as error:
        raise Refused(
            f"{path} must be a folder of this user, no link, with mode 0700"
        ) from error


def _empty(folder: Path) -> bool:
    """Whether nothing but an empty lock file is left, as after a stopped removal."""
    return all(
        entry.name == LOCK_FILE and entry.is_file() and not entry.stat().st_size
        for entry in folder.iterdir()
    )


def _ours(root: Path, folder: Path) -> dict | None:
    """The folder's marker when it names this checkout, this place and a real time."""
    marker = read_marker(folder)
    if marker is None:
        return None
    named = (marker.get("workspace"), marker.get("task"), marker.get("session"))
    if named != (str(root), folder.parent.name, folder.name):
        return None
    ends = marker.get("expires_at")
    if isinstance(ends, bool) or not isinstance(ends, int | float):
        return None
    return marker if math.isfinite(ends) else None


def create(
    root: Path,
    task: str,
    session: str,
    hours: int = DEFAULT_HOURS,
    now: float | None = None,
) -> Path:
    """Make the session's folder, or renew it when it is already the session's own."""
    _checked(task, session)
    if not 0 < hours <= MAX_HOURS:
        raise Refused(f"hours must be 1 to {MAX_HOURS}")
    now = time.time() if now is None else now
    area = _area(root)
    folder = area / task / session
    (root / AREA.parent).mkdir(exist_ok=True)
    _private(area)
    with _alone(area):
        known = _ours(root, folder) if folder.exists() else None
        if known is None and folder.exists() and not _empty(folder):
            raise Refused(f"{folder} holds files and is not this session's")
        for path in (folder.parent, folder):
            _private(path)
        held = hold_lock(folder)
        if held is None:
            raise Refused(f"{folder} is in use")
        try:
            write_marker(
                folder,
                {
                    "workspace": str(root),
                    "task": task,
                    "session": session,
                    "created_at": (known or {}).get("created_at", now),
                    "expires_at": now + hours * 3600,
                },
            )
        finally:
            os.close(held)
    return folder


def _state(root: Path, folder: Path, own: tuple[str, str] | None, now: float) -> str:
    marker = _ours(root, folder)
    if marker is None:
        return "empty" if _empty(folder) else "unknown"
    if own == (marker["task"], marker["session"]):
        return "own"
    return "expired" if marker["expires_at"] <= now else "live"


def clean(
    root: Path,
    task: str | None = None,
    session: str | None = None,
    apply: bool = False,
    now: float | None = None,
) -> list[dict]:
    """What each folder is, and which of them went."""
    own = None
    if task is not None or session is not None:
        _checked(task or "", session or "")
        own = (task, session)
    now = time.time() if now is None else now
    area = _area(root)
    if not area.is_dir():
        return []
    if not apply:
        return _sweep(root, area, own, False, now)  # ty: ignore[invalid-argument-type]
    with _alone(area):
        return _sweep(root, area, own, True, now)  # ty: ignore[invalid-argument-type]


def _sweep(
    root: Path, area: Path, own: tuple[str, str] | None, apply: bool, now: float
) -> list[dict]:
    report = []

    def tell(path: Path, state: str, removed: bool) -> None:
        place = path.relative_to(root).as_posix()
        report.append({"path": place, "state": state, "removed": removed})

    for parent in sorted(area.iterdir()):
        if parent.is_symlink() or not parent.is_dir():
            continue
        try:
            folders = sorted(parent.iterdir())
        except OSError:
            tell(parent, "unreadable", False)
            continue
        for folder in folders:
            if folder.is_symlink() or not folder.is_dir():
                continue
            try:
                state, removed = _state(root, folder, own, now), False
                if apply and state in GOES:
                    state, removed = _remove(root, folder, own, now)
            except OSError:
                state, removed = "unreadable", False
            tell(folder, state, removed)
        if apply:
            with contextlib.suppress(OSError):
                parent.rmdir()
    return report


def _remove(
    root: Path, folder: Path, own: tuple[str, str] | None, now: float
) -> tuple[str, bool]:
    held = hold_lock(folder)
    if held is None:
        return "in use", False
    try:
        # Read again under the lock: a process may have changed it meanwhile.
        state = _state(root, folder, own, now)
        if state not in GOES:
            return state, False
        if _holds_mount(folder):
            return "holds a mount", False
        if state == "empty":
            (folder / LOCK_FILE).unlink(missing_ok=True)
            folder.rmdir()
            return state, True
        return state, remove_owned(folder, str(root))
    finally:
        os.close(held)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ws tmp", description=(__doc__ or "").splitlines()[0]
    )
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new", help="make or renew the session's folder")
    new.add_argument("--hours", type=int, default=DEFAULT_HOURS)
    sweep = commands.add_parser("clean", help="show, or remove with --apply")
    sweep.add_argument("--apply", action="store_true")
    for command, needed in ((new, True), (sweep, False)):
        command.add_argument("--task", required=needed)
        command.add_argument("--session", required=needed)
    args = parser.parse_args(argv)
    try:
        root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel")).resolve()
        if args.command == "new":
            print(create(root, args.task, args.session, args.hours))
            return 0
        report = clean(root, args.task, args.session, args.apply)
    except (EnvError, OSError, Refused) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    failed = False
    for entry in report:
        stays = entry["state"] in ("live", "unknown")
        failed |= args.apply and not stays and not entry["removed"]
        if entry["removed"]:
            verb = "removed"
        elif stays:
            verb = "keeps"
        else:
            verb = "could not remove" if args.apply else "would remove"
            if entry["state"] not in GOES:
                verb = "cannot remove"
        print(f"{verb} {entry['path']} ({entry['state']})")
    mine = (AREA / (args.task or "") / (args.session or "")).as_posix()
    known = {entry["path"]: entry for entry in report}
    if args.task and mine not in known:
        print(f"no folder of task {args.task} and session {args.session}")
        failed |= args.apply
    elif args.task:
        failed |= args.apply and not known[mine]["removed"]
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
