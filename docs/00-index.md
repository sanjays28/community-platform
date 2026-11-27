# CommunityOS documentation: master index

This folder is the single source of truth for building CommunityOS, from requirements to release. It is written for the founder and for the gstack AI engineering team running in Claude Code. Start with the root `CLAUDE.md`, then this page.

**Precedence when documents disagree:** `05-delivery/decisions/` (ADRs), then `04-specs/`, then `03-engineering/`, then `01-product/` and `02-business/`, then `03-engineering/architecture-spec-v1.md`, then `09-discussions/` (background only) (ADR-0001).

**Status words:** every spec carries a status line. Only **Approved** specs may be built (`04-specs/README.md`).

## Reading paths

| You are | Read in this order |
| --- | --- |
| Anyone wanting to see the product end to end | 04-specs/flows README reading order |
| Founder deciding scope | 01-product 01, 05, 08, 36; 02-business 32, 33, 35; 05-delivery roadmap |
| gstack `/plan-ceo-review` | The ticket or epic, then the module file in 01-product/modules, 01-product 08 and 36, 02-business 35 |
| gstack `/autoplan` | CLAUDE.md, 03-engineering 37 to 44, the relevant 04-specs files, ADRs |
| Building a backend ticket | Ticket, module file, 04-specs (accounting, state machines, permissions, schema, API), 03-engineering 38 to 40 |
| Building a screen | Ticket, screen spec in 04-specs/screens, design system, information architecture, 03-engineering 41 |
| Building a mobile screen | Ticket, 04-specs/mobile (architecture plus the screen file), design system, ADR-0004 |
| Anything showing the product name, a colour, a plan or a feature switch | ADR-0005, 04-specs/config/README.md |
| Anything touching sign-in, tenancy, permissions, money, files or webhooks | ADR-0008, ADR-0009, 07-security-compliance/threat-model-wave-1.md, 03-engineering/43-security-privacy.md, CLAUDE.md section 3a |
| `/design-review` | Screen spec, 04-specs/design |
| `/qa` | Screen spec acceptance, 04-specs/acceptance |
| `/ship` | 05-delivery release checklist, definition of done |
| Support or incident | 06-operations runbooks and support playbook |
| Lawyer, chartered accountant | 07-security-compliance, 04-specs/accounting, 04-specs/reports |

## Contents

### Root

| File | Purpose |
| --- | --- |
| `../START-HERE.md` | Where the project stands and the next steps in order |
| `../CLAUDE.md` | Rules every Claude Code and gstack session follows; gstack section |

### 01-product: business and product requirements (BRD and PRD, sections 1 to 30 and 36)

| File | Purpose |
| --- | --- |
| `01-product/00-how-to-use-the-brd.md` | Conventions: requirement IDs, priorities, waves, evidence labels |
| `01-product/01-executive-summary.md` | The product, the opportunity and the plan in brief |
| `01-product/02-market-opportunity.md` | Market size, trends and why now |
| `01-product/03-customer-segments.md` | Segments and stakeholders |
| `01-product/04-objectives-and-metrics.md` | Business objectives and success measures |
| `01-product/05-revenue-and-pricing.md` | Revenue streams, tiers (Rs 10 to 20 per unit), unit economics |
| `01-product/06-competitive-landscape.md` | Competitors as opportunities |
| `01-product/07-product-map.md` | 13 modules, channels, platform |
| `01-product/08-prioritisation.md` | Module scoring, sequence options, waves, effort |
| `01-product/09-assumptions-risks-compliance.md` | Assumptions, constraints, risk register, compliance landscape |
| `01-product/10-personas-roles-permissions.md` | Personas and default permissions |
| `01-product/11-product-wide-requirements.md` | GEN requirements for every module |
| `01-product/modules/12-plt-platform.md` | PLT: accounts, societies, roles, plans, onboarding, support |
| `01-product/modules/13-res-residents-units.md` | RES: units, owners, tenants, vehicles, parking |
| `01-product/modules/14-gate-visitors-security.md` | GATE: visitors, guards, SOS, patrol (waves 2 and 3) |
| `01-product/modules/15-fin-finance-accounting.md` | FIN: billing, collection, reconciliation, expenses, books |
| `01-product/modules/16-com-communication.md` | COM: notices, polls, community |
| `01-product/modules/17-hlp-helpdesk.md` | HLP: tickets, maintenance, vendors, assets |
| `01-product/modules/18-fac-facilities.md` | FAC: amenities and bookings |
| `01-product/modules/19-stf-staff.md` | STF: staff, payroll lite, domestic help |
| `01-product/modules/20-gov-governance.md` | GOV: meetings, voting, documents, compliance |
| `01-product/modules/21-iot-smart-infrastructure.md` | IOT: meters, sensors, hardware adapters |
| `01-product/modules/22-mkt-marketplace.md` | MKT: services and commerce |
| `01-product/modules/23-anl-analytics.md` | ANL: dashboards, reports engine, insights |
| `01-product/modules/24-int-integrations.md` | INT: providers, API, webhooks |
| `01-product/modules/25-app-apps-and-channels.md` | APP: web, PWA, WhatsApp, native apps |
| `01-product/26-end-to-end-journeys.md` | Journeys across modules (acceptance scripts) |
| `01-product/27-notifications-catalogue.md` | Every notification type, class and channel |
| `01-product/28-reports-catalogue.md` | Every report |
| `01-product/29-data-model-overview.md` | Entity map, cross-module links, retention classes |
| `01-product/30-non-functional-requirements.md` | Availability, performance, security, scale targets |
| `01-product/36-differentiators-usp.md` | USPs (Open Books, Defect Shield, Construction Tracker, Reserve Planner and more) |

