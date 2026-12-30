#!/usr/bin/env bash
# SOURCE_TREES:
# bootstrap-project.sh
# Thin caller: scripts/setup/bootstrap-project.py is the bootstrap coordinator.
# An older Python cannot parse it, so say what it needs first.
if [[ "$(python3 -V 2>&1)" =~ ^Python\ (2|3\.([0-9]|1[0-3]))\. ]]; then
  echo "ERROR: Python 3.14 or later is required; python3 is $(python3 -V)" >&2
  exit 1
fi
exec python3 -B "$(dirname "${BASH_SOURCE[0]}")/bootstrap-project.py" "$@"
