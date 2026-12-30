#!/usr/bin/env bash
# SOURCE_TREES:
# Source-only bootstrap transaction for scripts/setup/bootstrap-project.py, the
# coordinator that validates the intake before calling bootstrap_main.

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  echo "Error: bootstrap-transaction is source-only; run scripts/setup/bootstrap-project.sh." >&2
  exit 2
fi
BOOTSTRAP_TRANSACTION_MODULE_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)

bootstrap_main() {
set -euo pipefail

# The template must be the top level of its own repository: outside Git, or
# inside another repository, every later step would act on the wrong tree.
SCRIPT_ROOT=$(cd "$BOOTSTRAP_TRANSACTION_MODULE_DIR/../../.." && pwd -P)
if ! REPO_ROOT=$(git -C "$SCRIPT_ROOT" rev-parse --show-toplevel 2>/dev/null) ||
  [[ "$(cd "$REPO_ROOT" && pwd -P)" != "$SCRIPT_ROOT" ]]; then
  echo "Error: bootstrap must run at the top level of its own Git repository." >&2
  echo "Create the repository from main with \"Use this template\", or clone with: git clone --single-branch --branch main <url>" >&2
  exit 1
fi
# Bootstrap leaves no bytecode in the project's scripts: every child Python,
# validators included, runs without writing __pycache__.
export PYTHONDONTWRITEBYTECODE=1
source "$REPO_ROOT/scripts/lib/project-template-identity.sh"
source "$REPO_ROOT/scripts/setup/lib/bootstrap-common.sh"
source "$REPO_ROOT/scripts/setup/lib/bootstrap-documents.sh"
source "$REPO_ROOT/scripts/setup/lib/bootstrap-identity.sh"
source "$REPO_ROOT/scripts/setup/lib/bootstrap-rollback.sh"
DRY_RUN=false
ALLOW_TEMPLATE_GITHUB_PLACEHOLDERS=false
PROJECT_NAME=""
PROJECT_SLUG=""
AUTHOR="Autonomous Agent"
DESCRIPTION="A new project initialized from Project-Template."
GITHUB_OWNER=""
GITHUB_REPO=""
REPOSITORY_VISIBILITY=""
SECURITY_EMAIL=""
CODEOWNERS_PREFIX=""
MAINTAINERS_TEAM="maintainers"
ARCHITECTS_TEAM="architects"
PLANNERS_TEAM="planners"
DEVOPS_TEAM="devops"
SECURITY_TEAM="security"
INTAKE_FILE=""
INTAKE_RECORD=""
PRODUCT_PURPOSE=""
TARGET_USERS=""
CORE_FEATURES=""
SUCCESS_CRITERIA=""
APP_TYPE=""
LANGUAGE_STACK=""
FRAMEWORK_STACK=""
RUNTIME_STACK=""
PACKAGE_MANAGER=""
DATABASE_STACK=""
DEPLOYMENT_TARGET=""
CI_TARGET=""
DATA_CONSTRAINTS=""
SECURITY_CONSTRAINTS=""
EXTERNAL_SERVICES=""
ENVIRONMENTS=""
OBSERVABILITY=""
SLO_NEEDED=""
RELEASE_MODEL=""
GIT_STRATEGY="git-flow-lite"
DEPLOY_ENVIRONMENT="none"

# Parse arguments
while [[ $# -gt 0 ]]; do
  case $1 in
    --dry-run) DRY_RUN=true; shift ;;
    --allow-template-github-placeholders) ALLOW_TEMPLATE_GITHUB_PLACEHOLDERS=true; shift ;;
    --name) PROJECT_NAME="$2"; shift 2 ;;
    --slug) PROJECT_SLUG="$2"; shift 2 ;;
    --author) AUTHOR="$2"; shift 2 ;;
    --desc) DESCRIPTION="$2"; shift 2 ;;
    --github-owner) GITHUB_OWNER="$2"; shift 2 ;;
    --github-repo) GITHUB_REPO="$2"; shift 2 ;;
    --visibility) REPOSITORY_VISIBILITY="$2"; shift 2 ;;
    --security-email) SECURITY_EMAIL="$2"; shift 2 ;;
    --codeowners-prefix) CODEOWNERS_PREFIX="$2"; shift 2 ;;
    --maintainers-team) MAINTAINERS_TEAM="$2"; shift 2 ;;
    --architects-team) ARCHITECTS_TEAM="$2"; shift 2 ;;
    --planners-team) PLANNERS_TEAM="$2"; shift 2 ;;
    --devops-team) DEVOPS_TEAM="$2"; shift 2 ;;
    --security-team) SECURITY_TEAM="$2"; shift 2 ;;
    --intake-file) INTAKE_FILE="$2"; shift 2 ;;
    --intake-record) INTAKE_RECORD="$2"; shift 2 ;;
    --product-purpose) PRODUCT_PURPOSE="$2"; shift 2 ;;
    --target-users) TARGET_USERS="$2"; shift 2 ;;
    --core-features) CORE_FEATURES="$2"; shift 2 ;;
    --success-criteria) SUCCESS_CRITERIA="$2"; shift 2 ;;
    --app-type) APP_TYPE="$2"; shift 2 ;;
    --language) LANGUAGE_STACK="$2"; shift 2 ;;
    --framework) FRAMEWORK_STACK="$2"; shift 2 ;;
    --runtime) RUNTIME_STACK="$2"; shift 2 ;;
    --package-manager) PACKAGE_MANAGER="$2"; shift 2 ;;
    --database) DATABASE_STACK="$2"; shift 2 ;;
    --deployment-target) DEPLOYMENT_TARGET="$2"; shift 2 ;;
    --ci-target) CI_TARGET="$2"; shift 2 ;;
    --data-constraints) DATA_CONSTRAINTS="$2"; shift 2 ;;
    --security-constraints) SECURITY_CONSTRAINTS="$2"; shift 2 ;;
    --external-services) EXTERNAL_SERVICES="$2"; shift 2 ;;
    --environments) ENVIRONMENTS="$2"; shift 2 ;;
    --observability) OBSERVABILITY="$2"; shift 2 ;;
    --slo-needed) SLO_NEEDED="$2"; shift 2 ;;
    --release-model) RELEASE_MODEL="$2"; shift 2 ;;
    --git-strategy) GIT_STRATEGY="$2"; shift 2 ;;
    --deploy-environment) DEPLOY_ENVIRONMENT="$2"; shift 2 ;;
    *) echo "Unknown option: $1"; exit 1 ;;
  esac
