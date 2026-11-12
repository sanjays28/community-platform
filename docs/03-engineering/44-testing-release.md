# 44. Testing, quality and release

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 44. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

## 44.1 Test layers

| Layer | Tool | What it covers | Where it runs |
| --- | --- | --- | --- |
| Static checks | Ruff, mypy or Pyright, ESLint, TypeScript compiler, import-linter | Style, types, module boundaries | Every commit |
| Unit tests | pytest; Vitest | Business rules in services, helpers, components | Every commit |
| Property tests | Hypothesis | Ledger invariants: every entry balances; balances equal the sum of postings; allocations never exceed payments; reversals restore balances | Every commit (FIN) |
| API tests | pytest with HTTPX against a real PostgreSQL (testcontainers) | Endpoints, permissions, error codes, idempotency | Every commit |
| Isolation tests | pytest | Two societies; every endpoint must hide the other's records (AT-PLT-03); pooled transactions start with an empty context (AT-PLT-25); workers stay in the job's society (AT-PLT-26) | Every commit, release gate |
| Own-record tests | pytest, generated from `x-scope` | Inside one society, `O` holders see only their own unit, claims and tickets; files follow their owning record (AT-PLT-20, AT-PLT-22) | Every commit, release gate |
| Block-scope tests | pytest, generated from `x-scope` | Block A's representative gets 403 or an empty list for Block B on every `block_or_all` and `block_own_or_all` operation; no `fin.*` operation outside the three collection ones is reachable by a block role; collection projections contain only allowlisted fields (AT-RES-03, AT-RES-04, AT-FIN-39, AT-FIN-41, AT-FIN-42) | Every commit, release gate |
| Database security checks | pytest against a migrated test database (ported from `docs/04-specs/schema/schema-checks.sql`) | No `BYPASSRLS` roles; grants match their class; `xt` functions pinned and granted as listed; partitions not granted; append-only including `TRUNCATE` (ADR-0008) | Every pull request touching migrations |
| Step-up and second factor | pytest, generated from `x-step-up` | Every marked operation refuses without a fresh step-up; members who require a second factor cannot finish sign-in without it (AT-PLT-05, AT-PLT-17) | Every pull request |
| Contract check | OpenAPI diff | No breaking change inside v1 (removed or renamed fields fail) | Every pull request |
| Contract lint | Redocly CLI with `docs/04-specs/api/redocly.yaml` | Valid OpenAPI, zero warnings | Every pull request |
| Config check | `scripts/config/validate_config.py config --openapi docs/04-specs/api/openapi.yaml` | Schemas, cross-file rules, WCAG contrast for every theme and partner, assets present (ADR-0005) | Every pull request |
| Feature-off suite | Generated from `x-feature` in the contract (AT-PLT-13) | Every switched-off feature is refused on every entry point; webhooks still recorded | Every pull request |
| Docs site | `python3 tools/docs-site/check_docs.py` and `mkdocs build --strict` (on documentation changes) | Every file in `docs/` is indexed and reachable; no broken links | Every pull request touching docs |
| Security static analysis | Semgrep CE with project rules (raw SQL outside approved files, `SET` without `LOCAL`, `set_config(..., false)`, routes without `require(`, `float` with money, `BYPASSRLS` or `disable row level security` in migrations) | Mistakes AI assistants make plausibly | Every pull request |
| Dependency audit | `pip-audit`, `pnpm audit` (fail on critical; high within 7 days) | Known vulnerable packages | Every pull request and weekly |
| Workflow audit | zizmor on `.github/workflows` | Unpinned Actions, broad permissions, injection in workflow expressions | Every pull request touching workflows |
| Infrastructure scan | Checkov or Trivy config scan on `infra/` | Public buckets, open security groups, unencrypted storage | Every pull request touching `infra/` (from sprint 13) |
| Brand lint | `scripts/config/brand_lint.py config backend web mobile packages` | No product name and no raw colour values in code | Every pull request |
| Dependency licences | `pip-licenses` and `license-checker` (or the pnpm equivalent) against an allow list (MIT, BSD, Apache 2.0, ISC, MPL 2.0 by review) | No GPL, AGPL or unknown licence enters the product without the founder's written approval | Every pull request |
| Token freshness | `make tokens` then `git diff --exit-code packages/config/generated` | Generated tokens match `theme.json` | Every pull request |
| End-to-end | Playwright (web), Maestro (mobile) | Journeys in section 26 | Nightly and before release |
| Load and failure | k6 or Locust; failure drills | Section 42.5 | Before each wave release |
| Accessibility | axe in Playwright | Contrast, labels, keyboard use | Nightly |

## 44.2 Test data

- Factories create societies, units, residents and ledgers in a few lines, so every test sets up its own data.
- A seed script builds demo societies (60, 200 and 500 units) with a year of history for local work and demos.
- No real resident data is ever copied to local, dev or staging.

## 44.3 Coverage expectations

- FIN, `core/auth`, `core/tenancy` and `core/permissions`: every business rule and acceptance criterion has a named test; line coverage at least 90%.
- Other modules: every acceptance criterion in the module section has a test; line coverage at least 75%.
- Coverage is a floor, not the goal; reviewers check that tests assert behaviour, not just run code.

## 44.4 Definition of done (for any requirement)

1. Code follows sections 38 to 41, passes all static checks.
2. Every acceptance criterion of the requirement has a passing test named with the requirement ID.
3. Permissions, audit events, notifications and translations are in place where the module section asks for them.
4. OpenAPI documentation updated; API client regenerated; no breaking change inside v1.
5. Migrations follow expand then contract; tested on a copy of staging data.
6. Loading, empty and error states built on every new screen.
7. Reviewed as `docs/05-delivery/gstack-operating-model.md` section 5 requires (founder decision FD-3): `/review` and green automated checks always; `/cso --diff` for sensitive paths; independent human review before merge for the critical components listed there. The founder approves every merge.
8. Feature flag in place if the feature is not ready for all societies.
9. Release note written in plain language for committees.

## 44.5 Release process

- Two-week release train for web and backend; mobile store releases every four weeks; hotfix path for gate and payment issues.
- Every release has a checklist (section 43 gates, test results, migrations, rollback plan) signed off in the release pull request.
- Pilot societies receive features first through flags; general release after one billing cycle without severity-one issues.