### 02-business: architecture changes, delivery, go-to-market (sections 31 to 35)

| File | Purpose |
| --- | --- |
| `02-business/31-architecture-v2-changes.md` | Changes from the first architecture for the full scope; ADR queue |
| `02-business/32-delivery-plan.md` | Waves, gates, team and cost model, critical path |
| `02-business/33-go-to-market.md` | Positioning, sales motions, pilot design, pricing approach |
| `02-business/34-metrics-plan.md` | Business, product and operations metrics |
| `02-business/35-open-questions-decisions.md` | Founder decisions and open questions (OQ) |
| `02-business/unit-economics/` | Unit economics model at Rs 10, 15 and 20 per flat, with sources (founder-cfo) |

### 03-engineering: engineering blueprint (sections 37 to 47) and architecture reference

| File | Purpose |
| --- | --- |
| `03-engineering/37-blueprint-and-stack.md` | Stack with reasons; honest note on skills and risk |
| `03-engineering/38-repository-structure.md` | Monorepo, module and layer rules, naming |
| `03-engineering/39-backend-conventions.md` | API design, auth, permissions, tenancy, transactions, jobs, worked example |
| `03-engineering/40-database-design.md` | Table conventions, RLS, balances, migrations, partitioning |
| `03-engineering/41-frontend-web-mobile.md` | Client rules, web app, resident app, offline guard app |
| `03-engineering/42-infrastructure-scaling.md` | Environments, AWS architecture, sizing, scale stages, deployment |
| `03-engineering/43-security-privacy.md` | Security and DPDP engineering checklist |
| `03-engineering/44-testing-release.md` | Test layers, coverage, definition of done, release process |
| `03-engineering/45-observability-operations.md` | Monitoring, alerts, runbook list, incidents |
| `03-engineering/46-ai-assisted-development.md` | Prompt templates and review checklist (rules now in CLAUDE.md) |
| `03-engineering/47-wave-1-build-plan.md` | Original sprint plan (order superseded by 05-delivery/backlog) |
| `03-engineering/architecture-spec-v1.md` | Deep reference: ledger, billing engine, payment model, reconciliation, API, outbox, threat model, ADRs 1 to 11 |

### 04-specs: the build contract (wave 1)

