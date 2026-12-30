#!/usr/bin/env python3
"""Name the design system of a project that has a user interface, and no other project's.

`project_intake.py` imports this module: `problems` refuses an intake that does
not state its user interface or contradicts itself, and `files` makes DESIGN.md and,
for the default system, the consumer settings. `check` is the command the
generated runner calls: a project, or a folder of a mixed repository, without a
user interface holds no design document, settings or UI source file (Design
System R7, R17). Stdlib only.

    python scripts/setup/lib/project_design.py check
"""

import json
import re
import subprocess  # nosec B404: fixed git invocation, no shell, no user input
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import project_fit  # noqa: E402 - sibling module

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

EDITION = "1.2.0"  # the first intake edition with has_ui and design
CHOICE = "1.3.0"  # the first one that names a design system
CONTRACT = "docs/99.templates/01.contracts/design-system-consumer-contract.json"
FORM = "docs/99.templates/02.templates/93.common/design-delegation.template.md"
RECORD = ".agents/config/project-intake.json"
CONFIG = ".agents/config/design-system-consumer.json"
DOCUMENT = "DESIGN.md"
VERSION = "3.16.3"
TOKEN_TARGETS = {
    "web": "css-variables",
    "mobile": "react-native-styles",
    "desktop": "desktop-webview-chrome",
    "multi-platform-template": "multi-platform-fixed",
}
UI_PURPOSES = ("web-app", "mobile-app", "desktop-app")
# A surface alone does not tell: Electron sits in a backend recipe, and these
# two frontend frameworks never draw a screen.
UI_SURFACES = {"frontend", "mobile", "application"}
SCREENLESS = {"mcp", "vite-plugin"}
# These always draw one, so an intake cannot deny it.
ALWAYS_UI = (
    "web-frontend/nextjs",
    "expo-mobile/expo",
    "tauri-application/tauri",
    "node-backend/electron",
    "android-kotlin/none",
)
# ponytail: a suffix list; HTML is left out because servers send mail and pages.
UI_SOURCES = (
    ".tsx",
    ".jsx",
    ".vue",
    ".svelte",
)
STYLESHEETS = (".css", ".scss", ".sass", ".less")
PACKAGES = ("@buenhyden/design-tokens", "@buenhyden/design-system")
# Only the default system knows these; the first two it cannot do without.
HY_NEEDS = ("archetype", "parallax_profile")
HY_KEYS = (*HY_NEEDS, "secondary_archetypes", "accent")
NPM_RECIPES = ("web-frontend", "node-backend", "expo-mobile", "tauri-application")


def system(project: dict) -> str:
    """hy, other or none; no answer means the default one."""
    return project.get("design", {}).get("system", "hy")


def choice_problems(intake: dict) -> list[str]:
    """What does not belong to the design system the intake names."""
    project = intake["project"]
    design, name = project["design"], system(project)
    if intake["contract_version"] == EDITION and {"system", "other"} & set(design):
        return [f"project.design.system needs intake contract_version {CHOICE}"]
    found = []
    if name == "hy":
        found += [
            f"project.design.{key} is required for hy.design-system; without access to"
            " it, set project.design.system to other or none"
            for key in HY_NEEDS
            if key not in design
        ]
    else:
        found += [
            f"project.design.{key} belongs to hy.design-system, not to {name!r}"
            for key in HY_KEYS
            if key in design
        ]
    if (name == "other") != ("other" in design):
        found.append("project.design.other goes with project.design.system other")
    packages = design.get("other", {}).get("packages", [])
    names = [item.rsplit("@", 1)[0] for item in packages]
    if len(set(names)) != len(names):
        found.append("project.design.other.packages names a package twice")
    if set(names) & set(PACKAGES):
        found.append(
            "project.design.other.packages names hy.design-system; set"
            " project.design.system to hy"
        )
    if packages and not set(NPM_RECIPES) & set(intake["stack"].get("recipe_ids", [])):
        found.append(
            "project.design.other.packages needs a stack that npm installs; add the"
            " system to the build by hand"
        )
    return found


