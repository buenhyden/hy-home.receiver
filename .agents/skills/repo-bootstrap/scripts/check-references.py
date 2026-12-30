#!/usr/bin/env python3
"""Check the repo-bootstrap references before an agent relies on them.

Reports, for every document under ../references/ other than the index, a
missing Sources, Applicability, Review by or Refresh trigger section, a source
entry without an access or query date, and a Review by date that has passed
(REFRESH_DUE, which sends the agent to references/REFRESH.md). A source marked
not re-fetched or not re-verified is listed as UNVERIFIED_SOURCE for the next
refresh without failing. It also checks
that every `./` link of the references' README indexes resolves and that the
indexes link every document. Stdlib only; it reads nothing outside the Skill folder.

Usage: python3 .agents/skills/repo-bootstrap/scripts/check-references.py [--today YYYY-MM-DD]
Exit 0 when every document is complete and current, 1 otherwise.
"""

import argparse
import datetime as dt
import re
import sys
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

REFERENCES = Path(__file__).resolve().parent.parent / "references"
SECTIONS = ("Sources", "Applicability", "Review by", "Refresh trigger")
DATE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")
DATED = re.compile(r"(?i)(?:accessed|queried|run|reviewed) \d{4}-\d{2}-\d{2}")
UNVERIFIED = re.compile(r"(?i)not re-(?:fetched|verified)")


def section(text: str, title: str) -> str | None:
    match = re.search(rf"(?ms)^### {re.escape(title)}\n(.*?)(?=^#{{2,3}} |\Z)", text)
    return match.group(1).strip() if match else None


def check(root: Path, today: dt.date, notes: list[str]) -> list[str]:
    findings: list[str] = []
    documents = sorted(p for p in root.rglob("*.md") if p.name != "README.md")
    for path in documents:
        name = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        for title in SECTIONS:
            if not section(text, title):
                findings.append(f"MISSING_SECTION: {name}: {title}")
        sources = section(text, "Sources") or ""
        if path.name != "REFRESH.md":
            for line in sources.splitlines():
                if line.startswith("- ") and UNVERIFIED.search(line):
                    notes.append(f"UNVERIFIED_SOURCE: {name}: {line[:80]}")
                elif line.startswith("- ") and not DATED.search(line):
                    findings.append(f"UNDATED_SOURCE: {name}: {line[:80]}")
        review = DATE.search(section(text, "Review by") or "")
        if section(text, "Review by") and not review:
            findings.append(f"UNDATED_REVIEW: {name}: Review by has no YYYY-MM-DD date")
        elif review and dt.date.fromisoformat(review.group(1)) < today:
            findings.append(
                f"REFRESH_DUE: {name}: review by {review.group(1)}; follow REFRESH.md"
            )
    linked: set[str] = set()
    for index in sorted(root.rglob("README.md")):
        for target in re.findall(
            r"\]\(\./([^)#]+)\)", index.read_text(encoding="utf-8")
        ):
            path = (index.parent / target).relative_to(root).as_posix()
            if not (root / path).is_file():
                findings.append(
                    f"BROKEN_INDEX_LINK: {index.relative_to(root)} -> {target}"
                )
            linked.add(path)
    for path in documents:
        if path.relative_to(root).as_posix() not in linked:
            findings.append(f"UNINDEXED: {path.relative_to(root).as_posix()}")
    return findings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--today", type=dt.date.fromisoformat, default=dt.date.today())
    args = parser.parse_args(argv)
    notes: list[str] = []
    findings = check(REFERENCES, args.today, notes)
    for note in notes:
        print(note)
    for finding in findings:
        print(finding)
    if not findings:
        print("References are complete and current.")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
