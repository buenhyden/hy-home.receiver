#!/usr/bin/env python3
"""Validate a project intake and generate what it selects (Project Initialization Intake).

`scripts/setup/bootstrap-project.py` imports this module to validate input
before any mutation; the bootstrap transaction runs `apply` inside its
snapshot, so a failed generation is rolled back with the rest of bootstrap.
Stdlib only: a release candidate carries no third-party validator.
"""

import argparse
import copy
import datetime as dt
import json
import re
import struct
import subprocess  # nosec B404: only its error type is named here
import sys
import unicodedata
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_ci import (  # noqa: E402 - sibling module
    RUNNER,
    SAFE_TOKEN,
    WorkflowError,
    release_workflow_text,
    workflow_text,
)
import design_local  # noqa: E402 - sibling module
import design_starter  # noqa: E402 - sibling module
import project_design  # noqa: E402 - sibling module
import project_plugin  # noqa: E402 - sibling module
import project_purpose  # noqa: E402 - sibling module
import project_security  # noqa: E402 - sibling module
import project_strategy  # noqa: E402 - sibling module
import project_updates  # noqa: E402 - sibling module
from project_runner import runner_text  # noqa: E402 - sibling module
from project_security import PUBLIC_CHANNEL  # noqa: E402 - sibling module

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import json_layout  # noqa: E402 - scripts/lib module

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

CONTRACT = "docs/99.templates/01.contracts/project-intake-contract.json"
CATALOG = "docs/99.templates/01.contracts/stack-profile-recipes.json"
RECORD = ".agents/config/project-intake.json"
BINDING = ".agents/config/stack-profile-bindings.json"
INTERACTION_POLICY = ".agents/config/interaction-policy.json"
SECURITY = ".github/SECURITY.md"
WORKFLOW = ".github/workflows/project-ci.yml"
RELEASE_WORKFLOW = ".github/workflows/plugin-release.yml"
GITIGNORE = ".gitignore"
LICENSE_PREFIXES = ("license", "licence", "copying", "unlicense")
PRIVATE_NOTICE = "All rights reserved. No license is granted.\n"
NO_FRAMEWORK = ("none", "not selected")
PRIVATE_CHANNELS = ("confidential-issue", "internal-channel", "email")
# Formatter defaults the template ships; a project that selects Prettier gets
# its own generated configuration instead.
TEMPLATE_TOOL_DEFAULTS = (".prettierrc.json", ".prettierignore")
SECRET_BASELINE = ".secrets.baseline"
PIN = re.compile(r"^[A-Za-z0-9._+-]+$")

