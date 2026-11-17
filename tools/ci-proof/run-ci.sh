#!/usr/bin/env bash
# Shows that every check of the main CI workflow (ci.yml) fails on a deliberately bad sample and passes on a good one
# (W1-S0-02). Prints a table and exits non-zero if any check did NOT behave as expected.
# Temporary folders come from mktemp and are left for the runner to discard (nothing is deleted here).
# Fake secrets are built at run time and never committed.
# Needs on PATH: python3 with pyyaml and pip-licenses (the hashed CI tool venv), uv, pnpm, node, git, tar.
# Needs: oasdiff (tools/ci/install_oasdiff.sh; set OASDIFF_BIN if it is not on PATH), backend/.venv (uv sync --locked), node_modules (pnpm install --frozen-lockfile), tools/ci/redocly/node_modules,
#        and the gitleaks binary at $GITLEAKS_BIN (default: gitleaks on PATH). Network is needed for the web install.
set -uo pipefail
cd "$(dirname "$0")/../.."
ROOT=$PWD
TMP=$(mktemp -d)
GITLEAKS=${GITLEAKS_BIN:-gitleaks}
REDOCLY=$ROOT/tools/ci/redocly/node_modules/.bin/redocly
VENV=$ROOT/backend/.venv/bin
BRAND_LINT=$ROOT/scripts/config/brand_lint.py
BRAND_CONFIG=$ROOT/config
failures=0
printf '%-58s %-9s %s\n' "CHECK" "EXPECTED" "RESULT"
printf '%-58s %-9s %s\n' "-----" "--------" "------"

report() { # name expected verdict
  printf '%-58s %-9s %s\n' "$1" "$2" "$3"
  case "$3" in PASS*) ;; *) failures=$((failures + 1));; esac
}
expect_fail_with() { # name pattern command...   (non-zero AND the output names the expected reason)
  local name=$1 pattern=$2; shift 2
  if "$@" >"$TMP/out" 2>&1; then report "$name" fails "NOT PROVEN (it passed the bad sample)"
  elif grep -qE -- "$pattern" "$TMP/out"; then report "$name" fails PASS
  else report "$name" fails "NOT PROVEN (failed, but not for: $pattern)"; fi
}
expect_exit() { # name code command...   (exits with exactly that code)
  local name=$1 code=$2; shift 2
  "$@" >"$TMP/out" 2>&1; local got=$?
  if [ "$got" -eq "$code" ]; then report "$name" "exit $code" PASS; else report "$name" "exit $code" "NOT PROVEN (exit $got)"; fi
}
expect_pass() { # name command...
  local name=$1; shift
  if "$@" >"$TMP/out" 2>&1; then report "$name" passes PASS; else report "$name" passes "FAILED on the good sample"; fi
}
inside() { local d=$1; shift; ( cd "$d" && "$@" ); } # run a command inside a directory
snap() { # paths... -> prints a fresh directory holding a copy of those tracked or new (not ignored) files
  local d; d=$(mktemp -d "$TMP/snap.XXXXXX")
  git ls-files -z --cached --others --exclude-standard -- "$@" | tar -cf - --null -T - | tar -xf - -C "$d" \
    || echo "snap: could not copy $* (a tracked file may be deleted in the working tree)" >&2
  printf '%s\n' "$d"
}

# 1. Backend: ruff, ruff format, mypy, pytest. Each bad sample is a new file in a fresh copy of backend/ (with config/, which the
#    backend and the web workspace read at start-up since W1-S0-06; real CI checks out the whole repository).
b=$(snap backend config)
expect_pass "backend good sample: ruff check" inside "$b/backend" "$VENV/ruff" check .
expect_pass "backend good sample: ruff format --check" inside "$b/backend" "$VENV/ruff" format --check .
expect_pass "backend good sample: mypy" inside "$b/backend" "$VENV/mypy" app tests
expect_pass "backend good sample: pytest" inside "$b/backend" "$VENV/python" -m pytest -q
b=$(snap backend config); printf 'import os\n' >"$b/backend/app/ci_proof_unused.py"
expect_fail_with "backend: ruff check (unused import)" "F401" inside "$b/backend" "$VENV/ruff" check .
b=$(snap backend config); printf 'x=1\n' >"$b/backend/app/ci_proof_format.py"
expect_fail_with "backend: ruff format --check (badly formatted)" "would be reformatted" inside "$b/backend" "$VENV/ruff" format --check .
b=$(snap backend config)
expect_pass "backend proof runs against its own copy, not the real tree" inside "$b/backend" "$VENV/python" -c "import app, os, sys; sys.exit(0 if os.path.realpath(app.__file__).startswith(os.path.realpath(sys.argv[1])) else 1)" "$b/backend"
b=$(snap backend config); printf 'value: int = "text"\n' >"$b/backend/app/ci_proof_types.py"
expect_fail_with "backend: mypy (type error)" "Found [0-9]+ error" inside "$b/backend" "$VENV/mypy" app tests
b=$(snap backend config); printf 'def test_w1_s0_02_fails_on_purpose():\n    assert False\n' >"$b/backend/tests/test_ci_proof_fail.py"
expect_fail_with "backend: pytest (failing test)" "failed" inside "$b/backend" "$VENV/python" -m pytest -q
b=$(snap backend config); for f in "$b"/backend/tests/test_*.py; do : >"$f"; done
expect_exit "backend: pytest (no tests found, exit code 5)" 5 inside "$b/backend" "$VENV/python" -m pytest -q

