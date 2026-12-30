#!/usr/bin/env python3
"""Bootstrap a derived project from the template (Project Initialization Intake).

The single initialization coordinator: it reads the intake from --intake-file
(JSON under docs/99.templates/01.contracts/project-intake-contract.json) or
from flags, validates it against that contract and the stack recipe catalog,
and refuses before any file changes. It then runs the bootstrap transaction
(scripts/setup/lib/bootstrap-transaction.sh), whose tar snapshot rolls back a
failed run, including the generation step of scripts/setup/lib/project_intake.py.
A derived workspace is never bootstrapped again (NO_REINIT): every run on it,
even with the intake recorded in .agents/config/project-intake.json, is
refused before any change.
"""

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

# Bootstrap leaves no bytecode in the project it initializes.
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/setup/lib"))
sys.path.insert(0, str(ROOT / "scripts/lib"))

import design_starter
from project_intake import IntakeError, check_targets, normalize, starter_for

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ()

TRANSACTION = "scripts/setup/lib/bootstrap-transaction.sh"
NO_REINIT = (
    "Error: NO_REINIT: this repository is already a derived project "
    "(workspace_mode 'derived'); bootstrap never re-initializes it and changed "
    "nothing. Adopt a later template release through a reviewed change of this "
    "project instead."
)
# Intake flag -> (section, key) in the contract.
INTAKE_FLAGS = {
    "name": ("project", "name"),
    "slug": ("project", "slug"),
    "desc": ("project", "description"),
    "author": ("project", "author"),
    "product_purpose": ("project", "purpose"),
    "purpose_id": ("project", "purpose_id"),
    "target_users": ("project", "target_users"),
    "core_features": ("project", "core_features"),
    "success_criteria": ("project", "success_criteria"),
    "visibility": ("project", "visibility"),
    "license_holder": ("project", "license_holder"),
    "github_owner": ("project", "github_owner"),
    "github_repo": ("project", "github_repo"),
    "app_type": ("stack", "app_type"),
    "language": ("stack", "language"),
    "framework": ("stack", "framework"),
    "runtime": ("stack", "runtime"),
    "package_manager": ("stack", "package_manager"),
    "database": ("stack", "database"),
    "deployment_target": ("stack", "deployment_target"),
    "formatter": ("stack", "formatter"),
    "ci_target": ("delivery", "ci_target"),
    "release_model": ("delivery", "release_model"),
    "git_strategy": ("delivery", "git_strategy"),
    "deploy_environment": ("delivery", "deploy_environment"),
    "data_constraints": ("operations", "data_constraints"),
    "security_constraints": ("operations", "security_constraints"),
    "external_services": ("operations", "external_services"),
    "environments": ("operations", "environments"),
    "observability": ("operations", "observability"),
    "slo_needed": ("operations", "slo_needed"),
    "coverage_scope": ("quality", "coverage_scope"),
    "secret_scan": ("quality", "secret_scan"),
    "security_channel": ("security", "channel"),
    "security_contact": ("security", "contact"),
}
LIST_FLAGS = {"stack": "recipe_ids", "supported_os": "supported_os"}
# Plugin flag -> key in project.plugin (purpose `plugin` only).
PLUGIN_FLAGS = {
    "plugin_kind": "kind",
    "plugin_host": "host",
    "plugin_min_host_version": "min_host_version",
    "plugin_entry_point_group": "entry_point_group",
    "plugin_release_file": "release_files",
    "plugin_has_ui": "has_ui",
}
# Design flag -> key in project.design (a project with a user interface only).
DESIGN_FLAGS = {
    "design_system": "system",
    "design_platform": "platform",
    "design_archetype": "archetype",
    "design_motion": "parallax_profile",
    "design_path": "workspace_paths",
    "design_name": "other.name",
    "design_documentation": "other.documentation",
    "design_package": "other.packages",
}
DESIGN_LISTS = ("workspace_paths", "other.packages")
INT_FLAGS = {
    "coverage_threshold": ("quality", "coverage_threshold"),
    "max_questions": ("initialization", "max_questions_per_task"),
}
# Flags the transaction reads that are not intake content.
TRANSACTION_FLAGS = (
    "codeowners_prefix",
    "maintainers_team",
    "architects_team",
    "planners_team",
    "devops_team",
    "security_team",
)


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="bootstrap-project",
        description=__doc__.split("\n\n")[0],
        epilog="Example: bash scripts/setup/bootstrap-project.sh --intake-file intake.json --dry-run",
    )
    p.add_argument(
        "--intake-file", type=Path, help="intake JSON; replaces every intake flag"
    )
    p.add_argument(
        "--dry-run", action="store_true", help="print the plan; change nothing"
    )
    p.add_argument(
        "--allow-template-github-placeholders",
        action="store_true",
        help="keep OWNER/REPO placeholders (template maintenance or offline drafts only)",
    )
    p.add_argument(
        "--github-url", help="derive --github-owner and --github-repo from this URL"
    )
    p.add_argument(
        "--security-email",
        help="email contact; on a private project selects the email channel",
    )
    group = p.add_argument_group("intake flags (or --intake-file)")
    for flag in INTAKE_FLAGS:
        group.add_argument("--" + flag.replace("_", "-"), dest=flag)
    group.add_argument(
        "--stack", action="append", help="stack recipe id; repeat or comma-separate"
    )
    for flag, key in PLUGIN_FLAGS.items():
        group.add_argument(
            "--" + flag.replace("_", "-"),
            dest=flag,
            action="append" if key == "release_files" else None,  # ty: ignore[invalid-argument-type]
            help=f"project.plugin.{key} for purpose plugin"
            + ("; repeat or comma-separate" if key == "release_files" else "")
            + ("; true or false" if key == "has_ui" else ""),
        )
    group.add_argument(
        "--has-ui",
        help="project.has_ui: true or false; never inferred from the stack",
    )
    for flag, key in DESIGN_FLAGS.items():
        group.add_argument(
            "--" + flag.replace("_", "-"),
            dest=flag,
            action="append" if key in DESIGN_LISTS else None,  # ty: ignore[invalid-argument-type]
            help=f"project.design.{key} for a project with a user interface"
            + ("; repeat or comma-separate" if key in DESIGN_LISTS else "")
            + ("; hy (default), other or none" if key == "system" else ""),
        )
    group.add_argument(
        "--supported-os",
        action="append",
        help="linux, macos or windows; repeat or comma-separate",
    )
    group.add_argument(
        "--toolchain",
        action="append",
        metavar="KEY=VERSION",
        help="toolchain pin, e.g. node=22",
    )
    group.add_argument("--coverage-threshold", type=int)
    group.add_argument(
        "--max-questions",
        type=int,
        help="question budget seeded once into interaction-policy.json",
    )
    owners = p.add_argument_group("CODEOWNERS")
    for flag in TRANSACTION_FLAGS:
        owners.add_argument("--" + flag.replace("_", "-"), dest=flag)
    return p


