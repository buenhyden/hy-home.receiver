#!/usr/bin/env bash
# SOURCE_TREES: scripts/lib
# Source-only bootstrap-common responsibilities for bootstrap-project.sh.

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  echo "Error: bootstrap-common is source-only; run scripts/setup/bootstrap-project.sh." >&2
  exit 2
fi

bootstrap_assert_no_symlink_components() {
  local target="$1"
  local relative
  local current="$REPO_ROOT"
  local component
  local components=()

  case "$target" in
    "$REPO_ROOT")
      relative=""
      ;;
    "$REPO_ROOT"/*)
      relative="${target#"$REPO_ROOT"/}"
      ;;
    *)
      echo "Error: bootstrap mutation target escapes the repository: $target" >&2
      return 1
      ;;
  esac

  if [[ -L "$current" ]]; then
    echo "Error: bootstrap mutation target has a symlink component: $current" >&2
    return 1
  fi
  IFS='/' read -r -a components <<< "$relative"
  for component in "${components[@]}"; do
    [[ -n "$component" ]] || continue
    current="$current/$component"
    if [[ -L "$current" ]]; then
      echo "Error: bootstrap mutation target has a symlink component: $current" >&2
      return 1
    fi
    if [[ ! -e "$current" ]]; then
      break
    fi
  done
}

BOOTSTRAP_CONTENT_DIRS="" # set once below, never taken from the environment

preflight_bootstrap_mutation_paths() {
  local target
  local stage
  local stage_dir
  local targets=(
    "$REPO_ROOT/.project-template.json"
    "$REPO_ROOT/DESIGN.md"
    "$REPO_ROOT/.agents/config/design-system-consumer.json"
    "$REPO_ROOT/docs/01.requirements/0001-project-intake.md"
    "$REPO_ROOT/docs/99.templates/registry.json"
  )

  # The list is a constant of the release inventory, and this runs before every write.
  if [[ -z "${BOOTSTRAP_CONTENT_DIRS:-}" ]]; then
    BOOTSTRAP_CONTENT_DIRS=$(bootstrap_distribution_inventory content-dirs) || return
  fi
  while IFS= read -r stage; do
    stage_dir="$REPO_ROOT/$stage"
    targets+=("$stage_dir" "$stage_dir/README.md")
  done <<< "$BOOTSTRAP_CONTENT_DIRS"
  for target in "${targets[@]}"; do
    bootstrap_assert_no_symlink_components "$target" || return
  done
}

# Print the release skeleton READMEs or the stage directories a reset clears.
bootstrap_distribution_inventory() {
  python3 -B "$REPO_ROOT/scripts/lib/release_inventory.py" "$1"
}

run_readme_updater() {
  local updater="$REPO_ROOT/scripts/docs/update-doc-readme-index.sh"
  preflight_bootstrap_mutation_paths
  bootstrap_assert_no_symlink_components "$updater"
  bash "$updater" "$@"
  preflight_bootstrap_mutation_paths
}

# Publish one file: the operation, the file, then what the operation takes.
bootstrap_publish() {
  local operation="$1"
  local target_file="$2"
  shift 2
  bootstrap_assert_no_symlink_components "$target_file"
  bootstrap_publisher "$target_file" "$operation" "$@"
}

# Publish many files in one process, in order and up to the first failure. The arguments
# are records of a file, its operation, the number of arguments and the arguments; the
# caller has checked each file for links. Starting Python once per file took most of a
# bootstrap.
bootstrap_publish_many() {
  [[ $# -gt 0 ]] || return 0
  printf '%s\0' "$@" | bootstrap_publisher --many
}

bootstrap_publisher() {
  python3 -c '
import json
import os
from pathlib import Path
import secrets
import stat
import sys

root = Path(os.path.abspath(sys.argv[1]))


def fail(message: str) -> "None":
    raise RuntimeError(f"bootstrap safe filesystem error: {message}")


required_flags = (
    "O_CLOEXEC",
    "O_CREAT",
    "O_DIRECTORY",
    "O_EXCL",
    "O_NOFOLLOW",
    "O_NONBLOCK",
    "O_RDONLY",
    "O_WRONLY",
)
missing_flags = [name for name in required_flags if not hasattr(os, name)]
if missing_flags:
    fail(
        "required safe filesystem flags are unavailable: "
        + ", ".join(missing_flags)
    )

dir_fd_support = getattr(os, "supports_dir_fd", None)
follow_symlink_support = getattr(os, "supports_follow_symlinks", None)
dir_fd_operations = (os.open, os.rename, os.stat, os.unlink)
if dir_fd_support is None or any(
    operation not in dir_fd_support for operation in dir_fd_operations
):
    fail("required descriptor-relative filesystem operations are unavailable")
if follow_symlink_support is None or os.stat not in follow_symlink_support:
    fail("required no-follow descriptor-relative stat is unavailable")

directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
read_flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
temporary_flags = (
    os.O_WRONLY
    | os.O_CREAT
    | os.O_EXCL
    | os.O_NOFOLLOW
    | os.O_CLOEXEC
)


def read_all(descriptor: int) -> bytes:
    chunks: list[bytes] = []
    while True:
        chunk = os.read(descriptor, 1024 * 1024)
        if not chunk:
            return b"".join(chunks)
        chunks.append(chunk)


def replace_literal(content: bytes, pattern: str, replacement: str) -> bytes:
    text = content.decode("utf-8")
    return text.replace(pattern, replacement).encode("utf-8")


def replace_line(content: bytes, pattern: str, replacement: str) -> bytes:
    lines = content.decode("utf-8").splitlines(keepends=True)
    for index, line in enumerate(lines):
        newline = ""
        body = line
        if line.endswith("\r\n"):
            body = line[:-2]
            newline = "\r\n"
        elif line.endswith("\n"):
            body = line[:-1]
            newline = "\n"
        if body == pattern:
            lines[index] = f"{replacement}{newline}"
    return "".join(lines).encode("utf-8")


def refresh_workspace_responsibility(text, lines, scope, replacement) -> str:
    from common_document import _HEADING, outer_descriptions
    from commonmark_blocks import _project_commonmark_blocks

    visible = _project_commonmark_blocks(text, for_sections=True).splitlines()
    headings = [
        (index, match) for index, line in enumerate(visible)
        if (match := _HEADING.fullmatch(line))
    ]
    section = next(
        index + 1 for index, match in headings
        if len(match[1]) == 3 and match[2] == "책임과 적용 범위"
    )
    boundary = next(
        (index for index, match in headings
         if index >= section and len(match[1]) <= 3),
        len(lines),
    )
    responsibility = "".join(lines[section:boundary])
    for language in ("en-first", "ko-first"):
        previous = outer_descriptions(
            text, scope=scope, prose_language=language,
        )["책임과 적용 범위"]
        if responsibility.strip() == previous:
            current = outer_descriptions(
                text, scope=replacement, prose_language=language,
            )["책임과 적용 범위"]
            return "".join([
                *lines[:section], responsibility.replace(previous, current, 1),
                *lines[boundary:],
            ])
    return "".join(lines)


def rebind_workspace_scope(content: bytes, subject: str, relative: Path) -> bytes:
    library = str(root / "scripts/lib")
    if library not in sys.path:
        sys.path.insert(0, library)
    from common_document import envelope_findings, is_enveloped, is_flat, parse_scope
    from frontmatter_parsing import parse_frontmatter

    text = content.decode("utf-8")
    flat = is_flat(text)
    if not is_enveloped(text) and not flat:
        return content
    if not flat and envelope_findings(text, root=root):
        fail(f"workspace scope target has an invalid common outer: {relative}")
    parsed, errors = parse_frontmatter(text, path=str(relative))
    if parsed is None or errors or "scope" not in parsed.fields:
        fail(f"workspace scope metadata cannot be parsed: {relative}")
    edition = "2.0.0" if flat else "1.1.1"
    scope = parse_scope(parsed.fields["scope"].value, root=root, edition=edition)
    if scope["layer"] != "workspace":
        return content
    replacement = {**scope, "subject": subject}
    parse_scope(json.dumps(replacement), root=root, edition=edition)
    lines = text.splitlines(keepends=True)
    closing = next(
        index for index, line in enumerate(lines[1:], 1)
        if line.rstrip("\r\n") == "---"
    )
    for index in range(1, closing):
        if lines[index].startswith("scope:"):
            newline = "\r\n" if lines[index].endswith("\r\n") else "\n"
            lines[index] = (
                "scope: " + json.dumps(replacement, ensure_ascii=False) + newline
            )
            break
    else:
        fail(f"workspace scope header is unavailable: {relative}")
    if flat:
        # No outer carries the subject; only the header does.
        return "".join(lines).encode("utf-8")
    return refresh_workspace_responsibility(
        text, lines, scope, replacement,
    ).encode("utf-8")


def publish(target: Path, operation: str, transform_arguments: list[str]) -> None:
    if operation == "stream":
        if transform_arguments:
            fail("stream publication does not accept transform arguments")
    elif operation == "workspace-scope":
        if len(transform_arguments) != 1:
            fail("workspace-scope publication requires the reviewed subject")
    elif operation in {"literal", "exact-line"}:
        if not transform_arguments or len(transform_arguments) % 2:
            fail(f"{operation} publication requires pattern and replacement")
    else:
        fail(f"unsupported publication operation: {operation}")

    try:
        relative = target.relative_to(root)
    except ValueError:
        fail(f"write target escapes the repository: {target}")
    parts = relative.parts
    if not parts or any(component in {"", ".", ".."} for component in parts):
        fail(f"write target is not a canonical repository-relative file: {target}")

    directory_descriptors: list[int] = []
    temporary_descriptor: int | None = None
    temporary_name: str | None = None
    try:
        root_descriptor = os.open(root, directory_flags)
        directory_descriptors.append(root_descriptor)
        parent_descriptor = root_descriptor
        for component in parts[:-1]:
            parent_descriptor = os.open(
                component,
                directory_flags,
                dir_fd=parent_descriptor,
            )
            directory_descriptors.append(parent_descriptor)

        final_name = parts[-1]
        source_identity: tuple[int, int] | None = None
        publication_mode: int | None = None
        if operation == "stream":
            content = sys.stdin.buffer.read()
            try:
                final_status = os.stat(
                    final_name,
                    dir_fd=parent_descriptor,
                    follow_symlinks=False,
                )
            except FileNotFoundError:
                final_status = None
            if final_status is not None and (
                not stat.S_ISREG(final_status.st_mode) or final_status.st_nlink != 1
            ):
                fail(
                    "write target must be absent or a single-link regular file: "
                    f"{relative}"
                )
            if final_status is not None:
                publication_mode = stat.S_IMODE(final_status.st_mode)
        else:
            source_descriptor = os.open(
                final_name,
                read_flags,
                dir_fd=parent_descriptor,
            )
            try:
                source_status = os.fstat(source_descriptor)
                if (
                    not stat.S_ISREG(source_status.st_mode)
                    or source_status.st_nlink != 1
                ):
                    fail(
                        "transform target must be a single-link regular file: "
                        f"{relative}"
                    )
                original = read_all(source_descriptor)
                source_identity = (source_status.st_dev, source_status.st_ino)
                publication_mode = stat.S_IMODE(source_status.st_mode)
            finally:
                os.close(source_descriptor)
            if operation == "workspace-scope":
                content = rebind_workspace_scope(
                    original, transform_arguments[0], relative
                )
            else:
                replace = replace_literal if operation == "literal" else replace_line
                content = original
                pairs = iter(transform_arguments)
                for pattern, replacement in zip(pairs, pairs):
                    content = replace(content, pattern, replacement)
            if content == original:
                content = None

        if content is not None:
            for _ in range(128):
                candidate = f".{final_name}.bootstrap-{secrets.token_hex(16)}.tmp"
                try:
                    temporary_descriptor = os.open(
                        candidate,
                        temporary_flags,
                        publication_mode if publication_mode is not None else 0o644,
                        dir_fd=parent_descriptor,
                    )
                except FileExistsError:
                    continue
                temporary_name = candidate
                break
            if temporary_descriptor is None or temporary_name is None:
                fail(f"cannot allocate an exclusive temporary file for: {relative}")
            temporary_status = os.fstat(temporary_descriptor)
            if (
                not stat.S_ISREG(temporary_status.st_mode)
                or temporary_status.st_nlink != 1
            ):
                fail(f"exclusive temporary target is not a regular file: {relative}")
            if publication_mode is not None:
                os.fchmod(temporary_descriptor, publication_mode)

            offset = 0
            while offset < len(content):
                written = os.write(temporary_descriptor, content[offset:])
                if written <= 0:
                    fail(f"cannot write publication bytes for: {relative}")
                offset += written
            os.fsync(temporary_descriptor)
            os.close(temporary_descriptor)
            temporary_descriptor = None

            try:
                final_status = os.stat(
                    final_name,
                    dir_fd=parent_descriptor,
                    follow_symlinks=False,
                )
            except FileNotFoundError:
                final_status = None
            if final_status is not None and (
                not stat.S_ISREG(final_status.st_mode) or final_status.st_nlink != 1
            ):
                fail(f"write target changed to an unsafe file: {relative}")
            if source_identity is not None:
                if final_status is None or (
                    final_status.st_dev,
                    final_status.st_ino,
                ) != source_identity:
                    fail(f"transform target changed before publication: {relative}")

            os.rename(
                temporary_name,
                final_name,
                src_dir_fd=parent_descriptor,
                dst_dir_fd=parent_descriptor,
            )
            temporary_name = None
            os.fsync(parent_descriptor)
    finally:
        active_error = sys.exc_info()[1]
        cleanup_errors: list[OSError] = []
        if temporary_descriptor is not None:
            try:
                os.close(temporary_descriptor)
            except OSError as cleanup_error:
                cleanup_errors.append(cleanup_error)
        if temporary_name is not None and directory_descriptors:
            try:
                os.unlink(temporary_name, dir_fd=directory_descriptors[-1])
            except FileNotFoundError:
                pass
            except OSError as cleanup_error:
                cleanup_errors.append(cleanup_error)
        for descriptor in reversed(directory_descriptors):
            try:
                os.close(descriptor)
            except OSError as cleanup_error:
                cleanup_errors.append(cleanup_error)
        if cleanup_errors:
            details = "; ".join(str(error) for error in cleanup_errors)
            if active_error is None:
                fail(f"filesystem cleanup failed: {details}")
            active_error.add_note(f"filesystem cleanup failed: {details}")


if sys.argv[2:] == ["--many"]:
    fields = iter(os.fsdecode(sys.stdin.buffer.read()).split("\0")[:-1])
    for name in fields:
        action, count = next(fields), int(next(fields))
        if action == "stream":
            fail("a batch reads its records from the stream; publish this file alone")
        publish(Path(os.path.abspath(name)), action, [next(fields) for _ in range(count)])
else:
    publish(Path(os.path.abspath(sys.argv[2])), sys.argv[3], sys.argv[4:])
' "$REPO_ROOT" "$@"
}


bootstrap_write_stream() {
  local target_file="$1"
  bootstrap_publish "stream" "$target_file"
}
replace_file_literal() {
  local target_file="$1"
  local pattern="$2"
  local replacement="$3"

  bootstrap_publish "literal" "$target_file" "$pattern" "$replacement"
}

yaml_string_literal() {
  local value="$1"

  python3 - "$value" <<'PY'
import json
import sys

print(json.dumps(sys.argv[1]))
PY
}
replace_literal() {
  local target_file="$1"
  local pattern="$2"
  local replacement="$3"
  bootstrap_assert_no_symlink_components "$target_file"
  if ! grep -qF "$pattern" "$target_file"; then
    return 0
  fi
  if [[ "$DRY_RUN" == "true" ]]; then
    echo "  [DRY] $target_file: $pattern -> $replacement"
  else
    replace_file_literal "$target_file" "$pattern" "$replacement"
  fi
}
