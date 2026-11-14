#!/usr/bin/env bash
# Fails if the backend contains any `nosemgrep` other than the single allow-listed /health line, or a .semgrepignore.
# Usage: check_nosemgrep.sh [directory]   (default: backend). Allow-list changes are deliberate edits to this file.
set -euo pipefail
cd "$(dirname "$0")/../.."
root=${1:-backend}
allowed='^backend/app/modules/plt/router\.py:[0-9]+:# nosemgrep: route-without-require$'
status=0
if [ -e .semgrepignore ] || [ -e "$root/.semgrepignore" ]; then
  echo "A .semgrepignore file is not allowed (it would hide files from the rules)."
  status=1
fi
hits=$(grep -rIn --exclude-dir=__pycache__ --exclude-dir=.venv --exclude-dir=node_modules 'nosemgrep' "$root" || true)
if [ -n "$hits" ]; then
  unexpected=$(printf '%s\n' "$hits" | grep -Ev "$allowed" || true)
  if [ -n "$unexpected" ]; then
    echo "Unexpected nosemgrep (only the /health line in backend/app/modules/plt/router.py is allowed):"
    printf '%s\n' "$unexpected"
    status=1
  fi
fi
exit "$status"