def _split(values: list[str] | None) -> list[str]:
    return [
        item.strip()
        for value in values or ()
        for item in value.split(",")
        if item.strip()
    ]


def intake_from_flags(args: argparse.Namespace) -> dict:
    intake: dict = {
        "contract_version": "1.3.0",
        "project": {},
        "stack": {},
        "quality": {},
        "security": {},
        "delivery": {},
        "operations": {},
    }
    if args.visibility not in (None, "public", "private"):
        raise IntakeError("--visibility must be public or private")
    for flag, (section, key) in {**INTAKE_FLAGS, **INT_FLAGS}.items():
        value = getattr(args, flag)
        if value is not None:
            intake.setdefault(section, {})[key] = value
    for flag, key in LIST_FLAGS.items():
        if getattr(args, flag):
            intake["stack"][key] = _split(getattr(args, flag))
    for flag, key in PLUGIN_FLAGS.items():
        value = getattr(args, flag)
        if value is not None:
            plugin = intake["project"].setdefault("plugin", {})
            if key == "release_files":
                value = _split(value)
            elif key == "has_ui":
                value = {"true": True, "false": False}.get(value, value)
            plugin[key] = value
    if args.has_ui is not None:
        intake["project"]["has_ui"] = {"true": True, "false": False}.get(
            args.has_ui, args.has_ui
        )
    for flag, key in DESIGN_FLAGS.items():
        value = getattr(args, flag)
        if value is not None:
            design = intake["project"].setdefault("design", {})
            if key.startswith("other."):
                design = design.setdefault("other", {})
            design[key.removeprefix("other.")] = (
                _split(value) if key in DESIGN_LISTS else value
            )
    if args.toolchain:
        pairs = [item.split("=", 1) for item in args.toolchain]
        if any(len(pair) != 2 or not all(pair) for pair in pairs):
            raise IntakeError("--toolchain takes KEY=VERSION")
        intake["stack"]["toolchain"] = dict(pairs)
    if args.security_email and "contact" not in intake["security"]:
        intake["security"]["contact"] = args.security_email
        if intake["project"].get("visibility") != "public":
            intake["security"].setdefault("channel", "email")
    return intake