# 2. Web: workspace scripts, eslint, tsc, vitest, next build, on a fresh install in a copy of the workspace.
w=$(snap package.json pnpm-workspace.yaml pnpm-lock.yaml tsconfig.base.json .node-version web packages config docs/04-specs/api)
if inside "$w" pnpm install --frozen-lockfile --ignore-scripts --ignore-pnpmfile >"$TMP/web-install.log" 2>&1; then
  expect_pass "web good sample: workspace scripts" python3 tools/ci/check_workspace_scripts.py "$w"
  expect_pass "web good sample: typecheck every package" inside "$w" pnpm -r typecheck
  expect_pass "web good sample: eslint" inside "$w" pnpm --filter @platform/web lint
  expect_pass "web good sample: vitest" inside "$w" pnpm --filter @platform/web test
  printf 'const value: any = 1;\nexport default value;\n' >"$w/web/app/ci_proof_lint.ts"
  expect_fail_with "web: eslint (explicit any)" "no-explicit-any" inside "$w" pnpm --filter @platform/web lint
  printf 'export {};\n' >"$w/web/app/ci_proof_lint.ts"
  expect_pass "web: eslint passes once the bad file is fixed" inside "$w" pnpm --filter @platform/web lint
  printf 'export const count: number = "text";\n' >"$w/web/app/ci_proof_types.ts"
  expect_fail_with "web: tsc (type error)" "TS2322" inside "$w" pnpm -r typecheck
  expect_fail_with "web: next build (type error)" "TS2322|Failed to type check" env NEXT_TELEMETRY_DISABLED=1 bash -c "cd '$w' && pnpm --filter @platform/web build"
  printf 'export {};\n' >"$w/web/app/ci_proof_types.ts"
  expect_pass "web: tsc passes once the bad file is fixed" inside "$w" pnpm -r typecheck
  printf 'import { expect, it } from "vitest";\nit("W1-S0-02 fails on purpose", () => {\n  expect(1).toBe(2);\n});\n' >"$w/web/app/ci_proof_fail.test.tsx"
  expect_fail_with "web: vitest (failing test)" "fails on purpose|FAIL" inside "$w" pnpm --filter @platform/web test
  printf 'import { expect, it } from "vitest";\nit("W1-S0-02 passes", () => {\n  expect(1).toBe(1);\n});\n' >"$w/web/app/ci_proof_fail.test.tsx"
  expect_pass "web: vitest passes once the bad test is fixed" inside "$w" pnpm --filter @platform/web test
  python3 - "$w/packages/ui/package.json" <<'PY'
import json, sys
p = sys.argv[1]
d = json.load(open(p))
d["scripts"].pop("typecheck", None)
json.dump(d, open(p, "w"))
PY
  expect_fail_with "web: a package without a typecheck script" "typecheck" python3 tools/ci/check_workspace_scripts.py "$w"
  cp "$ROOT/packages/ui/package.json" "$w/packages/ui/package.json"
  expect_pass "web: workspace scripts pass once restored" python3 tools/ci/check_workspace_scripts.py "$w"
else
  report "web checks (install in a copy of the workspace)" setup "SETUP FAILED (see $TMP/web-install.log)"
fi

# 3. OpenAPI: a drifted contract must fail, then be regenerated.
o=$(snap docs/04-specs/api tools/ci)
expect_pass "openapi good sample: contract matches its generator" bash "$o/tools/ci/check_openapi_drift.sh" "$o"
printf '\n# drift added by hand\n' >>"$o/docs/04-specs/api/openapi.yaml"
expect_fail_with "openapi: hand-edited contract (drift)" "differs from what generate_api_spec.py produces" bash "$o/tools/ci/check_openapi_drift.sh" "$o"
expect_pass "openapi: regenerated contract matches again" bash "$o/tools/ci/check_openapi_drift.sh" "$o"
expect_pass "redocly good sample: the real contract, 0 warnings" bash -c "set -o pipefail; '$REDOCLY' lint '$ROOT/docs/04-specs/api/openapi.yaml' --config '$ROOT/docs/04-specs/api/redocly.yaml' --format=json | python3 '$ROOT/tools/ci/check_redocly_zero.py'"
printf 'x: 1\n' >"$o/docs/04-specs/api/.redocly.lint-ignore.yaml"
expect_fail_with "openapi: a Redocly ignore file is refused" "Redocly ignore file" bash "$o/tools/ci/check_openapi_drift.sh" "$o"
printf 'openapi: 3.0.3\ninfo:\n  title: proof\n  version: "1"\npaths: {}\n' >"$TMP/bad-api.yaml"
expect_fail_with "redocly: a contract with problems" "Redocly reported" bash -c "set -o pipefail; '$REDOCLY' lint '$TMP/bad-api.yaml' --config '$ROOT/docs/04-specs/api/redocly.yaml' --format=json | python3 '$ROOT/tools/ci/check_redocly_zero.py'"

# 3b. Breaking-change check (W1-S0-04): one row per sample built from a temporary copy of the real contract. v1 is additive
#     only. Pass cases must pass; every kind of removal must fail with the expected reason. The five "*-with-deprecation"
#     removals are caught by check_deprecated_removals.py, because oasdiff never reports them (a past sunset is "sanctioned").
BREAK=$TMP/breaking; mkdir -p "$BREAK"
if python3 tools/ci/make_breaking_samples.py "$BREAK" >"$TMP/breaking-samples.log" 2>&1; then
  while IFS=$'\t' read -r name kind id basef headf; do
    if [ "$kind" = pass ]; then
      expect_pass "breaking: $name" bash tools/ci/check_openapi_breaking.sh "$BREAK/$basef" "$BREAK/$headf"
    else
      case "$id" in
        *-with-deprecation) pattern="deprecated in the base contract and missing from the head contract" ;;
        *) pattern="\\[$id\\]" ;;
      esac
      expect_fail_with "breaking: $name ($id)" "$pattern" bash tools/ci/check_openapi_breaking.sh "$BREAK/$basef" "$BREAK/$headf"
    fi
  done <"$BREAK/samples.tsv"
else
  report "breaking-change samples (built from the real contract)" setup "SETUP FAILED (see $TMP/breaking-samples.log)"
