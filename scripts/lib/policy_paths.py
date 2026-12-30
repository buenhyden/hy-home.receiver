"""Current locations of moved workspace policies and classification folders.

The workspace (W) policies moved to `docs/00.workspace/`, and
later into its numbered `01.project`, `03.process`, `04.quality` and
`05.environment` folders. The same later change numbered every other
classification folder under `docs/`. Committed records keep the path
they were written with, so a reader that resolves a path from a historical
row maps it here instead of failing on a missing file. Each former path maps
to exactly one current path, and no current path is itself a former one, so
the map is never chained. New records name the current path.
"""

import re
from pathlib import Path

WORKSPACE_POLICY_ROOT = "docs/00.workspace/"
_CURRENT = {
    "approval-boundaries": "04.quality",
    "ci-cd-workflow": "03.process",
    "documentation-protocol": "03.process",
    "git-workflow": "03.process",
    "github-repository-governance": "03.process",
    "project-initialization-intake": "03.process",
    "sdlc": "03.process",
    "sdlc-gates": "03.process",
    "template-document-lifecycle": "03.process",
    "versioning": "03.process",
    "data-handling": "04.quality",
    "design-system": "04.quality",
    "environment-readiness": "05.environment",
    "postflight": "04.quality",
    "quality-standards": "04.quality",
    "standards": "01.project",
}
_FIRST = {
    name: "02.process"
    for name in (
        "approval-boundaries ci-cd-workflow documentation-protocol git-workflow "
        "github-repository-governance project-initialization-intake sdlc "
        "sdlc-gates template-document-lifecycle versioning"
    ).split()
}
_FIRST.update(
    dict.fromkeys(
        "data-handling design-system environment-readiness postflight "
        "quality-standards standards".split(),
        "03.quality",
    )
)
RELOCATED = {
    **{
        f".agents/governance/{name}.md": f"{WORKSPACE_POLICY_ROOT}{folder}/{name}.md"
        for name, folder in _CURRENT.items()
    },
    **{
        f"{WORKSPACE_POLICY_ROOT}{_FIRST[name]}/{name}.md": (  # ty: ignore[invalid-argument-type]
            f"{WORKSPACE_POLICY_ROOT}{folder}/{name}.md"
        )
        for name, folder in _CURRENT.items()
    },
}
# template-document-lifecycle merged into document-lifecycle.
RELOCATED = {
    old: new.replace("/template-document-lifecycle.md", "/document-lifecycle.md")
    for old, new in RELOCATED.items()
}
# The persistent workspace documents were renamed NNNN-slug.md.
# Committed records keep the name they were written with; each former path
# maps to its one current path, and RELOCATED values already name the final path.
RENAMED: dict[str, str] = {
    "docs/00.workspace/01.project/standards.md": "docs/00.workspace/01.project/0001-standards.md",
    "docs/00.workspace/01.project/glossary.md": "docs/00.workspace/01.project/0002-glossary.md",
    "docs/00.workspace/02.architecture/01.descriptions/workspace-control-plane.md": "docs/00.workspace/02.architecture/01.descriptions/0001-workspace-control-plane.md",
    "docs/00.workspace/02.architecture/02.decisions/document-contract.md": "docs/00.workspace/02.architecture/02.decisions/0001-document-contract.md",
    "docs/00.workspace/02.architecture/02.decisions/memory-and-sessions.md": "docs/00.workspace/02.architecture/02.decisions/0002-memory-and-sessions.md",
    "docs/00.workspace/02.architecture/02.decisions/provider-runtime.md": "docs/00.workspace/02.architecture/02.decisions/0003-provider-runtime.md",
    "docs/00.workspace/02.architecture/02.decisions/template-distribution.md": "docs/00.workspace/02.architecture/02.decisions/0004-template-distribution.md",
    "docs/00.workspace/02.architecture/02.decisions/validation-boundary.md": "docs/00.workspace/02.architecture/02.decisions/0005-validation-boundary.md",
    "docs/00.workspace/02.architecture/02.decisions/workspace-document-boundaries.md": "docs/00.workspace/02.architecture/02.decisions/0006-workspace-document-boundaries.md",
    "docs/00.workspace/03.process/ci-cd-workflow.md": "docs/00.workspace/03.process/0001-ci-cd-workflow.md",
    "docs/00.workspace/03.process/document-language-and-naming.md": "docs/00.workspace/03.process/0002-document-language-and-naming.md",
    "docs/00.workspace/03.process/document-lifecycle.md": "docs/00.workspace/03.process/0003-document-lifecycle.md",
    "docs/00.workspace/03.process/document-links.md": "docs/00.workspace/03.process/0004-document-links.md",
    "docs/00.workspace/03.process/documentation-protocol.md": "docs/00.workspace/03.process/0005-documentation-protocol.md",
    "docs/00.workspace/03.process/git-workflow.md": "docs/00.workspace/03.process/0006-git-workflow.md",
    "docs/00.workspace/03.process/github-repository-governance.md": "docs/00.workspace/03.process/0007-github-repository-governance.md",
    "docs/00.workspace/03.process/project-initialization-intake.md": "docs/00.workspace/03.process/0008-project-initialization-intake.md",
    "docs/00.workspace/03.process/request-intake.md": "docs/00.workspace/03.process/0009-request-intake.md",
    "docs/00.workspace/03.process/sdlc.md": "docs/00.workspace/03.process/0010-sdlc.md",
    "docs/00.workspace/03.process/sdlc-gates.md": "docs/00.workspace/03.process/0011-sdlc-gates.md",
    "docs/00.workspace/03.process/versioning.md": "docs/00.workspace/03.process/0012-versioning.md",
    "docs/00.workspace/04.quality/approval-boundaries.md": "docs/00.workspace/04.quality/0001-approval-boundaries.md",
    "docs/00.workspace/04.quality/data-handling.md": "docs/00.workspace/04.quality/0002-data-handling.md",
    "docs/00.workspace/04.quality/design-system.md": "docs/00.workspace/04.quality/0003-design-system.md",
    "docs/00.workspace/04.quality/independent-review.md": "docs/00.workspace/04.quality/0004-independent-review.md",
    "docs/00.workspace/04.quality/postflight.md": "docs/00.workspace/04.quality/0005-postflight.md",
    "docs/00.workspace/04.quality/quality-standards.md": "docs/00.workspace/04.quality/0006-quality-standards.md",
    "docs/00.workspace/04.quality/validation-lifecycle.md": "docs/00.workspace/04.quality/0007-validation-lifecycle.md",
    "docs/00.workspace/05.environment/agent-environment.md": "docs/00.workspace/05.environment/0001-agent-environment.md",
    "docs/00.workspace/05.environment/environment-readiness.md": "docs/00.workspace/05.environment/0002-environment-readiness.md",
    "docs/00.workspace/06.maintenance/workspace-maintenance.md": "docs/00.workspace/06.maintenance/0001-workspace-maintenance.md",
}
RELOCATED = {old: RENAMED.get(new, new) for old, new in RELOCATED.items()}
# Classification folders that got a number, nested folders first.
RENUMBERED_FOLDERS = (
    (
        "docs/98.archive/superseded/02.architecture/decisions/",
        "docs/98.archive/01.superseded/02.architecture/02.decisions/",
    ),
    ("docs/98.archive/superseded/", "docs/98.archive/01.superseded/"),
    ("docs/02.architecture/descriptions/", "docs/02.architecture/01.descriptions/"),
    ("docs/02.architecture/decisions/", "docs/02.architecture/02.decisions/"),
    ("docs/05.operations/guides/", "docs/05.operations/01.guides/"),
    ("docs/05.operations/policies/", "docs/05.operations/02.policies/"),
    ("docs/05.operations/runbooks/", "docs/05.operations/03.runbooks/"),
    ("docs/05.operations/incidents/", "docs/05.operations/04.incidents/"),
    ("docs/90.references/research/", "docs/90.references/01.research/"),
    ("docs/90.references/audits/", "docs/90.references/02.audits/"),
    ("docs/90.references/data/", "docs/90.references/03.data/"),
    ("docs/99.templates/contracts/", "docs/99.templates/01.contracts/"),
    (
        "docs/99.templates/templates/requirements/",
        "docs/99.templates/02.templates/01.requirements/",
    ),
    (
        "docs/99.templates/templates/architecture/",
        "docs/99.templates/02.templates/02.architecture/",
    ),
    (
        "docs/99.templates/templates/specs/contracts/",
        "docs/99.templates/02.templates/03.specs/02.contracts/",
    ),
    ("docs/99.templates/templates/specs/", "docs/99.templates/02.templates/03.specs/"),
    (
        "docs/99.templates/templates/operations/",
        "docs/99.templates/02.templates/05.operations/",
    ),
    (
        "docs/99.templates/templates/references/",
        "docs/99.templates/02.templates/90.references/",
    ),
    (
        "docs/99.templates/templates/runtime/",
        "docs/99.templates/02.templates/92.runtime/",
    ),
    (
        "docs/99.templates/templates/common/",
        "docs/99.templates/02.templates/93.common/",
    ),
    (
        "docs/99.templates/templates/archive/",
        "docs/99.templates/02.templates/98.archive/",
    ),
)
# The governance forms split by consumer, one form at a time.
_FORM_FOLDERS = {
    "agents-folder": "91.agent-governance",
    "agents-root": "91.agent-governance",
    "knowledge": "91.agent-governance",
    "prompt": "91.agent-governance",
    "role": "91.agent-governance",
    "skill": "91.agent-governance",
    "skill-reference": "91.agent-governance",
    "claude-folder": "92.runtime",
    "provider": "92.runtime",
    "contract": "93.common",
    "control": "93.common",
    "rule": "93.common",
    "evaluation-record": "94.evaluations",
    "vocabulary": "00.workspace",
}
# Exact files the later change moved that are not workspace policies.
MOVED_FILES = {
    f"docs/99.templates/templates/governance/{form}.template.{suffix}": (
        f"docs/99.templates/02.templates/{folder}/{form}.template.{suffix}"
    )
    for form, folder in _FORM_FOLDERS.items()
    for suffix in ("json" if form == "evaluation-record" else "md",)
}
MOVED_FILES["docs/99.templates/templates/README.md"] = (
    "docs/99.templates/02.templates/README.md"
)
_TASKS = re.compile(r"^(docs/03\.specs/\d{4}-[a-z0-9-]+/)tasks/")
MOVED_FILES[f"{WORKSPACE_POLICY_ROOT}01.project/vocabulary.md"] = (
    ".agents/knowledge/glossary.md"
)
# The retired temporary-tree READMEs: their policy moved to its owners. They
# are link targets only, never a former path of those owners (no lineage).
RETIRED_LINKS: dict[str, str] = dict(RENAMED)
for _readme in (
    "README.md",
    "repo-support/README.md",
    "repo-support/analysis/README.md",
    "repo-support/previews/README.md",
):
    RETIRED_LINKS["_workspace/" + _readme] = (
        f"{WORKSPACE_POLICY_ROOT}06.maintenance/0001-workspace-maintenance.md"
    )