def apply_github_url(intake: dict, url: str | None) -> None:
    if not url:
        return
    match = re.fullmatch(
        r"(?:git@github\.com:|https://github\.com/)([^/]+)/([^/]+?)(?:\.git)?/?", url
    )
    if not match:
        raise IntakeError(f"--github-url is not a GitHub repository URL: {url}")
    intake["project"].setdefault("github_owner", match.group(1))
    intake["project"].setdefault("github_repo", match.group(2))


def load_intake(args: argparse.Namespace) -> dict:
    if args.intake_file:
        intake_flags = (*INTAKE_FLAGS, *LIST_FLAGS, *INT_FLAGS, *PLUGIN_FLAGS)
        extra = ("toolchain", "security_email", "github_url", "has_ui", *DESIGN_FLAGS)
        # Presence, not truthiness: `--max-questions 0` is still a flag.
        if any(getattr(args, flag) is not None for flag in (*intake_flags, *extra)):
            raise IntakeError("use either --intake-file or intake flags, not both")
        try:
            intake = json.loads(args.intake_file.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError) as error:
            raise IntakeError(f"--intake-file is not readable JSON: {error}") from error
    else:
        intake = intake_from_flags(args)
    if isinstance(intake, dict) and isinstance(intake.get("project"), dict):
        apply_github_url(intake, args.github_url)
    return intake


def options(args: argparse.Namespace) -> dict:
    """Non-intake values that still shape the result: CODEOWNERS and placeholders."""
    values = {flag: getattr(args, flag) for flag in TRANSACTION_FLAGS}
    values["allow_template_github_placeholders"] = (
        args.allow_template_github_placeholders
    )
    return values


def wait_through_signals(command: list[str]) -> int:
    """Run the transaction and let its own traps finish the rollback.

    The terminal's Ctrl-C reaches the whole process group; a signal sent to
    this process alone is forwarded. Either way this process waits for the
    transaction instead of killing it mid-rollback. The handlers are not
    SIG_IGN, which the child would inherit, disabling its traps.
    """
    child: subprocess.Popen | None = None
    early: list[int] = []

    def forward(number: int, _frame: object) -> None:
        if child is None:
            early.append(number)
        elif child.poll() is None:
            child.send_signal(number)

    # Before the start: a signal that lands while the child starts would
    # otherwise end this process without waiting for the rollback.
    previous = {
        number: signal.signal(number, forward)
        for number in (signal.SIGINT, signal.SIGTERM)
    }
    try:
        child = subprocess.Popen(command)
        for number in early:
            forward(number, None)
        return child.wait()
    finally:
        for number, handler in previous.items():
            signal.signal(number, handler)


def workspace_mode(root: Path) -> str | None:
    try:
        return json.loads(
            (root / ".project-template.json").read_text(encoding="utf-8")
        ).get("workspace_mode")
    except OSError, ValueError, AttributeError:
        return None


