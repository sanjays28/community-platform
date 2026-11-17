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

# Main CI (W1-S0-02)

`.github/workflows/ci.yml` runs on every pull request and every push to `main`. Its jobs: `backend` (ruff, format check, mypy, pytest), `web` (frozen install, typecheck, eslint, vitest, `next build`), `openapi` (the generated contract matches its generator, then Redocly lint with zero errors and zero warnings), `config-check` (`scripts/config/validate_config.py config`), `tokens` (config package tests, then the token build must leave `packages/config/generated` unchanged), `gen-client` (api-client and api-mocks tests, then both generators must leave their `generated` folders unchanged, plus the mock service worker guard), `demo-data` (api-mocks tests, then `seed-demo` must leave `packages/api-mocks/fixtures` unchanged, the fiction scan of the fixtures and the determinism scan of the generator source), `openapi-breaking` (`check_openapi_breaking.sh`, see below), `brand-lint` (reads the live `config/`), `licences`, `gitleaks`, `ci-proof`, and `ci-gate`. `ci-gate` depends on all the others and fails if any of them failed, was skipped or was cancelled. When branch protection is available the required checks are `ci-gate`, `docs` and the seven `security.yml` jobs.

## New CI-only tools and why

None of these is shipped or a project dependency. All are installed only in CI, from releases at least 7 days old.

| Tool | Why | How it is pinned |
| --- | --- | --- |
| pyyaml, pip-licenses, prettytable, wcwidth, jsonschema and its four supporting packages (attrs, referencing, rpds-py, jsonschema-specifications) | pyyaml runs the API contract generator; pip-licenses lists Python licences for the licence check (prettytable and wcwidth are its dependencies); jsonschema runs `scripts/config/validate_config.py` (W1-S0-06) | `tools/ci/requirements-ci.txt`, with hashes |
| Redocly CLI 2.77.0 | lints the API contract (zero errors and warnings) | `tools/ci/redocly/pnpm-lock.yaml` (integrity hash), installed with `--frozen-lockfile` |
| gitleaks 8.30.1 | secret scan of the full history | release binary, SHA-256 checked against `tools/ci/gitleaks.sha256`. The scan runs with the explicit `tools/ci/gitleaks.toml` (a `.gitleaks.toml` elsewhere is ignored), and `check_gitleaks_config.sh` fails if that file or `.gitleaksignore` (exactly two approved fingerprints) changes |
| oasdiff v1.37.0 (W1-S0-04) | the breaking-change diff of the API contract (Eng 44 "OpenAPI diff") | release binary (Apache-2.0), SHA-256 checked against `tools/ci/oasdiff.sha256` by `install_oasdiff.sh`. v1.38.0 was only 2 days old when this was chosen; v1.37.0 was 8 days old |

## Licence allow list

`tools/ci/licences-allow.txt` follows Engineering 44 plus the founder's approvals of 16 November 2026. One rule per line with a reason. Anything not listed fails, and so does an unknown licence. The one named exception is the LGPL-3.0-or-later native library `@img/sharp-libvips-*` (Next.js image handling, unmodified, not redistributed); the lawyer confirms it before the pilot (legal checklist item 22). Production and development packages, JavaScript and Python, use the same list. The CI tools above are not checked: they are not part of the product.

## Run the unit tests and the main CI proof locally

```bash
python3 -m unittest discover -s tools/ci -p 'test_*.py'
bash tools/ci-proof/run-ci.sh   # needs the hashed CI venv on PATH, backend/.venv, node_modules, tools/ci/redocly/node_modules and gitleaks
```

`tools/ci-proof/run-ci.sh` shows each main CI check failing on a deliberately bad sample and passing on a good one. Fake secrets are built at run time and never committed. It deletes nothing: temporary folders are left for the runner to discard.

## Breaking-change check for the API contract (W1-S0-04)