for _readme in ("README.md", "ci/README.md", "validation/README.md"):
    RETIRED_LINKS["_workspace/diagnostics/" + _readme] = (
        f"{WORKSPACE_POLICY_ROOT}04.quality/0002-data-handling.md"
    )
APPROVAL_AUTHORITY = RELOCATED[".agents/governance/approval-boundaries.md"]


def current_path(path: str, root: Path | None = None) -> str:
    """Return the current path of any moved policy or document, keeping `#anchor`.

    With `root`, a renumbered owner's former path first maps through the
    Registry's numbering generations (`git_lineage`).
    """
    base, sep, anchor = path.partition("#")
    if root is not None:
        try:
            from . import git_lineage
        except ImportError:
            import git_lineage
        renumbered = git_lineage.current_path(root, base)
        if renumbered != base:
            return _TASKS.sub(r"\g<1>01.tasks/", renumbered) + sep + anchor
    if base in RENAMED:
        return RENAMED[base] + sep + anchor
    if base in RELOCATED:
        return RELOCATED[base] + sep + anchor
    if base in MOVED_FILES:
        return MOVED_FILES[base] + sep + anchor
    base = _TASKS.sub(r"\g<1>01.tasks/", base)
    for old, new in RENUMBERED_FOLDERS:
        if base.startswith(old):
            base = new + base[len(old) :]
            break
    return base + sep + anchor


