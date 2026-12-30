#!/usr/bin/env python3
"""Start a project with a user interface from the design system's own starter.

`bootstrap-project.py` calls `fetch` before the transaction and
`project_intake.py` combines the files inside it. The starter comes from one
pinned commit of the design system, so a moved tag changes nothing, and Git's own
credentials reach the private repository: this module reads no token. A project
that could not get the starter runs `add` later:

    python scripts/setup/lib/design_starter.py add

Stdlib only.
"""

import io
import json
import os
import re
import subprocess  # nosec B404: fixed git invocations, no shell
import sys
import tarfile
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_design import PACKAGES, VERSION  # noqa: E402 - sibling module

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import json_layout  # noqa: E402 - scripts/lib module

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

REPOSITORY = "https://github.com/buenhyden/hy.design-system.git"
RELEASE = f"v{VERSION}"
# The commit of that release; `combine` refuses one whose packages differ.
COMMIT = "3b5cf1ac13215262d66ac224c86ed16f2ad06d52"  # pragma: allowlist secret
FOLDER = "templates/project-template"
RECORD = ".agents/config/project-intake.json"
ADD = "python scripts/setup/lib/design_starter.py add"
TIMEOUT = 120
# A caller's own repository (a hook sets these) must not receive the download.
CALLER_REPOSITORY = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_INDEX_FILE",
    "GIT_COMMON_DIR",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_NAMESPACE",
)
# recipe/framework -> the starter's platform folder. Tauri keeps two sibling
# folders the starter and the guard do not expect, so it has none yet.
STARTERS = {
    "web-frontend/nextjs": "web",
    "node-backend/electron": "desktop",
    "expo-mobile/expo": "mobile",
}
# Where each starter names its theme: file, text around the name, the name.
THEMES = {
    "web": (
        ("src/app/globals.css", "css/themes/{}.css", "service"),
        ("src/app/layout.tsx", "THEME_SKIN_TOKENS.{};", "service"),
        ("src/app/layout.tsx", 'defaultSkin="{}"', "service"),
    ),
    "desktop": (
        ("src/styles.css", "css/themes/{}.css", "console"),
        ("src/main.tsx", 'defaultSkin="{}"', "console"),
        ("vite.config.ts", "defaultSkin: '{}'", "console"),
        ("electron/window-chrome.mjs", "desktop/{}.window.json", "console"),
    ),
    "mobile": (("App.tsx", 'archetype="{}"', "service"),),
}
# Bootstrap writes the settings, the CI and the dependency updates, the recipe owns
# the application identifiers, and the Tauri files belong to a stack without a starter.
DROPPED = (".agents/", ".github/", "src-tauri/", "app.json")
# The recipe's own stay: the starter's tsconfig names App.tsx where MOVED takes it from.
RECIPE_FILES = {"mobile": ("tsconfig.json",)}
# The recipe's rules with the design system's on top. The starter's own settings hold
# fewer of the recipe's, or none, and for the desktop leave electron/ out.
LINT = {
    "web": """\
import designSystem from "@buenhyden/design-system/eslint-plugin";
import { defineConfig, globalIgnores } from "eslint/config";
import nextVitals from "eslint-config-next/core-web-vitals";
import nextTs from "eslint-config-next/typescript";

export default defineConfig([
  ...nextVitals,
  ...nextTs,
  designSystem.configs.web,
  globalIgnores([".next/**", "out/**", "build/**", "next-env.d.ts"]),
]);
""",
    "desktop": """\
import js from "@eslint/js";
import tsParser from "@typescript-eslint/parser";
import designSystem from "@buenhyden/design-system/eslint-plugin";
import { defineConfig, globalIgnores } from "eslint/config";

export default defineConfig([
  globalIgnores(["dist/**", "coverage/**"]),
  { files: ["**/*.{js,mjs,cjs}"], extends: [js.configs.recommended] },
  {
    // The main process has what Node.js has, and so does this file.
    files: ["electron/**"],
    languageOptions: {
      globals: Object.fromEntries(
        Object.getOwnPropertyNames(globalThis).map((name) => [name, "readonly"]),
      ),
    },
  },
  {
    ...designSystem.configs.web,
    languageOptions: { parser: tsParser, parserOptions: { ecmaFeatures: { jsx: true } } },
  },
]);
""",
    "mobile": """\
import designSystem from "@buenhyden/design-system/eslint-plugin";
import expoConfig from "eslint-config-expo/flat.js";
import { defineConfig, globalIgnores } from "eslint/config";

export default defineConfig([
  expoConfig,
  designSystem.configs.native,
  globalIgnores(["dist/**", ".expo/**"]),
]);
""",
}
# The recipe's entry point imports ./App from src/.
MOVED = {"mobile": {"App.tsx": "src/App.tsx", "story.ts": "src/story.ts"}}
# package.json keys the recipe keeps: its name, version and mobile entry point.
KEPT = ("name", "version", "private", "type")


