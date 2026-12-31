#!/usr/bin/env python3
"""Tell a project when, and from which changes, to report improvements of its template.

A project made from this template corrects some files that it received. Those changes
show what the template should do better. `notice` prints one line when a week has passed
since the last report, `status` lists the changes, and `record` keeps the user's answer
and the day. It sends nothing: an agent writes the issues. A repository that was not made
from the template hears nothing until its user agreed and `record` noted it.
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

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

MODE = ".project-template.json"
RECORD = ".agents/config/template-feedback.json"
GUIDE = "docs/00.workspace/06.maintenance/0001-workspace-maintenance.md"
STEP = "Improvements of the template"
DAYS = 7
# Every project fills these; a change there says nothing about the template.
FILLED = re.compile(
    r"docs/(?:0[1-5]|90|98)\.|docs/99\.templates/registry\.json$|(?:README|CHANGELOG)\.md$"
    r"|\.agents/config/|\.project-template\.json$"
)


# What a repository that was not made from the template can have in common with it.
SHARED = re.compile(
    r"(?:\.agents|\.claude|\.codex|\.github|scripts|docs/00\.workspace|docs/99\.templates)/"
    r"|(?:AGENTS|CLAUDE)\.md$"
)
# The record is read at every session start, so nothing but a name may stand in it.
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/(?!\.{1,2}$)[A-Za-z0-9._-]{1,100}")


def git(root: Path, *args: str) -> str:
    command = ("git", "-c", "core.quotePath=false", "-C", str(root), *args)
    own = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.run(
        command,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=True,
        env=own,
    ).stdout


def git_fails(root: Path, *args: str) -> bool:
    try:
        git(root, *args)
    except subprocess.CalledProcessError:
        return True
    return False


def mode(root: Path) -> str | None:
    """What the repository says it is: "template", "derived", or nothing known."""
    try:
        return json.loads((root / MODE).read_text("utf-8"))["workspace_mode"]
    except OSError, ValueError, KeyError, TypeError:
        return None


def started(root: Path) -> tuple[str, date] | None:
    """The commit that made a project of the template; None in any other repository."""
    if mode(root) != "derived":
        return None
    log = git(root, "log", "--format=%H %cs", "-S", '"derived"', "--", MODE).split()
    return (log[-2], date.fromisoformat(log[-1])) if log else None


def recorded(root: Path) -> tuple[str | None, date, str] | None:
    """The template's repository (None: the user refused), the day and the last commit."""
    try:
        record = json.loads((root / RECORD).read_text("utf-8"))
        name, commit = record["repository"], record["commit"]
        day = date.fromisoformat(record["reported"])
        if name is not None and not NAME.fullmatch(name):
            return None
        if day > datetime.now(UTC).date():
            return None
        return (name, day, commit) if re.fullmatch(r"[0-9a-f]{40,64}", commit) else None
    except OSError, ValueError, KeyError, TypeError:
        return None


def notice(root: Path) -> str:
    start, record = started(root), recorded(root)
    since = record[1] if record else start[1] if start else None
    if since is None or mode(root) == "template" or (record and record[0] is None):
        return ""
    passed = (datetime.now(UTC).date() - since).days
    if passed < DAYS:
        return ""
    do = (
        f"report them to {record[0]}"
        if record
        else "ask the user once whether improvements may be reported to the template"
    )
    guide = root / GUIDE
    here = guide.is_file() and STEP in guide.read_text("utf-8", errors="replace")
    owner = record[0] if record else "the template"
    place = GUIDE if here else f"{GUIDE} of {owner}"
    script = Path(__file__).resolve()
    if script.is_relative_to(root.resolve()):
        script = script.relative_to(root.resolve())
    return (
        f"Template feedback: {passed} days without a report; {do} "
        f"(`python3 -B {script.as_posix()}`; step '{STEP}' in {place})"
    )


def status(root: Path) -> str:
    if git(root, "rev-parse", "--is-shallow-repository").strip() == "true":
        raise ValueError("the history is cut off; run: git fetch --unshallow")
    start, record = started(root), recorded(root)
    if mode(root) == "template":
        return "This is the template."
    if start is None and record is None:
        if mode(root) == "derived":
            return "This project was made from the template, but that is not committed."
        return (
            "Not made from the template as far as the history shows. Once the user agreed "
            "to report improvements, note it: record --repository <owner/name>"
        )
    known = record and not git_fails(root, "cat-file", "-e", f"{record[2]}^{{commit}}")
    new = set(git(root, "rev-list", f"{record[2]}..HEAD").split()) if known else None
    if start:
        day = record[1] if known else start[1]
        head, span = (
            f"Changes to files of the template since {day}:",
            [f"{start[0]}..HEAD"],
        )
        ours = set(git(root, "ls-tree", "-r", "--name-only", start[0]).split("\n"))
    else:
        assert record
        head = f"Changes to what may be shared with the template since {record[1]}:"
        span = [f"{record[2]}..HEAD"] if known else [f"--since={record[1]}T00:00:00Z"]
        ours = set()
    if record and not known:
        gap = "" if start else " (older commits that were merged later may be missing)"
        head = f"The reported commit is not in this clone{gap}. {head}"
    form = "--format=%x00%H%n%h %cs %s"
    log = git(
        root, "log", "--reverse", "--no-merges", "-M", "--name-status", form, *span
    )
    lines = [head]
    for entry in filter(None, log.split("\0")):
        commit, subject, *changes = entry.split("\n")
        own = []
        for change in filter(None, changes):
            _, name, *moved = change.split("\t")
            if name in ours or (start is None and SHARED.match(name)):
                ours.update(moved)  # a file of the template under its new name
                own += [] if FILLED.match(name) else [moved[0] if moved else name]
        if own and (new is None or commit in new):
            lines += [subject, *(f"  {name}" for name in own)]
    return "\n".join(lines) if lines[1:] else head + " none"


def record(root: Path, name: str | None) -> None:
    if mode(root) == "template":
        raise ValueError("the template does not report to itself")
    path = root / RECORD
    if path.resolve() != root.resolve() / RECORD:
        raise ValueError(f"{RECORD} leads through a link")
    data = {
        "schema_version": 1,
        "repository": name,
        "reported": datetime.now(UTC).date().isoformat(),
        "commit": git(root, "rev-parse", "HEAD").strip(),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument(
        "command", nargs="?", default="status", choices=("status", "notice", "record")
    )
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[2]
    )
    answer = parser.add_mutually_exclusive_group()
    answer.add_argument("--repository", help="record: owner/name of the template")
    answer.add_argument(
        "--decline", action="store_true", help="record: the user refused"
    )
    args = parser.parse_args(argv)
    if isinstance(sys.stdout, io.TextIOWrapper):  # not the code page of Windows
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if args.command == "record":
        if not args.decline and not NAME.fullmatch(args.repository or ""):
            parser.error("record needs --repository owner/name or --decline")
        try:
            record(args.root, args.repository)
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            parser.error(str(error))
        return 0
    try:
        said = notice(args.root) if args.command == "notice" else status(args.root)
    except (
        OSError,
        ValueError,
        AttributeError,
        subprocess.CalledProcessError,
    ) as error:
        if args.command == "notice":
            return 0  # a session starts all the same
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if said:
        print("".join(c if c.isprintable() or c == "\n" else "?" for c in said))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
