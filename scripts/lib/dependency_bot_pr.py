#!/usr/bin/env python3
"""Check a bot PR's identity and scope, and a dependency bot's release age.

Policy: `.github/dependency-policy.json` (GitHub Repository Governance section 6).
A PR is a bot PR when its author is a declared bot or its head branch carries a
declared bot's prefix; every other PR passes untouched. A bot PR must match the
bot's numeric account ID and `Bot` type (never the login alone), come from a
branch of this repository (no fork), target a declared base and change only
declared paths. A dependency-bot PR must also show, for each changed Action
pin, a release older than its cooldown: major 14 days, minor and patch 7,
an exact trusted entry its own 1 to 3 days, a security fix 0 days when a
reviewed advisory in GitHub's database names the package, a vulnerable range
holding the old pin and a patched version the bump reaches. The age is the
newer of the release and the pinned commit's committer date and, unless the
release is immutable, the PR's server-recorded last update, which the upstream
cannot set. Every changed line must be a full `uses:` SHA pin with its version
comment, one commit per Action; the lowest old pin classifies the bump. Unreadable release data, a missing
timestamp, or a tag that no longer points at the pinned commit fails closed.
"""

import argparse
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from fnmatch import fnmatch
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Any
from collections.abc import Callable
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
POLICY_PATH = ROOT / ".github" / "dependency-policy.json"
API = "https://api.github.com"
HUNK_RE = re.compile(r"^@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@")
HEADER_PREFIXES = ("diff --git ", "index ", "--- ", "+++ ")
USES_RE = re.compile(
    r"^([+-])\s*(?:-\s*)?uses:\s*['\"]?([\w.-]+/[\w.-]+(?:/[\w./-]+)?)@"
    r"([0-9a-f]{40})['\"]?\s*#\s*(v?\d+(?:\.\d+)*)\s*$"
)

Fetch = Callable[[str], Any]


@dataclass(frozen=True)
class Change:
    package: str  # owner/repo[/path] as pinned
    old_tag: str
    new_tag: str
    new_sha: str

    @property
    def repository(self) -> str:
        return "/".join(self.package.split("/")[:2])


