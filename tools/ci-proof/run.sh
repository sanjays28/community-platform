#!/usr/bin/env bash
# Shows that every security check fails on a deliberately bad sample (and passes on a good one where that is
# deterministic). Prints a table and exits non-zero if any check did NOT behave as expected.
# Needs on PATH: semgrep, pip-audit, zizmor, uv, pnpm, npm, python3. Needs network for pip-audit and pnpm audit.
set -uo pipefail
cd "$(dirname "$0")/../.."
RULES=tools/semgrep/rules
SAMPLES=tools/ci-proof/samples
TMP=$(mktemp -d)
failures=0
printf '%-46s %-9s %s\n' "CHECK" "EXPECTED" "RESULT"
printf '%-46s %-9s %s\n' "-----" "--------" "------"

report() { # name expected verdict
  printf '%-46s %-9s %s\n' "$1" "$2" "$3"
  case "$3" in PASS*) ;; *) failures=$((failures + 1));; esac
}
expect_fail() { # name -- command...   (the command must exit non-zero)
  local name=$1; shift
  if "$@" >"$TMP/out" 2>&1; then report "$name" fails "NOT PROVEN (it passed the bad sample)"; else report "$name" fails PASS; fi
}
expect_fail_with() { # name pattern command...   (non-zero AND the output names the expected reason)
  local name=$1 pattern=$2; shift 2
  if "$@" >"$TMP/out" 2>&1; then report "$name" fails "NOT PROVEN (it passed the bad sample)"
  elif grep -q -- "$pattern" "$TMP/out"; then report "$name" fails PASS
  else report "$name" fails "NOT PROVEN (failed, but not for $pattern)"; fi
}
expect_pass() { # name -- command...
  local name=$1; shift
  if "$@" >"$TMP/out" 2>&1; then report "$name" passes PASS; else report "$name" passes "FAILED on the good sample"; fi
}
sg() { semgrep --config "$RULES" --metrics=off --disable-version-check --max-target-bytes 0 --error --quiet "$@"; }
ROOT=$PWD
new_tree() { # [bare] -> prints a fresh git-initialised mini repository (with the real .semgrepignore unless "bare")
  local d; d=$(mktemp -d "$TMP/tree.XXXXXX")
  mkdir -p "$d/backend/app" "$d/.github/workflows"
  if [ "${1:-}" != bare ] && [ -f .semgrepignore ]; then cp .semgrepignore "$d/.semgrepignore"; fi
  git -C "$d" init -q
  printf '%s\n' "$d"
}
sg_tree() { (cd "$1" && semgrep --config "$ROOT/$RULES" --metrics=off --disable-version-check --max-target-bytes 0 --error --quiet backend); }
gate() { bash "$ROOT/tools/ci/check_nosemgrep.sh" "$1"; }
setup_ok() { # name file -- report a setup problem instead of a misleading "not proven"
  [ -s "$2" ] && return 0
  report "$1" setup "SETUP FAILED ($2 was not created; network?)"
  return 1
}

# 1. Semgrep: one bad sample per rule, and good samples that must pass.
expect_fail_with "semgrep raw-sql-outside-approved-files" raw-sql-outside-approved-files sg "$SAMPLES/bad_raw_sql.py"
expect_fail_with "semgrep set-without-local" set-without-local sg "$SAMPLES/bad_set_without_local.py"
expect_fail_with "semgrep set-config-not-local" set-config-not-local sg "$SAMPLES/bad_set_config.py"
expect_fail_with "semgrep route-without-require" route-without-require sg "$SAMPLES/bad_route.py"
expect_fail_with "semgrep float-with-money" float-with-money sg "$SAMPLES/bad_float_money.py"
expect_fail_with "semgrep bypassrls-or-disable-rls (migrations)" bypassrls-or-disable-rls-in-migrations sg "$SAMPLES/alembic/bad_migration.py"
expect_pass "semgrep good app sample" sg "$SAMPLES/good_app.py"

# 2. pip-audit: a requirements file pinning an old, known-vulnerable package (generated here, not committed).
printf 'requests==2.19.1\n' >"$TMP/vulnerable-requirements.txt"
expect_fail_with "pip-audit (known-vulnerable pin)" "known vulnerabilit" pip-audit --strict --no-deps --disable-pip -r "$TMP/vulnerable-requirements.txt"