| File | Purpose |
| --- | --- |
| `04-specs/README.md` | Spec status table and change process |
| `04-specs/accounting/chart-of-accounts.md` | Default chart of accounts |
| `04-specs/accounting/posting-rules.md` | Debit and credit for every business event, worked examples, invariants |
| `04-specs/accounting/calculation-rules.md` | Billing formulas, largest remainder rounding, allocation order, late fees, reminders |
| `04-specs/accounting/reconciliation-rules.md` | Statement import, parsing, scoring, decisions |
| `04-specs/state-machines.md` | States and transitions for every wave 1 entity |
| `04-specs/permissions/capability-matrix.md` | Capabilities by role; multi-factor and step-up |
| `04-specs/schema/README.md` | Schema conventions and how it was verified |
| `04-specs/schema/wave-1-schema.sql` | Complete wave 1 DDL with row-level security, integrity constraints and the ADR-0008 security section (applied as the migrator on PostgreSQL 16) |
| `04-specs/schema/schema-checks.sql` | 97 reference behaviour checks for isolation, lookups, privileges, append-only, reversals, maker-checker and recovery (to port into backend tests) |
| `04-specs/api/generate_api_spec.py` | Single source for the API contract |
| `04-specs/api/openapi.yaml` | Generated OpenAPI 3.0.3 contract (274 operations) |
| `04-specs/api/endpoint-catalogue.md` | Generated readable list of endpoints with capabilities and requirements |
| `04-specs/api/error-codes.md` | Error format and codes |
| `04-specs/design/design-system.md` | Tokens, components, patterns, copy, accessibility |
| `04-specs/design/information-architecture.md` | Apps, navigation, routes |
| `04-specs/design/page-inventory.md` | Every page in every app and wave |
| `04-specs/screens/README.md` | How screen specs work; file map |
| `04-specs/screens/admin/01-access-and-shell.md` | A-01 to A-03 |
| `04-specs/screens/admin/02-society-setup.md` | A-04, A-05 |
| `04-specs/screens/admin/03-residents.md` | A-06 to A-11 |
| `04-specs/screens/admin/04-finance-setup.md` | A-14 to A-17 |
| `04-specs/screens/admin/05-billing.md` | A-18 to A-21, A-29 |
| `04-specs/screens/admin/06-collections.md` | A-22 to A-28 |
| `04-specs/screens/admin/07-expenses-ledger-reports.md` | A-30 to A-37 |
| `04-specs/screens/admin/08-community-helpdesk.md` | A-38 to A-43 |
| `04-specs/screens/admin/09-settings-and-privacy.md` | A-12, A-13, A-44 to A-48 |
| `04-specs/screens/resident/resident-web.md` | R-01 to R-16 |
| `04-specs/screens/public/public-pages.md` | P-01 to P-05 |
| `04-specs/screens/platform/platform-console.md` | S-01 to S-03 |
| `04-specs/notifications/wave-1-templates.md` | Message templates and channel fallback |
| `04-specs/reports/wave-1-report-specs.md` | Report definitions and checks |
| `04-specs/data/import-templates.md` | Import file formats and validation |
| `04-specs/data/seed-and-demo-data.md` | Seed, test and demo data rules |
| `04-specs/acceptance/wave-1-acceptance-tests.md` | Given / When / Then scenarios and end-to-end journeys |
| `04-specs/flows/README.md` | 58 diagrams: ecosystem, lifecycles, journey maps, user flows, system sequences, navigation maps; reading order |
| `04-specs/flows/01-ecosystem-and-lifecycles.md` | D-01 to D-04 |
| `04-specs/flows/02-user-journey-maps.md` | D-10 to D-18 journey maps per persona |
| `04-specs/flows/03-user-flows-admin.md` | D-20 to D-37 admin task flows |
| `04-specs/flows/04-user-flows-resident-and-public.md` | D-40 to D-45 resident and public flows |
| `04-specs/flows/05-user-flows-gate-and-mobile.md` | D-50 to D-56 gate and mobile flows |
| `04-specs/flows/06-system-sequences.md` | D-60 to D-66 technical sequences |
| `04-specs/flows/07-navigation-maps.md` | D-70 to D-73 navigation maps |
| `04-specs/flows/render_diagrams.py` | Renders all diagrams to `flows/rendered/` and catches syntax errors |
| `04-specs/mobile/README.md` | Mobile strategy: why not in wave 1, two apps, Android first |
| `04-specs/mobile/mobile-architecture.md` | Expo stack, auth, push, deep links, payments, offline, budgets, testing, store release |
| `04-specs/mobile/resident-app-screens.md` | RA-01 to RA-26 resident app screens |
| `04-specs/mobile/guard-app-screens.md` | Guard lite (wave 2) and GA-01 to GA-17 guard app (wave 3) |
| `04-specs/mobile/guard-offline-sync.md` | Exact offline sync protocol and conflict rules |
| `04-specs/mobile/mobile-api-and-data-additions.md` | Draft endpoints, tables and capabilities for mobile and gate |
| `04-specs/features/` | Specs for new features after wave 1, written with `feature-forge` |
| `04-specs/api/redocly.yaml` | OpenAPI lint config used in CI |

