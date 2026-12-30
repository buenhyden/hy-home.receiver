"""Small run-event log: one JSON line per check, setup or unit run.

Events go to the layout's run-event file and only when its directory already
exists. Observation never blocks: `record` never raises. A field that was not
measured stays null, never 0. No prompt text, secret or environment is stored:
only safe identifiers (a Task ID, a branch name, digests, a check name).

Version 2 adds the generation, branch, scope, provider surface and version, a
session digest, the child flag and the wait, install and cache times. A version
1 line is still read, its missing fields null (unmeasured). `read` keeps only
lines of the current generation: a line tagged with another generation, an
untagged line that ended before the current generation started, and a line of
an unknown version are refused, never re-packaged as new work.
"""

import contextlib
import functools
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path

try:
    from . import question_ledger as ledger
    from . import workspace_layout as layout
    from . import workspace_platform as platform
    from . import workspace_state as state
except ImportError:  # loaded by path: the adapter sits beside this file
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import question_ledger as ledger
    import workspace_layout as layout
    import workspace_platform as platform
    import workspace_state as state

NAME = "run-events.jsonl"
VERSION = 2
RETENTION = timedelta(days=90)
GIT_TIMEOUT = 5
FIELDS = (
    "event_version", "workspace_id", "task_id", "unit_id", "run_id",
    "parent_run_id", "provider", "stage", "action", "started_at", "ended_at",
    "queue_ms", "setup_ms", "execution_ms", "outcome", "exit_code", "check_id",
    "selected_reason", "cache_state", "cleanup_state",
    # version 2
    "generation", "branch", "scope", "provider_surface", "provider_version",
    "session_ref", "child_session", "wait_ms", "install_ms", "cache_ms",
)  # fmt: skip
SAFE = re.compile(r"[A-Za-z0-9._/+-]{1,64}\Z")


def now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _time(value: object) -> datetime | None:
    try:
        moment = datetime.fromisoformat(str(value))
    except ValueError:
        return None
    return moment if moment.utcoffset() is not None else None


def _load(path: Path) -> list[dict]:
    events = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            events.append(event)
    return events


def _dump(event: dict) -> str:
    return json.dumps(event, separators=(",", ":")) + "\n"


def _fresh(event: dict) -> bool:
    ended = _time(event.get("ended_at"))
    return ended is not None and ended >= datetime.now(UTC) - RETENTION


def _git(cwd: Path, *args: str) -> str:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True, text=True, env=env, timeout=GIT_TIMEOUT, check=True,
    ).stdout.strip()  # fmt: skip


@functools.lru_cache(maxsize=32)
def _main_root(cwd: Path) -> Path:
    """The main worktree root, asked once per process; a failing Git raises
    (and is not cached) and the caller skips."""
    return Path(_git(cwd, "rev-parse", "--path-format=absolute", "--git-common-dir")).parent  # fmt: skip


def clear_cache() -> None:
    """Forget the per-process root and writer context (tests, a moved checkout)."""
    _main_root.cache_clear()
    _worktree_context.cache_clear()


def _write(path: Path, text: str) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        platform.restrict(handle.fileno(), 0o600)
        handle.write(text)


def _safe(value: object) -> str | None:
    return value if isinstance(value, str) and SAFE.fullmatch(value) else None


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()[:12]


def provider() -> dict:
    """What the running agent observably states; anything else stays null.

    Only Claude Code's `CLAUDECODE=1` shell marker is read. Its other shell
    variables (entry point, session, child) are not a documented contract, so
    the surface, session and child fields stay null (unmeasured); Codex and
    Antigravity export no observed marker here and stay unobserved, never
    inferred. The capture hooks keep their own surface fields."""
    return {"provider": "claude"} if os.environ.get("CLAUDECODE") == "1" else {}


@functools.lru_cache(maxsize=32)
def _worktree_context(root: Path) -> tuple:
    """The bound Task and branch, read once per process: a hook records many
    events and each would otherwise spawn the same Git calls again."""
    task = branch = None
    with contextlib.suppress(Exception):  # an unreadable binding is unobserved
        task = (ledger.binding(root) or {}).get("task_id")
    with contextlib.suppress(Exception):  # detached or slow: unobserved
        branch = _safe(_git(root, "symbolic-ref", "--short", "-q", "HEAD"))
    return (("task_id", task), ("branch", branch))