fi
printf '%s  oasdiff_1.37.0_linux_amd64.tar.gz\n%s  oasdiff_1.37.0_linux_arm64.tar.gz\n%s  oasdiff_1.37.0_darwin_all.tar.gz\n' "$(printf '0%.0s' $(seq 64))" "$(printf '0%.0s' $(seq 64))" "$(printf '0%.0s' $(seq 64))" >"$TMP/wrong-oasdiff.sha256"
expect_fail_with "oasdiff download: a wrong checksum is rejected" "FAILED|did NOT match" env OASDIFF_SHA_FILE="$TMP/wrong-oasdiff.sha256" bash tools/ci/install_oasdiff.sh "$TMP/oasdiff-wrong"

# 3c. Generated client and mocks (W1-S0-04): the committed files must match a fresh build from the contract, a contract change
#     without regeneration must be caught, and a mock service worker must never be able to ship.
mkdir -p "$TMP/gen-client-good" "$TMP/gen-mocks-good" "$TMP/gen-client-stale" "$TMP/gen-mocks-stale"
CONTRACT=$ROOT/docs/04-specs/api/openapi.yaml
expect_pass "gen-client: build the client from the real contract" node packages/api-client/scripts/generate.ts --contract "$CONTRACT" --out "$TMP/gen-client-good"
expect_pass "gen-client: committed client files match a fresh build" diff -rq "$TMP/gen-client-good" "$ROOT/packages/api-client/generated"
expect_pass "gen-client: build the mock handlers from the real contract" node packages/api-mocks/scripts/generate.ts --contract "$CONTRACT" --out "$TMP/gen-mocks-good"
expect_pass "gen-client: committed mock files match a fresh build" diff -rq "$TMP/gen-mocks-good" "$ROOT/packages/api-mocks/generated"
python3 - "$CONTRACT" "$TMP/contract-changed.yaml" <<'PY'
import sys, yaml
loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
dumper = getattr(yaml, "CSafeDumper", yaml.SafeDumper)
doc = yaml.load(open(sys.argv[1], encoding="utf-8"), Loader=loader)
doc["components"]["schemas"]["Me"]["properties"]["proof_added_field"] = {"type": "string", "nullable": True}
doc["paths"]["/v1/proof/added"] = {"get": {**doc["paths"]["/v1/me"]["get"], "operationId": "get_proof_added"}}
yaml.dump(doc, open(sys.argv[2], "w", encoding="utf-8"), Dumper=dumper, sort_keys=False, width=1000)
PY
node packages/api-client/scripts/generate.ts --contract "$TMP/contract-changed.yaml" --out "$TMP/gen-client-stale" >/dev/null 2>&1
node packages/api-mocks/scripts/generate.ts --contract "$TMP/contract-changed.yaml" --out "$TMP/gen-mocks-stale" >/dev/null 2>&1
expect_fail_with "gen-client: a contract change without regeneration makes the client stale" "differ" diff -rq "$TMP/gen-client-stale" "$ROOT/packages/api-client/generated"
expect_fail_with "gen-client: a contract change without regeneration makes the mocks stale" "differ" diff -rq "$TMP/gen-mocks-stale" "$ROOT/packages/api-mocks/generated"
expect_pass "mock service worker guard: the real repository is clean" python3 tools/ci/check_no_mock_service_worker.py "$ROOT"
mkdir -p "$TMP/msw-public/web/public" "$TMP/msw-init/web"
printf '/* mock */\n' >"$TMP/msw-public/web/public/mockServiceWorker.js"
printf '{"name":"web","msw":{"workerDirectory":["public"]}}\n' >"$TMP/msw-init/web/package.json"
expect_fail_with "mock service worker guard: mockServiceWorker.js in a public folder" "public folder" python3 tools/ci/check_no_mock_service_worker.py "$TMP/msw-public"
expect_fail_with "mock service worker guard: msw init registration in package.json" "workerDirectory" python3 tools/ci/check_no_mock_service_worker.py "$TMP/msw-init"