def load_policy(path: Path = POLICY_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def version(tag: str) -> tuple[int, ...]:
    return tuple(int(part) for part in tag.lstrip("v").split("."))


def action_changes(diff_text: str) -> tuple[list[Change], list[str]]:
    """Pair removed and added `uses:` pins by action from a `--unified=0` diff.

    Every changed line must be a full pin; anything else is an error.
    """
    old: dict[str, str] = {}
    new: dict[str, set[tuple[str, str]]] = {}
    errors: list[str] = []
    remaining = 0
    for line in diff_text.splitlines():
        if line.startswith("\\ "):  # "\ No newline at end of file"
            continue
        if remaining:
            remaining -= 1
            match = USES_RE.match(line)
            if not match:
                errors.append(f"changed line is not a full SHA pin: {line[:120]}")
                continue
            sign, package, sha, tag = match.groups()
            if sign == "-":
                # The lowest old pin classifies the bump (v3 and v4.1 -> v4.2 is major).
                if package not in old or version(tag) < version(old[package]):
                    old[package] = tag
            else:
                new.setdefault(package, set()).add((sha, tag))
        elif hunk := HUNK_RE.match(line):
            remaining = sum(int(n) if n is not None else 1 for n in hunk.groups())
        elif not line.startswith(HEADER_PREFIXES):
            errors.append(f"unexpected diff line: {line[:120]}")
    changes: list[Change] = []
    for package, pins in sorted(new.items()):
        if len(pins) > 1:
            errors.append(f"{package} is pinned to different commits or tags")
            continue
        ((sha, tag),) = pins
        changes.append(Change(package, old.get(package, ""), tag, sha))
    for package in sorted(set(old) - set(new)):
        errors.append(f"{package} pin removed without a replacement")
    if not changes and not errors:
        errors.append("no Action pin change found")
    return changes, errors


def update_type(change: Change) -> str:
    if not change.old_tag:
        return "new"
    before, after = version(change.old_tag), version(change.new_tag)
    if before == after:
        return "retag"
    if before[:1] != after[:1]:
        return "major"
    if before[:2] != after[:2]:
        return "minor"
    return "patch"


def trusted_days(
    change: Change, kind: str, policy: dict[str, Any], now: datetime
) -> int | None:
    for entry in policy.get("trusted_entries", []):
        if (
            entry.get("ecosystem") == "github-actions"
            and entry.get("package") == change.repository
            and kind in entry.get("update_types", [])
            and entry.get("owner")
            and entry.get("reason")
            and now.date().isoformat() <= str(entry.get("expires", ""))
        ):
            days = entry.get("days", policy["trusted_default_days"])
            if days in policy["trusted_allowed_days"]:
                return days
    return None


VERSION_RE = r"v?\d+(?:\.\d+)*"
BOUND_RE = re.compile(rf"\s*(<=|>=|<|>|=)\s*({VERSION_RE})\s*")


def in_range(tag: str, spec: str) -> bool:
    """True when `tag` satisfies every `op version` bound; unparseable is False."""
    current = version(tag)
    for bound in spec.split(","):
        match = BOUND_RE.fullmatch(bound)
        if not match:
            return False
        op, limit = match.group(1), version(match.group(2))
        if not {
            "<": current < limit,
            "<=": current <= limit,
            ">": current > limit,
            ">=": current >= limit,
            "=": current == limit,
        }[op]:
            return False
    return True


def is_security_fix(change: Change, fetch: Fetch) -> bool:
    """A reviewed, not withdrawn advisory in GitHub's advisory database must name
    this Action, hold the old pin inside its vulnerable range and name a patched
    version the bump reaches. The PR text names nothing: anyone who can edit it
    could cite an unrelated advisory."""
    # ponytail: first 100 advisories only; page through when an Action has more.
    found = fetch(
        f"{API}/advisories?ecosystem=actions&type=reviewed"
        f"&affects={change.repository}&per_page=100"
    )
    for advisory in found if isinstance(found, list) else []:
        if (
            not isinstance(advisory, dict)
            or advisory.get("type") != "reviewed"
            or advisory.get("withdrawn_at") is not None
        ):
            continue
        for item in advisory.get("vulnerabilities") or []:
            package = item.get("package") or {}
            patched = item.get("first_patched_version") or ""
            vulnerable = item.get("vulnerable_version_range")
            if (
                package.get("ecosystem") == "actions"
                and str(package.get("name", "")).lower() == change.repository.lower()
                and re.fullmatch(VERSION_RE, patched)
                and version(change.old_tag)
                < version(patched)
                <= version(change.new_tag)
                and vulnerable
                and in_range(change.old_tag, str(vulnerable))
            ):
                return True
    return False


def parse_time(value: Any) -> datetime | None:
    try:
        moment = datetime.fromisoformat(str(value))
    except ValueError:
        return None
    return moment if moment.tzinfo else None


def release_age_errors(
    changes: list[Change],
    policy: dict[str, Any],
    now: datetime,
    fetch: Fetch,
    *,
    pr_updated: datetime | None,
) -> list[str]:
    errors: list[str] = []
    if pr_updated is None or pr_updated > now:
        return ["PR update time unknown; not adoptable"]
    for change in changes:
        label = f"{change.package} {change.old_tag or '(new)'} -> {change.new_tag}"
        kind = update_type(change)
        if kind in {"retag", "new"}:
            errors.append(
                f"{label}: {kind} has no comparable release; review it by hand"
            )
            continue
        commit = fetch(f"{API}/repos/{change.repository}/commits/{change.new_tag}")
        if not isinstance(commit, dict) or not commit:
            errors.append(f"{label}: release data could not be read; not adoptable")
            continue
        if commit.get("sha") != change.new_sha:
            errors.append(f"{label}: tag does not point at the pinned commit")
            continue
        committed = parse_time(
            ((commit.get("commit") or {}).get("committer") or {}).get("date")
        )
        if committed is None or committed > now:
            errors.append(f"{label}: commit time unknown; not adoptable")
            continue
        if is_security_fix(change, fetch):
            days, why = policy["security_days"], "security fix"
        elif kind == "major":
            days, why = policy["major_days"], "major"
        else:
            days = trusted_days(change, kind, policy, now)
            why = f"trusted {kind}"
            if days is None:
                days, why = policy[f"{kind}_days"], kind
        release = (
            fetch(f"{API}/repos/{change.repository}/releases/tags/{change.new_tag}")
            or {}
        )
        published = parse_time(release.get("published_at"))
        if published is None or published > now:
            errors.append(f"{label}: release time unknown; not adoptable ({why})")
            continue
        # Release and commit dates are upstream-controlled; only an immutable
        # release fixes them, so a mutable one also waits from the PR's own
        # server-recorded last update, which restarts when the head changes.
        start = max(published, committed)
        if release.get("immutable") is not True:
            start = max(start, pr_updated)
        not_before = start + timedelta(days=days)
        if now < not_before:
            errors.append(
                f"{label}: {why} cooldown {days} days; not before {not_before.isoformat()}"
            )
    return errors


def identity_errors(
    event: dict[str, str], paths: list[str], policy: dict[str, Any]
) -> list[str] | None:
    """Return None for a non-bot PR, else the bot PR's identity and scope errors."""
    bots: dict[str, dict[str, Any]] = policy.get("bots")  # ty: ignore[invalid-assignment]
    needed = {"id", "branch_prefix", "base", "paths"}
    if not isinstance(bots, dict) or any(
        not isinstance(spec, dict) or not needed <= set(spec) for spec in bots.values()
    ):
        return [
            ".github/dependency-policy.json needs `bots`, each entry with "
            + ", ".join(sorted(needed))
        ]
    author = event["author"]
    claimed = [
        name
        for name, spec in bots.items()
        if event["head_ref"].startswith(spec["branch_prefix"])
    ]
    if author not in bots and not claimed:
        return None
    if author not in bots:
        return [f"head branch claims {claimed[0]} but the author is {author}"]
    spec = bots[author]
    errors: list[str] = []
    if event["author_id"] != str(spec["id"]) or event["author_type"] != "Bot":
        errors.append(f"author {author} is not the bot account {spec['id']}")
    if event["head_repo"] != event["base_repo"]:
        errors.append(f"head repository {event['head_repo']} is a fork")
    if not event["head_ref"].startswith(spec["branch_prefix"]):
        errors.append(f"head branch {event['head_ref']} lacks {spec['branch_prefix']}")
    if event["base_ref"] not in spec["base"]:
        errors.append(f"base {event['base_ref']} is not one of {spec['base']}")
    for path in paths:
        if not any(fnmatch(path, pattern) for pattern in spec["paths"]):
            errors.append(f"path {path} is outside {author}'s scope")
    return errors


def pin_errors(
    paths: list[str],
    diff: Callable[..., str],
    policy: dict[str, Any],
    pr_updated: datetime | None,
) -> list[str]:
    """The pin and release-age errors of the changed files under `.github/`.

    Only Actions need this: Dependabot has no major wait for them. A package
    manager's files wait by the cooldown of their own entry.
    """
    pinned = [path for path in paths if path.startswith(".github/")]
    if not pinned:
        return []
    changes, errors = action_changes(diff("--unified=0", "--", *pinned))
    return errors + release_age_errors(
        changes, policy, datetime.now(UTC), fetch_json, pr_updated=pr_updated
    )


# Named, because the runner starts this with a Python that reads `except A, B:` as an error.
NO_ANSWER = (urllib.error.URLError, TimeoutError, ValueError)


def fetch_json(url: str) -> Any:
    # Only the GitHub API over HTTPS is opened; any other scheme or host reads as missing data.
    if not url.startswith(API + "/"):
        return None
    request = urllib.request.Request(  # noqa: S310
        url, headers={"Accept": "application/vnd.github+json"}
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:  # noqa: S310 - URL restricted to API above
            return json.load(response)
    except NO_ANSWER:
        return None


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=os.getcwd(), check=True, capture_output=True, text=True
    ).stdout


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base",
        default=os.environ.get("BASE_SHA"),
        help="PR base commit; by default BASE_SHA of the environment",
    )
    parser.add_argument(
        "--head",
        default=os.environ.get("HEAD_SHA"),
        help="PR head commit; by default HEAD_SHA of the environment",
    )
    parser.add_argument("--policy", type=Path, default=POLICY_PATH)
    parser.add_argument(
        "--classify",
        action="store_true",
        help="print `bot` or `not-bot` from the event alone, reading no commit",
    )
    args = parser.parse_args(argv)
    if not args.classify and not (args.base and args.head):
        parser.error("--base and --head are required unless --classify is given")
    env = os.environ
    event = {
        key: env.get(f"PR_{key.upper()}", "")
        for key in (
            "author",
            "author_id",
            "author_type",
            "head_repo",
            "base_repo",
            "head_ref",
            "base_ref",
        )
    }
    try:
        policy = load_policy(args.policy)
    except (OSError, ValueError) as error:
        print(
            f"bot PR check: {args.policy} of the base cannot be read ({error}); restore"
            " it on the base branch before other pull requests",
            file=sys.stderr,
        )
        return 1
    if args.classify:
        print("not-bot" if identity_errors(event, [], policy) is None else "bot")
        return 0
    span = f"{args.base}...{args.head}"
    paths = [
        line
        for line in git("diff", "--no-renames", "--name-only", span).splitlines()
        if line
    ]
    errors = identity_errors(event, paths, policy)
    if errors is None:
        print("bot PR check: not a bot PR")
        return 0
    if not errors and policy["bots"][event["author"]].get("release_age"):
        errors = pin_errors(
            paths,
            lambda *args: git("diff", "--no-renames", "--no-ext-diff", span, *args),
            policy,
            parse_time(env.get("PR_UPDATED_AT", "")),
        )
    for error in errors:
        print(f"bot PR check: {error}", file=sys.stderr)
    print(f"bot PR check: {'FAIL' if errors else 'PASS'} ({event['author']})")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