`tools/ci/check_openapi_breaking.sh` runs in the `openapi-breaking` job and in the `ci-proof` rows. **From the merge of W1-S0-04, v1 changes are additive only, with no bypass and no allow list.** A real breaking change needs its own approved ticket. `docs/04-specs/api/openapi.yaml` is never edited by hand (the `openapi` job checks it against `generate_api_spec.py`).

On a pull request the base is the contract in `HEAD^` (the target branch tip of the merge checkout). On a push to `main` it is the commit before the push (`OPENAPI_BASE_SHA`, set from `github.event.before`, with the full history checked out), so a push of several commits is compared as a whole; an all-zero SHA (a new branch) means `HEAD^`, and a SHA that is not a full commit id or not in the checkout fails. Only "the contract did not exist on the base" passes without a comparison. A missing parent commit, a missing `oasdiff` or a missing severity file fails. Two checks always both run, and either one fails the script:

1. **`oasdiff breaking`** with `--fail-on WARN` and `--severity-levels tools/ci/oasdiff-severity.txt`. New endpoints and new optional fields pass. Removed or renamed endpoints and fields, type changes, a new required request field and (for now) an added response enum value fail. oasdiff reports many removals only at info level, so the committed severity file raises these eight to error: `api-operation-id-removed`, `api-schema-removed`, `response-optional-property-removed`, `response-optional-write-only-property-removed`, `response-required-write-only-property-removed`, `response-property-enum-value-removed`, `optional-response-header-removed` and `response-non-success-status-removed`. Facts that surprised us:
   - the file cannot hold comments (oasdiff rejects them: `invalid line #1`), so everything is explained here;
   - an unknown ID makes oasdiff exit 106 (`invalid rule id`), so a stale ID fails loudly after an upgrade;
   - the level words are `err`, `warn`, `info` and `none`.
2. **`check_deprecated_removals.py`**. Five more checks were tried and **dropped from the severity file**: `api-removed-with-deprecation`, `api-path-removed-with-deprecation`, `request-parameter-removed-with-deprecation`, `request-property-removed-with-deprecation` and `response-required-property-removed-with-deprecation`. oasdiff treats a removal after a deprecation with a passed `x-sunset` date as "sanctioned" and never reports it, whatever the severity file says (and its deprecation-days flags did not change that). Left alone, anyone could deprecate something with a past sunset date and remove it in the next pull request. So this script enforces the rule instead: anything marked `deprecated: true` in the base contract must still exist in the head contract. Deprecating stays allowed, removing never. Identity: an operation is its path plus HTTP method; a parameter is its operation plus where it is sent (`in`) plus its name; a property is the JSON pointer of its schema's `properties` map plus its name. Items reached through `$ref` count. A renamed or moved item counts as removed. A file that cannot be read or parsed fails (exit 2). Why only these three kinds: oasdiff sanctions a removal after a passed sunset date only for operations, paths, parameters and properties (the five `*-with-deprecation` checks, the only checks carrying the "sanctioned" guard in v1.37.0). Removing a schema, a response header, a response status or an enum value is never sanctioned, so the severity file and the default levels already fail it.

Every ID in the severity file needs a proof row: `tools/ci/make_breaking_samples.py` builds one-change copies of the real contract (13 removal cases, 8 cases that default levels already catch, and 5 pass cases: identical contract, added optional response field, added endpoint, added optional request field, operation marked deprecated but not removed) and `run-ci.sh` turns each into a row. `test_check_openapi_breaking.py` fails if the script stops passing `--severity-levels` or calling the deprecated-removals check, or if the file holds an ID without a sample. Run it locally with `bash tools/ci/install_oasdiff.sh /tmp/oasdiff`, `PATH=/tmp/oasdiff:$PATH bash tools/ci/check_openapi_breaking.sh` (needs `git`, `python3` with `pyyaml`).

## Demo data (W1-S0-05)

