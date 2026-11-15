#!/usr/bin/env bash
# Runs the Semgrep rule tests and fails if any rule has no test (a vacuous pass must not count).
set -euo pipefail
cd "$(dirname "$0")/../.."
rules=$(find tools/semgrep/rules -name '*.yaml' | wc -l | tr -d ' ')
out=$(semgrep --test --metrics=off --disable-version-check --config tools/semgrep/rules tools/semgrep/tests 2>&1) || { echo "$out"; exit 1; }
echo "$out"
echo "$out" | grep -q "^${rules}/${rules}: .* All tests passed" || { echo "Expected ${rules}/${rules} rules tested and passing" >&2; exit 1; }
