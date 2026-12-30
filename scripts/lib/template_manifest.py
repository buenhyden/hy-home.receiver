"""The identity of a template release, and where a project started.

`build` and `check` run while a release copy is prepared: the manifest names the agent
surface and the Stage 99 contracts with their hashes and versions, and one identity for
the whole tree. The identity is taken from Git's own file identifiers, so any commit
that holds the release gives it again. Bootstrap keeps the manifest and writes the
lineage record beside it. `lineage` reports; it writes nothing and applies nothing.
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

MANIFEST = ".agents/config/template-manifest.json"
CHANGELOG = "CHANGELOG.md"
# The manifest names the files, and the notes of a version come after them.
UNCOUNTED = (MANIFEST, CHANGELOG)
LINEAGE = ".agents/config/template-lineage.json"
INTAKE = ".agents/config/project-intake.json"
CONTRACTS = "docs/99.templates/01.contracts/"
REGISTRY = "docs/99.templates/registry.json"
SURFACE = (".agents/", ".claude/", ".codex/", CONTRACTS)
SURFACE_FILES = ("AGENTS.md", "CLAUDE.md", REGISTRY)
VERSION_KEYS = ("version", "contract_version", "catalog_version", "schema_version")


class ManifestError(Exception):
    """The given target is not a release this command can read."""


def _on_disk(root: Path) -> list[str]:
    found = []
    for folder, names, files in os.walk(root):
        linked = [n for n in names if os.path.islink(os.path.join(folder, n))]
        names[:] = [n for n in names if n != ".git" and n not in linked]
        found += [
            Path(folder, name).relative_to(root).as_posix()
            for name in files + linked
            if name != ".git"  # a worktree has a file of that name
        ]
    return [path for path in found if path not in UNCOUNTED]


def _git(root: Path, *args: str) -> str | None:
    try:
        done = subprocess.run(
            ["git", "-C", str(root), *args], capture_output=True, check=False
        )
    except OSError:
        return None
    return os.fsdecode(done.stdout) if done.returncode == 0 else None


def _digest(data: bytes) -> str:
    """A labelled hash: a bare one reads as a secret to a project's secret scan."""
    return "sha256:" + hashlib.sha256(data).hexdigest()


def _identity(entries: dict[str, tuple[str, str]]) -> str:
    """One digest over `mode blob path`, the lines `git ls-tree -r` prints."""
    lines = (f"{mode} {blob} {path}\n" for path, (mode, blob) in entries.items())
    text = "".join(sorted(lines, key=lambda line: line.split(" ", 2)[2]))
    return _digest(os.fsencode(text))


def tree(root: Path) -> str:
    """The identity of the files on disk, without the manifest and the changelog."""
    entries = {}
    for path in _on_disk(root):
        file = root / path
        if file.is_symlink():
            mode, data = "120000", os.fsencode(os.readlink(file))
        else:
            mode = "100755" if file.stat().st_mode & 0o100 else "100644"
            data = file.read_bytes()
        blob = hashlib.sha1(b"blob %d\0" % len(data) + data, usedforsecurity=False)
        entries[path] = (mode, blob.hexdigest())
    return _identity(entries)


def committed_tree(root: Path, commit: str = "HEAD") -> str | None:
    """The same identity from a commit; None when Git cannot give it."""
    listed = _git(root, "ls-tree", "-r", "-z", "--full-tree", commit)
    if listed is None:
        return None
    entries = {}
    for line in filter(None, listed.split("\0")):
        head, _, path = line.partition("\t")
        mode, _, blob = head.split(" ")
        if path not in UNCOUNTED:
            entries[path] = (mode, blob)
    return _identity(entries)


def _surface(paths: list[str]) -> list[str]:
    own = {MANIFEST, LINEAGE}
    return sorted(
        path
        for path in paths
        if (path.startswith(SURFACE) or path in SURFACE_FILES) and path not in own
    )


def contracts(root: Path) -> list[dict[str, str]]:
    """Identifier, version and path of each versioned Stage 99 contract."""
    found = []
    files = [*sorted((root / CONTRACTS).glob("*.json")), root / REGISTRY]
    for file in files:
        try:
            data = json.loads(file.read_text(encoding="utf-8"))
        except OSError, ValueError:
            continue
        if not isinstance(data, dict):
            continue
        version = next((data[k] for k in VERSION_KEYS if k in data), None)
        if isinstance(version, str):
            name = str(data.get("contract_id") or file.stem)
            path = file.relative_to(root).as_posix()
            found.append({"id": name, "version": version, "path": path})
    return found


def build(root: Path) -> dict:
    files = {
        path: _digest((root / path).read_bytes()) for path in _surface(_on_disk(root))
    }
    return {
        "schema_version": "2.0.0",
        "tree": tree(root),
        "contracts": contracts(root),
        "files": files,
    }


def write(root: Path) -> None:
    text = json.dumps(build(root), indent=2, ensure_ascii=False) + "\n"
    (root / MANIFEST).parent.mkdir(parents=True, exist_ok=True)
    (root / MANIFEST).write_text(text, encoding="utf-8")