MIT = """MIT License

Copyright (c) {year} {holder}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


class IntakeError(ValueError):
    """An intake the contract or the recipe catalog refuses."""


def _load(root: Path, relative: str) -> dict:
    return json.loads((root / relative).read_text(encoding="utf-8"))


# A stdlib reader for the JSON Schema subset the intake contract uses.
_TYPES = {
    "object": dict,
    "array": list,
    "string": str,
    "integer": int,
    "boolean": bool,
}


_CHECKED = frozenset(
    "type const enum required properties additionalProperties items minItems"
    " uniqueItems minLength minimum maximum pattern".split()
)
_ANNOTATIONS = frozenset({"$schema", "$id", "title", "description", "contract_version"})


def unread_keywords(schema: dict, path: str = "$") -> list[str]:
    """Every rule of the contract that `schema_errors` would pass over unchecked."""
    found = [
        f"{path}: `{key}` is not a keyword this reader checks"
        for key in schema
        if key not in _CHECKED | _ANNOTATIONS
    ]
    if "type" in schema and schema["type"] not in list(_TYPES):
        found.append(f"{path}: `type` {schema['type']!r} is not one this reader checks")
    children = list(schema.get("properties", {}).items())
    children += [(key, schema[key]) for key in ("items",) if key in schema]
    if not isinstance(schema.get("additionalProperties", True), bool):
        children.append(("additionalProperties", schema["additionalProperties"]))
    for name, child in children:
        if isinstance(child, dict):
            found += unread_keywords(child, f"{path}.{name}")
        else:
            found.append(f"{path}.{name}: is not a schema object this reader checks")
    return found


def schema_errors(schema: dict, value: object, path: str = "$") -> list[str]:
    errors: list[str] = []
    expected = schema.get("type")
    if expected:
        kind = _TYPES[expected]
        if not isinstance(value, kind) or (
            expected == "integer" and isinstance(value, bool)
        ):
            return [f"{path}: expected {expected}"]
    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: must be {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: must be one of {', '.join(map(str, schema['enum']))}")
    if isinstance(value, str):
        if len(value.strip()) < schema.get("minLength", 0):
            errors.append(f"{path}: must not be empty")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: does not match {schema['pattern']}")
    if isinstance(value, int) and not isinstance(value, bool):
        if value < schema.get("minimum", value) or value > schema.get("maximum", value):
            errors.append(f"{path}: out of range")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{path}: needs at least {schema['minItems']} item(s)")
        if schema.get("uniqueItems") and len(set(map(json.dumps, value))) != len(value):
            errors.append(f"{path}: items must be unique")
        for index, item in enumerate(value):
            errors += schema_errors(schema.get("items", {}), item, f"{path}[{index}]")
    if isinstance(value, dict):
        properties = schema.get("properties", {})
        for key in schema.get("required", ()):
            if key not in value:
                errors.append(f"{path}.{key}: is required")
        extra = schema.get("additionalProperties", True)
        for key, item in value.items():
            if key in properties:
                errors += schema_errors(properties[key], item, f"{path}.{key}")
            elif extra is False:
                errors.append(f"{path}.{key}: is not allowed")
            elif isinstance(extra, dict):
                errors += schema_errors(extra, item, f"{path}.{key}")
    return errors


def slugify(name: str) -> str:
    """An ASCII package slug; a name without ASCII letters becomes `project`."""
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")[:64].strip("-")
    if not slug:
        return "project"
    return slug if slug[0].isalpha() else f"p-{slug}"


def frameworks(intake: dict) -> list[str]:
    text = intake["stack"]["framework"].strip().lower()
    if text in NO_FRAMEWORK:
        return []
    return [item.strip() for item in text.split(",") if item.strip()]


def normalize(intake: dict, root: Path) -> dict:
    """Validate against the contract and the catalog; fill deterministic defaults."""
    contract = _load(root, CONTRACT)
    errors = unread_keywords(contract) or schema_errors(contract, intake)
    if errors:
        raise IntakeError("; ".join(errors))
    data = copy.deepcopy(intake)
    project, stack, security = data["project"], data["stack"], data["security"]
    project.setdefault("slug", slugify(project["name"]))
    stack.setdefault("recipe_ids", [])
    stack.setdefault("supported_os", ["linux"])
    stack.setdefault("toolchain", {})
    data["quality"].setdefault("secret_scan", "none")
    data.setdefault("initialization", {}).setdefault("max_questions_per_task", 5)
    catalog = {r["recipe_id"]: r for r in _load(root, CATALOG)["recipes"]}
    problems: list[str] = []
    unknown = [r for r in stack["recipe_ids"] if r not in catalog]
    problems += [
        f"unknown stack recipe {r!r}; adopted recipes: {', '.join(catalog)}"
        for r in unknown
    ]
    chosen = [catalog[r] for r in stack["recipe_ids"] if r in catalog]
    offered = {f for recipe in chosen for f in recipe["frameworks"]}
    for name in frameworks(data):
        if name not in offered:
            problems.append(
                f"framework {name!r} is outside the adopted stack recipes"
                + (f" ({', '.join(sorted(offered))} offered)" if offered else "")
            )
    for recipe in chosen:
        mine = [f for f in frameworks(data) if f in recipe["frameworks"]]
        if len(mine) > 1:
            problems.append(f"{recipe['recipe_id']}: select one framework, not {mine}")
        if not mine and recipe["default_framework"] is None:
            problems.append(
                f"{recipe['recipe_id']}: name its framework ({', '.join(recipe['frameworks'])})"
            )
    uses_node = any(recipe["node_roots"] for recipe in chosen)
    if uses_node and "formatter" not in stack:
        problems.append(
            "a JavaScript or TypeScript recipe needs --formatter biome, oxfmt or prettier"
            " (stack.formatter in an intake file)"
        )
    if not uses_node and "formatter" in stack:
        problems.append("--formatter applies only to a JavaScript or TypeScript recipe")
    paths = [p for recipe in chosen for p in _recipe_paths(recipe, data)]
    clashes = sorted({p for p in paths if paths.count(p) > 1})
    purpose = project_purpose.selected(data, root)
    if clashes and not (purpose and purpose.get("package_root")):
        problems.append(f"selected recipes write the same files: {', '.join(clashes)}")
    visibility = project.get("visibility")
    channel = security.get("channel")
    if visibility == "public":
        security.setdefault("channel", PUBLIC_CHANNEL)
        if security["channel"] != PUBLIC_CHANNEL:
            problems.append(f"a public project reports through {PUBLIC_CHANNEL}")
        if not (
            project.get("license_holder")
            or project.get("author")
            or project.get("github_owner")
        ):
            problems.append(
                "a public project's MIT license needs --license-holder or --author"
            )
    elif visibility == "private":
        security.setdefault("channel", "confidential-issue")
        if security["channel"] not in PRIVATE_CHANNELS:
            problems.append(
                f"a private project reports through one of {', '.join(PRIVATE_CHANNELS)}"
            )
        if "contact" not in security:
            problems.append(
                "a private project's security channel needs --security-contact"
            )
    elif channel not in (None, "email"):
        problems.append("a security channel other than email needs --visibility")
    for key, value in stack["toolchain"].items():
        if not PIN.fullmatch(key) or not PIN.fullmatch(value):
            problems.append(f"toolchain pin {key}={value!r} must be plain version text")
    if data["quality"].get("coverage_threshold", 0) > 0:
        problems.append(
            "a coverage threshold is not enforced by the adopted recipes; omit it or record 0"
        )
    for recipe in chosen:
        for check_id, hosts in recipe.get("host_only", {}).items():
            if not set(hosts) & set(stack["supported_os"]):
                problems.append(
                    f"{recipe['recipe_id']}: {check_id} runs only on {', '.join(hosts)}; add it to --supported-os"
                )
    selected_frameworks = {}
    for recipe in chosen:
        name = next(
            (f for f in frameworks(data) if f in recipe["frameworks"]),
            recipe["default_framework"],
        )
        selected_frameworks[recipe["recipe_id"]] = name
        allowed = recipe["frameworks"].get(name, {}).get("purposes")
        if allowed and project.get("purpose_id") not in allowed:
            problems.append(
                f"{recipe['recipe_id']}: framework {name!r} is only for purpose"
                f" {' or '.join(repr(p) for p in allowed)}"
            )
    problems += project_purpose.problems(data, root)
    problems += project_plugin.problems(data, purpose, selected_frameworks)
    problems += project_design.problems(
        data, project_design.may_show_ui(chosen, selected_frameworks)
    )
    if not problems:
        problems += design_starter.problems(
            project,
            design_starter.selected(project, selected_frameworks, purpose),
            stack["toolchain"].get("node"),
        )
    if problems:
        raise IntakeError("; ".join(problems))
    project_plugin.normalize(data, purpose)
    data["delivery"].setdefault("git_strategy", project_strategy.DEFAULT_GIT_STRATEGY)
    data["delivery"].setdefault(
        "deploy_environment", project_strategy.default_deploy_environment(data)
    )
    return data


def starter_for(intake: dict, root: Path) -> dict | None:
    """The design system starter the selected stack takes, if any."""
    recipes = {r["recipe_id"]: r for r in _load(root, CATALOG)["recipes"]}
    names = {
        recipe_id: next(
            (f for f in frameworks(intake) if f in recipes[recipe_id]["frameworks"]),
            recipes[recipe_id]["default_framework"],
        )
        for recipe_id in intake["stack"]["recipe_ids"]
    }
    purpose = project_purpose.selected(intake, root)
    return design_starter.selected(intake["project"], names, purpose)


def _dress(files: dict[str, str | bytes], intake: dict) -> dict[str, str | bytes]:
    try:
        package = _values(intake)["package"]
        return design_local.dress(files, intake["project"], package)
    except ValueError as error:
        raise IntakeError(str(error)) from error


def check_targets(intake: dict, root: Path) -> None:
    """Refuse, before the transaction, a stack file that already exists."""
    files = _dress(plan_stack(intake, root)[0], intake)
    for path in files:
        if path not in TEMPLATE_TOOL_DEFAULTS and (
            (root / path).exists() or (root / path).is_symlink()
        ):
            raise IntakeError(
                f"{path} already exists; the selected stack would overwrite it"
            )


def _recipe_paths(recipe: dict, intake: dict) -> list[str]:
    """The paths a recipe writes with the intake's framework (a framework may
    replace a recipe file, so one recipe never clashes with itself)."""
    framework = next(
        (f for f in frameworks(intake) if f in recipe["frameworks"]),
        recipe["default_framework"],
    )
    if framework not in recipe["frameworks"]:
        return list(recipe["files"])
    return list({**recipe["files"], **recipe["frameworks"][framework]["files"]})


def _license_present(root: Path) -> str | None:
    for entry in sorted(root.iterdir()):
        if entry.is_file() and entry.name.lower().startswith(LICENSE_PREFIXES):
            return entry.name
    return None


def _bundle_segment(text: str) -> str:
    """A bundle identifier segment valid for Apple and Android: [a-z][a-z0-9]*."""
    segment = re.sub(r"[^a-z0-9]", "", text.lower())
    return segment if segment[:1].isalpha() else f"p{segment}"


def _values(intake: dict) -> dict[str, str]:
    project = intake["project"]
    slug = project["slug"]
    module = slug.replace("-", "_").replace(".", "_")
    bundle_id = ".".join(
        _bundle_segment(part)
        for part in ("com", project.get("github_owner") or "example", slug)
    )
    plugin = project.get("plugin", {})
    return {
        "name": json.dumps(project["name"], ensure_ascii=False)[1:-1],
        "name_html": project["name"].replace("&", "&amp;").replace("<", "&lt;"),
        "package": slug,
        "module": module,
        "crate": module,
        "crate_ident": module,
        "bundle_id": bundle_id,
        # A JVM package and its source folder share the bundle identifier.
        "jvm_package": bundle_id,
        "jvm_package_path": bundle_id.replace(".", "/"),
        "owner": project.get("github_owner") or "example",
        "plugin_host": plugin.get("host", ""),
        "min_host_version": plugin.get("min_host_version", ""),
        "entry_point_group": plugin.get("entry_point_group", ""),
        "xcode": re.sub(r"[^A-Za-z0-9]", "", slug.title()) or "App",
        "python_dependencies": "",
        "python_dev_dependencies": "",
    }


def _fill(text: str, values: dict[str, str]) -> str:
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def _expand(profile: dict, recipe: dict, intake: dict, catalog: dict) -> dict:
    stack = intake["stack"]
    framework = next(
        (f for f in frameworks(intake) if f in recipe["frameworks"]),
        recipe["default_framework"],
    )
    selected = recipe["frameworks"][framework]
    build = selected["build"]
    formatter = catalog["formatters"].get(stack.get("formatter", ""), {}).get("argv")
    profile = copy.deepcopy(profile)
    checks = []
    for check in profile["checks"]:
        if check["argv"] == ["@build"]:
            if not build:
                continue
            check["argv"] = list(build)
            check["produces"] = list(selected.get("produces", check["produces"]))
        if check["argv"][0] == "@formatter":
            check["argv"] = formatter + check["argv"][1:]
        checks.append(check)
    profile["checks"] = checks
    if "produces" in selected or not any(c["argv"] == build for c in checks):
        profile["build_outputs"] = [p for c in checks for p in c["produces"]]
    profile["toolchain"] = {
        key: stack["toolchain"].get(value.split(".", 1)[1], "unpinned")
        if value.startswith("@toolchain.")
        else value
        for key, value in profile["toolchain"].items()
    }
    return profile


def _png(size: int, rgba: list[int]) -> bytes:
    """Return a square PNG of one RGBA color (8-bit, color type 6)."""

    def chunk(kind: bytes, data: bytes) -> bytes:
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    rows = (b"\x00" + bytes(rgba) * size) * size
    header = struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(rows, 9))
        + chunk(b"IEND", b"")
    )


def _ico(size: int, rgba: list[int]) -> bytes:
    """Return an ICO holding one PNG image (ICONDIR, one ICONDIRENTRY, the PNG)."""
    png = _png(size, rgba)
    side = size % 256  # an ICO entry writes 256 as 0
    entry = struct.pack("<BBBBHHII", side, side, 0, 0, 1, 32, len(png), 22)
    return struct.pack("<HHH", 0, 1, 1) + entry + png


def plan_stack(intake: dict, root: Path) -> tuple[dict[str, str | bytes], list[dict]]:
    """Return the files and binding profiles the selected recipes generate."""
    catalog = _load(root, CATALOG)
    recipes = {r["recipe_id"]: r for r in catalog["recipes"]}
    values = _values(intake)
    stack = intake["stack"]
    purpose = project_purpose.selected(intake, root)
    files: dict[str, str | bytes] = {}
    profiles: list[dict] = []
    for recipe_id in stack["recipe_ids"]:
        recipe = recipes[recipe_id]
        own: dict[str, str | bytes] = {}
        framework_id = next(
            (f for f in frameworks(intake) if f in recipe["frameworks"]),
            recipe["default_framework"],
        )
        framework = recipe["frameworks"][framework_id]
        extra = project_plugin.layout(purpose, recipe_id)
        framework = {
            **framework,
            **{
                key: {**framework.get(key, {}), **extra.get(key, {})}
                for key in ("dependencies", "devDependencies", "package_json")
            },
        }
        if recipe_id == "python-backend":
            own_needs, dev_needs = (
                [json.dumps(f"{k}{v}") for k, v in framework[key].items()]
                for key in ("dependencies", "devDependencies")
            )
            values["python_dependencies"] = ", ".join(own_needs)
            values["python_dev_dependencies"] = "".join(f", {x}" for x in dev_needs)
        entries = {**recipe["files"], **framework["files"]}
        for path, spec in entries.items():
            if "json" in spec:
                data = copy.deepcopy(spec["json"])
                if path.endswith("package.json"):
                    data.update(copy.deepcopy(framework["package_json"]))
                    data["dependencies"] = {
                        **data.get("dependencies", {}),
                        **framework["dependencies"],
                    } or None
                    if data["dependencies"] is None:
                        del data["dependencies"]
                    dev = {**data["devDependencies"], **framework["devDependencies"]}
                    selected = catalog["formatters"][stack["formatter"]]
                    dev[selected["package"]] = selected["version"]
                    data["devDependencies"] = dict(sorted(dev.items()))
                body = json_layout.layout(data)
            elif "png" in spec:
                own[_fill(path, values)] = _png(**spec["png"])
                continue
            elif "ico" in spec:
                own[_fill(path, values)] = _ico(**spec["ico"])
                continue
            else:
                body = spec["text"]
            own[_fill(path, values)] = _fill(body, values)
        for node_root in recipe["node_roots"]:
            selected = catalog["formatters"][stack["formatter"]]
            prefix = "" if node_root == "." else f"{node_root}/"
            own[prefix + selected["config"]] = json_layout.layout(
                selected["config_json"]
            )
            for name, body in selected["extra_files"].items():
                own[prefix + name] = body
        expanded = [
            _expand(p, recipe, intake, catalog)
            for p in project_plugin.extend_profiles(recipe["profiles"], extra)
        ]
        try:
            own, expanded = project_purpose.combine(
                purpose, recipe_id, own, expanded, lambda text: _fill(text, values)
            )
        except ValueError as error:
            raise IntakeError(str(error)) from error
        shared = sorted(set(files) & set(own))
        if shared:
            raise IntakeError(
                f"selected recipes write the same file: {', '.join(shared)}"
            )
        files.update(own)
        profiles += expanded
    try:
        return project_purpose.workspace_roots(purpose, files, profiles)
    except ValueError as error:
        raise IntakeError(str(error)) from error


def _assert_no_symlink(root: Path, relative: str) -> None:
    """Refuse a write or removal through a symlink, a dangling one included."""
    current = root
    for part in Path(relative).parts:
        current = current / part
        if current.is_symlink():
            raise IntakeError(f"{relative}: path has a symlink component {current}")
        if not current.exists():
            return


def apply(root: Path, record_path: Path, dry_run: bool) -> list[str]:
    """Generate the intake's files; return the actions taken or planned."""
    record = json.loads(record_path.read_text(encoding="utf-8"))
    intake = record["intake"]
    project = intake["project"]
    actions: list[str] = []
    writes: dict[str, str | bytes] = {}
    removals: list[str] = []
    generated: dict = {
        "recipe_ids": intake["stack"]["recipe_ids"],
        "purpose_id": intake["project"].get("purpose_id", "not selected"),
        "git_strategy": intake["delivery"].get(
            "git_strategy", project_strategy.DEFAULT_GIT_STRATEGY
        ),
        "deploy_environment": intake["delivery"].get("deploy_environment", "none"),
    }

    existing = _license_present(root)
    visibility = project.get("visibility")
    if existing:
        generated["license"] = f"kept existing {existing}"
    elif visibility == "public":
        year = record.get("generated", {}).get(
            "license_year", dt.datetime.now(dt.UTC).year
        )
        holder = (
            project.get("license_holder")
            or project.get("author")
            or project["github_owner"]
        )
        writes["LICENSE"] = MIT.format(year=year, holder=holder)
        generated.update(license="MIT", license_year=year)
    elif visibility == "private":
        writes["LICENSE"] = PRIVATE_NOTICE
        generated["license"] = "all-rights-reserved"
    else:
        generated["license"] = "pending: no visibility recorded"
    actions.append(f"LICENSE: {generated['license']}")

    security_path = root / SECURITY
    if visibility and security_path.is_file():
        writes[SECURITY] = project_security.rewrite(
            security_path.read_text(encoding="utf-8"), intake
        )
    generated["security_channel"] = intake["security"].get("channel", "pending")

    for path in TEMPLATE_TOOL_DEFAULTS:
        if (root / path).is_file():
            removals.append(path)
    if (
        intake["quality"]["secret_scan"] != "detect-secrets"  # pragma: allowlist secret
        and (root / SECRET_BASELINE).is_file()
    ):
        removals.append(SECRET_BASELINE)
    if project_updates.template_changelog(root):
        removals.append("CHANGELOG.md")

    files, profiles = plan_stack(intake, root)
    starter = starter_for(intake, root)
    if starter:
        archetype = project["design"]["archetype"]
        files, generated["design_starter"] = design_starter.join(
            files, starter, archetype, record.get("starter")
        )
    files = _dress(files, intake)
    try:
        design = project_design.files(intake, root, design_local.tokens_path(files))
    except ValueError as error:
        raise IntakeError(str(error)) from error
    for path in files:
        if (root / path).exists() and path not in removals:
            raise IntakeError(
                f"{path} already exists; the selected stack would overwrite it"
            )
    writes.update(files)
    scan_tool = intake["quality"]["secret_scan"]  # pragma: allowlist secret
    scan = scan_tool == "detect-secrets"
    catalog = _load(root, CATALOG)
    if profiles:
        binding = {
            "contract_version": catalog["binding_contract_version"],
            "profiles": profiles,
        }
        writes[BINDING] = json.dumps(binding, indent=2) + "\n"
    if profiles or scan:
        host_only = {
            check_id: hosts
            for recipe in catalog["recipes"]
            if recipe["recipe_id"] in intake["stack"]["recipe_ids"]
            for check_id, hosts in recipe.get("host_only", {}).items()
        }
        purpose = project_purpose.selected(intake, root)
        values = _values(intake)
        plugin = project_plugin.runner_config(
            purpose, intake, lambda text: _fill(text, values)
        )
        writes[RUNNER] = runner_text(
            catalog["lock_commands"], host_only, scan, plugin, starter
        )
        try:
            writes[WORKFLOW] = workflow_text(intake, profiles, starter)
            if plugin:
                writes[RELEASE_WORKFLOW] = release_workflow_text(
                    intake, profiles, plugin, project["plugin"]["release_files"]
                )
                generated["plugin_kind"] = project["plugin"]["kind"]
        except WorkflowError as error:
            raise IntakeError(str(error)) from error
    generated["profiles"] = [p["profile_id"] for p in profiles]
    for path in design:
        if path in writes or (root / path).exists():
            raise IntakeError(f"{path} already exists; bootstrap would overwrite it")
    writes.update(design)
    has_checks = bool(profiles or scan)
    pre_commit_path = root / ".pre-commit-config.yaml"
    if (
        has_checks or (root / "scripts/harness/git-hooks/pre-push").is_file()
    ) and not pre_commit_path.exists():
        writes[".pre-commit-config.yaml"] = project_strategy.pre_commit_config_text(
            intake, has_checks=has_checks
        )
    if (root / ".github/PULL_REQUEST_TEMPLATE.md").is_file():
        writes.update(project_strategy.pr_templates(intake))
    current = project_updates.current(root)
    writes.update(project_updates.settings(intake, files, current, bool(starter)))
    writes.update(project_updates.origin(root))
    codeowners_path = root / ".github/CODEOWNERS"
    if codeowners_path.is_file():
        writes[".github/CODEOWNERS"] = project_strategy.augment_codeowners(
            codeowners_path.read_text(encoding="utf-8"), intake, profiles
        )
    contributing_path = root / "CONTRIBUTING.md"
    if contributing_path.is_file():
        writes["CONTRIBUTING.md"] = project_strategy.customize_contributing(
            contributing_path.read_text(encoding="utf-8"),
            intake,
            profiles=profiles,
        )
    ignored = [
        line
        for recipe in catalog["recipes"]
        if recipe["recipe_id"] in intake["stack"]["recipe_ids"]
        for line in recipe.get("gitignore", ())
    ]
    if ignored:
        current = (
            (root / GITIGNORE).read_text(encoding="utf-8")
            if (root / GITIGNORE).is_file()
            else ""
        )
        missing = [
            line for line in dict.fromkeys(ignored) if line not in current.split("\n")
        ]
        if missing:
            separator = "" if not current or current.endswith("\n") else "\n"
            writes[GITIGNORE] = (
                current
                + separator
                + "# Build state of the stack selected at intake.\n"
                + "".join(f"{line}\n" for line in missing)
            )

    policy_path = root / INTERACTION_POLICY
    if policy_path.is_file():
        budget = intake["initialization"]["max_questions_per_task"]
        text = policy_path.read_text(encoding="utf-8")
        seeded = re.sub(
            r'("max_questions_per_task":\s*)\d+', rf"\g<1>{budget}", text, count=1
        )
        if seeded != text:
            writes[INTERACTION_POLICY] = seeded
        actions.append(f"{INTERACTION_POLICY}: max_questions_per_task={budget}")

    record = {
        "record_version": "1.0.0",
        "contract": CONTRACT,
        "intake": intake,
        "generated": generated,
        "options": record.get("options", {}),
    }
    writes[RECORD] = json.dumps(record, indent=2, ensure_ascii=False) + "\n"

    for path in [*removals, *writes]:
        _assert_no_symlink(root, path)
    for path in removals:
        actions.append(f"remove {path} (not selected at intake)")
        if not dry_run:
            (root / path).unlink()
    for path, body in writes.items():
        actions.append(f"write {path}")
        if not dry_run:
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(body, bytes):
                target.write_bytes(body)
            else:
                target.write_text(body, encoding="utf-8", newline="\n")
    return actions


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Generate what a validated intake record selects."
    )
    parser.add_argument("command", choices=("apply",))
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--record", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        actions = apply(args.root.resolve(), args.record, args.dry_run)
        misplaced = [] if args.dry_run else project_design.findings(args.root.resolve())
        if misplaced:
            raise IntakeError("; ".join(misplaced))
    except (
        IntakeError,
        OSError,
        ValueError,
        KeyError,
        subprocess.CalledProcessError,
    ) as error:
        print(f"Error: intake generation failed: {error}", file=sys.stderr)
        return 1
    for action in actions:
        print(f"  {'[DRY] ' if args.dry_run else ''}{action}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