# 3d. Demo data (W1-S0-05): committed fixtures must match a fresh build, every fiction rule must catch its bad sample, and the
#     generator must never read the clock. Bad samples are built at run time from parts and never committed.
FIX=$ROOT/packages/api-mocks/fixtures
mkdir -p "$TMP/demo-fresh" "$TMP/demo-stale"
expect_pass "demo-data: build the fixtures from the generator" node packages/api-mocks/scripts/seed-demo.ts --out "$TMP/demo-fresh"
expect_pass "demo-data: committed fixtures match a fresh build" diff -rq "$TMP/demo-fresh/sunrise-residency" "$FIX/sunrise-residency"
cp -R "$FIX/sunrise-residency" "$TMP/demo-stale/"
printf ' ' >>"$TMP/demo-stale/sunrise-residency/units.json"
expect_fail_with "demo-data: an edited fixture file is stale" "differ" diff -rq "$TMP/demo-fresh/sunrise-residency" "$TMP/demo-stale/sunrise-residency"
expect_pass "fiction scan: the real fixtures are fictitious" python3 tools/ci/check_fixtures_fiction.py
expect_pass "fiction scan: the real generator source is deterministic" python3 tools/ci/check_fixtures_fiction.py --source-dir packages/api-mocks/seed
fiction_case() { # slug json-of-one-record
  mkdir -p "$TMP/fiction-$1"; cp "$FIX/fiction-allowlist.json" "$TMP/fiction-$1/"
  printf '{"society_id":"s","items":[%s]}\n' "$2" >"$TMP/fiction-$1/units.json"
}
fiction_case phone '{"phone_e164":"+91'"9$(printf '%09d' 123456789)"'"}'
fiction_case email '{"email":"a@'"gmail"'.com"}'
fiction_case digits '{"note":"'"$(printf '%012d' 123456789012)"'"}'
fiction_case ifsc '{"ifsc":"'"HDFC"'0123456"}'
fiction_case pan '{"pan":"'"ABCDE"'1234F"}'
fiction_case url '{"note":"see '"https"'://'"real"'-bank.com/pay"}'
fiction_case token '{"note":"'"$(printf 'z%.0s' $(seq 1 40))"'"}'
fiction_case name '{"billing_party_name":"'"Not A Person"'"}'
expect_fail_with "fiction scan: a real-form mobile number" "phone is not the impossible form" python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-phone"
expect_fail_with "fiction scan: an email outside example.invalid" "email outside the reserved domain" python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-email"
expect_fail_with "fiction scan: a long digit run" "a run of [0-9]+ digits" python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-digits"
expect_fail_with "fiction scan: a real-form IFSC" "ifsc code that is not the impossible form" python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-ifsc"
expect_fail_with "fiction scan: a real-form PAN" "pan that is not the impossible form" python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-pan"
expect_fail_with "fiction scan: a web address outside the reserved names" "web address" python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-url"
expect_fail_with "fiction scan: a token-like string" "token-like" python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-token"
expect_fail_with "fiction scan: a name that is not a person of the society" "is not a person of this society" python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-name"
fiction_case lower '{"note":"'"hdfc"'0001234"}'
fiction_case dotted '{"note":"call '"98765"'.'"43210"'"}'
fiction_case pincode '{"pincode":"'"56"'0001"}'
expect_fail_with "fiction scan: a bank code in lower case" "ifsc code that is not the impossible form" python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-lower"
expect_fail_with "fiction scan: a digit run split by dots" "a run of [0-9]+ digits" python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-dotted"
expect_fail_with "fiction scan: a pincode that is not 000000" "pincode that is not the impossible form" python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-pincode"
mkdir -p "$TMP/fiction-denied"
printf '{"given_names":["Asha"],"family_names":["Rao"],"denied_names":["Asha Rao"]}\n' >"$TMP/fiction-denied/fiction-allowlist.json"
printf '{"society_id":"s","items":[{"full_name":"Asha Rao"}]}\n' >"$TMP/fiction-denied/people.json"
expect_fail_with "fiction scan: the name of a denied public figure" "denied list" python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-denied"
mkdir -p "$TMP/fiction-narration"; cp "$FIX/fiction-allowlist.json" "$TMP/fiction-narration/"
printf '{"society_id":"s","items":[{"full_name":"Asha Rao"}]}\n' >"$TMP/fiction-narration/people.json"
printf '{"society_id":"s","items":[{"narration":"NEFT/000000100000/A-1/%s"}]}\n' "SOME STRANGER" >"$TMP/fiction-narration/statement-lines.json"
expect_fail_with "fiction scan: a stranger's name in a bank narration" "bank narration" python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-narration"
mkdir -p "$TMP/fiction-noallow"; printf '{"society_id":"s","items":[]}\n' >"$TMP/fiction-noallow/units.json"
expect_exit "fiction scan: a missing allow list fails closed" 2 python3 tools/ci/check_fixtures_fiction.py "$TMP/fiction-noallow"
for call in "Math.random()" "Date.now()" "new Date()" "performance.now()" "crypto.randomUUID()" "process.hrtime()"; do
  slug=$(printf '%s' "$call" | tr -c 'A-Za-z' '-')
  mkdir -p "$TMP/clock-$slug"; printf 'export const x = %s;\n' "$call" >"$TMP/clock-$slug/a.ts"
  expect_fail_with "generator source: $call is refused" "reads the clock" python3 tools/ci/check_fixtures_fiction.py --source-dir "$TMP/clock-$slug"
done
mkdir -p "$TMP/clock-comment"; printf '// Date.now() is never used here\nexport const x = 1;\n' >"$TMP/clock-comment/a.ts"
for form in 'Date .now()' 'Math["random"]()' 'new Intl.DateTimeFormat()' 'const { randomBytes } = require("node:crypto")' 'process["hrtime"]()'; do
  slug=$(printf '%s' "$form" | tr -c 'A-Za-z' '-'); mkdir -p "$TMP/clock2-$slug"; printf 'export const x = %s;\n' "$form" >"$TMP/clock2-$slug/a.ts"
  expect_fail_with "generator source: $form is refused" "reads the clock" python3 tools/ci/check_fixtures_fiction.py --source-dir "$TMP/clock2-$slug"
done
mkdir -p "$TMP/mock-path/web/app"; printf 'import d from "../../../packages/api-mocks/fixtures/sunrise-residency/invoices.json";\n' >"$TMP/mock-path/web/app/page.tsx"
expect_fail_with "mock guard: app code reaching the demo fixtures by a path" "reaches into the mock package" python3 tools/ci/check_no_mock_service_worker.py "$TMP/mock-path"
expect_pass "generator source: a comment that names a clock call is fine" python3 tools/ci/check_fixtures_fiction.py --source-dir "$TMP/clock-comment"
mkdir -p "$TMP/seed-noval"
expect_exit "seed-demo: an unknown shape is refused and writes nothing" 2 node packages/api-mocks/scripts/seed-demo.ts --shape nope --out "$TMP/seed-noval"
expect_pass "seed-demo: the refused run wrote no file" bash -c '[ -z "$(ls -A "$1")" ]' _ "$TMP/seed-noval"
expect_exit "seed-demo: a flag with no value is refused" 2 node packages/api-mocks/scripts/seed-demo.ts --out

# 3e. Docker files (W1-S0-03): the real files pass, and each rule fails on a bad sample made from a copy of the real files.
expect_pass "docker files: the real repository is clean" python3 tools/ci/check_infra_docker.py "$ROOT"
python3 - "$ROOT" "$TMP" <<'PY'
import os, re, shutil, sys
root, tmp = sys.argv[1:3]
def make(name, compose=lambda s: s, dockerfile=lambda s: s, dockerignore=lambda s: s):
    base = os.path.join(tmp, "docker-" + name)
    os.makedirs(os.path.join(base, "infra", "docker", "api"))
    for rel, fn in (("infra/docker/docker-compose.yml", compose), ("infra/docker/api/Dockerfile", dockerfile), (".dockerignore", dockerignore)):
        text = open(os.path.join(root, rel), encoding="utf-8").read()
        with open(os.path.join(base, rel), "w", encoding="utf-8") as fh:
            fh.write(fn(text))
