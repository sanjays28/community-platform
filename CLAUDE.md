# CommunityOS: rules for Claude Code and gstack

**No regression and no breaking change is allowed.** Existing behaviour, tests, API fields, migrations and ledger data must keep working. If a task seems to require breaking something, stop and ask the founder.

CommunityOS is an apartment and residents' association management platform for India (Bengaluru first): billing and collections with a double-entry ledger, resident communication, helpdesk, and later gate, facilities, governance, IoT and marketplace. The founder (Sanjay) is a frontend developer and the only human engineer; gstack skills act as the engineering team. Money and resident privacy are at stake in every change.

## 1. Where everything is

Start at `docs/00-index.md`. Short map:

| Need | Read |
| --- | --- |
| What to build and why | `docs/01-product/` (BRD and PRD, modules in `docs/01-product/modules/`) |
| Business plan, roadmap, open decisions | `docs/02-business/` |
| How to build (stack, structure, conventions) | `docs/03-engineering/` |
| Exact contract: accounting rules, state machines, permissions, schema, API, screens, templates, reports, tests | `docs/04-specs/` |
| What to do next, how to work, decisions | `docs/05-delivery/` (backlog, gstack operating model, ADRs, checklists) |
| Running it | `docs/06-operations/` |
| Security, privacy, legal | `docs/07-security-compliance/` |
| Archived online documents (BRD and PRD lifecycle, architecture review, early PRD, diagrams) | `docs/10-online-documents/` (read-only mirrors) |
| Why things were decided: brainstorms, research, evaluations, parked ideas | `docs/09-discussions/` (background only; never build a parked idea without a new decision) |

**Precedence when documents disagree** (ADR-0001): ADRs, then `docs/04-specs`, then `docs/03-engineering`, then `docs/01-product` and `docs/02-business`, then `docs/03-engineering/architecture-spec-v1.md`, then `docs/09-discussions/` (background only). Mention any conflict you find in your summary; never resolve it silently.

## 2. How to work

1. Work on one ticket from `docs/05-delivery/backlog/wave-1.md` at a time. Check it is Ready (`docs/05-delivery/definition-of-ready-and-done.md`).
2. Specs are the contract. If a needed rule, field, screen detail or endpoint is missing, **stop and ask**. Do not invent business rules, accounting entries, tax logic or legal wording.
3. Plan first and show the plan. Then write tests first, named with requirement or acceptance IDs (for example `test_fin_04_creator_cannot_approve_own_run`, `AT-FIN-10`).
4. Run lint, type checks and the full test suite before saying a task is done. Show the results and list every changed file.
5. Keep changes small and inside the ticket's scope. No unrelated refactors.

## 3. Non-negotiable engineering rules

**Configuration, brand and theme (all code; ADR-0005, `docs/04-specs/config/README.md`)**

- The product name is not final. Never write it (or any former name) in code, templates, tests, identifiers or commit-facing strings. Read it from `config/platform/brand.json` through `packages/config` (TypeScript) or `app/core/brand.py` (Python). `brand_lint.py` fails CI otherwise.
- Never write a raw colour, font, spacing or radius value in code. Use tokens generated from `config/platform/theme.json` (`make tokens`). Add a token to the config first if one is missing.
- Technical identifiers stay neutral forever: repository, packages (`@platform/*`), database, environment variables (`APP_`), cookies, queues, buckets, API paths. Error `type` URIs are relative (`/errors/{code}`).
- Plans, features, community types and languages come from `config/platform/*.json`. Check access to a feature only through `entitlements(society_id)`; never compare plan names or community types in code.
- **Feature control (ADR-0007, `docs/04-specs/platform/feature-control.md`):** every new module or capability is added to `features.json` first (dependencies, self-service, off behaviour, add-on). Every endpoint carries `x-feature` in the contract (null only for core) and the router enforces it before the capability check, in the order of `feature-control.md` section 9; a route without it must fail to start. The generated feature-off suite (AT-PLT-13) must stay green. Files, search, exports, jobs and notifications respect switches too; webhooks are never blocked. Background jobs check the feature per society before acting. Switching off hides, never deletes. Core (platform, ledger, security, audit, tenancy) is never switchable.
- Config, data or code: brand and theme are config; a society's own name, logo and rules are data; ledger, permissions, tenancy and security are code and are never made configurable.