done

if [[ -z "$PROJECT_NAME" || -z "$INTAKE_RECORD" ]]; then
  echo "Error: run scripts/setup/bootstrap-project.sh; it validates the intake first." >&2
  exit 1
fi

case "$REPOSITORY_VISIBILITY" in
  "" | public | private) ;;
  *) echo "Error: --visibility must be public or private." >&2; exit 1 ;;
esac
PROJECT_SLUG=${PROJECT_SLUG:-$(echo "$PROJECT_NAME" | tr '[:upper:]' '[:lower:]' | tr ' ' '-')}
GITHUB_REPO=${GITHUB_REPO:-$PROJECT_SLUG}

if [[ -n "$GITHUB_OWNER" && -z "$CODEOWNERS_PREFIX" ]]; then
  CODEOWNERS_PREFIX="@$GITHUB_OWNER"
fi

if [[ "$DRY_RUN" == "false" ]]; then
  acquire_bootstrap_lock
fi

# NO_REINIT precedes every other refusal (name, retired roots, history,
# clean tree), so a derived repository always gets its own message; none of
# these checks writes, so running them after the lock changes nothing.
bootstrap_require_template_workspace
bootstrap_validate_project_name "$PROJECT_NAME"
python3 -B "$REPO_ROOT/scripts/lib/retired_roots.py" "$REPO_ROOT"
bootstrap_require_release_history
bootstrap_require_clean_worktree
echo "=== Project Bootstrapper ==="
echo "Name: $PROJECT_NAME"
echo "Slug: $PROJECT_SLUG"
echo "Author: $AUTHOR"
echo "Description: $DESCRIPTION"
if [[ -n "$GITHUB_OWNER" ]]; then
  echo "GitHub Repository: $GITHUB_OWNER/$GITHUB_REPO"
else
  echo "GitHub Repository: <unchanged template placeholders>"
fi
echo "Visibility: ${REPOSITORY_VISIBILITY:-<not recorded>}"
echo "Git Strategy: $GIT_STRATEGY"
echo "Deploy Environment: $DEPLOY_ENVIRONMENT"
echo "Dry Run: $DRY_RUN"
echo "Allow Template GitHub Placeholders: $ALLOW_TEMPLATE_GITHUB_PLACEHOLDERS"
if [[ -n "$INTAKE_FILE" ]]; then
  echo "Intake File: $INTAKE_FILE"
else
  echo "Intake: explicit bootstrap flags"
fi
echo "============================"

trap bootstrap_transaction_exit EXIT
# Ignore further signals first, so a second Ctrl-C or forwarded signal cannot
# interrupt the rollback the EXIT trap runs.
trap "trap '' HUP INT TERM PIPE; exit 130" HUP INT TERM
trap 'exit 141' PIPE

if [[ "$DRY_RUN" == "false" ]]; then
  bootstrap_preflight_memory_layout || {
    echo "Error: the shared memory layout cannot start here (stores or another identity exist)." >&2
    exit 1
  }
  preflight_bootstrap_mutation_paths
  begin_bootstrap_transaction
else
  echo "  [DRY] .project-template.json: template -> derived ($PROJECT_NAME)"
fi
bootstrap_snapshot_markdown
bootstrap_replace_project_documents

reset_stage_history

write_intake_document

if [[ "$DRY_RUN" == "true" ]]; then
  python3 -B "$REPO_ROOT/scripts/setup/lib/project_intake.py" apply \
    --root "$REPO_ROOT" --record "$INTAKE_RECORD" --dry-run
  echo "  [DRY] policies, roles and references: keep what the intake chose; README.md: state it"
else
  echo "Generating the intake's license, security channel and selected stack..."
  python3 -B "$REPO_ROOT/scripts/setup/lib/project_intake.py" apply \
    --root "$REPO_ROOT" --record "$INTAKE_RECORD"
  echo "Keeping the rules, roles and references of what the intake chose..."
  python3 -B "$REPO_ROOT/scripts/setup/lib/project_fit.py" \
    --root "$REPO_ROOT" --record "$INTAKE_RECORD"
fi

bootstrap_raise_rewritten_versions

echo "Template stage history reset to README-driven stage folders."

if [[ "$DRY_RUN" == "true" ]]; then
  echo -e "\n✅ Bootstrapping dry run complete."
  echo "NOTE: This was a dry run. No files were modified."
else
  bootstrap_transition_workspace_identity "$PROJECT_NAME" "$REPOSITORY_VISIBILITY"
  echo "Verifying the derived workspace identity..."
  bash "$REPO_ROOT/scripts/ws.sh" verify-bootstrap
  echo "Starting the shared memory layout..."
  bootstrap_start_memory_layout
  echo -e "\n✅ Bootstrapping complete."
  echo "Next Steps: Replace Requirement Package TODOs; with a selected stack run python scripts/project/checks.py lock, commit the lockfiles, and continue through the governed SDLC transitions."
  finish_bootstrap_transaction
fi
}
