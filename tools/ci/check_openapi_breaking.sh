#!/usr/bin/env bash
# Fails if the API contract changed in a way that breaks v1 (W1-S0-04). v1 is additive only: no bypass, no allow list.
# Two checks, both always run, either one fails the script:
#   1. oasdiff breaking, with the committed severity file (tools/ci/oasdiff-severity.txt) and --fail-on WARN.
#      oasdiff reports removals of optional things only at info level; the severity file raises the removal checks that
#      oasdiff does report to error. The file cannot hold comments (oasdiff rejects them); see tools/ci/README.md.
#   2. check_deprecated_removals.py: anything marked deprecated in the base contract must still exist in the head contract
#      (oasdiff never reports a removal after a passed sunset date).
# Usage: check_openapi_breaking.sh [BASE_FILE [HEAD_FILE]]
#   Without arguments the base is the contract in the parent commit (HEAD^): on a pull request the checkout is the merge commit,
#   so HEAD^ is the target branch tip. On a push of several commits HEAD^ is only the last commit's parent, so CI sets
#   OPENAPI_BASE_SHA to the commit before the push (github.event.before) and checks out the full history (fetch-depth 0).
#   An empty or all-zero OPENAPI_BASE_SHA (a new branch) means HEAD^. A SHA that is not a full 40 character commit id, or not in
#   the checkout, fails. The head is the contract in the working tree. Only "the contract did not exist on the base" passes
#   without a comparison.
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
  base_sha=${OPENAPI_BASE_SHA:-}
  case "$base_sha" in
    "" | 0000000000000000000000000000000000000000) base_rev="HEAD^" ;;
    *)
      if ! printf '%s' "$base_sha" | grep -Eq '^[0-9a-f]{40}$'; then
        echo "OPENAPI_BASE_SHA must be a full 40 character commit id."
        exit 1
      fi
      base_rev=$base_sha
      ;;
  esac
  if ! git rev-parse --verify --quiet "${base_rev}^{commit}" >/dev/null; then
    echo "The base commit ($base_rev) is not in this checkout. Check out with fetch-depth: 0 (or 2 when only HEAD^ is needed)."
    exit 1
  fi
  listed=$(git ls-tree --name-only "$base_rev" -- "$api")
  if [ -z "$listed" ]; then
    echo "The API contract did not exist on the base commit, so there is nothing to compare."
    exit 0
  fi
  base_file=$(mktemp "${TMPDIR:-/tmp}/openapi-base.XXXXXX")
  git show "$base_rev:$api" >"$base_file"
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