def may_show_ui(recipes: list[dict], frameworks: dict[str, str]) -> set[str]:
    """The selected frameworks whose project may have a screen."""
    found = set()
    for recipe in recipes:
        name = frameworks.get(recipe["recipe_id"]) or "none"
        shown = UI_SURFACES & set(recipe["surfaces"])
        if name == "electron" or (shown and name not in SCREENLESS):
            found.add(f"{recipe['recipe_id']}/{name}")
    return found


def problems(intake: dict, screens: set[str]) -> list[str]:
    """Refusals for a missing or contradictory answer; nothing is inferred."""
    project = intake["project"]
    plugin_answer = project.get("plugin", {}).get("has_ui")
    if intake["contract_version"] not in (EDITION, CHOICE):
        found = [
            f"project.{key} needs intake contract_version {EDITION}"
            for key in ("has_ui", "design")
            if key in project
        ]
        if not found and (plugin_answer or (screens and plugin_answer is None)):
            found.append(
                f"state project.has_ui (and project.design) in an intake of"
                f" contract_version {EDITION}: the project"
                + (
                    f" may show a user interface ({', '.join(sorted(screens))})"
                    if screens
                    else " has a user interface"
                )
            )
        return found
    if "has_ui" not in project:
        return [
            "project.has_ui is required: state whether the project has a user interface"
        ]
    found = []
    has_ui, purpose = project["has_ui"], project.get("purpose_id")
    if plugin_answer is not None and plugin_answer != has_ui:
        found.append("project.has_ui and project.plugin.has_ui differ")
    if has_ui and "design" not in project:
        found.append("a project with a user interface needs project.design")
    if not has_ui and "design" in project:
        found.append("project.design applies only to a project with a user interface")
    if has_ui and "design" in project:
        found += choice_problems(intake)
    if not has_ui and purpose in UI_PURPOSES:
        found.append(f"purpose {purpose!r} has a user interface; set project.has_ui")
    if not has_ui and (shown := sorted(screens.intersection(ALWAYS_UI))):
        found.append(
            f"{', '.join(shown)} always shows a user interface; set project.has_ui"
        )
    return found


def settings_errors(settings: object, root: Path) -> list[str]:
    from project_intake import schema_errors, unread_keywords

    contract = json.loads((root / CONTRACT).read_text(encoding="utf-8"))
    return unread_keywords(contract) or schema_errors(contract, settings)


def _settings(design: dict, root: Path) -> str:
    settings = {
        "contract_version": "1.0.0",
        "authority_repository": "buenhyden/hy.design-system",
        "tokens_package": PACKAGES[0],
        "ui_package": PACKAGES[1],
        "version_range": VERSION,
        "delivery_mode": "package-registry",
        "platform": design["platform"],
        "token_target": TOKEN_TARGETS[design["platform"]],
        "archetype": design["archetype"],
        "secondary_archetypes": design.get("secondary_archetypes", []),
        "parallax_profile": design["parallax_profile"],
        "workspace_paths": design["workspace_paths"],
    }
    if "accent" in design:
        settings["accent"] = design["accent"]
    errors = settings_errors(settings, root)
    if errors:
        raise ValueError(f"{CONFIG}: {'; '.join(errors)}")
    return json.dumps(settings, indent=2, ensure_ascii=False) + "\n"