### 05-delivery: how the work runs

| File | Purpose |
| --- | --- |
| `05-delivery/startup-readiness-gap-analysis.md` | What a real startup needs, what we have, what is missing and when |
| `05-delivery/customer-interview-guide.md` | Script for customer discovery interviews |
| `05-delivery/delivery-rhythm.md` | How tickets flow, who approves what, sprint length assumption, weekly review |
| `05-delivery/gstack-operating-model.md` | gstack roles, the ticket loop, prompts, sensitive areas, cadence |
| `05-delivery/phase-0-bootstrap.md` | Step-by-step setup before wave 1 |
| `05-delivery/roadmap.md` | Waves and gates |
| `05-delivery/backlog/wave-1.md` | Wave 1 tickets in build order (admin dashboard first) |
| `05-delivery/backlog/mobile-waves-2-3.md` | Mobile tickets for waves 2 and 3 |
| `05-delivery/definition-of-ready-and-done.md` | When a ticket may start and when it is done |
| `05-delivery/release-checklist.md` | Release gates for staging and production |
| `05-delivery/CHANGELOG.md` | Plain-language release history |
| `05-delivery/decisions/ADR-0001-canonical-conventions.md` | Precedence, naming, ledger, errors, queue |
| `05-delivery/decisions/ADR-0002-vendors-and-providers.md` | Proposed providers and checks before signing |
| `05-delivery/decisions/ADR-0003-frontend-first-contract-first.md` | Build order: contract, mocks, UI, then backend |
| `05-delivery/decisions/ADR-0004-mobile-apps.md` | Two Expo apps sharing a core, Android first, timing |
| `05-delivery/decisions/ADR-0007-feature-control.md` | Owner and committee feature control, community types, add-ons and trials, kill switch |
| `05-delivery/decisions/ADR-0008-database-roles-and-access-paths.md` | Database roles, grants, cross-tenant access paths and the tested SECURITY DEFINER review (accepted in principle) |
| `05-delivery/decisions/ADR-0009-second-factor-step-up-and-recovery.md` | Who needs a second factor, TOTP at sign-in and step-up, sessions, account recovery by number of officers |
| `05-delivery/decisions/ADR-0010-block-administration-and-collection-coordination.md` | Block scope, block roles and the ceiling, collection coordination projection, activation, founder decisions B1 to B7 and C1 to C7, conflicts surfaced |
| `04-specs/platform/feature-control.md` | Feature control specification: decision order, "off" behaviour, owner console, Features page, add-ons, villa basics, developer rules |
| `05-delivery/decisions/ADR-0006-direct-upi-first.md` | Direct UPI into the society's account as the default; gateway optional (proposed) |
| `04-specs/payments/direct-upi.md` | Direct UPI design, research findings, confirmation options, risks |
| `02-business/pre-launch-spend-plan.md` | Free tiers until launch (decided) versus spending early; unavoidable launch costs and timing |
| `05-delivery/decisions/ADR-0005-brand-theme-and-configuration.md` | Brand, theme, plans and features in config; neutral identifiers; white-label levels |
| `04-specs/config/README.md` | Config specification: files, loaders, entitlements, white label, CI checks, how-tos |
| `04-specs/analytics/event-catalogue.md` | Product analytics events (first-party, no personal data) for the metrics plan |
| `05-delivery/templates/weekly-update-template.md` | Friday five-line update (operating model section 9) |
| `05-delivery/updates/` | Your Friday updates, one file per week |
| `04-specs/config/starter/` | Starter `config/` (brand, theme, locales, plans, features, schemas, placeholder assets) and `scripts/config/` to copy in phase 0 |
| `05-delivery/templates/` | ADR, spec, screen spec, ticket, release notes, incident review, runbook, retro templates |

### 06-operations

| File | Purpose |
| --- | --- |
| `06-operations/environments-and-access.md` | Environments, accounts, secrets, access policy |
| `06-operations/dev-environment.md` | Dev environment under D-10: local services, API image, dev web deploy |
| `06-operations/runbooks.md` | RB-01 to RB-10 |
| `06-operations/support-playbook.md` | Channels, severity, case recording, FAQ list |

