"""Validate issued artifact identity against the committed Baseline Namespace."""

import json
from pathlib import Path
import re
import subprocess

try:
    from . import git_lineage
    from .document_contract_types import *
    from .document_contract_types import _DuplicateJsonKey
    from .registry_parsing import _unique_object, baseline_namespace
    from .document_diagnostics import *
    from .workspace_documents import owner_prefixes
except ImportError:  # pragma: no cover - direct scripts/lib import mode
    import git_lineage
    from document_contract_types import *
    from document_contract_types import _DuplicateJsonKey
    from registry_parsing import _unique_object, baseline_namespace
    from document_diagnostics import *
    from workspace_documents import owner_prefixes


_ARTIFACT_LINE = re.compile(
    r'^artifact_id:\s*"?(?P<prefix>[A-Z]+(?:-[A-Z]+)*)-(?P<number>[0-9]{4})"?\s*$'
)

_REGISTRY_PATH = "docs/99.templates/registry.json"
_ARCHIVE_ROOT = "docs/98.archive"
# Owner frontmatter sits at the top of a document, as the high-water scan reads it.
_FRONTMATTER_LINES = 40
_MANIFEST_PATH = ".project-template.json"


def _git_read(root: Path, *arguments: str) -> subprocess.CompletedProcess[str] | None:
    """Run one bounded, read-only Git query and return None on any failure."""

    try:
        result = subprocess.run(
            ["git", *arguments],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
    except OSError, subprocess.TimeoutExpired, UnicodeError:
        return None
    return result if result.returncode == 0 else None


def _identity_history_diagnostic(
    registry: DocumentRegistry,
    code: str,
    *,
    path: str,
    actual: object | None,
    expected: object | None,
    message: str,
) -> Diagnostic:
    return Diagnostic(
        code=code,
        path=path,
        profile=None,
        actual=actual,
        expected=expected,
        contract=registry.human_contract,
        template=None,
        fixable=False,
        message=message,
    )


def _uncommitted_derivation(history_root: Path) -> bool:
    """Report a bootstrap not yet committed: a template HEAD, a derived tree."""

    committed = _git_read(history_root, "show", f"HEAD:{_MANIFEST_PATH}")
    if committed is None:
        return False
    try:
        head_mode = json.loads(committed.stdout).get("workspace_mode")
        working_mode = json.loads(
            (history_root / _MANIFEST_PATH).read_text(encoding="utf-8")
        ).get("workspace_mode")
    except OSError, ValueError, AttributeError:
        return False
    return head_mode == "template" and working_mode == "derived"


def _committed_identity(
    root: Path,
    owner_prefixes: set[str],
    excluded_roots: tuple[str, ...] = (),
) -> tuple[int, set[tuple[str, int]], dict[str, int]] | None:
    """Read the committed namespace, owner IDs and high-water at HEAD.

    The committed tree and Registry are the whole allocation input: an ID is
    issued when the committed high-water reaches it, so neither other refs nor
    earlier commits are read. An unborn branch or an uncommitted bootstrap has
    no committed identity yet.
    """

    inside = _git_read(root, "rev-parse", "--is-inside-work-tree")
    top_level = _git_read(root, "rev-parse", "--show-toplevel")
    if (
        inside is None
        or inside.stdout.strip() != "true"
        or top_level is None
        or not top_level.stdout.strip()
    ):
        return None
    history_root = Path(top_level.stdout.strip())
    if _git_read(history_root, "rev-parse", "--verify", "HEAD") is None:
        return (0, set(), {}) if git_lineage.unborn_head(history_root) else None
    if _uncommitted_derivation(history_root):
        # The template's issued numbers are not the new project's: its
        # numbering starts at the intake the bootstrap writes.
        return 0, set(), {}

    head_tree = _git_read(history_root, "ls-tree", "-z", "HEAD", "--", _REGISTRY_PATH)
    if head_tree is None:
        return None
    if not head_tree.stdout:
        return 0, set(), {}
    committed = _git_read(history_root, "show", f"HEAD:{_REGISTRY_PATH}")
    if committed is None:
        return None
    try:
        payload = json.loads(committed.stdout, object_pairs_hook=_unique_object)
    except _DuplicateJsonKey, json.JSONDecodeError, TypeError:
        return None
    controls = payload.get("identity_controls") if isinstance(payload, dict) else None
    namespace = baseline_namespace(controls)
    if namespace is None:
        return None
    raw_high_water = controls.get("issued_high_water", {})  # ty: ignore[missing-union-attribute]
    if not isinstance(raw_high_water, dict) or not all(
        isinstance(prefix, str)
        and isinstance(number, int)
        and not isinstance(number, bool)
        and number > 0
        for prefix, number in raw_high_water.items()
    ):
        return None

    # `git grep` exits 1 when nothing matches, which is an empty tree here.
    try:
        listed = subprocess.run(
            [
                "git",
                "grep",
                "-n",
                "-I",
                "-E",
                r"^artifact_id:",
                "HEAD",
                "--",
                "docs",
                *(
                    f":(exclude){excluded}"
                    for excluded in (*excluded_roots, _ARCHIVE_ROOT)
                ),
            ],
            cwd=history_root,
            check=False,
            capture_output=True,
            text=True,
            timeout=30,
        )
    except OSError, subprocess.TimeoutExpired, UnicodeError:
        return None
    if listed.returncode not in {0, 1}:
        return None
    issued: set[tuple[str, int]] = set()
    for record in listed.stdout.splitlines():
        # `HEAD:<path>:<line>:<text>`; a path holds no newline.
        _revision, _path, number, line = (record.split(":", 3) + ["", "", ""])[:4]
        if not number.isdigit() or int(number) > _FRONTMATTER_LINES:
            continue
        match = _ARTIFACT_LINE.fullmatch(line.strip())
        if match is not None and match.group("prefix") in owner_prefixes:
            issued.add((match.group("prefix"), int(match.group("number"))))
    return namespace, issued, dict(raw_high_water)


def validate_issued_identity_history(
    registry: DocumentRegistry,
    documents: tuple[ParsedDocument, ...],
    *,
    root: Path,
) -> tuple[Diagnostic, ...]:
    """Reject owner-ID gap reuse and non-atomic high-water allocation.

    The floor is the committed high-water of the current Baseline Namespace.
    A raised namespace starts every owner prefix again from 0001, so its owners
    must then run 0001..N without gaps and the high-water must equal N.
    """

    identity = registry.identity_controls
    if identity is None:
        return ()
    registry_path = _REGISTRY_PATH
    owned = owner_prefixes(registry.profiles)
    snapshot = _committed_identity(root, owned, identity.excluded_roots)
    if snapshot is None:
        return (
            _identity_history_diagnostic(
                registry,
                "DOC_IDENTITY_HISTORY_UNAVAILABLE",
                path=".git",
                actual="unavailable",
                expected="a readable committed Registry at HEAD",
                message=(
                    "The committed identity baseline is unavailable; no unused gap "
                    "can be inferred."
                ),
            ),
        )

    committed_namespace, issued, previous = snapshot
    if identity.baseline_namespace < committed_namespace:
        return (
            _identity_history_diagnostic(
                registry,
                "REG_INVALID_IDENTITY_HIGH_WATER",
                path=registry_path,
                actual={"baseline_namespace": identity.baseline_namespace},
                expected={"baseline_namespace": committed_namespace},
                message="The Baseline Namespace cannot decrease.",
            ),
        )
    if committed_namespace and identity.baseline_namespace > committed_namespace:
        # A new namespace: nothing committed counts as issued in it.
        issued, previous = set(), {}

    owner_parser = _document_identity_module().owner_artifact_identity
    candidates: dict[str, dict[int, list[ParsedDocument]]] = {}
    for document in documents:
        if document.path.startswith(f"{_ARCHIVE_ROOT}/"):
            # An archive body keeps the ID it was written with; it is no owner.
            continue
        value = document.fields.get(identity.declaration_key)
        owner = owner_parser(value)
        if owner is None:
            continue
        prefix, number = owner
        if prefix not in owned:
            continue
        candidates.setdefault(prefix, {}).setdefault(number, []).append(document)

    diagnostics: list[Diagnostic] = []
    prefixes = set(previous) | set(identity.issued_high_water) | set(candidates)
    for prefix in sorted(prefixes):
        floor = previous.get(prefix, 0)
        current = identity.issued_high_water.get(prefix, 0)
        if current < floor:
            diagnostics.append(
                _identity_history_diagnostic(
                    registry,
                    "REG_INVALID_IDENTITY_HIGH_WATER",
                    path=registry_path,
                    actual={prefix: current},
                    expected={prefix: floor},
                    message=(
                        "Issued identity high-water cannot decrease within its "
                        "Baseline Namespace."
                    ),
                )
            )
            continue

        new_numbers = sorted(
            number
            for number in candidates.get(prefix, {})
            if (prefix, number) not in issued
        )
        for number in (number for number in new_numbers if number <= floor):
            for document in candidates[prefix][number]:
                diagnostics.append(
                    _repository_diagnostic(
                        registry,
                        document,
                        "DOC_IDENTITY_REUSED",
                        actual=f"{prefix}-{number:04d}",
                        expected=f"{prefix}-{floor + 1:04d} or later sequential issue",
                        message=(
                            "A new owner identity cannot reuse an unissued gap at or "
                            "below the committed high-water."
                        ),
                    )
                )

        forward = [number for number in new_numbers if number > floor]
        expected_forward = list(range(floor + 1, floor + 1 + len(forward)))
        expected_high_water = forward[-1] if forward else floor
        if forward != expected_forward or current != expected_high_water:
            diagnostics.append(
                _identity_history_diagnostic(
                    registry,
                    "REG_INVALID_IDENTITY_HIGH_WATER",
                    path=registry_path,
                    actual={prefix: current, "new": forward},
                    expected={prefix: expected_high_water, "new": expected_forward},
                    message=(
                        "New owner identities and high-water must advance atomically "
                        "without gaps."
                    ),
                )
            )

    return tuple(sorted(diagnostics, key=diagnostic_sort_key))


__all__ = tuple(
    name
    for name, value in globals().items()
    if callable(value) and getattr(value, "__module__", None) == __name__
)