# 3. pnpm audit: a temporary project that depends on an old, known-vulnerable package.
mkdir -p "$TMP/pnpm-vuln"
printf '{"name":"proof","version":"1.0.0","private":true,"dependencies":{"lodash":"4.17.15"}}\n' >"$TMP/pnpm-vuln/package.json"
( cd "$TMP/pnpm-vuln" && pnpm install --lockfile-only --ignore-scripts >"$TMP/pnpm-install.log" 2>&1 )
if setup_ok "pnpm audit (known-vulnerable package)" "$TMP/pnpm-vuln/pnpm-lock.yaml"; then
  expect_fail_with "pnpm audit (known-vulnerable package)" "vulnerabilities found" bash -c "cd '$TMP/pnpm-vuln' && pnpm audit --audit-level=high"
fi

# 4. zizmor: a bad workflow (outside .github/) must fail, a good one and the real workflows must pass.
expect_fail_with "zizmor (bad workflow)" "unpinned-uses" zizmor --offline --persona pedantic tools/ci-proof/workflows/bad.yml
expect_pass "zizmor (good workflow)" zizmor --offline --persona pedantic tools/ci-proof/workflows/good.yml
expect_pass "zizmor (this repository's .github folder)" zizmor --offline --persona pedantic .github

# 5. Lockfile checks: a manifest changed without updating its lockfile must fail.
mkdir -p "$TMP/uv-stale"
cp backend/pyproject.toml backend/uv.lock "$TMP/uv-stale/"
python3 - "$TMP/uv-stale/pyproject.toml" <<'PY'
import sys
p = sys.argv[1]
s = open(p).read()
# add a dependency without touching uv.lock, whatever the current versions are
open(p, "w").write(s.replace("dependencies = [", 'dependencies = [\n    "toolz>=0.12",', 1))
PY
expect_pass "uv lock --check (real backend lockfile)" bash -c "cd backend && uv lock --check"
expect_fail_with "uv lock --check (stale lockfile)" "needs to be updated" bash -c "cd '$TMP/uv-stale' && uv lock --check"

mkdir -p "$TMP/pnpm-stale"
printf '{"name":"proof","version":"1.0.0","private":true}\n' >"$TMP/pnpm-stale/package.json"
( cd "$TMP/pnpm-stale" && pnpm install --lockfile-only --ignore-scripts >/dev/null 2>&1 )
pnpm_stale_ready=0; setup_ok "pnpm --frozen-lockfile (stale lockfile)" "$TMP/pnpm-stale/pnpm-lock.yaml" && pnpm_stale_ready=1
printf '{"name":"proof","version":"1.0.0","private":true,"dependencies":{"left-pad":"1.3.0"}}\n' >"$TMP/pnpm-stale/package.json"
[ "$pnpm_stale_ready" = 1 ] && expect_fail_with "pnpm --frozen-lockfile (stale lockfile)" "ERR_PNPM_OUTDATED_LOCKFILE" bash -c "cd '$TMP/pnpm-stale' && pnpm install --frozen-lockfile --ignore-scripts --ignore-pnpmfile"

mkdir -p "$TMP/npm-stale"
printf '{"name":"proof","version":"1.0.0","private":true}\n' >"$TMP/npm-stale/package.json"
( cd "$TMP/npm-stale" && npm install --package-lock-only --ignore-scripts >/dev/null 2>&1 )
npm_stale_ready=0; setup_ok "npm ci (stale lockfile)" "$TMP/npm-stale/package-lock.json" && npm_stale_ready=1
printf '{"name":"proof","version":"1.0.0","private":true,"dependencies":{"left-pad":"1.3.0"}}\n' >"$TMP/npm-stale/package.json"
[ "$npm_stale_ready" = 1 ] && expect_fail_with "npm ci (stale lockfile)" "in sync" bash -c "cd '$TMP/npm-stale' && npm ci --dry-run --ignore-scripts"