def transaction_argv(args: argparse.Namespace, intake: dict, record: Path) -> list[str]:
    project, stack = intake["project"], intake["stack"]
    flags = {
        "--name": project["name"],
        "--slug": project["slug"],
        "--author": project.get("author"),
        "--desc": project.get("description"),
        "--github-owner": project.get("github_owner"),
        "--github-repo": project.get("github_repo"),
        "--visibility": project.get("visibility"),
        "--security-email": intake["security"].get("contact")
        if intake["security"].get("channel") == "email"
        and not project.get("visibility")
        else None,
        "--intake-file": str(args.intake_file.resolve()) if args.intake_file else None,
        "--intake-record": str(record),
        "--product-purpose": project["purpose"],
        "--target-users": project["target_users"],
        "--core-features": project["core_features"],
        "--success-criteria": project["success_criteria"],
    }
    for key in (
        "app_type",
        "language",
        "framework",
        "runtime",
        "package_manager",
        "database",
        "deployment_target",
    ):
        flags["--" + key.replace("_", "-")] = stack[key]
    for section in ("delivery", "operations"):
        for key, value in intake[section].items():
            flags["--" + key.replace("_", "-")] = value
    for flag in TRANSACTION_FLAGS:
        flags["--" + flag.replace("_", "-")] = getattr(args, flag)
    argv = [item for flag, value in flags.items() if value for item in (flag, value)]
    if args.dry_run:
        argv.append("--dry-run")
    if args.allow_template_github_placeholders:
        argv.append("--allow-template-github-placeholders")
    return argv


def joined(argv: list[str], options: set[str]) -> list[str]:
    """Bind each value to its option, so a value such as `-Name` stays a value."""
    out: list[str] = []
    index = 0
    while index < len(argv):
        if argv[index] in options and index + 1 < len(argv):
            out.append(f"{argv[index]}={argv[index + 1]}")
            index += 2
        else:
            out.append(argv[index])
            index += 1
    return out


def main(argv: list[str]) -> int:
    cli = parser()
    valued = {
        option
        for action in cli._actions
        if action.nargs is None and action.option_strings and action.const is None
        for option in action.option_strings
    }
    args = cli.parse_args(joined(argv, valued))
    try:
        intake = normalize(load_intake(args), ROOT)
    except IntakeError as error:
        if workspace_mode(ROOT) == "derived":
            # NO_REINIT precedes intake errors; the run cannot reach the
            # transaction without a valid intake and is refused either way.
            print(NO_REINIT, file=sys.stderr)
        else:
            print(f"Error: project intake is invalid: {error}", file=sys.stderr)
        return 1
    # NO_REINIT: a derived workspace goes straight to the transaction, which
    # takes the bootstrap lock before refusing it, so a concurrent caller still
    # serializes on that lock and every refusal carries the same message.
    derived = workspace_mode(ROOT) == "derived"
    try:
        if not derived:
            check_targets(intake, ROOT)
    except IntakeError as error:
        print(f"Error: project intake is invalid: {error}", file=sys.stderr)
        return 1
    if (
        not derived
        and not intake["project"].get("github_owner")
        and not args.allow_template_github_placeholders
    ):
        print(
            "Error: derived bootstrap requires repository metadata for strict activation.\n"
            "Provide:\n  --github-owner or --github-url\n"
            "Use --allow-template-github-placeholders only for template maintenance or offline drafts.",
            file=sys.stderr,
        )
        return 1
    # The download comes before the transaction: it changes nothing here, and a
    # repository that cannot be read must not undo the bootstrap.
    downloads = tempfile.TemporaryDirectory(prefix="design-starter-files.")
    source, notice = None, ""
    starter = None if derived else starter_for(intake, ROOT)
    if starter and args.dry_run:
        print(
            f"  [DRY] fetch the design system starter {starter['platform']!r} ({design_starter.RELEASE})"
        )
    elif starter:
        try:
            for path, body in design_starter.fetch(starter["platform"]).items():
                target = Path(downloads.name) / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(body)
            source = downloads.name
        except design_starter.StarterError as error:
            notice = design_starter.missing_notice(str(error))
    descriptor, name = tempfile.mkstemp(prefix="project-intake.", suffix=".json")
    record = Path(name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(
                {"intake": intake, "options": options(args), "starter": source},
                handle,
                ensure_ascii=False,
            )
        script = 'source "$1" && shift && bootstrap_main "$@"'
        command = ["bash", "-c", script, "bootstrap-project", str(ROOT / TRANSACTION)]
        code = wait_through_signals(command + transaction_argv(args, intake, record))
        if notice and code == 0:
            print(notice, file=sys.stderr)
        return code
    finally:
        record.unlink(missing_ok=True)
        downloads.cleanup()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
