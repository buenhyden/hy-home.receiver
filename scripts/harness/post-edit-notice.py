#!/usr/bin/env python3
"""Tell the agent what the quick checks say about a file it has just edited.

A `PostToolUse` hook of Claude (`Edit|Write|MultiEdit`) and Codex (`apply_patch`)
gives the event on stdin. The answer is `additionalContext`, and only when a check
has something to say. It never changes a file, never blocks and always exits 0:
the commit hook and the pull request stay the gates, with
their own pinned tools. Antigravity takes no context after a tool, so it has no such
hook.

No code of another checkout runs: a file in another worktree is checked by this
checkout's own tools, and settings of that worktree are read only where they are
data.
"""

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[2]
BUDGET = 8  # seconds for all checks; the hook's own timeout is 15
MAX_FILES = 10
MAX_TEXT = 1500  # characters per check, so that a long report does not fill the context
PATCHED = re.compile(r"^\*\*\* (?:(?:Add|Update) File|Move to): (.+)$", re.M)
MAX_SIZE = 1_000_000  # bytes; a larger file would outlast the budget while it is parsed
# The formatter of a package. Its settings can name plugins, which are code, so only
# the settings and the program of this checkout are used, also for another worktree.
OXFMT = ".oxfmtrc.json"
OXFMT_BIN = "node_modules/oxfmt/bin/oxfmt"
OXFMT_TYPES = (".ts", ".tsx", ".js", ".mjs", ".css", ".html", ".json")
OXLINT = ".oxlintrc.json"
OXLINT_BIN = "node_modules/oxlint/bin/oxlint"
OXLINT_TYPES = (".ts", ".tsx")
CHECKS = "scripts/project/checks.py"
BASELINE = ".secrets.baseline"
BINDING = ".agents/config/stack-profile-bindings.json"
RUFF_SETTINGS = "ruff.toml"
RUSTFMT_SETTINGS = "src-tauri/rustfmt.toml"


def run(args: list[str], cwd: Path, end: float) -> tuple[int, str]:
    """(exit code, output); (0, "") when the tool cannot answer in time."""
    left = end - time.monotonic()
    # A relative PATH entry would be looked up in `cwd`, which may be another worktree,
    # by this script and by every program it starts.
    search = os.environ.get("PATH", "").split(os.pathsep)
    search = os.pathsep.join(filter(os.path.isabs, search))
    # Windows looks in the current folder first, also here, unless this is set.
    os.environ["NoDefaultCurrentDirectoryInExePath"] = "1"
    tool = shutil.which(args[0], path=search)
    if left <= 0 or not tool:
        return 0, ""
    # Python reads Korean text with the code page of Windows unless told otherwise, and
    # detect-secrets silently skips a file that it cannot read.
    own = {"PATH": search, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"}
    # A file and no pipe: a program that is stopped can leave a child that keeps the pipe
    # open, and Python would wait for it.
    with tempfile.TemporaryFile() as said:
        try:
            done = subprocess.run(
                [tool, *args[1:]],
                cwd=cwd,
                stdout=said,
                stderr=subprocess.STDOUT,
                timeout=left,
                check=False,
                stdin=subprocess.DEVNULL,
                env={**os.environ, **own},
            )
        except OSError, subprocess.SubprocessError:
            return 0, ""
        said.seek(0)
        return done.returncode, said.read().decode(errors="replace").strip()


def edited(event: dict) -> list[Path]:
    """The files the tool named, resolved."""
    given = event.get("tool_input")
    given = given if isinstance(given, dict) else {}
    names = [given["file_path"]] if isinstance(given.get("file_path"), str) else []
    if isinstance(given.get("command"), str):
        names += [name.strip() for name in PATCHED.findall(given["command"])]
    cwd = event["cwd"] if isinstance(event.get("cwd"), str) else os.getcwd()
    paths = dict.fromkeys(Path(cwd, name).resolve() for name in names)
    return [path for path in paths if path.is_file()][:MAX_FILES]


def checkout(path: Path, end: float) -> Path | None:
    """The checkout of this repository that holds the file, unless Git ignores it."""
    ask = ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"]
    code, out = run([*ask, "--show-toplevel"], path.parent, end)
    here = out.splitlines()
    if code or len(here) != 2 or here[0] != run(ask, ROOT, end)[1]:
        return None
    ignored, _ = run(["git", "check-ignore", "-q", "--", str(path)], path.parent, end)
    return Path(here[1]) if ignored == 1 else None


def oxfmt(path: Path, root: Path) -> list[str]:
    """The read-only format check of the package that holds the file, if it has one."""
    for folder in path.parents:
        if path.suffix not in OXFMT_TYPES or not folder.is_relative_to(root):
            break
        package = ROOT / folder.relative_to(root)
        program, settings = package / OXFMT_BIN, package / OXFMT
        if settings.is_file() and program.is_file():
            own = ["-c", str(settings), "--disable-nested-config"]
            quiet = ["--no-error-on-unmatched-pattern", "--check"]
            return ["node", str(program), *own, *quiet]
    return []


def oxlint(path: Path, root: Path) -> tuple[list[str], Path] | None:
    """The lint check of a source file of this checkout, and the folder it runs in."""
    # Another worktree can lie inside this folder, with its own program and settings.
    if root != ROOT or path.suffix not in OXLINT_TYPES:
        return None
    for package in path.parents:
        if not package.is_relative_to(ROOT):
            break
        if (package / OXLINT).is_file() and (package / OXLINT_BIN).is_file():
            # The fixtures are wrong on purpose.
            mine = path.relative_to(package).parts
            if mine[0] in ("src", "tests") and "fixtures" not in mine:
                own = ["-c", OXLINT, "--disable-nested-config"]
                return ["node", OXLINT_BIN, *own], package
            break
    return None


def project_checks(path: Path, root: Path) -> dict[str, list[str]]:
    """The project's own checks for the file; they run in this checkout's root."""
    if path.suffix == ".rs" and root == ROOT and (ROOT / RUSTFMT_SETTINGS).is_file():
        own = ["--edition", "2024", "--config-path", str(ROOT / RUSTFMT_SETTINGS)]
        return {"rustfmt": ["rustfmt", "--check", *own]}
    relative = path.relative_to(root)
    binding = json.loads((ROOT / BINDING).read_text(encoding="utf-8"))
    found = {}
    for check in [c for p in binding["profiles"] for c in p["checks"]]:
        # A pattern without a star names the settings of the tool, not its files.
        mine = [part for part in check["impact_paths"] if "*" in part]
        if check["argv"][0] != "uvx" or not any(map(relative.full_match, mine)):
            continue
        # Without the files it names, so that the edited one takes their place.
        argv = [part for part in check["argv"] if not (ROOT / part).exists()]
        if argv[1].startswith("ruff@"):
            argv += ["--config", str(ROOT / RUFF_SETTINGS)]
            if argv[2] == "check" and root != ROOT:
                # The folders the settings name are this checkout's.
                argv += ["--extend-ignore", "F401"]
        elif argv[1].startswith("ty@") and root != ROOT:
            continue  # it reads the modules beside the file
        found[check["check_id"]] = argv
    return found


def secrets(path: Path, relative: str, end: float) -> str:
    """What the secret scan says. A fault in it must not cost the other notices."""
    try:
        return scan(path, relative, end)
    except Exception as error:  # noqa: BLE001 - its text could hold a part of the file
        return f"the scan could not run: {type(error).__name__}"


def scan(path: Path, relative: str, end: float) -> str:
    """The secret scan of the commit. It names the kind and the line only."""
    spec = importlib.util.spec_from_file_location("checks", ROOT / CHECKS)
    assert spec and spec.loader
    checks = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checks)
    if checks.scan_excluded(relative) or checks.scan_accepted(
        relative, path.read_bytes
    ):
        return ""
    with tempfile.TemporaryDirectory() as folder:
        # The scanner can write into its baseline, and it passes a file of that name.
        baseline = shutil.copy(ROOT / BASELINE, folder)
        args = [*checks.SECRET_SCANNER, "--baseline", baseline, "--", str(path)]
        code, out = run(args, ROOT, end)
    return out if code else ""


