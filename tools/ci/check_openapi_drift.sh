#!/usr/bin/env bash
# Regenerates the API contract and fails if the generated files differ from what is committed (W1-S0-02).
# docs/04-specs/api/openapi.yaml and endpoint-catalogue.md are generated; edit generate_api_spec.py, never the outputs.
# Usage: check_openapi_drift.sh [repository-root]   Needs python3 with pyyaml. Exit 0 = no drift, 1 = drift.
set -euo pipefail
repo=${1:-$(cd "$(dirname "$0")/../.." && pwd)}
cd "$repo"
api=docs/04-specs/api
# A Redocly ignore file would hide problems from the zero-warnings lint, so it is not allowed.
for f in .redocly.lint-ignore.yaml "$api/.redocly.lint-ignore.yaml"; do
  if [ -e "$f" ]; then
    echo "A Redocly ignore file ($f) is not allowed: it hides problems from the zero-warnings check."
    exit 1
  fi
done
fingerprint() { python3 - "$api" <<'PY'
import hashlib, sys
for name in ("openapi.yaml", "endpoint-catalogue.md"):
    with open(f"{sys.argv[1]}/{name}", "rb") as fh:
        print(name, hashlib.sha256(fh.read()).hexdigest())
PY
}
before=$(fingerprint)
python3 "$api/generate_api_spec.py"
after=$(fingerprint)
if [ "$before" != "$after" ]; then
  echo "The committed API contract differs from what generate_api_spec.py produces."
  echo "Edit the generator, regenerate, and commit the generator and both generated files."
  diff <(printf '%s\n' "$before") <(printf '%s\n' "$after") || true
  exit 1
fi
echo "API contract is up to date with its generator"
