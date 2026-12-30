#!/usr/bin/env python3
"""Strict query and atomic transition support for workspace identity."""

from contextlib import contextmanager
from dataclasses import dataclass
import json
import os
import sys
from pathlib import Path
import stat
import tempfile
from typing import Any, Literal
from collections.abc import Generator
import unicodedata

try:
    from . import workspace_platform as platform
except ImportError:  # loaded by path: the adapter sits beside this file
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import workspace_platform as platform


MANIFEST_NAME = ".project-template.json"
SCHEMA_VERSION = 1
VALID_MODES = frozenset({"template", "derived"})
EXACT_KEYS = frozenset({"schema_version", "workspace_mode", "project_name"})
# A derived project may record its repository visibility at intake; it routes
# CI runners (public: GitHub-hosted; private: the project's own self-hosted).
VISIBILITY_KEY = "repository_visibility"
VALID_VISIBILITIES = frozenset({"public", "private"})
# Keep bootstrap's project-wide literal personalization from rewriting the
# identity contract before the manifest transition has completed.
CANONICAL_TEMPLATE_NAME = "-".join(("Project", "Template"))


@dataclass(frozen=True)
class WorkspaceIdentity:
    schema_version: int
    workspace_mode: Literal["template", "derived"]
    project_name: str
    repository_visibility: Literal["public", "private"] | None = None


@dataclass(frozen=True)
class _ManifestSnapshot:
    content: bytes
    mode: int
    device: int
    inode: int


def _reject_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate identity field: {key}")
        result[key] = value
    return result


def _reject_json_constant(value: str) -> object:
    raise ValueError(f"invalid JSON constant: {value}")


def _validate_mode(value: object, *, field: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{field} must be a string")
    if value not in VALID_MODES:
        allowed = ", ".join(sorted(VALID_MODES))
        raise ValueError(f"{field} must be one of: {allowed}")
    return value


def validate_project_name(value: object) -> str:
    if not isinstance(value, str):
        raise TypeError("project_name must be a string")
    if not value or value != value.strip():
        raise ValueError("project_name must be non-empty without edge whitespace")
    if any(unicodedata.category(character) == "Cc" for character in value):
        raise ValueError("project_name must not contain control characters")
    return value


def _validate_visibility(value: object, *, mode: str) -> str:
    if mode != "derived":
        raise ValueError(f"{VISIBILITY_KEY} is recorded only by a derived project")
    if not isinstance(value, str) or value not in VALID_VISIBILITIES:
        allowed = ", ".join(sorted(VALID_VISIBILITIES))
        raise ValueError(f"{VISIBILITY_KEY} must be one of: {allowed}")
    return value


def _validate_identity_pair(*, mode: str, project_name: str) -> None:
    if mode == "template" and project_name != CANONICAL_TEMPLATE_NAME:
        raise ValueError(
            "template workspace identity requires project_name "
            f"{CANONICAL_TEMPLATE_NAME!r}"
        )


def _absolute_root_without_symlinks(root: Path) -> Path:
    raw_directory = Path(root)
    if os.pardir in raw_directory.parts:
        raise ValueError("workspace root must not contain parent traversal components")
    directory = Path(os.path.abspath(os.fspath(raw_directory)))
    current = Path(directory.anchor)
    for component in directory.parts[1:]:
        current /= component
        metadata = current.lstat()
        if stat.S_ISLNK(metadata.st_mode):
            raise ValueError(
                f"workspace root must not contain symlink components: {current}"
            )
    if not stat.S_ISDIR(directory.lstat().st_mode):
        raise ValueError(f"workspace root must be a directory: {directory}")
    return directory


def _same_inode(left: os.stat_result, right: os.stat_result) -> bool:
    return left.st_dev == right.st_dev and left.st_ino == right.st_ino


def _revalidate_root_directory(directory: Path, descriptor) -> None:
    path_metadata = directory.lstat()
    if isinstance(descriptor, platform.Directory):
        same = (path_metadata.st_dev, path_metadata.st_ino) == descriptor.identity
    else:
        same = _same_inode(path_metadata, os.fstat(descriptor))
    if not stat.S_ISDIR(path_metadata.st_mode) or not same:
        raise ValueError("workspace root changed while accessing identity")


@contextmanager
def _open_root_directory(root: Path, *, lock: bool) -> Generator[tuple[Path, int]]:
    directory = _absolute_root_without_symlinks(root)
    if not platform.DESCRIPTOR_RELATIVE:
        # Without directory descriptors the root cannot be locked, so only
        # reading is offered; changing the identity is refused.
        if lock:
            raise platform.Unsupported("a directory lock", "changing the identity")
        handle = platform.open_dir(str(directory))
        _revalidate_root_directory(directory, handle)
        yield directory, handle
        return
    flags = os.O_RDONLY
    flags |= getattr(os, "O_CLOEXEC", 0)
    flags |= getattr(os, "O_DIRECTORY", 0)
    flags |= getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(directory, flags)
    try:
        if lock:
            platform.lock(descriptor)
        _revalidate_root_directory(directory, descriptor)
        yield directory, descriptor
    finally:
        os.close(descriptor)


def _read_manifest_snapshot(root_descriptor, *, path: Path) -> _ManifestSnapshot:
    flags = os.O_RDONLY | platform.CLOEXEC | platform.NONBLOCK
    descriptor = platform.open_at(root_descriptor, MANIFEST_NAME, flags)
    try:
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode):
            raise ValueError(
                f"identity manifest must be a regular non-symlink file: {path}"
            )
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            content = stream.read()
        current_metadata = platform.stat_at(root_descriptor, MANIFEST_NAME)
        if not _same_inode(metadata, current_metadata):
            raise ValueError("identity manifest changed while it was being read")
        return _ManifestSnapshot(
            content=content,
            mode=stat.S_IMODE(metadata.st_mode),
            device=metadata.st_dev,
            inode=metadata.st_ino,
        )
    finally:
        os.close(descriptor)