make("nodigest", compose=lambda s: re.sub(r"@sha256:[0-9a-f]{64}", "", s, count=1))
make("latest", compose=lambda s: s.replace("postgres:16.15-trixie", "postgres:" + "late" + "st"))
make("port", compose=lambda s: s.replace('"127.0.0.1:${APP_DB_PORT:-5432}:5432"', '"5432:5432"'))
make("password", compose=lambda s: s.replace("${APP_DB_PASSWORD:?set APP_DB_PASSWORD in .env (see .env.example)}", "hunter" + "2"))
make("privileged", compose=lambda s: s.replace("  mail:\n", "  mail:\n    privileged: true\n", 1))
make("socket", compose=lambda s: s.replace("  mail:\n", "  mail:\n    volumes:\n      - /var/run/docker.sock:/var/run/docker.sock\n", 1))
make("root", dockerfile=lambda s: s.replace("USER 10001\n", ""))
make("adds", dockerfile=lambda s: s.replace("WORKDIR /app/backend\nCOPY backend/pyproject.toml", "ADD https://example.invalid/x /x\nWORKDIR /app/backend\nCOPY backend/pyproject.toml", 1))
make("fromdigest", dockerfile=lambda s: re.sub(r"(FROM python:[^ @]+)@sha256:[0-9a-f]{64}( AS runtime)", r"\1\2", s))
make("envignore", dockerignore=lambda s: "\n".join(l for l in s.splitlines() if ".env" not in l) + "\n")
make("nestedenv", dockerignore=lambda s: "\n".join(l for l in s.splitlines() if "**/" not in l or ".env" not in l) + "\n")
# Dependabot: a copy without the docker entries.
text = open(os.path.join(root, ".github", "dependabot.yml"), encoding="utf-8").read()
head, *blocks = re.split(r"(?m)^(?=  - package-ecosystem:)", text)
kept = [b for b in blocks if not re.match(r"\s*- package-ecosystem: \"docker", b)]
with open(os.path.join(tmp, "dependabot-no-docker.yml"), "w", encoding="utf-8") as fh:
    fh.write(head + "".join(kept))
# Dependabot ignore rules: copies of the real file with one rule removed or wrong.
def dependabot(name, change):
    with open(os.path.join(tmp, "dependabot-" + name + ".yml"), "w", encoding="utf-8") as fh:
        fh.write(change(text))
def drop_rule(dependency):
    return lambda s: re.sub(r"(?m)^    ignore:\n(?:      #[^\n]*\n)*      - dependency-name: \"" + dependency + r"\"\n        update-types: \[[^\n]*\]\n", "", s, count=1)
dependabot("no-python-ignore", drop_rule("python"))
dependabot("no-postgres-ignore", drop_rule("postgres"))
dependabot("postgres-minor", lambda s: s.replace('update-types: ["version-update:semver-major"]', 'update-types: ["version-update:semver-major", "version-update:semver-minor"]', 1))
dependabot("bare-rule", lambda s: s.replace('        update-types: ["version-update:semver-major"]\n', "", 1))
dependabot("flow-bare", lambda s: s.replace('  - package-ecosystem: "github-actions"\n    directory: "/"\n', '  - package-ecosystem: "github-actions"\n    directory: "/"\n    ignore: [{dependency-name: "*"}]\n', 1))
dependabot("wildcard-patch", lambda s: s.replace('  - package-ecosystem: "github-actions"\n    directory: "/"\n', '  - package-ecosystem: "github-actions"\n    directory: "/"\n    ignore:\n      - dependency-name: "*"\n        update-types: ["version-update:semver-patch"]\n', 1))
PY
expect_fail_with "docker files: an image without a digest" "not pinned by digest" python3 tools/ci/check_infra_docker.py "$TMP/docker-nodigest"
expect_fail_with "docker files: the latest tag" "uses the latest tag" python3 tools/ci/check_infra_docker.py "$TMP/docker-latest"
expect_fail_with "docker files: a port not bound to loopback" "not bound to 127.0.0.1" python3 tools/ci/check_infra_docker.py "$TMP/docker-port"
expect_fail_with "docker files: a literal password" "must come from the environment" python3 tools/ci/check_infra_docker.py "$TMP/docker-password"
expect_fail_with "docker files: privileged mode" "privileged mode is not allowed" python3 tools/ci/check_infra_docker.py "$TMP/docker-privileged"
expect_fail_with "docker files: the docker socket mounted" "docker socket is mounted" python3 tools/ci/check_infra_docker.py "$TMP/docker-socket"
expect_fail_with "docker files: an image running as root" "non-root USER" python3 tools/ci/check_infra_docker.py "$TMP/docker-root"
expect_fail_with "docker files: ADD of a URL" "ADD of a URL" python3 tools/ci/check_infra_docker.py "$TMP/docker-adds"
expect_fail_with "docker files: a base image without a digest" "not pinned by digest" python3 tools/ci/check_infra_docker.py "$TMP/docker-fromdigest"
expect_fail_with "docker files: .dockerignore without .env" "does not exclude nested .env" python3 tools/ci/check_infra_docker.py "$TMP/docker-envignore"
expect_fail_with "docker files: .dockerignore with root-only .env patterns" "does not exclude nested .env" python3 tools/ci/check_infra_docker.py "$TMP/docker-nestedenv"
mkdir -p "$TMP/docker-empty/infra/docker"
expect_exit "docker files: nothing to check fails closed" 2 python3 tools/ci/check_infra_docker.py "$TMP/docker-empty"
expect_pass "dependabot config: the real file covers docker and docker-compose" python3 tools/ci/check_dependabot.py .github/dependabot.yml
expect_fail_with "dependabot config: no docker entries" "no entry for docker" python3 tools/ci/check_dependabot.py "$TMP/dependabot-no-docker.yml"
expect_fail_with "dependabot config: no python ignore rule" "docker has no ignore rule for python" python3 tools/ci/check_dependabot.py "$TMP/dependabot-no-python-ignore.yml"
expect_fail_with "dependabot config: no postgres ignore rule" "docker-compose has no ignore rule for postgres" python3 tools/ci/check_dependabot.py "$TMP/dependabot-no-postgres-ignore.yml"
expect_fail_with "dependabot config: postgres minor updates ignored" "docker-compose ignore rule for postgres must not cover version-update:semver-minor" python3 tools/ci/check_dependabot.py "$TMP/dependabot-postgres-minor.yml"
expect_fail_with "dependabot config: an ignore rule without update-types" "has no update-types" python3 tools/ci/check_dependabot.py "$TMP/dependabot-bare-rule.yml"
expect_fail_with "dependabot config: a bare rule in flow style" "block list" python3 tools/ci/check_dependabot.py "$TMP/dependabot-flow-bare.yml"
expect_fail_with "dependabot config: a wildcard rule that ignores patch updates" "uses a wildcard" python3 tools/ci/check_dependabot.py "$TMP/dependabot-wildcard-patch.yml"

