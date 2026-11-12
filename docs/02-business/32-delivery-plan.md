# 32. Delivery plan

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 32. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

The plan follows sequence option C from section 8 (balanced): finance, community and helpdesk first, a lite visitor flow in wave 2, and the full gate in wave 3. The bands are not to scale; wave length depends on team size. Effort figures are the section 8 estimates.

[Diagram in the online BRD: delivery roadmap · 4 waves, 4 gates, not to scale]

## 32.1 Waves in detail

| Wave | Deliverables | Exit gate | Main risks |
| --- | --- | --- | --- |
| W1 Core | Platform and onboarding (PLT), residents and units (RES), finance (FIN), notices and polls (COM-01 to COM-05, COM-09), helpdesk basics (HLP-01 to HLP-06), role dashboards and report engine (ANL-01 to ANL-03, ANL-12), WhatsApp reminders, resident PWA, admin web | A pilot society runs a full billing cycle with reconciliation and auditor-accepted exports | Ledger correctness (PR5), onboarding time (PR10), treasurer trust (PR13) |
| W2 Operate | Lite visitor flow (GATE-01 to GATE-04 basics), facilities (FAC), governance (GOV core), integration layer v1 (INT-01 to INT-05), accounting-as-a-service pilot, resident native app, imports from competitor formats | 100 societies live and a first builder or FM-company pilot | Support load (PR1), Redis and real-time introduction (section 31) |
| W3 Gate | Full GATE, guard app with offline mode, staff and domestic help (STF), hardware adapters v1 with core IOT device and meter features, telephony and IVR, marketplace service booking pilot (MKT-01 to MKT-04), public API | Gate live at two societies for three months with no severity-one incident | Gate reliability (PR4), hardware partners (PR14), scope growth (PR11) |
| W4 Layers | Remaining IOT, marketplace extensions and sponsored placements (subject to O-3), fintech partner features, white label, benchmarking and predictive insights, integration marketplace | Each item backed by measured demand from the earlier waves | Decision O-3, regulatory fit (PR9) |

## 32.2 Team assumption

The plan assumes 4 to 6 engineers over 18 to 24 months, which gives roughly the 88 to 114 person-months in section 8. This is an assumption to validate once the first two waves show real velocity.

| Role | Headcount | Joins | Notes |
| --- | --- | --- | --- |
| Technical lead (also backend) | 1 | Start | Owns architecture, ledger and tenancy code review |
| Backend engineers (Python) | 2 | Start | FIN, PLT, RES first; GATE and INT later |
| Web engineer | 1 | Start | Admin web and resident PWA |
| Mobile engineer | 1 | Start of W2 | Resident app, then guard app; a second in W3 if the guard app slips |
| QA and DevOps | 1 | Start of W3, part time earlier | Automation, release pipeline, on-call set-up |
| Product and design | 1 each, part time | Start | Founder acts as product owner until a hire is made |
| Support and onboarding | 1 | Before 20 societies | Onboarding is a cost line, not an afterthought |

## 32.3 Cost model

Engineering cost is effort multiplied by the loaded monthly cost of a person. The loaded cost is not known yet, so the plan states the sensitivity instead of a guess: for every Rs 1 lakh of loaded monthly cost per person-month, the 88 to 114 person-months in section 8 cost Rs 88 to Rs 114 lakh. Add infrastructure, messaging, third-party fees, security testing and legal costs, which are tracked as separate lines (open question OQ-3 in section 35 covers validating them against real quotes).

## 32.4 Critical path and dependencies

- Tenancy, permissions and audit (PLT) precede everything.
- The ledger (FIN) precedes billing, expenses, fines, bookings with fees, payroll and marketplace payouts.
- The notification service precedes every module that sends messages.
- Real-time infrastructure and the native resident app precede the full gate.
- Hardware adapters and partner agreements have long lead times and must start before W3.
- Legal advice (section 9.4) and the state-law templates (OQ-12) must be in hand before GOV and payroll ship.

## 32.5 Quality and release strategy

- Each wave ends with a pilot, not a launch: a few real societies, weekly feedback, a go or no-go review against the gate.
- Release trains every two weeks for web and every four weeks for mobile; hotfix path for the gate.
- Test layers: unit tests for rules, ledger invariants as property tests, tenant isolation tests as a release gate, end-to-end journeys from section 26, and a device lab for the guard app.
- Feature flags allow a module to be shipped dark and enabled per society.

## 32.6 What can be cut if time or money runs short

In order of cutting: wave 4 items, predictive and benchmarking features, marketplace beyond service booking, IOT beyond meters, custom report builder, community feed extras, then GATE-21 to GATE-23. The core of wave 1 and the lite visitor flow are not cut.
