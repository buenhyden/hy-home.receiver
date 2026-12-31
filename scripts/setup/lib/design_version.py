"""Whether a newer design system exists, and taking it whole or not at all.

`status` compares the release a project uses with the published ones and changes
nothing. `upgrade` raises both packages, the consumer settings and the lockfile on a
clean work branch, runs the project's checks with the new guard, and leaves the diff for
review. When a step fails or the run is stopped, those files go back; Git is asked
afterwards, and what still differs is named. Another major release is taken only when it
is named. A check that could not be made is said to be that, never "up to date".

In the template, `status` compares the release new projects start with.
"""

import argparse
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import workspace_platform
from design_starter import ADD, CALLER_REPOSITORY, REPOSITORY
from project_ci import DESIGN_REGISTRY
from project_design import CONFIG, PACKAGES, VERSION

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

RELEASES = "https://github.com/buenhyden/hy.design-system/releases"
EXACT = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)")
ASK_TIMEOUT, WORK_TIMEOUT = 30, 900
# npm may read the packages with this one; the checks run package code and get none.
READER = "NODE_AUTH_TOKEN"
WITHHELD = ("GH_TOKEN", "GITHUB_TOKEN", *CALLER_REPOSITORY)
# The scope is named in the request: on the public registry anyone could claim it.
SCOPE = f"--{PACKAGES[0].split('/')[0]}:registry={DESIGN_REGISTRY}"
INSTALL = "python scripts/project/checks.py install"
OTHER_LOCKS = ("pnpm-lock.yaml", "yarn.lock", "bun.lock", "bun.lockb")


class DesignVersionError(Exception):
    """The request cannot be carried out, or the answer cannot be known."""


class Stopped(BaseException):
    """The run was told to end."""


def _key(version: str) -> tuple[int, ...]:
    return tuple(map(int, version.split(".")))