# 3f. Dev smoke workflow and vercel.json (W1-S0-03): the real files pass their structure tests, and each safety property fails on
#     a bad sample made from a copy of the real workflow.
expect_pass "dev-smoke: the real workflow and vercel.json pass their structure tests" python3 -m unittest tools.ci.test_dev_smoke_workflow
python3 - "$ROOT" "$TMP" <<'PY'
import os, sys
root, tmp = sys.argv[1:3]
text = open(os.path.join(root, ".github", "workflows", "dev-smoke.yml"), encoding="utf-8").read()
def write(name, body):
    with open(os.path.join(tmp, "dev-smoke-" + name + ".yml"), "w", encoding="utf-8") as fh:
        fh.write(body)
write("target", text.replace("on:\n  deployment_status:\n", "on:\n  deployment_status:\n  pull_request_" + "target:\n", 1))
write("secret", text.replace("DEPLOYMENT_URL: ${{ github.event.deployment_status.environment_url }}", "DEPLOYMENT_URL: ${{ github.event.deployment_status.environment_url }}\n          EXTRA: ${{ " + "secrets." + "TOKEN }}", 1))
write("action", text.replace("    steps:\n", "    steps:\n      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1\n", 1))
write("inline", text.replace('base="${target%/}"', 'base="${{ github.event.deployment_status.environment_url }}"', 1))
write("ignore", text.replace("set -euo pipefail", "set +" + "e", 1))
write("either", text.replace(" && startsWith(", " || startsWith(", 1))
write("nonoindex", text.replace("          grep -i -q '^x-robots-tag:.*noindex' headers.txt\n", "", 1))
write("anyscheme", text.replace('            *) echo "the address is not an https address"; exit 1 ;;\n', "            *) ;;\n", 1))
write("continue", text.replace("    timeout-minutes: 5\n", "    timeout-minutes: 5\n    continue-on-" + "error: true\n", 1))
write("write", text.replace("permissions:\n  contents: read\n\nconcurrency", "permissions:\n  contents: write\n\nconcurrency", 1))
write("anyone", text.replace(" && github.event.deployment_status.creator.login == 'vercel[bot]'", "", 1))
write("domain", text.replace("          set -euo pipefail\n", "          set -euo pipefail\n          echo https://example" + ".com\n", 1))
PY
smoke_bad() { env DEV_SMOKE_WORKFLOW_FILE="$TMP/dev-smoke-$1.yml" python3 -m unittest tools.ci.test_dev_smoke_workflow; }
expect_fail_with "dev-smoke: a pull_request_target trigger" "FAIL: test_w1_s0_03_it_runs_only_on_deployment_status" smoke_bad target
expect_fail_with "dev-smoke: a secret" "FAIL: test_w1_s0_03_it_uses_no_action_no_checkout_and_no_secret" smoke_bad secret
expect_fail_with "dev-smoke: an action or checkout" "FAIL: test_w1_s0_03_it_uses_no_action_no_checkout_and_no_secret" smoke_bad action
expect_fail_with "dev-smoke: event data inside the shell script" "FAIL: test_w1_s0_03_event_data_reaches_the_shell_only_through_env" smoke_bad inline
expect_fail_with "dev-smoke: errors that do not stop the script" "FAIL: test_w1_s0_03_each_broken_deployment_makes_the_job_fail" smoke_bad ignore
expect_fail_with "dev-smoke: the conditions joined by or" "FAIL: test_w1_s0_03_it_only_acts_on_a_finished_production_deployment_made_by_the_vercel_app" smoke_bad either
expect_fail_with "dev-smoke: the noindex check removed" "FAIL: test_w1_s0_03_each_broken_deployment_makes_the_job_fail" smoke_bad nonoindex
expect_fail_with "dev-smoke: a non-https address accepted" "FAIL: test_w1_s0_03_an_empty_or_non_https_or_user_info_address_is_refused_before_any_request" smoke_bad anyscheme
expect_fail_with "dev-smoke: continue-on-error" "FAIL: test_w1_s0_03_nothing_can_pass_by_ignoring_a_failure_and_the_job_is_short" smoke_bad continue
expect_fail_with "dev-smoke: write permission" "FAIL: test_w1_s0_03_permissions_are_read_only_at_workflow_and_job_level" smoke_bad write
expect_fail_with "dev-smoke: runs for any deployment creator" "FAIL: test_w1_s0_03_it_only_acts_on_a_finished_production_deployment_made_by_the_vercel_app" smoke_bad anyone
expect_fail_with "dev-smoke: a domain written in the file" "FAIL: test_w1_s0_03_no_address_or_domain_is_written" smoke_bad domain