**Backend (Python, FastAPI, SQLAlchemy 2 async, Alembic, PostgreSQL 16)**

- Module layout and layer rules: `docs/03-engineering/38-repository-structure.md`. Routers are thin; business rules live in `service.py`; repositories touch only their own module's tables; modules talk only through service functions or events.
- Tenancy: every society-owned table has `society_id` and a row-level security policy. Requests set `app.society_id` per transaction with `SET LOCAL`. Never bypass, disable or weaken row-level security. Foreign society ids return 404. Database roles and cross-tenant paths: ADR-0008.
- Permissions: every endpoint declares its capability with `require(...)` (`docs/04-specs/permissions/capability-matrix.md`) and honours its `x-scope` and `x-step-up`. Maker-checker is enforced in services and by database checks: the creator never approves their own item.
- Money: integer paise (`bigint`, `_paise` suffix). Never `float`. Rates in basis points or paise per unit. Calculations follow `docs/04-specs/accounting/calculation-rules.md` with exact arithmetic and one rounding step.
- Ledger: postings only through `fin/posting.py`, one function per rule in `docs/04-specs/accounting/posting-rules.md`. Journal entries and lines, evidence, allocations, approvals and audit events are append-only (database triggers, `TRUNCATE` included); receipts only gain a void reference and a PDF once. Corrections are reversals or credit notes, never updates; one reversal per entry.
- Payments: claim, evidence, verification, allocation. A resident is never shown "paid" before verification. The platform never holds residents' money.
- Idempotency-Key on every money or messaging command; webhooks deduplicated on provider event id.
- External services only through `app/integrations/` interfaces and only from background jobs, with a fake provider for tests.
- Errors: RFC 9457 problem details with `code`, `request_id`, `errors[]` (`docs/04-specs/api/error-codes.md`).
- API contract: `docs/04-specs/api/openapi.yaml` is generated from `generate_api_spec.py`. Do not hand-edit the YAML. Inside v1, changes are additive only.
- Database: the target DDL is `docs/04-specs/schema/wave-1-schema.sql`. Migrations are expand then contract; never edit a merged migration.
- Never log personal data, tokens, secrets or full account numbers.

**Frontend (Next.js, TypeScript, Tailwind, shadcn/ui; Expo later)**

- Use only the generated API client (`packages/api-client`); regenerate after contract changes. Build against MSW mocks first (ADR-0003).
- TanStack Query for server data; React Hook Form with Zod for forms; components from `packages/ui` and tokens from `packages/config` (`docs/04-specs/design/design-system.md`).
- Every string through i18n keys; English first, Kannada must fit. Money via `<Money>`; statuses via `<StatusBadge>`.
- Every screen follows its spec in `docs/04-specs/screens/` and has loading, empty, error and permission states.

**Mobile (Expo, waves 2 and 3; ADR-0004)**

- Two apps, `mobile/resident` and `mobile/guard`, sharing `packages/mobile-core`, `api-client`, `i18n` and `ui` tokens. Rules: `docs/04-specs/mobile/mobile-architecture.md`.
- Push payloads carry no amounts or personal details. Never show "paid" from a client callback; wait for server verification.
- Guard offline sync follows `docs/04-specs/mobile/guard-offline-sync.md` exactly; guard actions are never dropped.
- Over-the-air updates only for JavaScript-only changes; anything needing native modules or new permissions goes through a store build.

## 3a. Security rules (always)

Details: ADR-0008 (database roles and access paths), ADR-0009 (second factor, step-up, recovery), `docs/07-security-compliance/threat-model-wave-1.md`, `docs/03-engineering/43-security-privacy.md`.