class StarterError(ValueError):
    """The starter could not be obtained or does not look as expected."""


def package_root(purpose: dict | None, recipe_id: str) -> str:
    root = (purpose or {}).get("package_root")
    return root.replace("{recipe_id}", recipe_id) if root else "."


def selected(
    project: dict, frameworks: dict[str, str], purpose: dict | None
) -> dict | None:
    """The one starter this project takes; none without a UI or with two."""
    if not project.get("has_ui") or project["design"].get("system", "hy") != "hy":
        return None
    found = [
        {
            "platform": STARTERS[f"{recipe}/{framework}"],
            "recipe_id": recipe,
            "package_root": package_root(purpose, recipe),
        }
        for recipe, framework in frameworks.items()
        if f"{recipe}/{framework}" in STARTERS
    ]
    # ponytail: the guard takes one platform per run, so two starters get none.
    return found[0] if len(found) == 1 else None


def problems(project: dict, starter: dict | None, node: str | None) -> list[str]:
    """What would stop the starter or its guard later, refused before any change."""
    if starter is None:
        return []
    design, found = project["design"], []
    if design["platform"] != starter["platform"]:
        found.append(
            f"project.design.platform is {design['platform']!r}, but the selected"
            f" stack is {starter['platform']!r}"
        )
    folders = [path.rstrip("/") for path in design["workspace_paths"]]
    if folders != [starter["package_root"]]:
        found.append(
            "project.design.workspace_paths must be the package folder"
            f" [{starter['package_root']!r}], where the starter puts package.json"
        )
    named = re.fullmatch(r"v?(\d+)(\.\d+){0,2}", node or "26")
    if not named or int(named.group(1)) < 26:
        found.append(f"the design system needs Node.js 26 or later, not {node}")
    return found


