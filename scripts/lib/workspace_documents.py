"""The governed document folders and profile selection by path and type.

One table gives each folder its identifier prefix and kind. The Registry check
reads the prefixes; the development-only `workspace_document_checks` reads the
whole table.
"""

import re

try:
    from .document_path_binding import _posix_glob_match
except ImportError:
    from document_path_binding import _posix_glob_match

# folder, identifier prefix, kind
FOLDERS = (
    ("docs/00.workspace/01.project", "WS-PRJ", "ws-project-doc"),
    (
        "docs/00.workspace/02.architecture/01.descriptions",
        "WS-AD",
        "ws-architecture-description",
    ),
    (
        "docs/00.workspace/02.architecture/02.decisions",
        "WS-ADR",
        "ws-architecture-decision",
    ),
    ("docs/00.workspace/03.process", "WS-PRC", "ws-process-policy"),
    ("docs/00.workspace/04.quality", "WS-QUA", "ws-quality-standard"),
    ("docs/00.workspace/05.environment", "WS-ENV", "ws-environment-spec"),
    ("docs/00.workspace/06.maintenance", "WS-MNT", "ws-maintenance-guide"),
    (
        "docs/02.architecture/01.descriptions",
        "PROD-AD",
        "product-architecture-description",
    ),
    ("docs/02.architecture/02.decisions", "PROD-ADR", "product-architecture-decision"),
)


def owner_prefixes(profiles) -> set[str]:
    """Every identifier prefix whose issued number the Registry records.

    A policy profile names its documents by path, so its folder owns the prefix.
    """
    return {prefix for _folder, prefix, _kind in FOLDERS} | {
        profile.stable_identity.prefixes["artifact_id"]
        for profile in profiles
        if "artifact_id" in profile.stable_identity.prefixes
        and "artifact_id" not in profile.stable_identity.identity_forms
    }


def matching_profiles(path: str, profiles, text: str = "") -> list:
    """The profiles whose targets match a path; the authored `type` breaks a tie."""
    matches = [
        p for p in profiles if any(_posix_glob_match(t, path) for t in p.targets)
    ]
    authored = re.search(r'^type: "([^"]+)"', text, re.MULTILINE)
    if len(matches) > 1 and authored:
        typed = [
            p
            for p in matches
            if (p.authored_type or f"{p.document_type}/{p.profile}")
            == authored.group(1)
        ]
        matches = typed or matches
    return matches