- **Tenant isolation:** set context only with `SET LOCAL` or `set_config(..., true)`. Never use a role with `BYPASSRLS`, connect as the owner, grant a partition, or add a cross-tenant path that is not in ADR-0008 section 4.1. Lookup functions live only in schema `xt`, with a pinned `search_path`, and return ids only.
- **Block administration (ADR-0010):** block scope is a service filter, never a widening; block roles may hold only `block_scopable` capabilities (ceiling in service and trigger); representatives never get `fin.invoice.read` or any amount, only the fixed collection projection (`x-projection` contract test); collection coordination is activated only by two officers including the treasurer.
- **Authorisation on the server:** capability, `x-scope` and `x-feature` on every operation; files, exports and jobs follow the owning record. Hidden buttons and middleware are never security.
- **Identity:** members whose roles require it pass the authenticator at sign-in and step-up (ADR-0009). Never weaken code limits, token rotation, per-request session checks or the two-step activation of privileged roles.
- **Money:** amounts come from the server; statements and claims are evidence to verify, never proof (reconciliation-rules.md section 8); webhooks are verified, then confirmed with the provider.
- **Input and files:** Pydantic models refuse unknown fields; no raw SQL outside approved files; uploads and imports go through scanning and parser limits.
- **Secrets:** never read, print or commit `.env*`, keys or tokens; no production credentials or data in any session.
- **Tests:** every security-relevant change adds or updates a test named with its AT ID; the generated security suites stay green. A control written in a spec or the schema is not done until its test passes.
- **Never trade a security control for convenience**, speed or a passing build. If a rule blocks the work, stop and ask.

## 4. Sensitive areas: slow down

Use `/careful` (or `/guard`) and `/freeze` to the directory, run `/cso --diff`, and require independent human review before merge where `docs/05-delivery/gstack-operating-model.md` section 5a says so, for: `backend/app/core/` (auth, tenancy, permissions, db, idempotency, outbox), the ADR-0008 roles, grants, policies and `xt` functions, `backend/app/modules/fin/`, `backend/alembic/`, `infra/`, CI workflows, webhooks and payment providers, and `mobile/guard/offline/`.

## 4a. Documentation is the single source of truth

- `docs/` is the master. The online documents are read-only archived mirrors in `docs/10-online-documents/`; never treat them as newer.
- Every new file under `docs/` must be listed in `docs/00-index.md`.
- `python3 tools/docs-site/check_docs.py` and `mkdocs build --strict` must pass after any docs change (see `tools/docs-site/README.md`).
- No regression and no breaking change is allowed.

## 5. Never

- Hard-code the product name, a domain or a colour, or add a `brand-lint: allow` comment without a stated reason.
- Use production credentials or real resident data anywhere except production.
- Commit secrets or `.env` files (only `.env.example`).
- Weaken, skip or delete tests to make a change pass.
- Add a dependency without stating why and getting approval.
- Mark a spec Approved (only the founder does).
- Change posted financial data, merged migrations or the API contract outside an approved ticket.

## 6. gstack

This project uses gstack (installed globally in `~/.claude/skills/gstack`, version 1.99.2.0, commit 4414f4c, pinned in `.claude/skills/VENDORED.md`). How the skills map to this project: `docs/05-delivery/gstack-operating-model.md`.

- Planning: `/plan-ceo-review` (scope and product sense against `docs/01-product`), `/autoplan` (architecture and tests against `docs/03-engineering` and `docs/04-specs`).
- Building and checking: `/review` for every diff, `/design-review` for screens, `/qa` with `/browse` for running apps, `/investigate` for bugs.
- Releasing: `/ship` with `docs/05-delivery/release-checklist.md`, then `/document-release`.
- Safety: `/careful`, `/freeze`, `/guard`, `/unfreeze` (section 4).
- Security: `/cso --diff` on sensitive changes; `/cso` comprehensive before each wave gate, the pilot and paid launch (verified modes: `--diff`, `--comprehensive`, `--supply-chain`, `--scope <domain>`; `--comprehensive` needs Docker).
- Weekly: `/retro`.
- Use the `/browse` skill from gstack for web browsing.
- If gstack skills are not working, run `cd ~/.claude/skills/gstack && ./setup`.
- Skill names may change between gstack versions; use `/gstack-upgrade` and follow the current README.
- Three extra skills sit next to gstack: `feature-forge` (spec a new, unspecified feature into `docs/04-specs/features/`), `the-fool` (pre-mortems and red-team passes) and `founder-cfo` (unit economics in `docs/02-business/unit-economics/`). When and how: `docs/05-delivery/gstack-operating-model.md` section 8. Do not install other third-party skills without the founder's approval; record any in `.claude/skills/VENDORED.md`.