### 07-security-compliance

| File | Purpose |
| --- | --- |
| `07-security-compliance/threat-model-wave-1.md` | Assets, entry points, threats and controls (T1 to T26) |
| `07-security-compliance/pre-bootstrap-security-readiness.md` | Gate report: is the blueprint secure and consistent enough to start Phase 0 |
| `07-security-compliance/privacy-dpdp.md` | DPDP roles, data inventory, features, documents to produce |
| `07-security-compliance/legal-and-compliance-checklist.md` | Items for lawyer and chartered accountant, with deadlines |

### 08-reference

| File | Purpose |
| --- | --- |
| `08-reference/48-glossary-and-sources.md` | Glossary and research sources |

## Document lifecycle

- Requirements change through pull requests to `01-product`; specs are updated to match before code.
- Every wave starts by writing its specs (page inventory lists them) and its backlog, using `05-delivery/templates/`.
- `/document-release` keeps docs and the changelog current at every release.

## Discussions, brainstorms and research (background only)

| File | What |
| --- | --- |
| `09-discussions/README.md` | How to use this folder; list of records |
| `09-discussions/2026-11-12-block-administration-proposal-v2.md` | Approved proposal for block administration and collection coordination (background; ADR-0010 governs) |
| `09-discussions/2026-11-12-agency-agents-evaluation.md` | Evaluation of msitarzewski/agency-agents |
| `09-discussions/2026-11-12-config-and-white-label.md` | Rename any time, white label and theme in config |
| `09-discussions/2026-11-12-direct-upi-research.md` | Avoiding gateway fees with direct UPI |
| `09-discussions/2026-11-12-feature-control-and-villas.md` | Owner feature controls, community types and villas |
| `09-discussions/2026-11-12-founder-skill-and-unit-economics.md` | founder-skill evaluation and the first unit economics |
| `09-discussions/2026-11-12-gaps-brainstorm.md` | What else is missing (founder plus developer view) |
| `09-discussions/2026-11-12-online-docs-synced.md` | Online documents synced with the repository; docs site built |
| `09-discussions/2026-11-12-pre-bootstrap-security-audit.md` | Pre-bootstrap security audit, founder decisions FD-1 to FD-5 and the consistency check |
| `09-discussions/2026-11-12-naming.md` | Product name |
| `09-discussions/2026-11-12-project-management.md` | Project management: Jira or GitHub |
| `09-discussions/2026-11-12-readiness-reviews.md` | "Are we ready to develop?" |
| `09-discussions/2026-11-12-registration-timing.md` | When to register the business |
| `09-discussions/2026-11-12-skills-evaluation.md` | Evaluation of six Claude skills (Jeffallan/claude-skills) |
| `09-discussions/2026-11-12-spending-and-claude-offer.md` | Free tiers versus spending; Claude open source offer |
| `09-discussions/2026-11-28-s0-07-prototype-decisions.md` | PROPOSED decisions for the W1-S0-07 prototype only (D-21); not a spec change |
| `09-discussions/earlier-sessions.md` | Earlier work (before 12 November 2026 discussions above) |
| `09-discussions/parked-ideas.md` | Parked ideas (not in the plan yet) |

### 10-online-documents: archived copies of the online documents

| File | Purpose |
| --- | --- |
| `10-online-documents/README.md` | Which copy is the master, how the export was made, how to refresh it |
| `10-online-documents/brd-and-prd-complete-lifecycle.md` | Archived copy of the combined online BRD and PRD (sections 1 to 49) |
| `10-online-documents/architecture-and-technical-design.md` | Archived copy of the online architecture and technical design review |
| `10-online-documents/early-prd-draft.md` | Archived copy of the first PRD draft (superseded) |
| `10-online-documents/diagrams/` | The four diagrams embedded in the online BRD and PRD: source (`source/*.jsx`) and rendered SVG |

### Documentation site

The site is built from this folder, the repository root files and the source files under `04-specs`. It is a reader only; it never holds content of its own. Build, run and check instructions are in `tools/docs-site/README.md` at the repository root. Configuration: `mkdocs.yml` and `tools/docs-site/hooks.py`.