def _context(root: Path) -> dict:
    """The bound Task, branch and staged-tree scope of this worktree, if any."""
    found = {k: v for k, v in _worktree_context(Path(root)) if v is not None}
    tree = os.environ.get("PROJECT_TEMPLATE_PREPARED_TREE")
    if tree and re.fullmatch(r"[0-9a-f]{40}([0-9a-f]{24})?", tree):
        found["scope"] = "tree:" + tree[:12]  # the exact staged input of a commit
    return found


def record(root: Path, **fields) -> None:
    try:
        main = _main_root(Path(root))
        path = layout.layout(main).run_events
        if not path.parent.is_dir():
            return
        gate = state.write_gate(main)  # a fence or maintenance refuses
        seen = {**provider(), **_context(Path(root))}
        event = {name: fields.get(name, seen.get(name)) for name in FIELDS}
        event["event_version"] = VERSION
        event["generation"] = gate["generation"]
        event["workspace_id"] = fields.get("workspace_id") or _digest(str(main))
        event["ended_at"] = event["ended_at"] or now()
        lock = os.open(path.with_name(NAME + ".lock"), os.O_RDWR | os.O_CREAT, 0o600)
        with os.fdopen(lock, "w") as handle:
            platform.lock(handle.fileno(), blocking=False)  # busy: skip, never wait
            old = None
            if path.exists():
                with path.open(encoding="utf-8", errors="replace") as log:
                    first = log.readline()  # only the first line decides pruning
                try:
                    oldest = _time(json.loads(first).get("ended_at"))
                except ValueError, AttributeError:
                    oldest = None
                if oldest and oldest < datetime.now(UTC) - RETENTION:
                    old = _load(path)
            if old is None:
                fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
                with os.fdopen(fd, "a", encoding="utf-8") as log:
                    log.write(_dump(event))
            else:
                temp = path.with_suffix(".tmp")
                _write(temp, "".join(_dump(e) for e in [*filter(_fresh, old), event]))
                os.replace(temp, path)
    except Exception:  # noqa: BLE001 - observation never blocks
        return


def _current(main: Path) -> tuple[object, datetime | None]:
    identity = state.read_identity(main)
    if identity is None:
        return None, None
    return identity["generation"], _time(identity.get("started_at"))


def _admitted(
    event: dict, generation, started: datetime | None, after_v2: bool
) -> bool:
    """Current generation only. An untagged (version 1) line under an identity
    counts only if it ended after the generation started and stands before the
    log's first version 2 line: a writer still on version 1 after that is late."""
    if event.get("event_version", 1) not in (1, VERSION):
        return False
    tagged = event.get("generation")
    if tagged is not None or generation is None:
        return tagged == generation
    ended = _time(event.get("ended_at"))
    return (
        not after_v2 and started is not None and ended is not None and ended >= started
    )


def read_report(root: Path, since: datetime | None = None) -> tuple[list[dict], int]:
    """(current-generation events with every field, refused line count)."""
    try:
        main = _main_root(Path(root))
        generation, started = _current(main)
        events = _load(layout.layout(main).run_events)
    except Exception:  # noqa: BLE001 - missing or unreadable: nothing observed
        return [], 0
    kept, refused, after_v2 = [], 0, False
    for event in events:
        admitted = _admitted(event, generation, started, after_v2)
        after_v2 = after_v2 or event.get("event_version") == VERSION
        if not admitted:
            refused += 1
            continue
        if since is not None:
            ended = _time(event.get("ended_at"))
            if ended is None or ended < since:
                continue  # a bad or naive timestamp skips only this line
        kept.append({name: event.get(name) for name in FIELDS})
    return kept, refused


def read(root: Path, since: datetime | None = None) -> list[dict]:
    return read_report(root, since)[0]