# 4. Brand lint: the product name (read from the config at run time, never written in the repo) and a raw colour.
NAME=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['product']['name'])" "$BRAND_CONFIG/platform/brand.json")
for d in good name colour; do mkdir -p "$TMP/brand-$d/backend" "$TMP/brand-$d/web" "$TMP/brand-$d/packages"; done
printf 'x = 1\n' >"$TMP/brand-good/backend/x.py"
printf 'x = "%s"\n' "$NAME" >"$TMP/brand-name/backend/x.py"
printf 'a { color: #ff0000; }\n' >"$TMP/brand-colour/web/x.css"
expect_pass "brand lint good sample" inside "$TMP/brand-good" python3 "$BRAND_LINT" "$BRAND_CONFIG" backend web packages
expect_fail_with "brand lint: product name in code" "brand name in code" inside "$TMP/brand-name" python3 "$BRAND_LINT" "$BRAND_CONFIG" backend web packages
expect_fail_with "brand lint: raw colour in code" "raw colour value" inside "$TMP/brand-colour" python3 "$BRAND_LINT" "$BRAND_CONFIG" backend web packages

# 4b. Brand lint tightening (W1-S0-06): only the token build output folder is skipped, by exact path. A folder that is merely
#     named "generated" elsewhere is scanned, so a colour or the product name cannot hide there.
mkdir -p "$TMP/brand-gen-other/web/generated" "$TMP/brand-gen-other/backend" "$TMP/brand-gen-other/packages" \
  "$TMP/brand-gen-ok/packages/config/generated" "$TMP/brand-gen-ok/backend" "$TMP/brand-gen-ok/web"
printf 'a { color: #ff0000; }\n' >"$TMP/brand-gen-other/web/generated/x.css"
printf 'a { color: #ff0000; }\n' >"$TMP/brand-gen-ok/packages/config/generated/tokens.css"
expect_fail_with "brand lint: colour in a non-token generated folder" "raw colour value" inside "$TMP/brand-gen-other" python3 "$BRAND_LINT" "$BRAND_CONFIG" backend web packages
expect_pass "brand lint: token build output folder is skipped by exact path" inside "$TMP/brand-gen-ok" python3 "$BRAND_LINT" "$BRAND_CONFIG" backend web packages
for d in unreadable build dist coverage; do mkdir -p "$TMP/brand-$d/backend" "$TMP/brand-$d/web" "$TMP/brand-$d/packages"; done
printf 'x = 1\n\377\376 not utf-8\n' >"$TMP/brand-unreadable/backend/bad.py"
for d in build dist; do mkdir -p "$TMP/brand-$d/web/$d"; printf 'a { color: #ff0000; }\n' >"$TMP/brand-$d/web/$d/x.css"; done
mkdir -p "$TMP/brand-coverage/packages/x/coverage"; printf 'a { color: #ff0000; }\n' >"$TMP/brand-coverage/packages/x/coverage/x.css"
expect_fail_with "brand lint: a file that cannot be read is a violation" "cannot read file" inside "$TMP/brand-unreadable" python3 "$BRAND_LINT" "$BRAND_CONFIG" backend web packages
expect_fail_with "brand lint: a colour in a folder named build is found" "raw colour value" inside "$TMP/brand-build" python3 "$BRAND_LINT" "$BRAND_CONFIG" backend web packages
expect_fail_with "brand lint: a colour in a folder named dist is found" "raw colour value" inside "$TMP/brand-dist" python3 "$BRAND_LINT" "$BRAND_CONFIG" backend web packages
expect_fail_with "brand lint: a colour in a folder named coverage is found" "raw colour value" inside "$TMP/brand-coverage" python3 "$BRAND_LINT" "$BRAND_CONFIG" backend web packages
expect_pass "brand lint: the real tree is clean against the live config" inside "$ROOT" python3 "$BRAND_LINT" "$BRAND_CONFIG" backend web mobile packages