def _git(arguments: list[str], cwd: str) -> bytes:
    environment = {k: v for k, v in os.environ.items() if k not in CALLER_REPOSITORY}
    environment |= {"GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never"}
    try:
        done = subprocess.run(  # nosec B603 B607
            # The user's line-ending setting would change what `archive` returns.
            ["git", "-c", "core.autocrlf=false", *arguments],
            cwd=cwd,
            env=environment,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=TIMEOUT,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise StarterError(f"git {arguments[0]} did not finish: {error}") from error
    if done.returncode:
        lines = done.stderr.decode("utf-8", "replace").strip().splitlines()
        causes = [x for x in lines if x.startswith(("fatal:", "error:"))] or lines[-1:]
        # Git may print an address with the credential its configuration put there.
        cause = re.sub(r"://[^/\s'\"]*@", "://", " ".join(causes))
        raise StarterError(f"git {arguments[0]} failed: {cause}")
    return done.stdout


def fetch(
    platform: str, repository: str = REPOSITORY, commit: str = COMMIT
) -> dict[str, bytes]:
    """The platform folder of exactly `commit`; Git checks its content by hash."""
    prefix = f"{FOLDER}/{platform}/"
    with tempfile.TemporaryDirectory(prefix="design-starter.") as directory:
        _git(["init", "-q", "--object-format=sha1", "."], directory)
        _git(
            ["fetch", "-q", "--depth", "1", "--filter=blob:none", repository, commit],
            directory,
        )
        archive = _git(
            ["archive", "--format=tar", commit, "--", prefix.rstrip("/")], directory
        )
    files: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for member in tar:
            if member.isdir():
                continue
            path = member.name.removeprefix(prefix)
            if not member.isreg() or path == member.name or ".." in path.split("/"):
                raise StarterError(f"the starter holds an unexpected entry {path!r}")
            files[path] = tar.extractfile(member).read()  # type: ignore[union-attr]
    if "package.json" not in files:
        raise StarterError(f"the starter {platform!r} holds no package.json")
    return files


def adapt(files: dict[str, bytes], platform: str, archetype: str) -> dict[str, str]:
    """The starter in the project's theme, at the recipe's paths."""
    try:
        texts = {
            path: body.decode("utf-8")
            for path, body in files.items()
            if not path.startswith(DROPPED)
            and path not in RECIPE_FILES.get(platform, ())
        }
    except UnicodeDecodeError as error:
        raise StarterError(
            f"the starter holds a file that is no text: {error}"
        ) from error
    for path, around, theme in THEMES[platform]:
        old = around.format(theme)
        if texts.get(path, "").count(old) != 1:
            raise StarterError(f"{path} does not name its theme once as {old!r}")
        texts[path] = texts[path].replace(old, around.format(archetype))
    texts["eslint.config.mjs"] = LINT[platform]
    moved = MOVED.get(platform, {})
    return {moved.get(path, path): text for path, text in texts.items()}


def merge_manifest(recipe: dict, starter: dict, platform: str) -> dict:
    """The recipe's package.json with everything the starter needs."""
    merged = {**recipe}
    for key, value in starter.items():
        if key in KEPT or (key == "main" and platform == "mobile"):
            continue
        merged[key] = (
            {**merged.get(key, {}), **value} if isinstance(value, dict) else value
        )
    for group in ("dependencies", "devDependencies"):
        # The recipe may name a package in the other group; one place is enough.
        other = "devDependencies" if group == "dependencies" else "dependencies"
        for name in starter.get(group, {}):
            if name not in starter.get(other, {}):
                merged.get(other, {}).pop(name, None)
        if group in merged:
            merged[group] = dict(sorted(merged[group].items()))
    if platform == "desktop":
        merged["scripts"].pop("tauri", None)
        merged["devDependencies"].pop("@tauri-apps/cli", None)
    if platform == "mobile":
        # The Expo rules stop with an error on the starter's ESLint 10.
        merged["devDependencies"]["eslint"] = recipe["devDependencies"]["eslint"]
        # GitHub Packages drops the package's mark that react-dom is optional, so
        # npm installs it; only the version beside this exact react resolves.
        merged["dependencies"]["react-dom"] = merged["dependencies"]["react"]
    return merged


def combine(
    planned: dict[str, str | bytes], starter: dict, archetype: str, source: dict
) -> dict[str, str | bytes]:
    """The planned recipe files with the starter's own in their place."""
    root, platform = starter["package_root"], starter["platform"]
    prefix = "" if root == "." else f"{root}/"
    texts = adapt(source, platform, archetype)
    manifest = json.loads(planned[f"{prefix}package.json"])
    given = json.loads(texts.pop("package.json"))
    for name in PACKAGES:
        if (found := given.get("dependencies", {}).get(name)) != VERSION:
            raise StarterError(
                f"the starter asks for {name} {found}, not {VERSION}; the template"
                " pins the wrong commit, which no read access mends"
            )
    merged = merge_manifest(manifest, given, platform)
    combined = {
        **planned,
        **{f"{prefix}{path}": text for path, text in texts.items()},
        f"{prefix}package.json": json_layout.layout(merged),
    }
    if f"{prefix}biome.json" in planned:
        # The starter's stylesheets use Tailwind directives.
        biome = json.loads(planned[f"{prefix}biome.json"])
        biome["css"] = {"parser": {"tailwindDirectives": True}}
        combined[f"{prefix}biome.json"] = json_layout.layout(biome)
    if platform == "mobile":
        app = json.loads(planned[f"{prefix}app.json"])
        app["expo"]["userInterfaceStyle"] = "automatic"
        combined[f"{prefix}app.json"] = json_layout.layout(app)
    return combined


def missing_notice(reason: str) -> str:
    return (
        f"The design system starter ({RELEASE}) was not added: {reason}\n"
        f"  It needs read access to {REPOSITORY}. Once Git can read it, run:\n"
        f"    {ADD}\n"
        "  Until then a commit only reports this, and the pull request checks fail.\n"
        "  Without that access, start again from the clean copy and set\n"
        "  project.design.system to other or none."
    )


def join(
    planned: dict[str, str | bytes], starter: dict, archetype: str, source: str | None
) -> tuple[dict[str, str | bytes], str]:
    """The planned files with the downloaded starter, or as they are and why."""
    if not source:
        return planned, "pending"
    folder = Path(source)
    try:
        read = {
            path.relative_to(folder).as_posix(): path.read_bytes()
            for path in sorted(folder.rglob("*"))
            if path.is_file()
        }
        combined = combine(planned, starter, archetype, read)
    except (ValueError, KeyError) as error:
        print(missing_notice(str(error)), file=sys.stderr)
        return planned, "pending"
    print(next_steps())
    return combined, RELEASE


def next_steps() -> str:
    return (
        "The design system starter needs two private packages. Next:\n"
        "  1. give npm a token that can only read packages, and in GitHub give this\n"
        "     project's repository read access in the settings of both packages;\n"
        "  2. run python scripts/project/checks.py with lock, then install, then format."
    )


def add(root: Path) -> list[str]:
    """Put the starter into a project that was bootstrapped without it."""
    import project_intake

    record = json.loads((root / RECORD).read_text(encoding="utf-8"))
    intake = record["intake"]
    starter = project_intake.starter_for(intake, root)
    if starter is None:
        raise StarterError("this project's stack has no design system starter")
    planned, _ = project_intake.plan_stack(intake, root)
    source = fetch(starter["platform"])
    combined = combine(
        planned, starter, intake["project"]["design"]["archetype"], source
    )
    changed = {p: b for p, b in combined.items() if planned.get(p) != b}
    kept = []
    for path, body in changed.items():
        project_intake._assert_no_symlink(root, path)
        target = root / path
        if not target.exists():
            continue
        current = target.read_bytes()
        if current not in [
            item if isinstance(item, bytes) else item.encode("utf-8")
            for item in (body, planned.get(path))
            if item is not None
        ]:
            kept.append(path)
    if kept:
        raise StarterError(
            "these files changed since bootstrap and are not overwritten: "
            + ", ".join(sorted(kept))
        )
    record["generated"]["design_starter"] = RELEASE
    recorded = json.dumps(record, indent=2, ensure_ascii=False) + "\n"
    _replace_all(root, {**changed, RECORD: recorded})
    return sorted(changed)


def _replace_all(root: Path, files: dict[str, str | bytes]) -> None:
    """Write every file beside its target first: a full disk or a blocked folder
    stops here, before the first target changes."""
    ready: list[tuple[Path, Path]] = []
    try:
        for path, body in files.items():
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            beside = target.with_name(f".{target.name}.design-starter")
            ready.append((beside, target))
            beside.write_bytes(
                body if isinstance(body, bytes) else body.encode("utf-8")
            )
        for beside, target in ready:
            beside.replace(target)
    finally:
        for beside, _ in ready:
            beside.unlink(missing_ok=True)


def main(argv: list[str]) -> int:
    if argv != ["add"]:
        print("usage: design_starter.py add", file=sys.stderr)
        return 2
    try:
        written = add(Path(__file__).resolve().parents[3])
    except (OSError, ValueError, KeyError) as error:
        print(f"DESIGN_STARTER: not added: {error}", file=sys.stderr)
        return 1
    print("\n".join(f"write {path}" for path in written))
    print(next_steps())
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
