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

check_tool_version() {
  local tool_name="$1"
  local requirement="$2"
  local expected_version="$3"
  local note="${4:-}"
  local observed_version=""

  if ! command -v "$tool_name" >/dev/null 2>&1; then
    check_tool "$tool_name" "$requirement" "$note"
    return
  fi
  if observed_version="$("$tool_name" --version 2>/dev/null)" \
    && [[ "$observed_version" == "$expected_version" \
      || "$observed_version" == "$tool_name $expected_version" ]]; then
    echo "  [OK] $tool_name $expected_version: $(command -v "$tool_name")"
  else
    echo "  [MISMATCH] $tool_name: expected version $expected_version${note:+ - $note}"
  fi
}

check_docs_theme() {
  local config="" candidate line inside=0 theme="" launcher shebang interpreter

  for candidate in mkdocs.yml mkdocs.yaml; do
    if [[ -f "$candidate" ]]; then
      config="$candidate"
      break
    fi
  done
  [[ -n "$config" ]] || return 0

  # Builtin-only parsing: this reporter must not fail when an inspection tool
  # is absent from the environment it is reporting on.
  while IFS= read -r line || [[ -n "$line" ]]; do
    if [[ "$line" == "theme:"* ]]; then
      inside=1
      continue
    fi
    if ((inside)); then
      [[ "$line" == [![:space:]]* ]] && break
      if [[ "$line" =~ ^[[:space:]]+name:[[:space:]]*([^[:space:]#]+) ]]; then
        theme="${BASH_REMATCH[1]}"
        theme="${theme%\"}"
        theme="${theme#\"}"
        theme="${theme%\'}"
        theme="${theme#\'}"
        break
      fi
    fi
  done < "$config"
  [[ -n "$theme" ]] || return 0

  if ! command -v mkdocs > /dev/null 2>&1; then
    echo "  [OPTIONAL] mkdocs theme '$theme': needed alongside mkdocs before 'ws docs build' can run"
    return 0
  fi

  launcher="$(command -v mkdocs)"
  shebang=""
  read -r shebang < "$launcher" 2> /dev/null || shebang=""
  interpreter="${shebang#\#!}"
  interpreter="${interpreter%% *}"
  if [[ -z "$interpreter" || ! -x "$interpreter" ]]; then
    echo "  [OPTIONAL] mkdocs theme '$theme': the mkdocs environment could not be inspected, so availability is unverified"
    return 0
  fi

  if "$interpreter" - "$theme" << 'THEME_PROBE' > /dev/null 2>&1
import sys
from importlib.metadata import entry_points

sys.exit(0 if sys.argv[1] in {entry.name for entry in entry_points(group="mkdocs.themes")} else 1)
THEME_PROBE
  then
    echo "  [OK] mkdocs theme '$theme': available to the installed mkdocs"
  else
    echo "  [MISSING] mkdocs theme '$theme': mkdocs is installed but this theme is not, so 'ws docs build' fails"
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

echo "[ Optional local lint tools ]"
check_tool "markdownlint-cli2" "optional" "Markdown linting"
check_tool "yamllint" "optional" "YAML linting"
check_tool "shellcheck" "optional" "shell script linting"
check_tool "actionlint" "optional" "GitHub Actions workflow syntax linting"
check_tool "mkdocs" "optional" "docs site build or serve"
check_docs_theme

echo "[ Optional security and stack tools ]"
check_tool "bandit" "optional" "Python security checks"
check_tool "pip-audit" "optional" "Python dependency audit"
check_tool "gitleaks" "optional" "focused secret scan"
check_tool "zizmor" "optional" "GitHub Actions workflow security audit"
check_tool "trivy" "optional" "container image scan"

echo "[ Conditional stack profiles ]"
echo "  [INFO] These tools are optional until project intake and manifests activate the related profile."
check_tool "node" "optional" "derived JavaScript/TypeScript stacks"
check_tool "npm" "optional" "derived JavaScript/TypeScript dependency tasks"
check_tool "pnpm" "optional" "derived Node.js, Express.js, React, Next.js, or React Native projects"
check_tool "yarn" "optional" "derived Node.js, Express.js, React, Next.js, or React Native projects"
check_tool "npx" "optional" "derived JavaScript/TypeScript tool execution"
check_tool "pip" "optional" "derived Python dependency tasks"
check_tool "uv" "optional" "derived Python dependency and environment tasks"
check_tool "poetry" "optional" "derived Python package management tasks"
check_tool "ruff" "optional" "derived Python lint/format tasks"
check_tool "black" "optional" "derived Python formatting tasks when adopted"
check_tool "pytest" "optional" "derived Python tests"
check_tool "mypy" "optional" "derived Python type checks when adopted"
check_tool "flutter" "optional" "derived Flutter mobile projects"
check_tool "dart" "optional" "derived Flutter/Dart checks"
check_tool "docker" "optional" "derived container tasks"

echo "[ Stack roots ]"
if stack_discovery_has_active_stack_roots "$REPO_ROOT"; then
  echo "  [NOTICE] Active implementation roots detected. Confirm they are intentional for this project."
else
  echo "  [OK] No active application stack roots in the minimal template."
fi

echo "[ Local environment ]"
# Compares key names only; values are never read into output and .env is never written.
if [[ ! -f "$REPO_ROOT/.env.example" ]]; then
  echo "  [INFO] .env.example absent; no local environment keys to compare."
elif [[ ! -f "$REPO_ROOT/.env" ]]; then
  echo "  [INFO] .env absent; create it from .env.example only if this project needs local values."
else
  missing_env_keys=0
  while IFS= read -r line || [[ -n "$line" ]]; do
    [[ "$line" =~ ^[[:space:]]*(export[[:space:]]+)?([A-Za-z_][A-Za-z0-9_]*)= ]] || continue
    key="${BASH_REMATCH[2]}"
    if ! grep -Eq "^[[:space:]]*(export[[:space:]]+)?${key}=" "$REPO_ROOT/.env"; then
      echo "  [MISSING] .env key: $key"
      missing_env_keys=$((missing_env_keys + 1))
    fi
  done <"$REPO_ROOT/.env.example"
  if [[ "$missing_env_keys" -eq 0 ]]; then
    echo "  [OK] .env declares every .env.example key."
  fi
fi


echo "[ Policy ]"
echo "  [INFO] ws setup is report-only; it must not install tools or mutate files."
echo "  [INFO] Read docs/00.workspace/05.environment/0002-environment-readiness.md before changing prerequisite classes."

echo "=== Prerequisite check complete ==="