# 4c. Config checks (W1-S0-06): config/ must validate, and the committed token files must match what config/ builds.
expect_pass "config check: the real config/ validates" python3 "$ROOT/scripts/config/validate_config.py" "$ROOT/config"
cp -R "$ROOT/config" "$TMP/config-bad"
python3 - "$TMP/config-bad/platform/brand.json" <<'PY'
import json, sys
path = sys.argv[1]
data = json.load(open(path, encoding="utf-8"))
del data["product"]["short_name"]
json.dump(data, open(path, "w", encoding="utf-8"))
PY
expect_fail_with "config check: a required brand field is missing" "short_name.*required" python3 "$ROOT/scripts/config/validate_config.py" "$TMP/config-bad"
mkdir -p "$TMP/tokens-good"
expect_pass "tokens: build from the real config/" node "$ROOT/packages/config/scripts/build-tokens.ts" --config "$ROOT/config" --out "$TMP/tokens-good"
expect_pass "tokens: committed generated files match a fresh build" diff -rq -x schema-types.ts "$TMP/tokens-good" "$ROOT/packages/config/generated"
cp -R "$ROOT/config" "$TMP/config-stale"
python3 - "$TMP/config-stale/platform/theme.json" <<'PY'
import json, re, sys
path = sys.argv[1]
data = json.load(open(path, encoding="utf-8"))
done = False
def walk(node):
    global done
    items = node.items() if isinstance(node, dict) else enumerate(node) if isinstance(node, list) else ()
    for key, value in items:
        if done:
            return
        if isinstance(value, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", value):
            node[key] = "#123456" if value.lower() != "#123456" else "#654321"
            done = True
            return
        walk(value)
walk(data)
json.dump(data, open(path, "w", encoding="utf-8"))
PY
mkdir -p "$TMP/tokens-stale"
node "$ROOT/packages/config/scripts/build-tokens.ts" --config "$TMP/config-stale" --out "$TMP/tokens-stale" >/dev/null 2>&1
expect_fail_with "tokens: a changed theme colour makes the committed files stale" "differ" diff -rq -x schema-types.ts "$TMP/tokens-stale" "$ROOT/packages/config/generated"

# 5. Licences: the allow list rejects what it should (the real trees are checked by the licences job).
ALLOW=$ROOT/tools/ci/licences-allow.txt
printf '[{"Name":"a","Version":"1","License":"MIT"}]' >"$TMP/py-good.json"
printf '[{"Name":"gplpkg","Version":"1","License":"GPL-3.0-only"}]' >"$TMP/py-gpl.json"
printf '[{"Name":"mystery","Version":"1","License":"UNKNOWN"}]' >"$TMP/py-unknown.json"
printf '{"AGPL-3.0-only":[{"name":"agplpkg","versions":["1"]}]}' >"$TMP/js-agpl.json"
printf '[]' >"$TMP/py-empty.json"
expect_pass "licences good sample" python3 tools/ci/check_licences.py --allow "$ALLOW" --python-json "$TMP/py-good.json"
expect_fail_with "licences: GPL package (Python)" "gplpkg" python3 tools/ci/check_licences.py --allow "$ALLOW" --python-json "$TMP/py-gpl.json"
expect_fail_with "licences: AGPL package (JavaScript)" "agplpkg" python3 tools/ci/check_licences.py --allow "$ALLOW" --js-json "$TMP/js-agpl.json"
expect_fail_with "licences: unknown licence" "mystery" python3 tools/ci/check_licences.py --allow "$ALLOW" --python-json "$TMP/py-unknown.json"
expect_fail_with "licences: an empty list is refused" "refusing" python3 tools/ci/check_licences.py --allow "$ALLOW" --python-json "$TMP/py-empty.json"

# 6. gitleaks: a fake token built at run time in a temporary repository, and a wrong download checksum.
g_bad=$TMP/leak-bad; g_good=$TMP/leak-good
for d in "$g_bad" "$g_good"; do mkdir -p "$d"; git -C "$d" init -q; done
printf 'token = "%s"\n' "$(python3 -c "import secrets,string; print('ghp_' + ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(36)))")" >"$g_bad/settings.txt"
printf 'name = "not a secret"\n' >"$g_good/settings.txt"
for d in "$g_bad" "$g_good"; do git -C "$d" add -A && git -C "$d" -c user.name=ci-proof -c user.email=ci-proof@example.invalid -c commit.gpgsign=false commit -q -m "sample"; done
GL_CONFIG=$ROOT/tools/ci/gitleaks.toml
expect_pass "gitleaks good sample" inside "$g_good" "$GITLEAKS" git --redact --no-banner --exit-code 1 --config "$GL_CONFIG" .
expect_fail_with "gitleaks: a secret in history" "leaks found" inside "$g_bad" "$GITLEAKS" git --redact --no-banner --exit-code 1 --config "$GL_CONFIG" .
# A pull request must not be able to silence the scan: the explicit config wins over a repo-root .gitleaks.toml,
# and the gate refuses any change to the approved config and to the two approved ignore fingerprints.
g_rogue=$TMP/leak-rogue; mkdir -p "$g_rogue"; git -C "$g_rogue" init -q
cp "$g_bad/settings.txt" "$g_rogue/settings.txt"
printf '[extend]\nuseDefault = true\n[allowlist]\npaths = [".*"]\n' >"$g_rogue/.gitleaks.toml"
git -C "$g_rogue" add -A && git -C "$g_rogue" -c user.name=ci-proof -c user.email=ci-proof@example.invalid -c commit.gpgsign=false commit -q -m "sample"
expect_fail_with "gitleaks: a rogue root .gitleaks.toml does not silence it" "leaks found" inside "$g_rogue" "$GITLEAKS" git --redact --no-banner --exit-code 1 --config "$GL_CONFIG" .
gl_tree() { local d; d=$(mktemp -d "$TMP/gltree.XXXXXX"); mkdir -p "$d/tools/ci"; cp "$ROOT/tools/ci/gitleaks.toml" "$d/tools/ci/" 2>/dev/null; cp "$ROOT/.gitleaksignore" "$d/"; printf '%s\n' "$d"; }
expect_pass "gitleaks config gate (real repository)" bash tools/ci/check_gitleaks_config.sh
t=$(gl_tree); expect_pass "gitleaks config gate (approved files only)" bash tools/ci/check_gitleaks_config.sh "$t"
t=$(gl_tree); printf 'abcdef0123456789abcdef0123456789abcdef01:settings.txt:github-pat:1\n' >>"$t/.gitleaksignore"
expect_fail_with "gitleaks gate: an extra ignore fingerprint" "gitleaksignore" bash tools/ci/check_gitleaks_config.sh "$t"
t=$(gl_tree); printf '[allowlist]\npaths = [".*"]\n' >>"$t/tools/ci/gitleaks.toml"
expect_fail_with "gitleaks gate: a changed config" "gitleaks.toml" bash tools/ci/check_gitleaks_config.sh "$t"
t=$(gl_tree); : >"$t/tools/ci/gitleaks.toml"
expect_fail_with "gitleaks gate: an emptied config" "gitleaks.toml" bash tools/ci/check_gitleaks_config.sh "$t"
python3 - "$ROOT/tools/ci/gitleaks.sha256" "$TMP/wrong.sha256" <<'PY'
import sys
with open(sys.argv[1]) as src, open(sys.argv[2], "w") as dst:
    for line in src:
        dst.write("0" * 64 + line[64:])
PY
expect_fail_with "gitleaks download: a wrong checksum is rejected" "FAILED|did NOT match" env GITLEAKS_SHA_FILE="$TMP/wrong.sha256" bash tools/ci/install_gitleaks.sh "$TMP/gitleaks-wrong"

# 7. ci-gate: only all-success passes.
gate() { NEEDS_JSON=$1 python3 tools/ci/check_needs.py; }
expect_pass "ci-gate good sample: every job succeeded" gate '{"a":{"result":"success"},"b":{"result":"success"}}'
expect_fail_with "ci-gate: a job failed" "finished with result 'failure'" gate '{"a":{"result":"success"},"b":{"result":"failure"}}'
expect_fail_with "ci-gate: a job was skipped" "finished with result 'skipped'" gate '{"a":{"result":"success"},"b":{"result":"skipped"}}'
expect_fail_with "ci-gate: no dependencies at all" "no jobs" gate '{}'

echo
echo "Temporary folders were left in $TMP (this script deletes nothing)."
if [ "$failures" -eq 0 ]; then echo "All checks behaved as expected."; else echo "$failures check(s) did not behave as expected."; fi
exit $((failures > 0))
