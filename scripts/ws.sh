#!/usr/bin/env bash
# SOURCE_TREES:
# ws.sh (Workspace CLI)
# Unified entry point for all Project-Template operations.

set -euo pipefail

COMMAND="${1-help}"
SCRIPT_SOURCE="${BASH_SOURCE[0]}"
case "$SCRIPT_SOURCE" in
  */*) SCRIPT_DIR_PART="${SCRIPT_SOURCE%/*}" ;;
  *) SCRIPT_DIR_PART="." ;;
esac
SCRIPT_DIR="$(cd "$SCRIPT_DIR_PART" && pwd)"
REPO_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel)"
cd "$REPO_ROOT"

# An older Python cannot parse the scripts, so say what they need before the first one runs.
# Each command reports a missing one itself.
require_python() {
  if [[ "$(python3 -V 2>&1)" =~ ^Python\ (2|3\.([0-9]|1[0-3]))\. ]]; then
    echo "ERROR: Python 3.14 or later is required; python3 is $(python3 -V)" >&2
    exit 1
  fi
}

# The validated workspace_mode of .project-template.json; a missing or unknown mode stops the command.
workspace_mode() {
  if ! command -v python3 > /dev/null 2>&1; then
    echo "ERROR: python3 is not installed; the workspace mode cannot be read without it" >&2
    return 127
  fi
  python3 "$REPO_ROOT/scripts/setup/project-template-identity.py" mode "$REPO_ROOT" 2>/dev/null && return 0
  echo "ERROR: cannot read a valid workspace mode (template or derived) from .project-template.json" >&2
  return 2
}

# 0: package.json declares a qa:docs script; 1: it does not (or there is no package.json); 2: it cannot be read.
qa_docs_declared() {
  [[ -f "$REPO_ROOT/package.json" ]] || return 1
  python3 - "$REPO_ROOT/package.json" <<'PY'
import json, sys

try:
    data = json.load(open(sys.argv[1], encoding="utf-8"))
except (OSError, ValueError) as error:
    print(f"ERROR: package.json cannot be read: {error}", file=sys.stderr)
    sys.exit(2)
if not isinstance(data, dict) or not isinstance(data.get("scripts", {}), dict):
    print("ERROR: package.json must be an object whose scripts, if present, is an object", file=sys.stderr)
    sys.exit(2)
script = data.get("scripts", {}).get("qa:docs")
sys.exit(0 if isinstance(script, str) and script else 1)
PY
}

# The Template's own checks exist on dev only; main ships this refusal alone.
# shellcheck disable=SC2317,SC2329 # redefined in the dev-only block below
template_run() {
  echo "ERROR: template-mode $1 is not shipped in this tree" >&2
  return 2
}

# check and test: the project runner in derived mode, the Template runners in template mode.
run_mode_command() {
  if [[ "$MODE" == derived ]]; then
    if [[ ! -f "$REPO_ROOT/scripts/project/checks.py" ]]; then
      echo "ERROR: this project has no scripts/project/checks.py: bootstrap writes it for a chosen stack or secret scan" >&2
      exit 2
    fi
    if (( $# > 1 )); then
      python3 "$REPO_ROOT/scripts/project/checks.py" run "${@:2}"
    elif [[ "$COMMAND" == check ]]; then
      python3 "$REPO_ROOT/scripts/project/checks.py" run --stage pr
    else
      python3 "$REPO_ROOT/scripts/project/checks.py" run --stage push
    fi
  else
    template_run "$COMMAND"
  fi
}

show_help() {
  echo "Usage: ws <command> [args]"
  echo ""
  echo "Commands:"
  echo "  setup      - Report local prerequisite status without installing tools"
  echo "  verify-bootstrap - Confirm the derived workspace identity bootstrap wrote"
  echo "  lineage    - Show the template release this project started from, or compare it with another (ws lineage [--against <checkout or manifest>]); changes nothing"
  echo "  design     - Compare the design system release in use with the published ones, or take a newer one (ws design <status|upgrade>); an upgrade is left uncommitted for review"
  echo "  tmp        - Make or clean this session's temporary folder (ws tmp <new|clean> --task <id> --session <id>); clean only shows until --apply"
  echo "  check      - Run the checks of the workspace mode (template: fast profile and projections; derived: scripts/project/checks.py, default --stage pr)"
  echo "  test       - Run the tests of the workspace mode (template: regression; derived: scripts/project/checks.py --stage push)"
  echo "  docs       - Build or serve the documentation site (ws docs <build|serve>); a derived project uses its qa:docs script, else its mkdocs.yml"
  echo "  intelligence - Generate repository intelligence graph"
  echo "  dispatch   - Create a transient governed subagent dispatch packet"
  echo "  bootstrap  - Personalize the template for a new project"
  echo "  help       - Show this help message"
}

# Read once; a missing or unknown mode stops these commands before anything runs.
# check and test need the mode to validate their arguments; docs reads it after.
MODE=""
case "$COMMAND" in
  setup|help|-h|--help) ;;
  *) require_python ;;
esac
case "$COMMAND" in
  check|test) MODE="$(workspace_mode)" || exit "$?" ;;
esac

case "$COMMAND" in
  setup|verify-bootstrap|intelligence|help|-h|--help)
    if (( $# > 1 )); then
      echo "ERROR: unexpected workspace argument" >&2
      exit 2
    fi
    ;;
  docs)
    if (( $# > 2 )); then
      echo "ERROR: unexpected workspace argument" >&2
      exit 2
    fi
    case "${2-build}" in
      build|serve) ;;
      *) echo "ERROR: docs accepts only build or serve" >&2; exit 2 ;;
    esac
    ;;
  check|test)
    if [[ "$MODE" != derived ]] && (( $# > 1 )); then
      echo "ERROR: unexpected workspace argument" >&2
      exit 2
    fi
    ;;
  dispatch|bootstrap|lineage|tmp|design) ;;
  *) echo "ERROR: unknown workspace command" >&2; exit 2 ;;
esac

if [[ "$COMMAND" == docs ]]; then
  MODE="$(workspace_mode)" || exit "$?"
fi

case "$COMMAND" in
  setup)
    bash "$REPO_ROOT/scripts/setup/setup-environment.sh"
    ;;
  verify-bootstrap)
    bash "$REPO_ROOT/scripts/setup/verify-bootstrap.sh"
    ;;
  lineage)
    python3 -B "$REPO_ROOT/scripts/lib/template_manifest.py" lineage "${@:2}"
    ;;
  design)
    # In this process, so that a stop reaches the upgrade and it can put files back.
    exec python3 -B "$REPO_ROOT/scripts/setup/lib/design_version.py" "${@:2}"
    ;;
  tmp)
    python3 -B "$REPO_ROOT/scripts/lib/session_folder.py" "${@:2}"
    ;;
  dispatch)
    bash "$REPO_ROOT/scripts/harness/dispatch-subagent.sh" "${@:2}"
    ;;
  intelligence)
    python3 "$REPO_ROOT/scripts/harness/generate-repo-intelligence.py"
    ;;
  bootstrap)
    bash "$REPO_ROOT/scripts/setup/bootstrap-project.sh" "${@:2}"
    ;;
  check)
    run_mode_command "$@"
    ;;
  test)
    run_mode_command "$@"
    ;;
  docs)
    # A derived project's declared qa:docs script wins over a mkdocs file; it has no serve.
    declared=1
    if [[ "$MODE" == derived ]]; then
      declared=0
      qa_docs_declared || declared=$?
      (( declared != 2 )) || exit 2
    fi
    if (( declared == 0 )); then
      if [[ "${2-build}" != build ]]; then
        echo "ERROR: the qa:docs runner has no serve mode" >&2
        exit 2
      fi
      if ! command -v npm > /dev/null 2>&1; then
        echo "ERROR: npm is not installed; the qa:docs runner needs it" >&2
        exit 127
      fi
      npm run qa:docs
      exit
    fi
    if [[ "$MODE" == derived && ! -f "$REPO_ROOT/mkdocs.yml" && ! -f "$REPO_ROOT/mkdocs.yaml" ]]; then
      echo "ERROR: no documentation runner declared (expected a qa:docs script in package.json or a mkdocs.yml)" >&2
      exit 2
    fi
    bash "$REPO_ROOT/scripts/docs/build-docs.sh" "${2-build}"
    ;;
  help|-h|--help)
    show_help
    ;;
esac
