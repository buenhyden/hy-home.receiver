#!/usr/bin/env bash
# SOURCE_TREES:
# Source-only bootstrap-identity responsibilities for bootstrap-project.sh.

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  echo "Error: bootstrap-identity is source-only; run scripts/setup/bootstrap-project.sh." >&2
  exit 2
fi

bootstrap_validate_project_name() {
  local project_name="${1:?project name is required}"
  if ! python3 "$REPO_ROOT/scripts/setup/project-template-identity.py" \
    validate-name -- "$project_name"; then
    echo "Error: --name is invalid." >&2
    return 1
  fi
}

bootstrap_require_template_workspace() {
  local workspace_mode
  if ! workspace_mode="$(project_template_workspace_mode "$REPO_ROOT")"; then
    echo "Error: workspace identity manifest is missing or invalid." >&2
    return 1
  fi
  # NO_REINIT (Project Initialization Intake): an existing derived repository
  # is never bootstrapped again, not even with its recorded intake.
  if [[ "$workspace_mode" == "derived" ]]; then
    echo "Error: NO_REINIT: this repository is already a derived project (workspace_mode 'derived'); bootstrap never re-initializes it and changed nothing. Adopt a later template release through a reviewed change of this project instead." >&2
    return 1
  fi
  if [[ "$workspace_mode" != "template" ]]; then
    echo "Error: bootstrap requires workspace_mode 'template'; found '$workspace_mode'." >&2
    return 1
  fi
}

# A project derives only from main: history from any ref that retained Archive
# records is the maintenance surface, whose checks a new project cannot pass.
bootstrap_require_release_history() {
  local retained
  if [[ "$(git -C "$REPO_ROOT" rev-parse --is-shallow-repository)" != "false" ]]; then
    echo "Error: this clone is shallow, and issuing identities needs its complete history; run: git fetch --unshallow" >&2
    return 1
  fi
  if ! retained="$(git -C "$REPO_ROOT" log --all --diff-merges=first-parent \
    --diff-filter=A --no-renames --name-only --format= \
    -- docs/98.archive ':(exclude)docs/98.archive/README.md')"; then
    echo "Error: cannot read the repository history." >&2
    return 1
  fi
  if [[ -n "$retained" ]]; then
    echo "Error: this history carries the template maintenance surface; derive a project only from main." >&2
    echo "Create the repository from main with \"Use this template\", or clone with: git clone --single-branch --branch main <url>" >&2
    return 1
  fi
}

# Bootstrap resets stage folders and rewrites files, so it runs only over a
# committed tree: uncommitted or untracked work is never lost (Project
# Initialization Intake R4). Ignored files are outside this check.
bootstrap_require_clean_worktree() {
  local changes
  if ! changes="$(git --no-optional-locks -C "$REPO_ROOT" status --porcelain --untracked-files=all)"; then
    echo "Error: cannot read the working tree status." >&2
    return 1
  fi
  if [[ -n "$changes" ]]; then
    echo "Error: bootstrap refuses a working tree with uncommitted changes; commit or remove them first:" >&2
    printf '%s\n' "$changes" >&2
    return 1
  fi
}

# A derived project starts in the new memory layout once intake is done: only
# `identity.json` (active, generation 1) is published; no store is created.
bootstrap_start_memory_layout() {
  python3 "$REPO_ROOT/scripts/harness/memory-migrate.py" init --root "$REPO_ROOT"
}

# Read-only: refuse before any mutation if that start would be refused later.
bootstrap_preflight_memory_layout() {
  python3 "$REPO_ROOT/scripts/harness/memory-migrate.py" init --root "$REPO_ROOT" --check >/dev/null
}

bootstrap_transition_workspace_identity() {
  local project_name="${1:?project name is required}"
  local visibility="${2:-}"
  local visibility_args=()
  [[ -z "$visibility" ]] || visibility_args=(--repository-visibility "$visibility")
  python3 "$REPO_ROOT/scripts/setup/project-template-identity.py" \
    transition "$REPO_ROOT" \
    --expected-mode template \
    --new-mode derived \
    --project-name="$project_name" \
    ${visibility_args[@]+"${visibility_args[@]}"}
}