def _same_manifest(left: _ManifestSnapshot, right: _ManifestSnapshot) -> bool:
    return (
        left.device == right.device
        and left.inode == right.inode
        and left.content == right.content
    )


def _parse_identity(content: bytes, *, path: Path) -> WorkspaceIdentity:
    try:
        text = content.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ValueError(f"identity manifest is not UTF-8: {path}") from exc
    try:
        payload = json.loads(
            text,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_json_constant,
        )
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise ValueError(f"identity manifest is malformed: {path}: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError("identity manifest root must be a JSON object")
    actual_keys = frozenset(payload) - {VISIBILITY_KEY}
    if actual_keys != EXACT_KEYS:
        missing = sorted(EXACT_KEYS - actual_keys)
        extra = sorted(actual_keys - EXACT_KEYS)
        raise ValueError(
            f"identity manifest fields must be exact; missing={missing}, extra={extra}"
        )

    schema_version = payload["schema_version"]
    if type(schema_version) is not int or schema_version != SCHEMA_VERSION:
        raise ValueError(f"schema_version must be integer {SCHEMA_VERSION}")
    try:
        workspace_mode = _validate_mode(
            payload["workspace_mode"], field="workspace_mode"
        )
        project_name = validate_project_name(payload["project_name"])
    except TypeError as exc:
        raise ValueError(f"identity manifest has an invalid field type: {exc}") from exc
    _validate_identity_pair(mode=workspace_mode, project_name=project_name)
    visibility = None
    if VISIBILITY_KEY in payload:
        visibility = _validate_visibility(payload[VISIBILITY_KEY], mode=workspace_mode)
    return WorkspaceIdentity(
        schema_version=schema_version,
        workspace_mode=workspace_mode,  # ty: ignore[invalid-argument-type]
        project_name=project_name,
        repository_visibility=visibility,  # ty: ignore[invalid-argument-type]
    )


def load_identity(root: Path) -> WorkspaceIdentity:
    """Load and strictly validate the workspace identity at *root*."""

    with _open_root_directory(root, lock=False) as (directory, descriptor):
        manifest = directory / MANIFEST_NAME
        snapshot = _read_manifest_snapshot(descriptor, path=manifest)
    return _parse_identity(snapshot.content, path=manifest)


def _canonical_bytes(
    *, mode: str, project_name: str, repository_visibility: str | None = None
) -> bytes:
    payload = {
        "schema_version": SCHEMA_VERSION,
        "workspace_mode": mode,
        "project_name": project_name,
    }
    if repository_visibility is not None:
        payload[VISIBILITY_KEY] = repository_visibility
    return (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def _fsync_directory(directory: Path) -> None:
    if not platform.DESCRIPTOR_RELATIVE:
        return  # no directory descriptor to flush; the file itself was synced
    descriptor = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _write_temporary(
    directory: Path,
    *,
    prefix: str,
    content: bytes,
    mode: int,
) -> Path:
    descriptor, raw_path = tempfile.mkstemp(prefix=prefix, suffix=".tmp", dir=directory)
    path = Path(raw_path)
    try:
        platform.restrict(descriptor, mode)
        with os.fdopen(descriptor, "wb") as stream:
            descriptor = -1
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
    except BaseException:
        if descriptor >= 0:
            os.close(descriptor)
        path.unlink(missing_ok=True)
        raise
    return path


def transition_identity(
    root: Path,
    *,
    expected_mode: str,
    new_mode: str,
    project_name: str,
    repository_visibility: str | None = None,
) -> None:
    """Perform a serialized atomic compare-and-swap of the identity manifest."""

    expected = _validate_mode(expected_mode, field="expected_mode")
    replacement = _validate_mode(new_mode, field="new_mode")
    name = validate_project_name(project_name)
    if expected == replacement:
        raise ValueError("identity transition must change workspace_mode")
    _validate_identity_pair(mode=replacement, project_name=name)
    if repository_visibility is not None:
        _validate_visibility(repository_visibility, mode=replacement)

    with _open_root_directory(root, lock=True) as (directory, root_descriptor):
        manifest = directory / MANIFEST_NAME
        original = _read_manifest_snapshot(root_descriptor, path=manifest)
        current = _parse_identity(original.content, path=manifest)
        if current.workspace_mode != expected:
            raise ValueError(
                "workspace identity compare-and-swap failed: "
                f"expected {expected!r}, found {current.workspace_mode!r}"
            )

        replacement_bytes = _canonical_bytes(
            mode=replacement,
            project_name=name,
            repository_visibility=repository_visibility,
        )
        temporary: Path | None = None
        rollback: Path | None = None
        prepared: _ManifestSnapshot | None = None
        installed: _ManifestSnapshot | None = None
        replaced = False
        try:
            _revalidate_root_directory(directory, root_descriptor)
            temporary = _write_temporary(
                directory,
                prefix=f"{MANIFEST_NAME}.",
                content=replacement_bytes,
                mode=original.mode,
            )
            _revalidate_root_directory(directory, root_descriptor)
            temporary_metadata = temporary.lstat()
            if not stat.S_ISREG(temporary_metadata.st_mode):
                raise ValueError("identity replacement temporary is not a regular file")
            prepared = _ManifestSnapshot(
                content=replacement_bytes,
                mode=stat.S_IMODE(temporary_metadata.st_mode),
                device=temporary_metadata.st_dev,
                inode=temporary_metadata.st_ino,
            )
            revalidated = _read_manifest_snapshot(root_descriptor, path=manifest)
            if not _same_manifest(original, revalidated):
                raise ValueError("workspace identity changed during transition")
            _revalidate_root_directory(directory, root_descriptor)
            os.replace(temporary, manifest)
            replaced = True
            temporary = None
            candidate = _read_manifest_snapshot(root_descriptor, path=manifest)
            if not _same_manifest(prepared, candidate):
                raise ValueError("workspace identity replacement could not be verified")
            installed = candidate
            _revalidate_root_directory(directory, root_descriptor)
            _fsync_directory(directory)
        except BaseException as transition_error:
            if not replaced and prepared is not None:
                try:
                    observed = _read_manifest_snapshot(root_descriptor, path=manifest)
                except BaseException:  # noqa: BLE001
                    observed = None
                if observed is not None and _same_manifest(prepared, observed):
                    replaced = True
                    installed = observed
                    temporary = None
                elif observed is not None and not _same_manifest(original, observed):
                    raise RuntimeError(
                        "identity transition failed and manifest ownership was lost"
                    ) from transition_error
            if replaced:
                if installed is None:
                    raise RuntimeError(
                        "identity transition failed after replacement; rollback ownership "
                        "could not be established"
                    ) from transition_error
                try:
                    owned = _read_manifest_snapshot(root_descriptor, path=manifest)
                    if not _same_manifest(installed, owned):
                        raise RuntimeError(
                            "identity transition failed after replacement; rollback skipped "
                            "because the manifest is no longer owned by this transition"
                        ) from transition_error
                    _revalidate_root_directory(directory, root_descriptor)
                    rollback = _write_temporary(
                        directory,
                        prefix=f"{MANIFEST_NAME}.rollback.",
                        content=original.content,
                        mode=original.mode,
                    )
                    _revalidate_root_directory(directory, root_descriptor)
                    still_owned = _read_manifest_snapshot(
                        root_descriptor, path=manifest
                    )
                    if not _same_manifest(installed, still_owned):
                        raise RuntimeError(
                            "identity transition failed after replacement; rollback skipped "
                            "because the manifest is no longer owned by this transition"
                        ) from transition_error
                    _revalidate_root_directory(directory, root_descriptor)
                    os.replace(rollback, manifest)
                    rollback = None
                    _revalidate_root_directory(directory, root_descriptor)
                    _fsync_directory(directory)
                except RuntimeError:
                    raise
                except BaseException as rollback_error:
                    raise RuntimeError(
                        "identity transition failed and original manifest could not be restored"
                    ) from rollback_error
            raise transition_error
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
            if rollback is not None:
                rollback.unlink(missing_ok=True)
