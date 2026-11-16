#!/usr/bin/env bash
# Fails if a pull request weakens the secret scan through its files (W1-S0-02 /cso fix). Standard tools only.
# gitleaks reads a .gitleaksignore file in the repository root and any config it is given. This gate requires:
#   1. tools/ci/gitleaks.toml holds exactly the approved default-rules config;
#   2. .gitleaksignore holds exactly the two approved fingerprints (public example headers in two early documents).
# Changing either is a deliberate edit to this script, reviewed with /cso --diff.
# Usage: check_gitleaks_config.sh [repository-root]   Exit 0 = approved, 1 = anything else.
set -euo pipefail
repo=${1:-$(cd "$(dirname "$0")/../.." && pwd)}
cd "$repo"
status=0
effective() { grep -Ev '^[[:space:]]*(#|$)' "$1" 2>/dev/null || true; }

expected_config=$'[extend]\nuseDefault = true'
if [ ! -f tools/ci/gitleaks.toml ] || [ "$(effective tools/ci/gitleaks.toml)" != "$expected_config" ]; then
  echo "tools/ci/gitleaks.toml must contain exactly the approved default-rules config ([extend] useDefault = true)."
  status=1
fi

expected_ignore=$'ae0554795d95c6e2600390685865c0b893a07d0d:docs/03-engineering/architecture-spec-v1.md:generic-api-key:1061\nae0554795d95c6e2600390685865c0b893a07d0d:docs/10-online-documents/architecture-and-technical-design.md:generic-api-key:1066'
if [ ! -f .gitleaksignore ] || [ "$(effective .gitleaksignore)" != "$expected_ignore" ]; then
  echo ".gitleaksignore must contain exactly the two approved fingerprints; found:"
  effective .gitleaksignore
  status=1
fi
exit "$status"