def stamp(moment: float) -> str:
    return datetime.fromtimestamp(moment, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def record_units(root: Path, report: dict, dispatcher) -> None:
    """One `unit` event per unit that ran; run after the dispatcher's cleanup."""
    elapsed, wall = dispatcher.now(), time.time()
    for uid, unit in report.get("units", {}).items():
        if "run_seconds" not in unit or "finished" not in unit:
            continue  # never ran: nothing was measured
        ended = wall - (elapsed - unit["finished"])
        wait, setup = dispatcher.waits.get(uid), dispatcher.setups.get(uid)
        record(
            root,
            unit_id=uid,
            run_id=dispatcher.run_dir.name,
            action="unit",
            started_at=stamp(ended - unit["run_seconds"]),
            ended_at=stamp(ended),
            queue_ms=None if wait is None else round(wait * 1000),
            setup_ms=None if setup is None else round(setup * 1000),
            execution_ms=round(unit["run_seconds"] * 1000),
            outcome=unit["state"],
        )


def record_scope_check(worktree: Path, unit: str, ok: bool, started: float) -> None:
    record(
        worktree,
        unit_id=unit,
        action="scope-check",
        execution_ms=round((time.monotonic() - started) * 1000),
        outcome="ok" if ok else "outside",
    )


OK_OUTCOMES = {"passed", "accepted", "ok", "returned"}
CANCELLED = {"cancelled", "stopped"}
ACTIVE = ("setup_ms", "install_ms", "cache_ms", "execution_ms")
WAIT = ("queue_ms", "wait_ms")
TIMES = (*WAIT, *ACTIVE)


def _sum(event: dict, names: tuple) -> float | None:
    """The measured parts of one event; null when none of them was measured."""
    parts = [event[f] for f in names if isinstance(event.get(f), int | float)]
    return sum(parts) if parts else None


def summary(events: list[dict], refused: int = 0) -> dict:
    """Group run events by (stage, action, check or unit): counts, medians, gaps.

    Only completed (passing) events are timing samples: a failed or cancelled
    run keeps its count, never its time. Medians only; no p95 from these runs.
    """
    groups: dict[tuple, list[dict]] = {}
    for e in events:
        key = (e.get("stage"), e.get("action"), e.get("check_id") or e.get("unit_id"))
        groups.setdefault(key, []).append(e)
    out = []
    for (stage, action, name), items in sorted(groups.items(), key=str):
        done = [e for e in items if e.get("outcome") in OK_OUTCOMES]
        measured = {
            f: [e[f] for e in done if isinstance(e.get(f), int | float)] for f in TIMES
        }
        times = measured["execution_ms"]
        # Only measured phases are classified; an unmeasured one stays absent.
        phase = action if action in {"setup", "check"} else "execution"
        names = {"queue_ms": "queue", "wait_ms": "wait", "setup_ms": "setup",
                 "install_ms": "install", "cache_ms": "cache", "execution_ms": phase}  # fmt: skip
        latency = {names[f]: statistics.median(v) for f, v in measured.items() if v}
        split = {}
        for label, parts in (("active", ACTIVE), ("wait", WAIT)):
            sums = [s for s in (_sum(e, parts) for e in done) if s is not None]
            split[label] = statistics.median(sums) if sums else None
        out.append(
            {
                "stage": stage,
                "action": action,
                "id": name,
                "n": len(items),
                "completed": len(done),
                "cancelled": sum(e.get("outcome") in CANCELLED for e in items),
                "failed": sum(
                    e.get("outcome") not in OK_OUTCOMES | CANCELLED for e in items
                ),
                "tasks": len({e.get("task_id") for e in items} - {None}),
                "median_execution_ms": statistics.median(times) if times else None,
                "latency_ms": latency,
                "median_split_ms": split,
                "measured": {f: len(v) for f, v in measured.items()},
                "unmeasured": {f: len(done) - len(v) for f, v in measured.items()},
            }
        )
    providers: dict[str, int] = {}
    for e in events:
        label = "/".join(filter(None, (e.get("provider"), e.get("provider_surface"))))
        providers[label or "unobserved"] = providers.get(label or "unobserved", 0) + 1
    return {
        "events": len(events),
        "refused": refused,
        "providers": providers,
        "groups": out,
    }