def _run(
    command: list[str], cwd: Path, timeout: int = ASK_TIMEOUT
) -> subprocess.CompletedProcess[str]:
    """Run to the end, or end the command with everything it started."""
    environment = {
        k: v
        for k, v in os.environ.items()
        if k not in WITHHELD and (k != READER or command[0] == "npm")
    } | {"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}
    try:
        process = subprocess.Popen(
            # On Windows npm is `npm.CMD`, which only its full name starts.
            [shutil.which(command[0]) or command[0], *command[1:]],
            cwd=cwd,
            env=environment,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            **workspace_platform.group_options(),
        )
    except OSError as error:
        return subprocess.CompletedProcess(command, 127, "", str(error))
    try:
        out, err = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        workspace_platform.end_tree(process)
        return subprocess.CompletedProcess(command, 124, "", f"no end in {timeout} s")
    except BaseException:
        workspace_platform.end_tree(process)
        raise
    return subprocess.CompletedProcess(command, process.returncode, out, err)


def _published(package: str, folder: Path) -> set[str]:
    """What the registry names; empty when it gave no usable answer."""
    asked = _run(["npm", "view", package, "versions", "--json", SCOPE], folder)
    try:
        found = json.loads(asked.stdout) if asked.returncode == 0 else []
    except ValueError:
        found = []
    found = [found] if isinstance(found, str) else found
    return {v for v in found if isinstance(v, str) and EXACT.fullmatch(v)}


def released(folder: Path) -> list[str]:
    """The releases both packages have, oldest first; without a registry, the tags'."""
    tokens, components = (_published(package, folder) for package in PACKAGES)
    if tokens and components:
        if not tokens & components:
            raise DesignVersionError("there is no release that both packages have")
        return sorted(tokens & components, key=_key)
    asked = _run(["git", "ls-remote", "--tags", REPOSITORY], folder)
    tags = re.findall(r"\trefs/tags/v(\S+)$", asked.stdout, re.M)
    versions = {t for t in tags if asked.returncode == 0 and EXACT.fullmatch(t)}
    if not versions:
        raise DesignVersionError(
            "the design system's releases could not be checked: neither its packages nor"
            " its tags could be read. This says nothing about being current"
        )
    return sorted(versions, key=_key)


class Project:
    """Where one project names its design system release."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.settings = root / CONFIG
        settings = json.loads(self.settings.read_text(encoding="utf-8"))
        self.release = settings["version_range"]
        folders = [root / folder for folder in settings["workspace_paths"]]
        self.declared: dict[Path, dict[str, str]] = {}
        # A declared folder may hold its packages further down; Git leaves out what is
        # installed there.
        listed = _run(["git", "ls-files", "-z", "-co", "--exclude-standard"], root)
        if listed.returncode:
            raise DesignVersionError("Git cannot list the files of this project")
        found = [root / x for x in listed.stdout.split("\0") if x]
        for manifest in sorted(set(found)):
            if manifest.name != "package.json" or not manifest.is_file():
                continue
            if not any(manifest.is_relative_to(folder) for folder in folders):
                continue
            data = json.loads(manifest.read_text(encoding="utf-8"))
            named = {**data.get("devDependencies", {}), **data.get("dependencies", {})}
            mine = {name: named[name] for name in PACKAGES if name in named}
            if mine:
                self.declared[manifest] = mine
        self.package = next(iter(self.declared), folders[0] / "x").parent
        # npm keeps one lockfile for a workspace, in the folder above its packages.
        above = [
            p for p in (self.package, *self.package.parents) if p.is_relative_to(root)
        ]
        held = [
            p / "package-lock.json"
            for p in above
            if (p / "package-lock.json").is_file()
        ]
        self.lockfile = held[0] if held else self.package / "package-lock.json"

    def in_use(self) -> str:
        """The one release every place names; the settings' own while none is installed."""
        named = {CONFIG: {self.release}}
        for manifest, mine in self.declared.items():
            place = manifest.relative_to(self.root).as_posix()
            named[place] = {mine.get(name, "absent") for name in PACKAGES}
        if self.declared and self.lockfile.is_file():
            place = self.lockfile.relative_to(self.root).as_posix()
            try:
                packages = json.loads(self.lockfile.read_text("utf-8")).get(
                    "packages", {}
                )
            except (ValueError, AttributeError) as error:
                raise DesignVersionError(f"{place} cannot be read") from error
            locked = {
                entry.get("version")
                for path, entry in packages.items()
                if path.endswith(tuple(f"node_modules/{name}" for name in PACKAGES))
            }
            if locked:
                named[place] = locked
        if set().union(*named.values()) != {self.release} or not EXACT.fullmatch(
            self.release
        ):
            raise DesignVersionError(
                "the places that name the design system differ or name no exact release: "
                + ", ".join(
                    f"{p} {' and '.join(map(str, v))}" for p, v in named.items()
                )
            )
        return self.release

    def movable(self) -> None:
        """Refuse what this command cannot change whole, before it changes anything."""
        if not self.declared:
            raise DesignVersionError(
                f"the design system's packages are not installed yet; where the stack has"
                f" a starter: {ADD}"
            )
        if len(self.declared) > 1:
            raise DesignVersionError(
                "more than one folder installs the design system; raise them by hand: "
                + ", ".join(p.relative_to(self.root).as_posix() for p in self.declared)
            )
        for folder in {self.package, self.root}:
            for name in OTHER_LOCKS:
                if (folder / name).exists():
                    raise DesignVersionError(f"{name}: only npm is supported here")
        for path in (*self.declared, self.settings, self.lockfile):
            steps = [path, *path.parents]
            if any(p.is_symlink() for p in steps[: steps.index(self.root)]):
                raise DesignVersionError(f"{path} is reached through a link")

    def raise_to(self, new: str) -> None:
        """Change the versions where they stand, and no other byte of either file."""
        changed = {}
        manifest = next(iter(self.declared))
        for path, names in ((manifest, PACKAGES), (self.settings, ("version_range",))):
            body = path.read_bytes()
            for name in names:
                pattern = rf'("{re.escape(name)}"\s*:\s*"){re.escape(self.release)}(")'
                body, count = re.subn(
                    pattern.encode(), rb"\g<1>" + new.encode() + rb"\g<2>", body
                )
                if count != 1:
                    raise DesignVersionError(f"{path} names {name} {count} times")
            changed[path] = body
        for path, body in changed.items():
            path.write_bytes(body)


def _newer(current: str, versions: list[str]) -> tuple[list[str], list[str]]:
    """The newer releases of this major, and those of a later one."""
    later = [v for v in versions if _key(v) > _key(current)]
    major = _key(current)[0]
    return [v for v in later if _key(v)[0] == major], [
        v for v in later if _key(v)[0] != major
    ]


def status(root: Path, mode: str) -> None:
    template = mode == "template"
    installed = False
    if template:
        current, folder = VERSION, root
        print(f"new projects start with: {current}")
    elif not (root / CONFIG).is_file():
        print(
            "This project does not use hy.design-system; another design system's packages"
            " are raised like any other dependency."
        )
        return
    else:
        project = Project(root)
        current, folder = project.in_use(), project.package
        installed = bool(project.declared)
        if installed:
            print(f"in use: {current}")
        else:
            print(f"not installed yet; the settings name {current}")
            print(f"where the stack has a starter: {ADD}")
            folder = root
    versions = released(folder)
    same, other = _newer(current, versions)
    if same:
        print(f"newest of this major: {same[-1]} (newer: {', '.join(same)})")
        print(f"what changed: {RELEASES}")
        if template:
            print(
                "raise it in design_starter.py and project_design.py, in a reviewed change"
            )
        elif installed:
            print("ask the user, then: bash scripts/ws.sh design upgrade")
    if other:
        print(
            f"{other[-1]} is another major: read its migration notes; it is taken only by"
            f" name{f', with upgrade --to {other[-1]}' if installed else ''}"
        )
    if current not in versions:
        raise DesignVersionError(f"{current} is not among the published releases")
    if not same:
        print("up to date within this major")


def _ready(root: Path) -> None:
    """Refuse where the diff could not be told apart, or would sit on a shared branch."""
    changed = _run(["git", "status", "--porcelain"], root)
    if changed.returncode or changed.stdout.strip():
        raise DesignVersionError("the upgrade needs a clean work tree: commit first")
    branch = _run(["git", "symbolic-ref", "--short", "-q", "HEAD"], root).stdout.strip()
    if not branch or branch in {"main", "dev"}:
        raise DesignVersionError(
            f"the upgrade needs a work branch, not {branch or 'a detached commit'}"
        )


def _changed(root: Path) -> list[str] | None:
    """What differs from the last commit; None when Git gives no answer."""
    listed = _run(["git", "status", "--porcelain", "-z", "--no-renames"], root)
    if listed.returncode:
        return None
    return [entry[3:] for entry in listed.stdout.split("\0") if entry]


def upgrade(root: Path, wanted: str | None, keep: bool) -> int:
    if not (root / CONFIG).is_file():
        raise DesignVersionError("this project has no design system settings")
    _ready(root)
    project = Project(root)
    project.movable()
    current = project.in_use()
    versions = released(project.package)
    same, _ = _newer(current, versions)
    if wanted is None and not same:
        print(f"no newer release within this major: {current}")
        return 0
    target = wanted or same[-1]
    if target not in versions or _key(target) <= _key(current):
        raise DesignVersionError(
            f"{target} is no published release newer than {current}"
        )

    places = (*project.declared, project.settings, project.lockfile)
    before = {path: path.read_bytes() if path.is_file() else None for path in places}
    held = [p.relative_to(root).as_posix() for p, body in before.items() if body]
    tracked = _run(["git", "ls-files", "--", *held], root).stdout.split("\n")
    names = " ".join(shlex.quote(name) for name in held if name in tracked)
    print(f"{current} -> {target}")
    print(
        f"if this run is killed, bring the old files back: git restore {names}",
        flush=True,
    )
    npm = ["npm", "install", "--ignore-scripts", "--no-audit", "--no-fund", SCOPE]
    checks = [sys.executable, "scripts/project/checks.py", "run", "--stage", "pr"]
    kept = False
    said = ""
    # Nothing is printed until the outcome stands: a reader that has left would raise.
    try:
        project.raise_to(target)
        done, failed = (
            _run(npm, project.package, WORK_TIMEOUT),
            "npm could not install it",
        )
        if done.returncode:
            done.stderr += (
                f"\nonly {READER} reaches npm, not {' or '.join(WITHHELD[:2])}"
            )
        else:
            done = _run([*checks, "--installed"], root, WORK_TIMEOUT)
            failed = "the project's checks do not pass with it"
            kept = keep and done.returncode != 0
        if done.returncode and not kept:
            said = _put_back(root, before)
    except BaseException as error:
        said = _put_back(root, before)
        if not isinstance(error, Stopped):
            print(f"DESIGN_VERSION: {said}", file=sys.stderr)
            raise
        print(f"DESIGN_VERSION: stopped; {said}", file=sys.stderr)
        return 130
    if done.returncode:
        print(done.stdout + done.stderr, file=sys.stderr)
        said = "kept for you to fix" if kept else said
        print(f"DESIGN_VERSION: {failed}; {said}", file=sys.stderr)
        return 1
    print("changed, not committed: " + ", ".join(_changed(root) or held))
    print("review the diff, record both releases in the Spec, then commit")
    return 0


def _put_back(root: Path, before: dict[Path, bytes | None]) -> str:
    """Restore the files this command changes, and tell what Git still sees."""
    _listen(signal.SIG_IGN)  # a stop must not break this off halfway
    for path, body in before.items():
        if body is None:
            path.unlink(missing_ok=True)
        else:
            path.write_bytes(body)
    left = _changed(root)
    if left is None:
        told = "the files of the design system are put back, but Git could not be asked"
    elif left:
        told = (
            "the files of the design system are put back, but these changed meanwhile: "
            + ", ".join(left)
        )
    else:
        told = "every file is put back"
    return f"{told}. The installed packages may be the new ones: {INSTALL}"


def _listen(handler: object) -> None:
    for name in ("SIGINT", "SIGTERM", "SIGHUP"):
        if hasattr(signal, name):
            signal.signal(getattr(signal, name), handler)  # ty: ignore[invalid-argument-type]


def _stop(number: int, _frame: object) -> None:
    _listen(signal.SIG_IGN)
    raise Stopped(number)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ws design", description=(__doc__ or "").splitlines()[0]
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[3],
        help=argparse.SUPPRESS,
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status", help="compare with the published releases")
    take = commands.add_parser("upgrade", help="take the newest release of this major")
    take.add_argument("--to", help="this release instead; needed for another major")
    take.add_argument(
        "--keep", action="store_true", help="keep the change when only the checks fail"
    )
    args = parser.parse_args(argv)
    root = args.root.resolve()
    _listen(_stop)
    try:
        identity = json.loads(
            (root / ".project-template.json").read_text(encoding="utf-8")
        )
        if args.command == "status":
            status(root, identity["workspace_mode"])
            return 0
        return upgrade(root, args.to, args.keep)
    except Stopped:
        print(
            "DESIGN_VERSION: stopped; git status shows what this run left",
            file=sys.stderr,
        )
        return 130
    except (
        DesignVersionError,
        OSError,
        ValueError,
        KeyError,
        IndexError,
        TypeError,
    ) as error:
        print(f"DESIGN_VERSION: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