`make seed-demo` regenerates `packages/api-mocks/fixtures` (see its README). The `demo-data` job runs the api-mocks tests, regenerates the fixtures and fails if `git status` shows any difference, so the committed fixtures cannot drift from the generator. `check_fixtures_fiction.py` has two modes. With no argument it scans every string of every fixture file and fails on anything that could be real: a phone that is not `+91` followed by a number starting with 0, a mobile number of the real form, an email outside `example.invalid`, a run of ten or more digits (except the marked statement reference), an IFSC, PAN or GSTIN of the real form, a web address outside the reserved names, a token-like string, or a person name that is not a given name plus a family name of `fiction-allowlist.json`. With `--source-dir` it scans the generator source and fails on `Math.random`, `Date.now`, `new Date`, `performance.now`, `crypto.randomUUID`, `crypto.getRandomValues` or `process.hrtime`, so the output stays deterministic. A missing allow list or an unreadable file fails closed (exit 2). The scans look for patterns: they cannot prove a value is not real, which is why every generated value takes an impossible form by construction.

## Generated client and mocks (W1-S0-04)

`make gen-client` regenerates `packages/api-client/generated` (types and the operation table) and `packages/api-mocks/generated` (mock handler table and schemas) from the contract. The `gen-client` job runs both generators and fails if `git status` shows any difference, so a contract change without regeneration cannot merge. `check_no_mock_service_worker.py` fails if a `mockServiceWorker*` file sits under any `public` folder (any case), a `package.json` has an `msw.workerDirectory` entry (written by `msw init`), a `package.json` under `web/` or `mobile/` lists `@platform/api-mocks` or `msw` as anything but a dev dependency, a non-test source file under `web/` or `mobile/` imports them or calls `setupWorker(` or `serviceWorker.register(`, or a `package.json` cannot be parsed (fail closed). Mocks are for tests only and no service worker may ship.

## Known limits

- Brand lint reads the live `config/`. It skips only tool-managed folders (`node_modules`, `.venv`, `.next`, `__pycache__`, `.git`, `.expo`) and the token output at the exact path `packages/config/generated`. It fails on a file it cannot read. This is a deliberate difference from the starter copy, which skipped every folder named `generated`, `build`, `dist` or `coverage` and skipped unreadable files silently; it can only be stricter. It does not yet cover 2-character names, `.svg`/`.sh`/`.toml` files or named colours (follow-up).
- No PostgreSQL service container yet.
- `oasdiff` and the deprecated-removals check look at the structure of the contract, not at the `x-` extensions. Changing `x-scope`, `x-step-up`, `x-feature` or `x-projection` of an existing operation (which can weaken a security control) passes the breaking-change check. Closing this needs a rule for what counts as loosened, which is a decision for the founder and not in the specs yet (follow-up).
- The checks run from the pull request's own files, so a pull request can edit the severity file, the check scripts, `oasdiff.sha256` or the workflow. This is the limit already listed below for every check; it needs CODEOWNERS and branch protection (GitHub Pro).
- The `oasdiff` binary is pinned by hand and is not tracked by Dependabot (like gitleaks and uv). The severity file raises only the removal checks listed below; other info-level checks of `oasdiff` (tags, security scopes, constraint relaxations in requests, media types) are not raised.
- The breaking-change check compares the contract with the one in the parent commit (`HEAD^`, so the job checks out with `fetch-depth: 2`), not with a published release. There is no release yet.
- `config-check` and `tokens` run only the validator and the token build. They do not check that every colour in the web app comes from a token (brand lint covers raw colour values only).
- `ci-gate` only covers the jobs of `ci.yml`.
- `check_workspace_scripts.py` checks that the scripts exist, not what they do. A package that defines `typecheck` as `echo ok` would pass.
- The checks run from the pull request's own files, so a pull request can edit a rule, a gate or a workflow. This needs CODEOWNERS and branch protection (GitHub Pro) to close.
- The gitleaks and uv versions are pinned by hand and are not tracked by Dependabot. The pnpm version comes from `packageManager` without an integrity hash.
- `ci-proof` is part of `ci-gate` and uses the network (a web install, a gitleaks download, `next build`), so an outage of a package registry can turn the gate red.
- `ci-gate` has no `merge_group` trigger and `ci.yml` has no weekly schedule. Add them if a merge queue or a scheduled licence scan is wanted.