def notices(path: Path, root: Path, end: float) -> list[str]:
    """What each quick check of the file says, empty when it passes."""
    relative = path.relative_to(root).as_posix()
    if relative.endswith(".invalid.json") or path.stat().st_size > MAX_SIZE:
        return []
    with ThreadPoolExecutor() as pool:
        # At the same time, so that an edit waits only for the slowest one.
        scanned = pool.submit(secrets, path, relative, end)
        said = parsed(path) or [
            (name, out)
            for name, (code, out) in pool.map(
                lambda check: (check[0], run(check[1], check[2], end)),
                quick_checks(path, root, relative),
            )
            if code
        ]
    if secret := scanned.result():
        # The other tools can show the line with the secret.
        said = [(name, "see the file") for name, _ in said]
        said.append(("secret-scan", secret))
    return [f"{name} ({relative}):\n{out[:MAX_TEXT]}".rstrip() for name, out in said]


def parsed(path: Path) -> list[tuple[str, str]]:
    """Why a Python or JSON file cannot be read at all."""
    if path.suffix not in (".py", ".json"):
        return []
    try:
        text = path.read_text(encoding="utf-8")
        if path.suffix == ".py":
            compile(text, path.name, "exec", dont_inherit=True)
        else:
            json.loads(text)
    except (SyntaxError, ValueError, RecursionError) as error:
        return [("does not parse", str(error))]
    return []


def quick_checks(
    path: Path, root: Path, relative: str
) -> list[tuple[str, list[str], Path]]:
    """The name, the command and the folder of each check of the file."""
    checks: list[tuple[str, list[str], Path]] = []
    if tool := oxfmt(path, root):
        checks.append(("oxfmt", [*tool, f"./{relative}"], root))
    # It finds its type checker from the package's folder.
    if linter := oxlint(path, root):
        checks.append(("oxlint", [*linter[0], str(path)], linter[1]))
    # These start here, so that no program of another checkout runs; what ShellCheck
    # and the workflow linters may read beside the file is data.
    for name, tool in project_checks(path, root).items():
        checks.append((name, [*tool, str(path)], ROOT))
    return checks


def main() -> int:
    sys.dont_write_bytecode = True  # also for the scan's settings, which are a module
    found = []
    try:
        event = json.loads(sys.stdin.buffer.read())
        end = time.monotonic() + BUDGET
        for path in edited(event):
            root = checkout(path, end)
            found += notices(path, root, end) if root else []
    except Exception:  # noqa: BLE001,S110 - advisory: what it cannot read gets no notice
        pass
    if found:
        head = "Quick checks after the edit (advisory; no file was changed):"
        context = "\n".join([head, *found])
        out = {"hookEventName": "PostToolUse", "additionalContext": context}
        print(json.dumps({"hookSpecificOutput": out}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