def files(intake: dict, root: Path, tokens: str | None = None) -> dict[str, str]:
    """The design files of a project with a user interface; none otherwise. `tokens` is
    the generated file of design values, when there is one."""
    project = intake["project"]
    if not project.get("has_ui"):
        return {}
    design, name = project["design"], system(project)
    form = (root / FORM).read_text(encoding="utf-8")
    payload = re.search(
        r"<!-- native-payload:start -->\n```markdown\n(.*?)```\n<!-- native-payload:end -->",
        form,
        re.DOTALL,
    )
    if payload is None:
        raise ValueError(f"{FORM}: carries no native payload")
    other = design.get("other", {})
    if tokens:
        values = f"`{tokens}`"
    elif "android-kotlin" in intake["stack"].get("recipe_ids", []):
        values = "the color scheme and type of the app's `MaterialTheme`"
    else:
        folder = design["workspace_paths"][0].rstrip("/")
        source = "" if folder.rsplit("/", 1)[-1] == "src" else "src/"
        place = f"{'' if folder == '.' else folder + '/'}{source}styles/tokens.css"
        values = f"`{place}`, written with the first screen"
    text = project_fit.fit(payload[1], {project_fit.DESIGNS[name]}, FORM)
    for token, value in (
        ("__PLATFORM__", design["platform"]),
        ("__ARCHETYPE__", design.get("archetype", "")),
        ("__PARALLAX_PROFILE__", design.get("parallax_profile", "")),
        ("__SYSTEM_NAME__", other.get("name", "")),
        ("__SYSTEM_DOCUMENTATION__", other.get("documentation", "")),
        ("__SYSTEM_PACKAGES__", ", ".join(f"`{x}`" for x in other.get("packages", ()))),
        ("__DESIGN_VALUES__", values),
        ("__WORKSPACE_PATHS__", "`, `".join(design["workspace_paths"])),
    ):
        text = text.replace(token, value or "none named")
    made = {DOCUMENT: text}
    if name == "hy":
        made[CONFIG] = _settings(design, root)
    return made


def _tracked(root: Path) -> list[str]:
    listed = subprocess.run(  # nosec B603 B607
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=root,
        capture_output=True,
        check=True,
    ).stdout
    return sorted(
        path
        for path in {
            item.decode("utf-8", "surrogateescape") for item in listed.split(b"\0")
        }
        if path and ((root / path).is_file() or (root / path).is_symlink())
    )


def _uses_design_package(path: Path) -> bool:
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except OSError, ValueError:
        return False
    if not isinstance(manifest, dict):
        return False
    declared = [
        manifest.get(key)
        for key in (
            "dependencies",
            "devDependencies",
            "peerDependencies",
            "optionalDependencies",
        )
    ]
    return any(
        name in group
        for group in declared
        if isinstance(group, dict)
        for name in PACKAGES
    )


def findings(root: Path) -> list[str]:
    """Every design file out of place and every one missing, by relative path."""
    record = json.loads((root / RECORD).read_text(encoding="utf-8"))
    project = record["intake"]["project"]
    has_ui = bool(project.get("has_ui"))
    found: list[str] = []
    folders: list[str] = []
    if has_ui:
        if not (root / DOCUMENT).is_file():
            found.append(f"{DOCUMENT}: a project with a user interface needs it")
        settings = project["design"]
        if system(project) == "hy":
            try:
                settings = json.loads((root / CONFIG).read_text(encoding="utf-8"))
            except (OSError, ValueError) as error:
                return [*found, f"{CONFIG}: is not readable JSON: {error}"]
            errors = settings_errors(settings, root)
            if errors:
                return [*found, *(f"{CONFIG}: {error}" for error in errors)]
        folders = [
            "" if folder.strip("/") in ("", ".") else folder.strip("/") + "/"
            for folder in settings["workspace_paths"]
        ]
    for path in _tracked(root):
        if has_ui and path == DOCUMENT:
            continue
        if path == CONFIG and has_ui:
            if system(project) != "hy":
                found.append(f"{path}: belongs to hy.design-system, which is not used")
            continue
        if any(path.startswith(folder) for folder in folders):
            continue
        name = path.rsplit("/", 1)[-1]
        if name in (DOCUMENT, CONFIG.rsplit("/", 1)[-1]):
            found.append(f"{path}: a design file outside a user interface")
        elif name.lower().endswith(UI_SOURCES) or (
            # A documentation site has stylesheets without being a product screen.
            name.lower().endswith(STYLESHEETS) and not path.startswith("docs/")
        ):
            found.append(f"{path}: a UI source file outside a user interface")
        elif name == "package.json" and _uses_design_package(root / path):
            found.append(
                f"{path}: depends on the design system outside a user interface"
            )
    return found


def main(argv: list[str]) -> int:
    if argv != ["check"]:
        print("usage: project_design.py check", file=sys.stderr)
        return 2
    try:
        found = findings(Path(__file__).resolve().parents[3])
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        found = [f"the design check could not read the project: {error!r}"]
    for item in found:
        print(f"DESIGN_ISOLATION: {item}", file=sys.stderr)
    return 1 if found else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
