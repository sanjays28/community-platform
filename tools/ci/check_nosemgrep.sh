#!/usr/bin/env bash
# Fails if a pull request adds a way to silence or skip Semgrep findings (W1-S0-09 /cso fix).
# Usage: check_nosemgrep.sh [repository-root]   (default: this repository). Checks:
#   1. any suppression comment (the prefix "nosem" covers both "nosem" and "nosemgrep") in backend/, except the one
#      allowed /health line;
#   2. the root .semgrepignore exists and holds exactly the one approved pattern (a project file replaces Semgrep's
#      default ignores, which would otherwise hide vendor/, build/ and dist/); no nested .semgrepignore files;
#   3. no semgrep option that skips or hides findings in workflows or the Makefile.
# Changing an allow-list here is a deliberate edit, reviewed with /cso --diff.
set -euo pipefail
repo=${1:-$(cd "$(dirname "$0")/../.." && pwd)}
cd "$repo"
allowed='^backend/app/modules/plt/router\.py:[0-9]+:# nosemgrep: route-without-require$'
expected_ignore='/backend/tests/'
status=0

if [ -d backend ]; then
  hits=$(grep -rIn --exclude-dir=__pycache__ --exclude-dir=.venv --exclude-dir=node_modules 'nosem' backend || true)
  if [ -n "$hits" ]; then
    unexpected=$(printf '%s\n' "$hits" | grep -Ev "$allowed" || true)
    if [ -n "$unexpected" ]; then
      echo "Unexpected suppression comment (nosem / nosemgrep); only the /health line in backend/app/modules/plt/router.py is allowed:"
      printf '%s\n' "$unexpected"
      status=1
    fi
  fi
  nested=$(find backend -name .semgrepignore -not -path '*/.venv/*' -not -path '*/node_modules/*' || true)
  if [ -n "$nested" ]; then
    echo "A nested .semgrepignore is not allowed (only the repository root file is used):"
    printf '%s\n' "$nested"
    status=1
  fi
fi

if [ ! -f .semgrepignore ]; then
  echo "Missing .semgrepignore: without it Semgrep silently skips vendor/, build/, dist/ and tests/ folders."
  status=1
else
  effective=$(grep -Ev '^[[:space:]]*(#|$)' .semgrepignore || true)
  if [ "$effective" != "$expected_ignore" ]; then
    echo ".semgrepignore must contain exactly one pattern ($expected_ignore); found:"
    printf '%s\n' "$effective"
    status=1
  fi
fi

files=$(ls .github/workflows/*.yml .github/workflows/*.yaml Makefile 2>/dev/null || true)
if [ -n "$files" ]; then
  # shellcheck disable=SC2086
  flags=$(grep -nE 'semgrep.*(--exclude|--include|--baseline-commit|--severity|--exclude-rule)' $files || true)
  if [ -n "$flags" ]; then
    echo "forbidden semgrep option (skips or hides findings):"
    printf '%s\n' "$flags"
    status=1
  fi
fi
exit "$status"
