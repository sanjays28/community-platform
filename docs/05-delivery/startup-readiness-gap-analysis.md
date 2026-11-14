# Startup readiness: what we have and what is missing

Status: Living document, reviewed 14 November 2026. Purpose: before building, list everything a real early-stage startup needs from idea to paying customers, mark what exists, and decide when each missing item is produced. Review at every wave gate.

Status key: **Have**, **Partial**, **Missing**. Priority: **P0** before writing product code, **P1** before the first pilot society goes live, **P2** before charging money or public launch, **P3** later.

## 1. Product and design

| Item | Status | Where or what | Priority | Owner | Next action |
| --- | --- | --- | --- | --- | --- |
| Business and product requirements | Have | `docs/01-product`, `docs/02-business` | | | Keep updated by pull request |
| User journeys and user flows | Have | `docs/04-specs/flows` (58 diagrams) | | | Replace target scores with real ones after interviews |
| Screen specs and page inventory | Have | `docs/04-specs/screens`, `design/page-inventory.md` | | | Founder approval |
| Design system | Have (draft) | `design/design-system.md` | P0 | Founder | Approve colours and type |
| Low-fidelity wireframes of key screens | Missing | | P0 | Founder | Sketch 8 screens (A-03, A-19, A-23, A-25, R-03, R-04, P-03, R-10) on paper or a design tool and show them to 3 committee members before sprint 1. The clickable mock dashboard (milestone M1, end of sprint 4) then becomes the real prototype |
| Brand: final name check, logo, domain | Partial | "CommunityOS" is a working name | P1 | Founder | Trademark and domain search (legal checklist item 2); simple logo before store listing and website |
| Copy and translations (Kannada, Hindi) | Partial | English templates only | P1 | Founder plus native speakers | Translate resident-facing screens and templates before the pilot |
| Usability testing plan | Missing | | P1 | Founder | 5 residents and 3 committee members try the M1 mock dashboard and resident web; record where they get stuck; fix before pilot |

## 2. Customer and market validation

| Item | Status | Where or what | Priority | Owner | Next action |
| --- | --- | --- | --- | --- | --- |
| Customer discovery interviews | Missing | Guide ready: `customer-interview-guide.md` | P0 | Founder | 8 to 10 interviews (treasurers, secretaries, RGHCL committee members, 2 residents) in the next two weeks |
| Validated personas and pains | Partial | Personas in BRD section 10 are assumptions | P0 | Founder | Update after interviews |
| Willingness to pay at Rs 10 to 20 per unit | Partial | Assumption (OQ-1) | P0 | Founder | Ask in interviews; record answers |
| RGHCL facts: associations formed, who runs maintenance, occupancy | Missing | | P0 | Founder | Ask in your own project first (open question from the business discussion) |
| Pilot agreement template | Missing | | P1 | Founder with lawyer | One page: scope, free period, data handling, conversion price, exit |
| Demo script and demo data | Partial | Demo data spec in `docs/04-specs/data/seed-and-demo-data.md` | P1 | Founder | Write a 10-minute demo script around journeys J-1 to J-3 once M1 exists |

## 3. Business

| Item | Status | Where or what | Priority | Owner | Next action |
| --- | --- | --- | --- | --- | --- |
| Revenue model and pricing | Have | BRD section 5 | | | Validate in interviews |
| Financial model (costs, revenue, runway by month) | Partial | First unit economics model in `docs/02-business/unit-economics/` (built from list prices and estimates) | P1 | Founder | Replace estimates with quotes and pilot numbers; chartered accountant to check structure and GST treatment |
| Company incorporation, bank, GST, PAN, TAN | Missing | Legal checklist item 1 | P1 | Founder, CA | Before charging any society |
| Go-to-market collateral: one-page brochure (English and Kannada), simple website, WhatsApp intro message | Missing | | P1 | Founder | After interviews confirm the message |
| Pitch deck | Missing | | P3 | Founder | Only if raising money |

## 4. Engineering

| Item | Status | Where or what | Priority | Owner | Next action |
| --- | --- | --- | --- | --- | --- |
| Architecture, conventions, schema, API contract | Have | `docs/03-engineering`, `docs/04-specs` | | | Specialist review of schema and accounting |
| Accounting rules | Have (draft) | `docs/04-specs/accounting` | P0 | Founder, CA | CA review before sprint 7 |
| Analytics event list (exact events and properties) | Partial | Metrics plan in BRD section 34 | P1 | Founder | Write the event list before sprint 12 (ANL-12) |
| Data migration from other platforms (NoBrokerHood or Excel exports) | Partial | Import templates exist; competitor export mapping is PLT-14 (wave 2) | P1 | Founder | Ask the pilot society for a sample export; add a mapping before onboarding them |
| Mobile apps | Have (specs for waves 2 and 3) | `docs/04-specs/mobile` | | | Build in wave 2 |
| Specialist backend reviewer | Missing (identified as needed) | Engineering section 37.4 | P0 | Founder | Engage before sprint 5 |

Progress (14 November 2026): the repository, gstack and the first ticket, W1-S0-01 (monorepo skeleton), are done ([PR #1](https://github.com/sanjays28/community-platform/pull/1)).

## 5. Operations, legal and trust

| Item | Status | Where or what | Priority | Owner | Next action |
| --- | --- | --- | --- | --- | --- |
| Runbooks, support playbook, environments | Have | `docs/06-operations` | | | Rehearse in sprint 15 |
| Pilot onboarding playbook (training agenda, resident adoption kit: poster, WhatsApp announcement, help session) | Missing | BRD section 33.5 describes it | P1 | Founder | Write before sprint 16 |
| Help centre articles, plus Kannada videos, WhatsApp picture guides and a notice-board poster (GEN-22) | Missing | FAQ topic list in support playbook; ticket W1-S12-07 | P1 | Founder | Before the pilot |
| Privacy notice, terms, data processing agreement | Missing | `docs/07-security-compliance/privacy-dpdp.md` lists them | P1 | Lawyer | Before the first pilot handles real data |
| Registered business (company, LLP, or proprietorship with Udyam and GST), PAN and current account | Missing (decided: register later) | Not needed to build: sandbox and test modes cover sprints 9 to 11. Needed for the live pilot: DLT, WhatsApp verification, live gateway keys, invoices | P0 for the pilot | Founder with a chartered accountant | Start at sprint 12, about 8 weeks before the pilot (W1-S12-06) |
| DLT registration, WhatsApp Business, gateway partner | Missing | Legal checklist items 3 to 5 | P0 for the pilot (slow, 2 to 3 weeks after registration) | Founder | Apply right after registration (W1-S12-06) |
| Security testing | Planned | Sprint 15 | P1 | External tester | Book early |

## 6. What this means for the order of work

1. **This week:** customer interviews (section 2) and the name check start. Business registration and provider onboarding start at sprint 12 (section 5). Approve the P0 specs.
2. **Phase 0 bootstrap** while interviews run.
3. **Sprints 1 to 4:** mock dashboard (the prototype); usability tests at the end of sprint 4; adjust specs.
4. **Before sprint 7:** chartered accountant review of accounting specs; specialist reviewer engaged before sprint 5.
5. **Before the pilot (sprint 16):** legal documents, translations, onboarding playbook, help articles, brochure.
