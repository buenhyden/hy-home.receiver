#!/usr/bin/env python3
"""Tell a project when, and from which changes, to report improvements of its template.

A project made from the template corrects some files that it received. Those changes
show what the template should do better. `notice` prints one line when a report is due,
`status` lists the changes, `record` notes the day, and `on` and `off` keep what the
user decided. Nothing is sent from here: an agent writes the issues by the SKILL.md
beside this folder.
"""

import argparse
import io
import json
import os
import re
import subprocess
import sys
from datetime import UTC, date, datetime
from pathlib import Path
from typing import TypedDict

MODE = ".project-template.json"
STATE = ".agents/config/template-feedback.json"
SKILL = ".agents/skills/template-feedback/SKILL.md"
DAYS = 7
SECONDS: int = 5  # a session start waits no longer for Git
# Every project fills these; a change there says nothing about the template.
FILLED = re.compile(
    r"docs/(?:0[1-5]|90|98)\.|docs/99\.templates/registry\.json$|(?:README|CHANGELOG)\.md$"
    r"|\.agents/config/|\.project-template\.json$"
)


class State(TypedDict):
    schema_version: int
    enabled: bool
    reported: str | None
    commit_id: str | None


def git(root: Path, *args: str, seconds: int | None = None) -> str:
    own = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    own["GIT_NO_LAZY_FETCH"] = "1"  # a partial clone would ask the network
    return subprocess.run(
        ("git", "-c", "core.quotePath=false", "-C", str(root), *args),
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=True,
        env=own,
        timeout=seconds,
    ).stdout


def started(root: Path, seconds: int | None = None) -> tuple[str, date] | None:
    """The commit that made a project of the template; None in any other repository."""
    try:
        mode = json.loads((root / MODE).read_text("utf-8"))["workspace_mode"]
    except OSError, ValueError, KeyError, TypeError:
        return None
    if mode != "derived":
        return None
    form = ("log", "--format=%H %cs", "-S", '"derived"', "--", MODE)
    log = git(root, *form, seconds=seconds).split()
    return (log[-2], date.fromisoformat(log[-1])) if log else None


def decided(root: Path) -> State | None:
    """What the user decided; None when nobody did or the file cannot be trusted."""
    try:
        state = json.loads((root / STATE).read_text("utf-8"))
        enabled, day, commit = state["enabled"], state["reported"], state["commit_id"]
        if not isinstance(enabled, bool):
            return None
        if day is None and commit is None:
            pass
        elif date.fromisoformat(day) > datetime.now(UTC).date():
            return None
        elif not re.fullmatch(r"[0-9a-f]{40,64}", commit):
            return None
    except OSError, ValueError, KeyError, TypeError:
        return None
    return State(schema_version=1, enabled=enabled, reported=day, commit_id=commit)


def keep(root: Path, state: State) -> None:
    path = root / STATE
    if path.resolve() != root.resolve() / STATE:
        raise ValueError(f"{STATE} leads through a link")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8", newline="\n")


def notice(root: Path) -> str:
    state = decided(root)
    if state is None and (root / STATE).exists():
        return f"Template feedback: {STATE} cannot be read; tell the user"
    if state is None:
        start = started(root, SECONDS)
        if not start or (datetime.now(UTC).date() - start[1]).days < DAYS:
            return ""
        return (
            "Template feedback is not decided: ask the user once whether improvements"
            f" may be reported to the template every week, then follow {SKILL}"
        )
    if not state["enabled"]:
        return ""
    if state["reported"] is None:
        return f"Template feedback: the first report is due; follow {SKILL}"
    passed = (datetime.now(UTC).date() - date.fromisoformat(state["reported"])).days
    if passed < DAYS:
        return ""
    return f"Template feedback: {passed} days since the last report; follow {SKILL}"


def status(root: Path) -> str:
    state = decided(root)
    if state is None and (root / STATE).exists():
        raise ValueError(f"{STATE} cannot be read")
    if state and not state["enabled"]:
        return "Weekly reports: off."
    if git(root, "rev-parse", "--is-shallow-repository").strip() == "true":
        raise ValueError("the history is cut off; run: git fetch --unshallow")
    start = started(root)
    if start is None:
        raise ValueError("the history does not show that a template made this project")
    weekly = "on" if state else "not decided"
    since, new = start[0], f"since the start on {start[1]}"
    if state and state["commit_id"]:
        try:
            git(root, "merge-base", "--is-ancestor", state["commit_id"], "HEAD")
            since, new = state["commit_id"], f"since the report on {state['reported']}"
        except subprocess.CalledProcessError:
            new += " (the reported commit is not in this history)"
    ours = set(git(root, "ls-tree", "-r", "--name-only", start[0]).split("\n"))
    after = set(git(root, "rev-list", f"{since}..HEAD").split())
    form = ("log", "--reverse", "--no-merges", "-M", "--name-status")
    log = git(root, *form, "--format=%x00%H%n%h %cs %s", f"{start[0]}..HEAD")
    lines = []
    for entry in filter(None, log.split("\0")):
        commit, subject, *changes = entry.split("\n")
        own = []
        for change in filter(None, changes):
            _, name, *moved = change.split("\t")
            if name in ours:
                ours.update(moved)  # a file of the template under its new name
                own += [] if FILLED.match(name) else [moved[0] if moved else name]
        if own and commit in after:
            lines += [subject, *(f"  {name}" for name in own)]
    head = f"Weekly reports: {weekly}. Changes to files of the template {new}:"
    return "\n".join([head, *lines]) if lines else head + " none"


def switch(root: Path, enabled: bool) -> None:
    state = decided(root)
    if state is None:
        if (root / STATE).exists():
            raise ValueError(f"{STATE} cannot be read; repair it, or remove it first")
        state = State(schema_version=1, enabled=enabled, reported=None, commit_id=None)
    state["enabled"] = enabled
    keep(root, state)


def record(root: Path) -> None:
    state = decided(root)
    if state is None or not state["enabled"]:
        raise ValueError("weekly reports are off or not decided; nothing was noted")
    state["reported"] = datetime.now(UTC).date().isoformat()
    state["commit_id"] = git(root, "rev-parse", "HEAD").strip()
    keep(root, state)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    commands = ("status", "notice", "record", "on", "off")
    parser.add_argument("command", nargs="?", default="status", choices=commands)
    root = Path(__file__).resolve().parents[4]
    parser.add_argument("--root", type=Path, default=root)
    args = parser.parse_args(argv)
    if isinstance(sys.stdout, io.TextIOWrapper):  # not the code page of Windows
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    said = ""
    try:
        match args.command:
            case "status":
                said = status(args.root)
            case "notice":
                said = notice(args.root)
            case "record":
                record(args.root)
            case _:
                switch(args.root, args.command == "on")
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        if args.command == "notice":
            return 0  # a session starts all the same
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if said:
        print("".join(c if c.isprintable() or c == "\n" else "?" for c in said))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