# 5b. Suppression gate: every way to silence Semgrep that a pull request could add must be caught.
expect_pass "suppression gate (real repository)" bash tools/ci/check_nosemgrep.sh
t=$(new_tree); mkdir -p "$t/backend/app/modules/plt"; cp backend/app/modules/plt/router.py "$t/backend/app/modules/plt/"
expect_pass "suppression gate (only the allowed /health line)" gate "$t"
t=$(new_tree); printf '# nosem\n@router.get("/x")\ndef x():\n    return {}\n' >"$t/backend/app/r.py"
expect_fail_with "suppression gate (# nosem shorthand)" "Unexpected suppression" gate "$t"
t=$(new_tree); printf '# nosemgrep: raw-sql-outside-approved-files\nQ = 1\n' >"$t/backend/app/r.py"
expect_fail_with "suppression gate (# nosemgrep: rule id)" "Unexpected suppression" gate "$t"
t=$(new_tree); printf 'x = text("SELECT 1")  # nosem\n' >"$t/backend/app/r.py"
expect_fail_with "suppression gate (end-of-line # nosem)" "Unexpected suppression" gate "$t"
t=$(new_tree bare)
expect_fail_with "suppression gate (.semgrepignore missing)" "semgrepignore" gate "$t"
t=$(new_tree); printf '/backend/app/\n' >>"$t/.semgrepignore"
expect_fail_with "suppression gate (.semgrepignore extra pattern)" "semgrepignore" gate "$t"
t=$(new_tree); printf '*\n' >"$t/backend/app/.semgrepignore"
expect_fail_with "suppression gate (nested .semgrepignore)" "semgrepignore" gate "$t"
t=$(new_tree); printf 'jobs:\n  s:\n    steps:\n      - run: semgrep --config rules --exclude-rule raw-sql-outside-approved-files backend\n' >"$t/.github/workflows/x.yml"
expect_fail_with "suppression gate (semgrep --exclude-rule in a workflow)" "forbidden semgrep option" gate "$t"

# 5c. Semgrep skips tests/, test/, vendor/, build/, dist/ and node_modules/ by default; the project .semgrepignore
#     replaces those defaults, so application code in vendor/, build/ or dist/ is still scanned.
t=$(new_tree); for d in vendor build dist; do mkdir -p "$t/backend/app/$d"; cp "$SAMPLES/bad_raw_sql.py" "$t/backend/app/$d/m.py"; done
for d in vendor build dist; do
  expect_fail_with "semgrep scans backend/app/$d/ (project .semgrepignore)" "app/$d/m.py" sg_tree "$t"
done

# 5d. Only backend/alembic/versions/ may hold raw SQL, not a nested alembic/versions folder anywhere.
t=$(new_tree); mkdir -p "$t/backend/alembic/versions"; cp "$SAMPLES/alembic/versions/good_migration.py" "$t/backend/alembic/versions/"
expect_pass "raw SQL allowed in backend/alembic/versions" sg_tree "$t"
t=$(new_tree); mkdir -p "$t/backend/app/x/alembic/versions"; cp "$SAMPLES/bad_nested_alembic_sql.py" "$t/backend/app/x/alembic/versions/"
expect_fail_with "raw SQL flagged in a nested alembic/versions" "raw-sql-outside-approved-files" sg_tree "$t"

# 6. Dependabot config: a copy without the uv entry must fail.
sed 's/package-ecosystem: "uv"/package-ecosystem: "pip"/' .github/dependabot.yml >"$TMP/dependabot-missing-uv.yml"
expect_pass "dependabot config (real file)" python3 tools/ci/check_dependabot.py .github/dependabot.yml
expect_fail_with "dependabot config (uv entry missing)" "no entry for uv" python3 tools/ci/check_dependabot.py "$TMP/dependabot-missing-uv.yml"

# 7. Claude Code deny rules: an empty deny list, or one that blocks .env.example, must fail.
printf '{"permissions":{"deny":[]}}\n' >"$TMP/settings-empty.json"
printf '{"permissions":{"deny":["Read(**/.env*)"]}}\n' >"$TMP/settings-blocks-example.json"
expect_pass "claude settings deny rules (real file)" python3 tools/ci/check_claude_settings.py .claude/settings.json
expect_fail_with "claude settings (empty deny list)" "missing deny rule" python3 tools/ci/check_claude_settings.py "$TMP/settings-empty.json"
expect_fail_with "claude settings (blocks .env.example)" "would also block" python3 tools/ci/check_claude_settings.py "$TMP/settings-blocks-example.json"

echo
if [ "$failures" -eq 0 ]; then echo "All checks behaved as expected."; else echo "$failures check(s) did not behave as expected."; fi
exit $((failures > 0))