def read(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        texts = [data["tree"]]
        texts += [c[key] for c in data["contracts"] for key in ("id", "version")]
        if isinstance(data["files"], dict) and all(isinstance(t, str) for t in texts):
            return data
    except OSError, ValueError, KeyError, TypeError, RecursionError:
        pass
    raise ManifestError(f"{path} is not a readable template manifest")


def check(root: Path) -> list[str]:
    """How the manifest and the files of a release differ; empty when they agree."""
    try:
        given = read(root / MANIFEST)
    except ManifestError as error:
        return [str(error)]
    actual = build(root)
    errors = [
        f"{path} differs from {MANIFEST}"
        for path in sorted({*given["files"], *actual["files"]})
        if given["files"].get(path) != actual["files"].get(path)
    ]
    if given["contracts"] != actual["contracts"]:
        errors.append(f"the contracts differ from {MANIFEST}")
    if given["tree"] != actual["tree"]:
        errors.append(f"the files are not the tree {MANIFEST} names")
    return errors


def versions(root: Path) -> list[tuple[str, str | None]]:
    """The published versions, newest first, and the identity each one names."""
    try:
        text = (root / CHANGELOG).read_text(encoding="utf-8")
    except OSError, UnicodeError:
        return []
    entry = r"^## \[(v[^\]\s]+)\][^\n]*\n<!-- release-source: [^\n]*?(?:; tree: (\S+))? -->$"
    return [(m[1], m[2]) for m in re.finditer(entry, text, re.MULTILINE)]


def lineage(root: Path) -> str | None:
    """The record a new project keeps; None when its template carried no manifest."""
    try:
        origin = read(root / MANIFEST)
    except ManifestError:
        return None
    known = versions(root)
    same = committed_tree(root) == origin["tree"]
    named = next((v for v, tree in known if tree == origin["tree"]), None)
    record = {
        "schema_version": "2.0.0",
        # None when the files moved after the last version.
        "version": named if same else None,
        "last_version": known[0][0] if known else None,
        "tree": origin["tree"],
        "base_commit_matches": same,
        "contracts": [
            {"id": c["id"], "version": c["version"]} for c in origin["contracts"]
        ],
    }
    return json.dumps(record, indent=2, ensure_ascii=False) + "\n"


def _versions(items: list[dict[str, str]]) -> dict[str, str]:
    found: dict[str, set[str]] = {}
    for item in items:
        found.setdefault(item["id"], set()).add(item["version"])
    return {name: ", ".join(sorted(values)) for name, values in found.items()}


def origin_version(record: dict) -> str | None:
    """The version a project started from, or the last one before its release."""
    if version := record.get("version"):
        return version
    last = record.get("last_version")
    return f"after {last}, before the next version" if last else None


def report(root: Path, against: Path | None) -> list[str]:
    """What the project says of its origin, and how a release differs by contract and path."""
    try:
        record = json.loads((root / LINEAGE).read_text(encoding="utf-8"))
        same = "equal to" if record["base_commit_matches"] is True else "other than"
        lines = [f"origin: {record['tree']}"]
        lines[0] += f" (bootstrap started from a commit {same} that release)"
        if told := origin_version(record):
            lines.append(f"version: {told}")
        origin = record["tree"]
    except OSError, ValueError, KeyError, TypeError:
        lines, origin = ["origin: not recorded; compared by contracts and paths"], None
    if against is None:
        return lines
    target = read(against / MANIFEST if against.is_dir() else against)
    lines.append(f"compared with: {target['tree']}")
    lines.append("contract versions and paths follow; file contents are not compared")
    if target["tree"] == origin:
        lines.append("the project started from this release")
    here, there = _versions(contracts(root)), _versions(target["contracts"])
    for name in sorted({*here, *there}):
        old, new = here.get(name, "none"), there.get(name, "none")
        if old != new:
            lines.append(f"contract {name}: {old} -> {new}")
    listed = _git(root, "ls-files", "-z", "-co", "--exclude-standard")
    paths = _on_disk(root) if listed is None else listed.split("\0")
    own = {path for path in _surface(paths) if (root / path).is_file()} - {INTAKE}
    lines += [f"only in the template: {p}" for p in sorted({*target["files"]} - own)]
    lines += [f"only in the project: {p}" for p in sorted(own - {*target["files"]})]
    return lines


def _printable(line: str) -> str:
    """The line without control characters: a manifest may come from anywhere."""
    return "".join(c if c.isprintable() else repr(c)[1:-1] for c in line)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument(
        "command",
        choices=("build", "check", "identity", "lineage"),
        help="build and check are for a prepared release copy; identity prints the "
        "identity of --commit; lineage reports and changes nothing",
    )
    parser.add_argument("--commit", default="HEAD", help="identity: the commit")
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[2]
    )
    parser.add_argument(
        "--against",
        type=Path,
        help="lineage: a checkout of a template release, or its manifest file",
    )
    args = parser.parse_args(argv)
    if args.command == "build":
        write(args.root)
        return 0
    if args.command == "check":
        errors = check(args.root)
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1 if errors else 0
    if args.command == "identity":
        found = committed_tree(args.root, args.commit)
        if found is None:
            print("ERROR: Git cannot read that commit", file=sys.stderr)
            return 2
        print(found)
        return 0
    try:
        print("\n".join(map(_printable, report(args.root, args.against))))
    except ManifestError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