def former_paths(path: str) -> list[str]:
    """Every path a current document held before the folders were numbered, newest first.

    The inverse of `current_path` without numbering generations: a reader of
    a revision before that change finds a moved document at one of these.
    """

    formers = [
        old
        for old, new in (*RELOCATED.items(), *MOVED_FILES.items(), *RENAMED.items())
        if new == path
    ]
    tasks = re.sub(
        r"^(docs/03\.specs/\d{4}-[a-z0-9-]+/)01\.tasks/", r"\g<1>tasks/", path
    )
    if tasks != path:
        formers.append(tasks)
    for old, new in RENUMBERED_FOLDERS if not formers else ():
        if path.startswith(new):
            formers.append(old + path[len(new) :])
            break
    # A policy moved twice is found at both of its former folders.
    for former in list(formers):
        formers.extend(old for old, new in RELOCATED.items() if new == former)
    return formers


def current_policy_path(path: str) -> str:
    """Return the current path of a policy, keeping any `#anchor`."""
    base, sep, anchor = path.partition("#")
    return RELOCATED.get(base, base) + sep + anchor


def names_approval_authority(text: str) -> bool:
    """Whether text cites Approval Boundaries at its current or a former path."""
    return any(
        path in text
        for path in (
            APPROVAL_AUTHORITY,
            ".agents/governance/approval-boundaries.md",
            "docs/00.workspace/02.process/approval-boundaries.md",
            "docs/00.workspace/04.quality/approval-boundaries.md",
        )
    )


def relocated_link_target(root: Path, source: str, target: str) -> str:
    """Resolve a dated record's link to a moved policy or folder at its current path.

    A Stage 03 record and a Stage 90 reference record keep the path they were
    written with; any other source, or a target that still exists or never
    moved, is returned as is.
    """
    path = Path(target)
    if path.exists() or not source.startswith(
        ("docs/03.specs/", "docs/90.references/")
    ):
        return target
    try:
        relative = path.relative_to(root).as_posix()
    except ValueError:
        return target
    moved = RETIRED_LINKS.get(relative) or current_path(relative, root)
    return str(root / moved) if moved != relative else target
