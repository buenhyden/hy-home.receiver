#!/usr/bin/env bash
# SOURCE_TREES:
# setup-environment.sh
# Reports local prerequisites for the minimal governance template.

set -euo pipefail

REPO_ROOT=$(git rev-parse --show-toplevel)
# shellcheck source=../lib/stack-discovery.sh
source "$REPO_ROOT/scripts/lib/stack-discovery.sh"

echo "=== Workspace Prerequisite Check ==="

check_tool() {
  local tool_name="$1"
  local requirement="$2"
  local note="${3:-}"

  if command -v "$tool_name" >/dev/null 2>&1; then
    echo "  [OK] $tool_name: $(command -v "$tool_name")"
  elif [[ "$requirement" == "core" ]]; then
    echo "  [MISSING] $tool_name: required for core governance workflows${note:+ - $note}"
  elif [[ "$requirement" == "profile" ]]; then
    echo "  [MISSING] $tool_name: required by task/full/release validation profiles${note:+ - $note}"
  elif [[ "$requirement" == "workflow" ]]; then
    echo "  [MISSING] $tool_name: required for explicit pre-commit workflows${note:+ - $note}"
  else
    echo "  [OPTIONAL] $tool_name: install only if the related task or declared stack needs it${note:+ - $note}"
  fi
}

check_python_module() {
  local module_name="$1"
  local required="$2"
  local note="${3:-}"

  if python3 -c "import ${module_name}" >/dev/null 2>&1; then
    echo "  [OK] python module ${module_name}"
  elif [[ "$required" == "required" ]]; then
    echo "  [MISSING] python module ${module_name}: required for core governance workflows${note:+ - $note}"
  else
    echo "  [OPTIONAL] python module ${module_name}: install only if the related task needs it${note:+ - $note}"
  fi
}


check_pinned_runtime() {
  local tool_name="$1" pin_file="$2" wanted="" actual
  [[ -f "$REPO_ROOT/$pin_file" ]] || return 0
  read -r wanted < "$REPO_ROOT/$pin_file" || true
  wanted="${wanted%%#*}"
  wanted="${wanted//[[:space:]]/}"
  wanted="${wanted#v}"
  if [[ ! "$wanted" =~ ^[0-9]+(\.[0-9]+)*$ ]]; then
    echo "  [INFO] $tool_name: $pin_file names no plain version (${wanted:-empty}), so it is not compared"
    return 0
  fi
  actual="$("$tool_name" --version 2> /dev/null || true)"
  if [[ "$actual" =~ [0-9]+(\.[0-9]+)* ]]; then actual="${BASH_REMATCH[0]}"; else actual=""; fi
  if [[ "$actual" == "$wanted" || "$actual" == "$wanted".* ]]; then
    echo "  [OK] $tool_name $actual: $pin_file pins $wanted"
  else
    echo "  [MISMATCH] $tool_name: $pin_file pins $wanted, found ${actual:-none}"
  fi
}

echo "[ Core ]"
check_tool "git" "core" "repository state, validation, and PR workflow"
check_tool "bash" "core" "workspace command router and shell validators"
if [[ "$(python3 -V 2>&1)" =~ ^Python\ (2|3\.([0-9]|1[0-3]))\. ]]; then
  echo "  [MISMATCH] python3: Python 3.14 or later is required; python3 is $(python3 -V) - governance validators and bootstrap helpers"
else
  check_tool "python3" "core" "Python 3.14 or later: governance validators and bootstrap helpers"
fi
check_tool "rg" "core" "fast repository search and reference audits"
check_python_module "yaml" "required" "workflow and metadata validators"


echo "[ Pinned runtimes ]"
check_pinned_runtime "python3" ".python-version"
check_pinned_runtime "node" ".nvmrc"

echo "[ Review and publishing ]"
check_tool "gh" "optional" "local PR creation, PR inspection, and CI status review"

echo "[ Checks of this project ]"
check_tool "pre-commit" "core" "commit and push hooks"
check_tool "detect-secrets-hook" "core" "secret scan of every commit and pull request"
check_tool "uvx" "core" "Python, shell, YAML and workflow linters at the versions the stack binding pins"
check_tool "node" "core" "screen: type check, lint, format, tests and build"
check_tool "npm" "core" "screen: locked packages"
check_tool "cargo" "core" "app: lint, tests and build"
check_tool "rustfmt" "core" "app: format"
check_tool "cargo-tauri" "optional" "app: installer build"

echo "[ Stack roots ]"
if stack_discovery_has_active_stack_roots "$REPO_ROOT"; then
  echo "  [NOTICE] Active implementation roots detected. Confirm they are intentional for this project."
else
  echo "  [OK] No active application stack roots in the minimal template."
fi

echo "[ Policy ]"
echo "  [INFO] ws setup is report-only; it must not install tools or mutate files."
echo "  [INFO] Read docs/00.workspace/05.environment/0002-environment-readiness.md before changing prerequisite classes."

echo "=== Prerequisite check complete ==="
