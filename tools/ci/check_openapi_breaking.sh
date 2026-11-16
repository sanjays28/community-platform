#!/usr/bin/env bash
# Fails if the API contract changed in a way that breaks v1 (W1-S0-04). v1 is additive only: no bypass, no allow list.
# Two checks, both always run, either one fails the script:
#   1. oasdiff breaking, with the committed severity file (tools/ci/oasdiff-severity.txt) and --fail-on WARN.
#      oasdiff reports removals of optional things only at info level; the severity file raises the removal checks that
#      oasdiff does report to error. The file cannot hold comments (oasdiff rejects them); see tools/ci/README.md.
#   2. check_deprecated_removals.py: anything marked deprecated in the base contract must still exist in the head contract
#      (oasdiff never reports a removal after a passed sunset date).
# Usage: check_openapi_breaking.sh [BASE_FILE [HEAD_FILE]]
#   Without arguments the base is the contract in the parent commit (HEAD^), so CI checks out with fetch-depth 2, and the
#   head is the contract in the working tree. Only "the contract did not exist on the base" passes without a comparison.
# OASDIFF_BIN names the oasdiff binary (default: oasdiff on PATH). Needs python3 with pyyaml.
set -euo pipefail
repo=$(cd "$(dirname "$0")/../.." && pwd)
api=docs/04-specs/api/openapi.yaml
severity=$repo/tools/ci/oasdiff-severity.txt
deprecated_check=$repo/tools/ci/check_deprecated_removals.py
oasdiff=${OASDIFF_BIN:-oasdiff}

if [ ! -s "$severity" ]; then
  echo "The oasdiff severity file $severity is missing or empty. It raises the removal checks to error, so the breaking-change check cannot run without it."
  exit 1
fi
if ! command -v "$oasdiff" >/dev/null 2>&1; then
  echo "oasdiff is not available ($oasdiff). Install it with tools/ci/install_oasdiff.sh and put it on PATH or set OASDIFF_BIN."
  exit 1
fi

head_file=${2:-$repo/$api}
if [ "$#" -ge 1 ]; then
  base_file=$1
  if [ ! -r "$base_file" ]; then
    echo "Cannot read the base contract $base_file"
    exit 1
  fi
else
  cd "$repo"
  if ! git rev-parse --verify --quiet HEAD^ >/dev/null; then
    echo "There is no parent commit to compare with. Check out with fetch-depth: 2 (the base is the contract in HEAD^)."
    exit 1
  fi
  listed=$(git ls-tree --name-only HEAD^ -- "$api")
  if [ -z "$listed" ]; then
    echo "The API contract did not exist on the base commit, so there is nothing to compare."
    exit 0
  fi
  base_file=$(mktemp "${TMPDIR:-/tmp}/openapi-base.XXXXXX")
  git show "HEAD^:$api" >"$base_file"
fi
if [ ! -r "$head_file" ]; then
  echo "Cannot read the head contract $head_file"
  exit 1
fi

status=0
"$oasdiff" breaking "$base_file" "$head_file" --severity-levels "$severity" --fail-on WARN || status=1
python3 "$deprecated_check" "$base_file" "$head_file" || status=1
if [ "$status" -eq 0 ]; then
  echo "No breaking change in the API contract"
fi
exit "$status"
