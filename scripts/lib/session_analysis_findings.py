"""Review findings that carry the same key in more than one review row.

`session_analysis_support.operational_patterns` calls `repeated`. It reads the evidence
tables of the Tasks in the checkout and keeps only the keys, Task and evidence IDs and
the day a Task was last updated, never the text of a row. A reviewer names a finding
`[finding: key]` (Independent Review R10); what follows from a repeated key is the
user's decision.
"""

import re
from datetime import datetime
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

KEY = re.compile(r"\[finding: ([a-z0-9]+(?:-[a-z0-9]+)*)\]")
CELL = r"(?:\\.|[^|\\\n])*"  # an escaped pipe does not end a cell
ROW = re.compile(rf"^\|\s*(EVD-\d+)\s*\|{CELL}\|{CELL}\|\s*review\s*\|.*$", re.M | re.I)
UPDATED = re.compile(r'^updated: "(\d{4}-\d\d-\d\d)"$', re.M)
# Problem, proposal, risk and acceptance test of the candidate.
CANDIDATE = (
    "Independent reviews reported the same kind of finding",
    "Decide on a rule, a Skill reference or a check that prevents it",
    "One key can cover findings with different causes",
    "No later review row names this key",
)
TASK = re.compile(r'^artifact_id: "([A-Z0-9-]+)"$', re.M)


def _dated(day: str) -> datetime | None:
    try:
        return datetime.fromisoformat(f"{day}T00:00:00+00:00")
    except ValueError:
        return None  # not a date


def repeated(root: Path, since: datetime, moment: datetime) -> dict[str, list[str]]:
    """Per key, the review rows that name it, when at least two do.

    Only Tasks updated after the day of `since`, up to `moment`, count. The caller's window
    is no longer than the life of a decision, so a rejected key needs a new row.
    """
    named: dict[str, list[str]] = {}
    for path in sorted(root.glob("docs/03.specs/*/01.tasks/*.md")):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError, UnicodeError:
            continue  # an unreadable Task is unobserved, never zero
        day, task = UPDATED.search(text), TASK.search(text)
        dated = _dated(day[1]) if day else None
        if not dated or not task or not since.date() < dated.date() <= moment.date():
            continue
        for row in ROW.finditer(text):
            for key in sorted(set(KEY.findall(row[0]))):
                ref = f"finding:{day[1]}T00:00:00Z:{task[1]}:{row[1]}"  # ty: ignore[not-subscriptable]
                named.setdefault(key, []).append(ref)
    return {key: refs for key, refs in sorted(named.items()) if len(refs) > 1}
