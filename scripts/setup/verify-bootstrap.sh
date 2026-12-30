#!/usr/bin/env bash
# verify-bootstrap.sh
# Runtime self-check of bootstrap's own result: the workspace identity is derived.
# It ships with the runtime and calls no validation or QA code.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="${PROJECT_TEMPLATE_ROOT:-$(cd "$SCRIPT_DIR/../.." && pwd)}"
source "$REPO_ROOT/scripts/lib/project-template-identity.sh"

if ! WORKSPACE_MODE="$(project_template_workspace_mode "$REPO_ROOT")"; then
  echo "❌ Bootstrap left no valid workspace identity manifest." >&2
  exit 1
fi
if [[ "$WORKSPACE_MODE" != "derived" ]]; then
  echo "❌ Bootstrap requires workspace_mode 'derived'; found '$WORKSPACE_MODE'." >&2
  exit 1
fi
echo "✅ Derived workspace identity confirmed."
