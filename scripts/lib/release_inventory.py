#!/usr/bin/env python3
"""The release skeleton inventory: which files a derived skeleton keeps.

Bootstrap resets and the release preview read these lists; the
distribution check imports them, so this module is their only source. It
imports nothing from validation or QA code and ships with the runtime.
"""

import subprocess
import sys
from pathlib import Path

# scripts/ and tests/ trees whose contents its scans read (scripts/lib/test_impact.py).
SOURCE_TREES = ("scripts", "tests")

DISTRIBUTION_ALLOWED_FILES = (
    "docs/01.requirements/README.md",
    "docs/02.architecture/README.md",
    "docs/03.specs/README.md",
    "docs/05.operations/README.md",
    "docs/05.operations/04.incidents/README.md",
    "docs/90.references/README.md",
    "docs/90.references/02.audits/README.md",
    "docs/90.references/03.data/README.md",
    "docs/90.references/01.research/README.md",
    "docs/98.archive/README.md",
)

# Folder agent routers and their Claude imports that a derived project keeps
# beside the skeleton READMEs. They are not Registry documents, so the README
# contract run and the README updater skip them.
DISTRIBUTION_FOLDER_ROUTERS = tuple(
    f"docs/{stage}/{name}"
    for stage in (
        "01.requirements",
        "02.architecture",
        "03.specs",
        "05.operations",
        "90.references",
    )
    for name in ("AGENTS.md", "CLAUDE.md")
)

# The directories whose project content a release preview and a bootstrap
# reset remove, keeping only the skeleton READMEs above. Each collection is
# its own entry so the reset keeps the folder that governed documents name.
DISTRIBUTION_CONTENT_DIRS = (
    "docs/01.requirements",
    "docs/02.architecture/01.descriptions",
    "docs/02.architecture/02.decisions",
    "docs/03.specs",
    "docs/05.operations/01.guides",
    "docs/05.operations/04.incidents",
    "docs/05.operations/02.policies",
    "docs/05.operations/03.runbooks",
    "docs/90.references",
    "docs/98.archive",
)

# Maintenance record folders whose records stay on dev; the release keeps only
# each folder's README.
MAINTENANCE_RECORD_DIRS = (
    ".agents/evaluations",
    # Why the template is built as it is; its rules live in the policies.
    "docs/00.workspace/02.architecture/02.decisions",
)

# Dev-only code the `main` candidate leaves out: QA, test, validation, lint
# and format code, the CI workflows and hooks a derived project generates after
# intake, and the release tooling that runs from `dev`.
QA_PATHS = (
    "scripts/harness/collect-context.sh",
    ".agents/skills/ci-quality-check/scripts/profile-member-command.py",
    ".agents/skills/skill-package-conformance/scripts",
    ".github/actionlint.yaml",
    ".github/checks",
    ".github/labeler.yml",
    ".github/workflows",
    ".github/zizmor.yml",
    # Settings of tools and services a new project does not have.
    ".gitleaksignore",
    ".graphifyignore",
    ".hadolint.yaml",
    ".pre-commit-config.yaml",
    ".nvmrc",
    ".python-version",
    ".readthedocs.yaml",
    ".ruff.toml",
    "bandit.yaml",
    # Earlier editions of two contracts; the Registry adopts the later ones.
    "docs/99.templates/01.contracts/repository-vocabulary-3.0.1.json",
    "docs/99.templates/01.contracts/repository-vocabulary-4.0.0.json",
    "docs/99.templates/01.contracts/repository-vocabulary-v14.7.json",
    "docs/99.templates/01.contracts/workspace-document-role-design-4.0.0.json",
    "docs/99.templates/01.contracts/workspace-document-role-design-5.0.0.json",
    "scripts/docs/derive-adoption-view.py",
    "scripts/docs/derive-requirement-owners.py",
    "scripts/docs/project-template-definitions.py",
    "scripts/lib/commit_contract.py",
    "scripts/lib/common_relations.py",
    "scripts/lib/commonmark_inline.py",
    "scripts/lib/commonmark_projection.py",
    "scripts/lib/detect_secrets_policy.py",
    "scripts/lib/dev_only.py",
    "scripts/lib/document_invocation.py",
    "scripts/lib/document_lifecycle.py",
    "scripts/lib/document_scope.py",
    "scripts/lib/execution_cli.py",
    "scripts/lib/git_changes.py",
    "scripts/lib/issued_numbers.py",
    "scripts/lib/lifecycle_events.py",
    "scripts/lib/lifecycle_snapshot.py",
    "scripts/lib/lifecycle_task_transitions.py",
    "scripts/lib/lifecycle_transitions.py",
    "scripts/lib/release_pr_body.py",
    "scripts/lib/release_projection.py",
    "scripts/lib/release_secret_baseline.py",
    "scripts/lib/release_text.py",
    "scripts/lib/stack_discovery.py",
    "scripts/lib/stack_profiles.py",
    "scripts/lib/task_forecast.py",
    "scripts/lib/task_status_sync.py",
    "scripts/lib/test_impact.py",
    "scripts/lib/wiki_consumer.py",
    "scripts/lib/workspace_document_checks.py",
    "scripts/qa",
    "scripts/setup/pr-worker-reset.sh",
    "scripts/setup/prepare-release-template.sh",
    "scripts/setup/release-notes.json",
    "scripts/setup/render-release-pr-body.py",
    "scripts/setup/validation-env",
    "scripts/setup/validation-env.lock",
    "scripts/setup/validation-env.py",
    "scripts/setup/versioned-release.py",
    "scripts/validation",
    "tests/__init__.py",
    "tests/template_contract",
)

LISTING = {
    "allowed-files": DISTRIBUTION_ALLOWED_FILES,
    "kept-files": DISTRIBUTION_ALLOWED_FILES + DISTRIBUTION_FOLDER_ROUTERS,
    "content-dirs": DISTRIBUTION_CONTENT_DIRS,
    "maintenance-dirs": MAINTENANCE_RECORD_DIRS,
    "qa-paths": QA_PATHS,
}


def tracked_files(root: Path) -> frozenset[str]:
    """What Git tracks under `root`; empty outside a work tree."""
    command = ["git", "-C", str(root), "ls-files", "-z"]
    listed = subprocess.run(command, capture_output=True, text=True, check=False)
    return frozenset(filter(None, listed.stdout.split("\0")))


def check_tooling(root: Path) -> frozenset[str]:
    """Dev-only files a check copy adds back, untracked, to run its checks.

    The release check commits the candidate and copies the dev checks in
    beside it, so those files are tooling, not part of what is checked. On
    `dev` every such file is tracked, so this is empty and nothing is skipped;
    outside a Git work tree it is empty too.
    """
    listed = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"],
        capture_output=True,
        text=True,
        check=False,
    )
    if listed.returncode != 0:
        return frozenset()
    tracked = set(filter(None, listed.stdout.split("\0")))
    found: set[str] = set()
    for entry in QA_PATHS:
        path = root / entry
        files = (
            [path]
            if path.is_file()
            else [item for item in path.rglob("*") if item.is_file()]
            if path.is_dir()
            else []
        )
        for item in files:
            relative = item.relative_to(root).as_posix()
            if relative not in tracked and "__pycache__" not in item.parts:
                found.add(relative)
    return frozenset(found)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in LISTING:
        raise SystemExit(f"usage: {sys.argv[0]} {{{'|'.join(LISTING)}}}")
    print("\n".join(LISTING[sys.argv[1]]))
