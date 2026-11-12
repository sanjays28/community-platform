# 47. Wave 1 build plan, sprint by sprint

> **Superseded order:** for the solo founder working with gstack, the ticket order in `docs/05-delivery/backlog/wave-1.md` (frontend first on mocks, then backend; ADR-0003) replaces the sprint order below. Scope is unchanged.

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 47. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

Wave 1 (section 32) delivers the core: platform, residents, finance, notices, helpdesk basics, dashboards, WhatsApp reminders, the resident web app and the admin web app, plus Open Books (USP-01) and zero-fee payments with privacy controls (USP-18). The plan below uses two-week sprints. Durations assume the section 32.2 team; with fewer people, keep the order and stretch the dates. Backend and frontend work on the same sprint goal in parallel: backend builds the endpoint, frontend builds the screen against the generated client.

## 47.1 Before sprint 0

| Task | Why | Reference |
| --- | --- | --- |
| Engage a part-time senior backend reviewer | Review of ledger, tenancy, auth, infrastructure | Section 37.4 |
| Get quotes and sandbox accounts: payment gateway, WhatsApp provider, SMS, email | Needed by sprints 6 and 7 | OQ-3, OQ-4, OQ-5 |
| Line up 3 to 5 pilot societies and one chartered accountant | Real data and audit acceptance | Section 33.3, OQ-8 |
| Legal advice on retention, consent text and data processing agreement | Needed by sprint 12 | OQ-9 |
| Set up AWS accounts, GitHub organisation, domain, Sentry | Sprint 0 depends on it | Section 42 |

## 47.2 Sprints

| Sprint | Goal | Main requirements | Done when |
| --- | --- | --- | --- |
| 0 | Foundations | Monorepo (38.1), CLAUDE.md (46.1), Docker Compose, CI with lint, types and tests, Terraform for dev, core kernel skeleton (config, db, errors, logging), design tokens, first ADRs | A "hello" endpoint and web page deploy to dev automatically from `main` |
| 1 | Sign-in, roles and isolation | PLT-01, PLT-04, GEN-06; `core/auth`, `core/tenancy`, `core/permissions`, `core/audit`; RLS helper and coverage test; isolation test harness | A user signs in with OTP, holds roles in two societies, and isolation tests prove neither society sees the other |
| 2 | Society setup | PLT-02, PLT-03, PLT-05, PLT-10, GEN-14; admin web shell and navigation | An admin creates a society, builds towers and units, and invites committee members |
| 3 | Residents and import | RES-01, RES-02, RES-06, RES-08, RES-13, RES-14, GEN-07 | A 500-unit spreadsheet imports with a dry-run error report; the directory respects privacy settings |
| 4 | Ledger core | FIN-01, FIN-06, FIN-19, FIN-20; balances table, nightly invariant job, property tests | Opening balances import; manual journals need maker-checker; all invariant tests pass |
| 5 | Billing | FIN-02, FIN-03, FIN-04, FIN-05 | A billing run previews, is approved by a second person, publishes numbered invoices, and totals match exactly |
| 6 | Notifications | GEN-04, GEN-15, INT-01, INT-02, COM-01, COM-02, COM-05; outbox dispatcher and job queue | A published bill sends WhatsApp, SMS or email by preference with delivery status; notices reach the chosen audience |
| 7 | Online payments | FIN-07, FIN-11, FIN-12, USP-18 (zero-fee collection); pay-link page; webhooks | A resident pays from a WhatsApp link without signing in; receipt arrives in seconds; duplicates are impossible |
| 8 | Offline payments and reconciliation | FIN-08, FIN-09; exceptions queue | A treasurer uploads a bank statement and at least 90% of referenced credits match automatically on pilot data |
| 9 | Collections and resident app | FIN-13, FIN-14, FIN-26, FIN-30; resident PWA (dues, pay, statement, notices) | Reminders go by aging bucket; residents see their statement; the collection dashboard is correct against the ledger |
| 10 | Expenses and Open Books | FIN-15, FIN-21, USP-01; vendor master basics | Expenses need approval before payment; financial statements reconcile to the trial balance; owners see Open Books |
| 11 | Helpdesk and polls | HLP-01 to HLP-06, COM-09 | Residents raise tickets with photos; staff resolve; residents confirm or reopen; polls work with one vote per unit |
| 12 | Dashboards, privacy and exit | ANL-01 to ANL-03, ANL-12, GEN-16, GEN-20, PLT-15 | Role dashboards load in under 3 seconds; consent ledger and data export work; offboarding produces a full export |
| 13 | Onboarding, support and hardening | PLT-08, PLT-09, GEN-19; load test (42.5); security review and external penetration test; runbooks (45.3) | A new society reaches its first bill within 60 minutes of focused work; section 43 gates all pass |
| 14 | Pilot launch | Onboard pilot societies; fix issues; weekly reviews | Wave 1 exit gate (section 32.1): a pilot runs a full billing cycle with reconciliation and auditor-accepted exports |

## 47.3 Parallel tracks during wave 1

- **Design:** screens for the next sprint are designed one sprint ahead, using the key screens listed in each module section.
- **Translations:** English first; Kannada and Hindi catalogues added from sprint 9 for resident-facing screens.
- **Content:** help-centre articles and onboarding checklists written alongside each feature (GEN-18).
- **Wave 2 preparation:** from sprint 10, ADRs 12 and 13 (mobile app structure, Redis and real-time) and the Handover and Defect Shield design (section 36).

## 47.4 After wave 1

Repeat the same pattern for each later wave: list the requirements from section 32.1, order them by the dependencies in section 32.4, split them into sprints with a "done when" line taken from each requirement's acceptance criteria, and keep the definition of done (section 44.4) unchanged.
