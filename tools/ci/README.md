# Security checks (W1-S0-09)

These run in `.github/workflows/security.yml` on every pull request, every push to `main` and every Monday. The tools are
pinned with hashes in `requirements-security.txt` (all at least 7 days old). They are CI tools, not project dependencies.

## Install the tools locally

```bash
uv venv /tmp/sec-venv && uv pip install --python /tmp/sec-venv/bin/python --require-hashes -r tools/ci/requirements-security.txt
export PATH="/tmp/sec-venv/bin:$PATH"
```

## Run each check

| Check | Command |
| --- | --- |
| Semgrep project rules | `semgrep --config tools/semgrep/rules --metrics=off --disable-version-check --max-target-bytes 0 --error backend` |
| No way to silence or skip Semgrep except the one allowed line | `bash tools/ci/check_nosemgrep.sh` |
| Semgrep rule tests | `bash tools/ci/run-semgrep-tests.sh` |
| pip-audit | `uv export --project backend --locked --format requirements-txt --no-hashes --no-emit-project -o /tmp/req.txt && pip-audit --strict --no-deps --disable-pip -r /tmp/req.txt` |
| pnpm audit | `pnpm audit --audit-level=high` |
| zizmor (offline) | `zizmor --offline --persona pedantic .github` (workflows and the Dependabot config) |
| Lockfiles | `(cd backend && uv lock --check)`, `pnpm install --frozen-lockfile --ignore-scripts --ignore-pnpmfile`, `(cd tools/docs-site && npm ci --dry-run --ignore-scripts)` |
| Proof that each check fails on a bad sample | `bash tools/ci-proof/run.sh` (needs the network) |

## The six Semgrep rules

Rules are in `tools/semgrep/rules/`, their tests in `tools/semgrep/tests/` (`# ruleid:` marks a line that must be
flagged, `# ok:` a line that must not be). Only these six exist, taken from the W1-S0-09 ticket and Eng 44. Raw SQL is
allowed only under `alembic/versions/`; adding another approved file means editing that rule and getting `/cso --diff`.
The one allow-listed route is `/v1/health`, with an inline `# nosemgrep: route-without-require` comment.

## Every way to silence or skip a Semgrep finding, and what covers it

Read from `semgrep scan --help` (1.184.0) and tested in a scratch repository.

| Way to silence or skip | Covered by |
| --- | --- |
| `# nosem` or `# nosemgrep[: rule]` comments (also at the end of a line, any comment style) | `check_nosemgrep.sh` fails on any `nosem` in `backend/` except the `/health` line |
| `.semgrepignore` (only the one at the repository root is read; nested ones are ignored) | The gate requires the root file with exactly one pattern, `/backend/tests/`, and rejects nested files |
| Semgrep's default ignores: `tests/`, `test/`, `vendor/`, `build/`, `dist/`, `node_modules/` anywhere | A project `.semgrepignore` replaces them. `vendor/`, `build/` and `dist/` are proven scanned; only `backend/tests/` is skipped (database tests will hold raw SQL) |
| Files over 1 MB | `--max-target-bytes 0` in the job |
| Command-line options `--exclude`, `--exclude-rule`, `--include`, `--baseline-commit`, `--severity` | The gate fails if a workflow or the Makefile uses them on a `semgrep` line |
| Path exemptions inside a rule file | The raw-SQL exemption is anchored to `backend/alembic/versions/`; a nested folder is still flagged (proof row) |
| A tracked file that is also in `.gitignore` | Still scanned (tested) |
| Files Semgrep does not treat as Python: `.pyw` and other extensions. Extensionless scripts with a shebang and `.pyi` are scanned (tested) | Not covered; no such files are expected |
| A pull request that edits a rule, a rule test, the gate, the proof script or the workflow itself | **Not covered.** The checks run from the PR tree. Needs CODEOWNERS and branch protection (GitHub Pro) |
| Environment variables set in a workflow (for example `SEMGREP_RULES`) | **Not covered**, same reason: it is a workflow edit |

These rules are tripwires for known bad patterns, not a full review. They are name- and pattern-based and miss unusual spellings, so tests (such as the isolation suite) and `/cso --diff` stay the real controls. `backend/tests` is not scanned on purpose (database tests will contain raw SQL). The scan runs with `--max-target-bytes 0` so large files are not skipped silently.

## Claude Code deny rules

`.claude/settings.json` refuses to read `.env` files, keys, and credential files. `.env.example` stays readable. The
`Bash` entries are a speed bump, not a boundary: only the file `Read` rules are reliable.
