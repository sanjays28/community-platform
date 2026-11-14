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
| Only the one allowed `nosemgrep` | `bash tools/ci/check_nosemgrep.sh backend` |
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
The one allow-listed route is `/v1/health`, with an inline `# nosemgrep: route-without-require` comment; `tools/ci/check_nosemgrep.sh` fails the build on any other `nosemgrep` or on a `.semgrepignore` file.

These rules are tripwires for known bad patterns, not a full review. They are name- and pattern-based and miss unusual spellings, so tests (such as the isolation suite) and `/cso --diff` stay the real controls. Semgrep skips `tests/` folders by default, so `backend/tests` is not scanned (intended: database tests will contain raw SQL). The scan runs with `--max-target-bytes 0` so large files are not skipped silently.

## Claude Code deny rules

`.claude/settings.json` refuses to read `.env` files, keys, and credential files. `.env.example` stays readable. The
`Bash` entries are a speed bump, not a boundary: only the file `Read` rules are reliable.
