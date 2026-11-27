# Wave 1 backlog (admin dashboard first)

Status: Draft. This ticket order follows ADR-0003 (contract first, frontend first) and **replaces the sprint order in `docs/03-engineering/47-wave-1-build-plan.md`** for a solo founder with AI assistance. Scope is the same wave 1 scope.

How to use: work top to bottom. A ticket is **Ready** when its specs are Approved (`docs/04-specs/README.md`) and the tickets before it are Done (definition of ready and done: `../definition-of-ready-and-done.md`). Size: **S** up to half a day, **M** one to two days. Anything larger must be split before starting. Update the Status column (Todo, Ready, In progress, Done with pull request link).

Milestones: **M1 Demo-ready admin dashboard on mocks** (end of sprint 4). **M2 Real backend for setup and residents** (sprint 6). **M3 Money flows live in sandbox** (sprint 11). **M4 Pilot-ready** (sprint 15). **M5 Wave 1 exit gate** (sprint 16).

## Sprint 0: foundations

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S0-01 | Monorepo skeleton | Eng 38.1, phase 0 step 4 | `make dev` serves web and `/v1/health`; `make test` passes | M | Done ([PR #1](https://github.com/sanjays28/community-platform/pull/1)) |
| W1-S0-02 | CI pipeline | Phase 0 step 5, Eng 44 | Lint, types, tests, OpenAPI check, gitleaks block merges on failure; security baseline from W1-S0-09 | M | Done ([PR #130](https://github.com/sanjays28/community-platform/pull/130)) |
| W1-S0-03 | Dev environment deploy | Phase 0 step 6, Eng 42, decision D-10 | Merge to `main` deploys the dev web app (Vercel Hobby); local services start with `make services-up`; CI builds the API image and checks `/v1/health` on it (the hosted API comes with W1-S13-07) | M | Done ([PR #147](https://github.com/sanjays28/community-platform/pull/147)) |
| W1-S0-04 | API client and MSW mock generation | ADR-0003, phase 0 step 7 | `make gen-client` produces typed client and mock handlers; CI fails if stale | M | Done ([PR #142](https://github.com/sanjays28/community-platform/pull/142)) |
| W1-S0-05 | Demo data generator (fixtures only) | Specs data/seed-and-demo-data.md section 3 | Fixtures for Sunrise Residency exported to `packages/api-mocks/fixtures`; balances consistent | M | Done ([PR #145](https://github.com/sanjays28/community-platform/pull/145)) |
| W1-S0-06 | Config, brand and theme foundation | ADR-0005, specs/config/README.md | `config/` and `scripts/config/` copied from the starter; `packages/config` loader typed from the schemas; `make tokens` generates CSS variables, RN theme and email CSS; `backend/app/core/config_loader.py` and `brand.py` validate at start-up; config check, brand lint and token freshness block merges in CI; changing `product.name` in `brand.json` changes the web title, sign-in page and a test email with no other edit; `features.json` and `presets.json` (ADR-0007) load and validate, including dependency and preset rules | M | Done ([PR #132](https://github.com/sanjays28/community-platform/pull/132)) |
| W1-S0-07 | Founder task: clickable wireframes and a usability test | startup-readiness-gap-analysis.md, design-system.md. Exception requested (D-21, Proposed): if accepted, W1-S0-07 only would be exempt from ready items 1, 2 and 7 and the requirement ID rule; see `09-discussions/2026-11-28-s0-07-prototype-decisions.md` | 8 key screens (A-03, A-19, A-23, A-25, R-03, R-04, P-03, R-10) as paper or Figma prototypes; tested with 3 committee members and 5 residents including at least 2 older residents; findings written into the screen specs before sprint 2 | M | Todo |
| W1-S0-08 | Docs site builds in CI | tools/docs-site/README.md | `.github/workflows/docs.yml` runs the completeness check and `mkdocs build --strict`; site uploaded as an artifact; never deployed publicly | S | Done ([PR #118](https://github.com/sanjays28/community-platform/pull/118)) |
| W1-S0-09 | Security baseline in CI and repository | Eng 43.1, 44.1, gstack-operating-model.md section 5a, ADR-0008 | Semgrep CE with the project rules (raw SQL, session `SET`, `set_config(..., false)`, routes without `require(`, float money, `BYPASSRLS` in migrations); `pip-audit` and `pnpm audit`; zizmor; all workflows (including `docs.yml`) pinned to commit SHAs with `permissions: contents: read`; Dependabot on; lockfiles enforced; Claude Code settings deny `.env*`; gstack `/cso` presence confirmed and recorded. Each check proven by a deliberately failing sample | S | Done ([PR #120](https://github.com/sanjays28/community-platform/pull/120)) |

## Sprint 1: design system and app shell (mock data)

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S1-01 | Base components on config tokens | design-system.md sections 2 and 3, W1-S0-06 | Button, inputs, Money, MoneyInput, DateInput, StatusBadge, Card, StatTile in Storybook with axe passing; no raw colour values (brand lint clean); a theme switch in Storybook shows the `_example` partner theme | M | Todo |
| W1-S1-02 | DataTable, FilterBar, PageHeader, EmptyState, ErrorState | design-system.md section 3 and 4 | Cursor pagination, URL filters, CSV export button wired to API call | M | Todo |
| W1-S1-03 | ConfirmDialog, StepUpDialog, ApprovalPanel, Timeline, FileDrop | design-system.md | Each with stories and tests Also `FeatureUnavailable` page state (design system section 4) with resident and committee variants (AT-PLT-16 on mocks). | M | Todo |
| W1-S1-04 | i18n setup (English, Kannada placeholders) | GEN-03, design-system.md section 5 | Lint rule blocks hard-coded strings; language switch works | S | Todo |
| W1-S1-05 | A-01 sign in (mocked) | screens/admin/01 | Acceptance 1 to 4 on mocks; step 3 (authenticator or recovery code) and the `mfa_pending` state on mocks (ADR-0009) | M | Todo |
| W1-S1-06 | A-02 shell, navigation by capability and entitlements, society switcher, global search, logo and product name from config, icon with every navigation label, text size setting (GEN-21) | screens/admin/01, information-architecture.md | Acceptance 1 to 3 on mocks | M | Todo |
| W1-S1-07 | A-03 home dashboard | screens/admin/01 | Acceptance 1 to 3 on mocks | M | Todo |
| W1-S1-08 | Owner console and Features page on mocks | ADR-0007, specs/platform/feature-control.md, screens/platform S-04 to S-07, screens/admin A-49 | Owner can switch a feature platform-wide, for one community and in bulk; see sources and history; committee page shows on, add-ons and coming soon; navigation hides modules that are off; all on mock data Every switch shows the impact preview first (on mocks). | M | Todo |

## Sprint 2: setup and residents screens (mock data)

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S2-01 | A-04 setup wizard steps 1 to 4 | screens/admin/02 | Steps save and resume on mocks | M | Todo |
| W1-S2-02 | A-04 setup wizard steps 5 to 8 | screens/admin/02 | Maker-checker rule in step 5 enforced | M | Todo |
| W1-S2-03 | A-05 settings tabs | screens/admin/02 | Late fee example text matches calc example 7.1 | M | Todo |
| W1-S2-04 | A-06 units list, A-07 unit detail | screens/admin/03 | Natural sort, statement tab, edit with version | M | Todo |
| W1-S2-05 | A-08 people, A-09 person profile | screens/admin/03 | Masking by permission | S | Todo |
| W1-S2-06 | A-10 import centre, A-11 join requests | screens/admin/03, data/import-templates.md | Error table and commit gating | M | Todo |

## Sprint 3: finance setup and billing screens (mock data)

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S3-01 | A-14 chart of accounts and bank accounts | screens/admin/04 | Tree, locks on system accounts | S | Todo |
| W1-S3-02 | A-15 opening balances | screens/admin/04 | Balancing figure and two-officer confirm on mocks | M | Todo |
| W1-S3-03 | A-16 charge heads | screens/admin/04 | Fund heads restricted to 3xxx | S | Todo |
| W1-S3-04 | A-17 policy editor and simulator | screens/admin/04, calculation-rules.md | Demo policy shows example 1 amounts (mock simulate) | M | Todo |
| W1-S3-05 | A-18, A-19 billing runs | screens/admin/05 | All states and confirmations; creator cannot approve | M | Todo |
| W1-S3-06 | A-20, A-21 invoices; A-29 adjustments | screens/admin/05 | No edit on issued invoices; credit note flow | M | Todo |

## Sprint 4: collections, expenses, reports, community, helpdesk screens (mock data)

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S4-01 | A-22 collections overview, A-23 claims queue | screens/admin/06 | Verify and reject flows with step-up on mocks | M | Todo |
| W1-S4-02 | A-24 record payment and cheques, A-27 payments and receipts | screens/admin/06 | Idempotency key per form; cheque lifecycle | M | Todo |
| W1-S4-03 | A-25 reconciliation, A-26 suspense, A-28 defaulters | screens/admin/06, ADR-0010, FIN-40 | Proposal reasons shown; send reminders flow; block-representative collection view and follow-up log on mocks (R-19, status only, no amounts), and the activation screen on mocks (A-28) | M | Todo |
| W1-S4-04 | A-30, A-31, A-32 expenses and vendors | screens/admin/07 | Approval bands display; TDS computation | M | Todo |
| W1-S4-05 | A-33, A-34, A-35, A-36, A-37 ledger, reports, periods, Open Books | screens/admin/07 | Report picker and drill-down on mocks | M | Todo |
| W1-S4-06 | A-38 to A-43 notices, polls, tickets | screens/admin/08 | Composer audience count; ticket board views | M | Todo |
| W1-S4-07 | A-12, A-13, A-44 to A-48 settings, approvals, privacy, plan, profile | screens/admin/09 | Approvals inbox splits own items; A-12 role status, activation and Recovery tab, A-48 enrolment and recovery codes on mocks (ADR-0009) | M | Todo |
| W1-S4-08 | **M1 demo**: click-through of the whole admin dashboard on mocks, Kannada spot checks, gstack `/design-review` and `/qa` | All admin screens | Recorded demo; issues logged as tickets | S | Todo |

## Sprint 5: backend core

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S5-01 | Core kernel: config, db session with tenant context, errors (RFC 9457), request ids, logging | Eng 39, ADR-0001, error-codes.md | Unit tests for context and error format; `SET LOCAL` only, AT-PLT-25; idempotency scoped to society, user and operation with request hash; Pydantic `extra='forbid'`; enforcement of `x-scope` and `x-step-up` hooks in the router | M | Todo |
| W1-S5-02 | Migrations: platform and core tables plus RLS helper | schema/wave-1-schema.sql (PLT, CORE), ADR-0010 | RLS coverage test passes; isolation harness in place; ADR-0008 roles, grants, role-targeted policies and `xt` functions migrated; database security checks ported from `schema-checks.sql` pass (part of AT-PLT-26); append-only and `TRUNCATE` guards for core tables (part of AT-FIN-35). Independent human review required; block tables (`plt_role_assignment_block`, `fin_collection_followup`), `block_scopable` ceiling and its trigger, reminder attribution and rate triggers migrated; schema checks B1 to B11 ported (AT-RES-04, AT-FIN-39) | M | Todo |
| W1-S5-03 | Auth: OTP request and verify, sessions, refresh rotation, logout, step-up, MFA enrolment | Eng 39.2, A-01, A-48 | AT-PLT-01, AT-PLT-02, AT-PLT-05, AT-PLT-17, AT-PLT-18 (ADR-0009: TOTP at sign-in and step-up, recovery codes, per-request session check, single-use refresh tokens with no grace issuance and single-flight refresh, OTP HMAC, per-phone failure cap). Independent human review required | M | Todo |
| W1-S5-04 | Permissions: capability catalogue, default roles seeding, `require()` dependency, generated permission test | capability-matrix.md, PLT-24, ADR-0010 | AT-PLT-04; `requires_mfa` derived from capabilities; custom roles cannot hold platform capabilities; step-up suite generated from `x-step-up`; own-record test harness generated from `x-scope`; scope `block` with union rule; block-role ceiling enforced by the service; generated block suite from `x-scope` `block_own_or_all` and `block_or_all` (AT-RES-03); block roles require an authenticator (AT-PLT-04) | M | Todo |
| W1-S5-05 | Audit writer, idempotency store, outbox, job runner | Eng 39.5, 39.6, arch spec 13 | Job retries and dead letter tested | M | Todo |
| W1-S5-06 | File uploads: pre-signed URLs, scanning worker, download URLs | GEN-08, threat model T9 | Upload tests pass; AT-PLT-22 (files follow their owning record, attachment disposition); import parser limits | M | Todo |

## Sprint 6: platform and residents backend

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S6-01 | Society sign-up, profile, settings, setup checklist, dashboard stub | PLT-02, PLT-08, PLT-10 | A-04 and A-05 switched to real API | M | Todo |
| W1-S6-02 | Blocks, units, people, memberships, vehicles, directory | RES-01, RES-02, RES-06, RES-08, PLT-24 | AT-RES-02; A-06 to A-09 on real API; block assignments, "my blocks" resolution and block filter in the service; `block_rep` directory visibility (AT-RES-04, AT-RES-07 to AT-RES-09) | M | Todo |
| W1-S6-03 | Imports (units, residents, vehicles) with dry run | GEN-07 | AT-RES-01 | M | Todo |
| W1-S6-04 | Invitations, join requests, members, roles | PLT-04, PLT-05, PLT-24 | A-11, A-12 on real API; AT-PLT-19, AT-PLT-21; two-step activation of privileged roles with notifications; block roles and block assignment in A-12 with two-step activation; AT-RES-04 | M | Todo |
| W1-S6-05 | Audit log API and A-13 | GEN-06 | Filters work | S | Todo |
| W1-S6-07 | Feature control engine | GEN-14, PLT-16, ADR-0007, specs/platform/feature-control.md section 2 and 3 | `entitlements()` implements the 7-step decision order with sources and `blocked_by`; tables `plt_platform_feature`, `plt_society_feature` (scope platform and society), `plt_subscription_addon`; `require_feature()` on every switchable endpoint built so far; money features switch off at period end; cache with invalidation; AT-PLT-07 to AT-PLT-10 Switch changes broadcast on `feature_changed` (PostgreSQL LISTEN/NOTIFY) and clear caches on every server and worker; platform-wide state cached at most 2 seconds; database fallback when the listener drops; workers re-check before each external action; error carries `feature_key` and `reason`; AT-PLT-14. | M | Todo |
| W1-S6-08 | Product analytics events foundation | specs/analytics/event-catalogue.md, metrics plan 34.4 | `anl_event` table with row-level security; outbox consumer writes server events for the modules built so far; `POST /v1/events` for client events honouring consent; no personal data (test fails if a payload contains a phone or email pattern) | M | Todo |
| W1-S6-09 | Owner console and Features page on the real API | PLT-18, PLT-21, S-04 to S-07, A-49 | Owner endpoints with step-up and reasons; platform staff must pass TOTP; separate console session; bulk change reports applied and skipped; committee switches only self-service features; feature requests reach S-07; every change audited and society admins notified Preview endpoints with `preview_token` and `plt.feature_preview_stale`; AT-PLT-15, AT-PLT-16. | M | Todo |
| W1-S6-10 | Add-ons and free trials | PLT-20, feature-control.md section 6 | Start trial (committee or owner); reminders 7 and 1 days before the end; automatic end by off behaviour; active add-ons on the platform invoice, prorated; AT-PLT-11 | M | Todo |
| W1-S6-11 | Community types and villa basics | PLT-19, RES-18 | Community type at sign-up applies preset defaults; unit type plot, plot area and built status in units, imports and A-06 to A-09; labels follow the type; change type with keep or re-apply; AT-PLT-12 | M | Todo |
| W1-S6-12 | **M2** feature-off security suite | AT-PLT-13, feature-control.md section 9 | Generated from `x-feature` in the contract for every endpoint built so far; routes without `x-feature` fail to start; files, search, exports, jobs and notifications covered; green in CI next to the isolation suite (W1-S6-06) | S | Todo |
| W1-S6-13 | Account recovery inside a society (officer paths) | ADR-0009 section 4, A-12 Recovery tab | AT-PLT-27 for officer paths: low risk (authenticator reset) and high risk (roles to a new account); two officers with 24 or 72 hours; one officer plus platform verification plus member attestations; R-17 attestation page; cancellation ends, objection escalates; one open request per subject, expiry, requester limits; resets revoke sessions and return roles to `pending_mfa`; money freeze after high-risk completion; every step notified and audited. Independent human review required | M | Todo |
| W1-S6-14 | My blocks: block summary and requests for representatives | PLT-24, R-18, R-19 (summary part), ADR-0010 | Representatives use the resident app with a My blocks area; counts under 5 suppressed; block notices go to approval by default and publish directly only when the society allows it (AT-RES-05, AT-RES-06) | M | Todo |
| W1-S6-06 | **M2** isolation suite across all endpoints built so far | AT-PLT-03 | Green in CI, together with the own-record suite AT-PLT-20 for every endpoint built so far | S | Todo |

## Sprint 7: ledger core (specialist review required)

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S7-01 | Finance migrations: accounts, periods, journal, balances, charge heads | schema (FIN part 1) | Trigger and immutability tests pass (AT-FIN-22, AT-FIN-34, AT-FIN-35, AT-FIN-37); integrity constraints and composite foreign keys from the schema's INTEGRITY block. Independent human review required | M | Todo |
| W1-S7-02 | Chart of accounts seeding and API | chart-of-accounts.md, A-14 | Template seeded per society | S | Todo |
| W1-S7-03 | Posting service: one function per posting rule, with balance updates | posting-rules.md | Unit tests for P-01 to P-51 shapes | M | Todo |
| W1-S7-04 | Opening balances flow | posting-rules.md P-20, A-15 | Opening example leaves 3901 at zero | M | Todo |
| W1-S7-05 | Manual journals with maker-checker | P-51, A-33 | AT-FIN-21 | S | Todo |
| W1-S7-06 | Nightly invariant job and alerts | posting-rules.md invariants | Broken fixture triggers alert | M | Todo |

## Sprint 8: billing engine

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S8-01 | Calculation core (pure functions) with property tests | calculation-rules.md 1 to 4 | AT-FIN-04 and properties 1 to 5 | M | Todo |
| W1-S8-02 | Policies, versions, freezing, simulator | FIN-03, USP-21 | AT-FIN-05; A-17 on real API | M | Todo |
| W1-S8-07 | Plot-area billing basis | RES-18, calculation-rules.md basis `plot_area`, `fin.plot_billing` | A villa layout bills by plot area with a vacant-plot multiplier; a unit without plot area fails the preview with a clear error; apartment policies unchanged (existing billing tests still green) | S | Todo |
| W1-S8-03 | Billing runs: snapshot, compute job, preview, diff | FIN-04, state machine 1 | AT-FIN-01 | M | Todo |
| W1-S8-04 | Approve and publish: numbering, invoices, P-01, P-15 | FIN-04, FIN-05 | AT-FIN-02, AT-FIN-03 | M | Todo |
| W1-S8-05 | Invoice PDFs (WeasyPrint, Kannada font), invoice APIs, disputes | FIN-05, FIN-33 | PDFs render in English and Kannada | M | Todo |
| W1-S8-06 | Adjustments, credit notes, one-off invoices, supersede | P-03 to P-05, A-29 | Superseding run credits old invoices | M | Todo |

## Sprint 9: notifications

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S9-01 | Notification service, templates, preferences, quiet hours, fallbacks, delivery tracking | GEN-04, notifications/wave-1-templates.md | Fake provider tests for fallback order | M | Todo |
| W1-S9-02 | WhatsApp Cloud API adapter and webhook | ADR-0002, INT-02 | Test number sends bill template | M | Todo |
| W1-S9-03 | SMS (DLT) and email adapters | ADR-0002 | OTP via SMS in dev | M | Todo |
| W1-S9-04 | Messages log and usage | A-45 | Costs recorded per delivery | S | Todo |

## Sprint 10: online payments

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S10-01 | Payment provider interface and fake provider | Arch spec 11.6 | Contract tests | S | Todo |
| W1-S10-02 | Gateway adapter (sandbox): orders, webhooks with signature, order polling | FIN-07, threat T6 | Duplicate webhooks produce one payment; AT-FIN-36 (forged, replayed and cross-merchant events); secret resolution per gateway account confirmed with the provider. Independent human review required | M | Todo |
| W1-S10-03 | Evidence, verification, payment, allocation, receipts (P-10, P-14, P-16) | posting-rules examples 2 | AT-FIN-10 | M | Todo |
| W1-S10-04 | Pay links and public pay page P-03, P-04, receipt verification P-05 | FIN-07, USP-18 | Page weight and expiry rules met | M | Todo |
| W1-S10-05 | Direct UPI: pay instruction, UPI links and QR, UTR report | FIN-38, ADR-0006, specs/payments/direct-upi.md | AT-FIN-30, AT-FIN-31; tested on Google Pay, PhonePe, Paytm and BHIM on Android and iPhone; gateway path unchanged (AT-FIN-10 still green) | M | Todo |

## Sprint 11: offline payments and reconciliation

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S11-01 | Payment claims and verification | FIN-08, A-23 | AT-FIN-12 | M | Todo |
| W1-S11-02 | Offline payments, cash maker-checker, cheques, reversals, refunds | FIN-08, P-12, P-13, P-40, P-90 | AT-FIN-17 | M | Todo |
| W1-S11-03 | Statement import, parsers for 3 banks first, column mapping | reconciliation-rules.md 1 and 2 | AT-FIN-16 | M | Todo |
| W1-S11-04 | Matching, proposals, accept, suspense, identify, remembered rules | reconciliation-rules.md 3 to 6 | AT-FIN-11, AT-FIN-15 | M | Todo |
| W1-S11-05 | **M3** monthly cycle in sandbox end to end | E2E-02 | Green | S | Todo |
| W1-S11-06 | Direct UPI matching and "reported, not found" list | FIN-38, specs/payments/direct-upi.md section 3 step 5 | AT-FIN-32, AT-FIN-33; auto-match by UTR, then reference in narration, then amount with known payer UPI ID | M | Todo |
| W1-S11-07 | Statement attestation and second-officer confirmation | reconciliation-rules.md section 8, A-25, posting-rules invariant 7 | AT-FIN-38: auto-verify off by default; continuity check on import; single-officer limit with `pending_confirmation`; blind attestation by a different officer; mismatch alerts and period-close block; bank tie-out invariant. Independent human review required | M | Todo |

## Sprint 12: collections automation and resident app

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S12-01 | Late fee job | calculation-rules.md 7 | AT-FIN-13, AT-FIN-14 | M | Todo |
| W1-S12-02 | Reminders job and send-now | calculation-rules.md 8, A-28, FIN-40 | Quiet hours respected; representative reminder path with limits and attribution (AT-FIN-40) | M | Todo |
| W1-S12-03 | Finance summary, dashboard figures, unit statements | FIN-26, FIN-30, A-03, A-22 | Tile values equal list sums | M | Todo |
| W1-S12-04 | Resident web: R-01 to R-07 | screens/resident, GEN-21 | Works on a low-end Android over 3G; pay and report-a-payment in three steps or fewer; usable at 200% text size | M | Todo |
| W1-S12-05 | Resident web: R-08 to R-16, PWA install | screens/resident | Lighthouse PWA checks pass | M | Todo |
| W1-S12-06 | Founder task: register the business, then apply for SMS DLT (entity, sender ID, templates), WhatsApp business verification and template approval, and live Razorpay keys | START-HERE step 2, legal checklist items 3 to 5, ADR-0002 | All three approved before W1-S16 pilot launch; live keys stored in production secrets only | M | Todo |
| W1-S12-07 | Founder task: Kannada and English help content | GEN-22 | Videos under 90 seconds for pay, report a payment, raise a request, read notices, and for treasurer tasks (billing run, verify payments); WhatsApp picture guides; notice-board poster; reviewed by two residents of the pilot society | M | Todo |
| W1-S12-08 | Collection coordination for block representatives | FIN-40, ADR-0010, screens/admin/06 A-28, resident R-19 | Fixed projection with `x-projection` allowlist contract test (AT-FIN-39); follow-up log and escalations (AT-FIN-41, AT-FIN-42); activation by two officers including the treasurer and refusal through the ordinary feature switch (AT-FIN-43); resident-visible reminders and report-misuse (AT-FIN-44); R-19 on the real API. Independent human review required for the finance read path and projection | M | Todo |

## Sprint 13: expenses, ledger views, reports, Open Books

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S13-01 | Vendors, expenses, approvals, payments, TDS | FIN-15, FIN-16, P-30 to P-33 | AT-FIN-20 | M | Todo |
| W1-S13-02 | Approvals inbox API | A-44 | Lists all pending types | S | Todo |
| W1-S13-03 | Ledger explorer APIs | A-34 | Drill-down both ways | S | Todo |
| W1-S13-04 | Reports engine and 13 reports (json, csv, pdf) | reports/wave-1-report-specs.md | AT-FIN-23 | M | Todo |
| W1-S13-05 | Periods and close, year-end P-21 | FIN-22 | Close blocked by invariants | M | Todo |
| W1-S13-06 | Open Books | USP-01 | AT-FIN-24 | S | Todo |
| W1-S13-07 | Staging environment | Eng 42.1 | Release tag deploys staging | M | Todo |

## Sprint 14: community and helpdesk backend

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S14-01 | Notices: audience, translations, approval, send, read and acknowledge, delivery report | COM-01 to COM-05, COM-19 | AT-COM-01 | M | Todo |
| W1-S14-02 | Polls with one vote per unit | COM-09 | AT-COM-02 | M | Todo |
| W1-S14-03 | Helpdesk: categories, tickets, timeline, transitions, SLA job, ratings | HLP-01 to HLP-06 | AT-HLP-01, AT-HLP-02 | M | Todo |

## Sprint 15: privacy, support, hardening

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S15-01 | Consents, data requests, exports, retention jobs, offboarding | GEN-16, GEN-20, PLT-15, privacy-dpdp.md | Export contains all society data; AT-PLT-24 (step-up, notifications, 15-minute link); erasure pseudonymises person records without editing append-only tables (legal checklist item 20) | M | Todo |
| W1-S15-02 | Platform console S-01 to S-03 and support grants | PLT-09, GEN-19 | Grants visible in society audit log; AT-PLT-23; platform-assisted recovery cases (AT-PLT-27): identity verification against records as of 30 days earlier, member attestations or the small-society fallback, cooling-off up to 7 days, notice to every member, money freeze up to 14 days; the platform cannot complete a case (ADR-0009 section 4) | M | Todo |
| W1-S15-03 | Subscription and platform invoices (manual payment acceptable) | PLT-06, PLT-07 | Trial, grace, suspended states work | M | Todo |
| W1-S15-04 | Load test and fixes | Eng 42.5 | Targets met at 1.5 times expected pilot peak | M | Todo |
| W1-S15-05 | Security review, external penetration test, fixes | threat-model-wave-1.md, Eng 43 | `/cso` comprehensive run first; external test before any real resident data; no open high findings; security alerts of engineering 45.2 live; legal checklist items 17 to 20 answered | M | Todo |
| W1-S15-06 | Runbooks rehearsed, backups restore drill | 06-operations | Drill time recorded | S | Todo |
| W1-S15-07 | **M4** E2E-01 onboarding test with the 200-unit file | Acceptance E2E-01 | Under 60 minutes of user work | S | Todo |

## Sprint 16: pilot launch

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| W1-S16-01 | Production environment and go-live checklist | release-checklist.md | Production live with monitoring | M | Todo |
| W1-S16-02 | Onboard pilot societies (start with founder's own RGHCL project, disclosed) | Business 33.3 | 3 to 5 pilots set up | M | Todo |
| W1-S16-03 | First real billing cycle with weekly reviews | Wave 1 exit gate | **M5** gate met: full cycle, reconciliation, auditor-accepted exports | M | Todo |
