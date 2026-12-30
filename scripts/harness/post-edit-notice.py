#!/usr/bin/env python3
"""Tell the agent what the quick checks say about a file it has just edited.

A `PostToolUse` hook of Claude (`Edit|Write|MultiEdit`) and Codex (`apply_patch`)
gives the event on stdin. The answer is `additionalContext`, and only when a check
has something to say. It never changes a file, never blocks and always exits 0:
the commit hook and the pull request stay the gates, with
their own pinned tools. Antigravity takes no context after a tool, so it has no such
hook.

No code of another checkout runs: a file in another worktree is checked by this
checkout's own validator and by tools whose configuration is data.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

ROOT = Path(__file__).resolve().parents[2]
BUDGET = 8  # seconds for all checks; the hook's own timeout is 15
MAX_FILES = 10
MAX_TEXT = 1500  # characters per check, so that a long report does not fill the context
PATCHED = re.compile(r"^\*\*\* (?:(?:Add|Update) File|Move to): (.+)$", re.M)
DOCUMENTS = "scripts/validation/documents.py"
MAX_SIZE = 1_000_000  # bytes; a larger file would outlast the budget while it is parsed
# suffix -> (the configuration that says this checkout uses the tool, its read-only
# form). Without it a tool would judge by its own defaults, which nobody here chose.
# A tool that is not installed is left to the commit hook.
YAMLLINT = ((".yamllint",), ("yamllint", "--format", "parsable"))
SHELL = (((), ("bash", "-n")), ((), ("shellcheck", "--format", "gcc")))
TOOLS = {
    ".sh": SHELL,
    ".bash": SHELL,
    ".yaml": (YAMLLINT,),
    ".yml": (YAMLLINT,),
    ".md": (((".markdownlint-cli2.yaml",), ("markdownlint-cli2", "--")),),
}
# These load configuration files that are code, also from the file's own folder.
LOADS_CODE = ("markdownlint-cli2",)
# The formatter of a package. Its settings can name plugins, which are code, so only
# the settings and the program of this checkout are used, also for another worktree.
OXFMT = ".oxfmtrc.json"
OXFMT_BIN = "node_modules/oxfmt/bin/oxfmt"
OXFMT_TYPES = (".ts", ".tsx", ".js", ".mjs", ".css", ".html", ".json")
OXLINT = ".oxlintrc.json"
OXLINT_BIN = "node_modules/oxlint/bin/oxlint"
OXLINT_TYPES = (".ts", ".tsx")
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
    try:
        done = subprocess.run(
            [tool, *args[1:]],
            cwd=cwd,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=left,
            check=False,
            stdin=subprocess.DEVNULL,
            env={**os.environ, "PATH": search, "PYTHONDONTWRITEBYTECODE": "1"},
        )
    except OSError, subprocess.SubprocessError:
        return 0, ""
    return done.returncode, (done.stdout + done.stderr).strip()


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


def configured(root: Path, names: tuple[str, ...]) -> bool:
    """Whether the checkout sets the tool up."""
    return not names or any((root / name).is_file() for name in names)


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
            if path.is_relative_to(package / "src"):
                own = ["-c", OXLINT, "--disable-nested-config"]
                return ["node", OXLINT_BIN, *own], package
            break
    return None


def project_checks(path: Path, root: Path) -> dict[str, list[str]]:
    """The project's own checks for the file; they run in this checkout's root."""
    if path.suffix == ".rs" and root == ROOT and (ROOT / RUSTFMT_SETTINGS).is_file():
        own = ["--edition", "2024", "--config-path", str(ROOT / RUSTFMT_SETTINGS)]
        return {"rustfmt": ["rustfmt", "--check", *own]}
    if path.suffix != ".py" or not (ROOT / RUFF_SETTINGS).is_file():
        return {}
    binding = json.loads((ROOT / BINDING).read_text(encoding="utf-8"))
    found = {}
    for check in [c for p in binding["profiles"] for c in p["checks"]]:
        argv = check["argv"]
        if argv[0] != "uvx" or "edit" not in check["stages"]:
            continue
        if argv[1].startswith("ruff@"):
            # The folders the settings name are this checkout's.
            passed_on = [] if root == ROOT else ["--extend-ignore", "F401"]
            own = ["--config", str(ROOT / RUFF_SETTINGS)]
            own += passed_on if argv[2] == "check" else []
            found[check["check_id"]] = [*argv, *own]
        elif root == ROOT:  # ty reads the modules beside the file
            found[check["check_id"]] = argv
    return found


def notices(path: Path, root: Path, end: float) -> list[str]:
    """What each quick check of the file says, empty when it passes."""
    relative, found = path.relative_to(root).as_posix(), []
    if relative.endswith(".invalid.json") or path.stat().st_size > MAX_SIZE:
        return found
    if path.suffix in (".py", ".json"):
        try:
            text = path.read_text(encoding="utf-8")
            if path.suffix == ".py":
                compile(text, relative, "exec", dont_inherit=True)
            else:
                json.loads(text)
        except (SyntaxError, ValueError, RecursionError) as error:
            return [f"{relative} does not parse: {error}"]
    checks = [
        (" ".join(tool), [*tool, f"./{relative}"], root)  # never read as an option
        for configs, tool in TOOLS.get(path.suffix, ())
        if shutil.which(tool[0])
        and configured(root, configs)
        and (root == ROOT or tool[0] not in LOADS_CODE)
    ]
    if tool := oxfmt(path, root):
        checks.append(("oxfmt", [*tool, f"./{relative}"], root))
    if linter := oxlint(
        path, root
    ):  # it finds its type checker from the package's folder
        checks.append(("oxlint", [*linter[0], str(path)], linter[1]))
    # A tool that starts here reads no settings of another checkout.
    for name, tool in project_checks(path, root).items():
        checks.append((name, [*tool, str(path)], ROOT))
    validator = str(ROOT / DOCUMENTS)
    if path.suffix == ".md" and Path(validator).is_file():
        contract = [sys.executable, "-IB", validator, "contracts", "--root", str(root)]
        args = [*contract, "--mode", "paths", f"--path={relative}"]
        checks.append(("document contract", args, root))
    for name, args, cwd in checks:
        code, out = run(args, cwd, end)
        # The contract check exits 2 for a document no profile owns.
        if code and not (validator in args and code == 2):
            found.append(f"{name} ({relative}):\n{out[:MAX_TEXT]}".rstrip())
    return found


def main() -> int:
    try:
        event = json.loads(sys.stdin.buffer.read())
        end = time.monotonic() + BUDGET
        found = []
        for path in edited(event):
            root = checkout(path, end)
            found += notices(path, root, end) if root else []
    except Exception:  # noqa: BLE001 - advisory: an event it cannot read gets no notice
        return 0
    if found:
        head = "Quick checks after the edit (advisory; no file was changed):"
        context = "\n".join([head, *found])
        out = {"hookEventName": "PostToolUse", "additionalContext": context}
        print(json.dumps({"hookSpecificOutput": out}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
