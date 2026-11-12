# 9. Assumptions, constraints, risks and compliance

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 9. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

The plan rests on ten assumptions that have not been verified, faces six hard constraints, and carries fourteen named risks; the compliance items at the end need a lawyer or chartered accountant before the related modules are finalised.

## 9.1 Assumptions

| ID | Assumption | If wrong |
| --- | --- | --- |
| PA1 | A third of target societies still use spreadsheets or basic tools and will pay for a better system | The addressable base shrinks; sales shifts to switching from incumbents |
| PA2 | Committees buy for transparency and collection, not only for gate security | Gate-first order (option B in section 8) becomes necessary |
| PA3 | Residents will open a WhatsApp link and pay without installing an app | Native apps move earlier |
| PA4 | WhatsApp utility messages stay at roughly Rs 0.15 to Rs 0.50 each | Reminder defaults and pricing change |
| PA5 | Gateways allow direct settlement to each society's bank account with workable onboarding times | Payment-linked revenue and collection design change |
| PA6 | Hardware partners will integrate through standard interfaces (RFID, relays, ANPR APIs) | Gate and IOT cost and timeline rise |
| PA7 | A 4 to 6 engineer team can be funded for 18 to 24 months | Scope shrinks to W1 and W2 |
| PA8 | Data hosted in India satisfies customers and regulators | A different hosting model is needed |
| PA9 | Societies accept a platform that does not hold their money | A different financial structure and licence are needed |
| PA10 | Incumbents will not respond quickly with price cuts or feature copying | Positioning must shift earlier |

## 9.2 Constraints

- **Team size and cash** limit how many modules can run in parallel.
- **Payment regulation:** the platform must not hold or route resident funds without the right authorisation.
- **Data protection law** applies to resident, visitor and staff data, with phased obligations.
- **Gate reliability:** gate services have far higher uptime expectations than billing.
- **Third-party dependence:** messaging provider, gateway, banks, hardware vendors and app stores set rules and lead times.
- **Housing law varies by state**, so governance features must be configurable, not hard-coded.

## 9.3 Risk register

Likelihood (L) and impact (I): low, medium, high. Ratings are judgement.

| ID | Risk | L | I | Mitigation | Early warning |
| --- | --- | --- | --- | --- | --- |
| PR1 | Unit economics do not support small societies | High | High | Minimum price, payment-linked revenue, add-ons, accounting service, self-serve onboarding | Support hours per society above plan |
| PR2 | Incumbents match features and use price or bundling | High | High | Compete on auditor-grade accounting, transparency, operators; avoid their strongest ground first | Win and loss notes show price as the main reason |
| PR3 | Gate build overruns and delays revenue | Medium | High | Balanced sequence; lite visitor flow first; hardware through partners | Gate estimates grow past 20 percent |
| PR4 | Gate outage creates a security incident | Medium | High | Offline-capable guard app, fallbacks, tight uptime, drills | Severity-one incidents at pilot |
| PR5 | Ledger bug or incorrect auto-verification | Low | Critical | Double-entry ledger, invariants, shadow mode, maker-checker | Any invariant alert |
| PR6 | Cross-society data leak | Low | Critical | Row-level security, isolation tests as a release gate, penetration test | Any isolation test failure |
| PR7 | Privacy breach involving visitor, vehicle or staff data | Medium | High | Data minimisation, retention limits, consent records, no facial recognition | Unplanned data exports |
| PR8 | Messaging provider changes pricing or suspends the number | Medium | High | Provider interface, SMS, email and print fallbacks, app parity | Quality rating drops |
| PR9 | Regulatory change in payments or data protection | Medium | Medium | Legal memo; configuration over code; watch list | New circular or rule |
| PR10 | Onboarding takes weeks per society | High | High | Import tools, templates, measure and automate the slowest step | Onboarding above five working days |
| PR11 | Scope creep from the full catalogue | High | Medium | Waves, ADRs for new modules, founder gate per wave | Backlog items outside the active wave |
| PR12 | Key-person and small-team fragility | High | Medium | Runbooks, managed services, external reviewer for money code | Support absorbing engineering |
| PR13 | Treasurers keep parallel spreadsheets and never trust the platform | Medium | High | Shadow mode, auditor-accepted exports, gradual adoption | Pilot treasurer keeps a shadow ledger after W1 |
| PR14 | Hardware partner failure or lock-in | Medium | Medium | Adapter layer, two partners per device class | Partner SLA misses |

## 9.4 Compliance and legal landscape

These are issues to take to a lawyer or chartered accountant, not legal advice.

| Area | Why it matters | Effect on the product |
| --- | --- | --- |
| Data protection (DPDP Act and rules, phased) | Residents, visitors, staff and vehicles are personal data | Consent records, purpose limits, access and erasure workflows, breach plan, processor agreements, retention rules |
| Payments (RBI payment aggregator directions) | Holding or routing funds can need authorisation | Direct settlement, no pooling, licensed partners for virtual accounts |
| Tax on society charges (GST and income tax) | Treatment depends on entity type and thresholds | Configurable tax fields, accountant review of invoices and reports |
| State housing law | Cooperative, apartment owners and society laws differ | Configurable bye-laws, meeting and voting rules, template documents |
| Tenant and domestic-help verification | Police verification practices vary by state | Verification workflow with document storage, no promise of legal sufficiency |
| Electricity and water sub-metering | Resale and billing rules vary by state | Bill on behalf of the society using its tariff; legal review before launch |
| Labour law for staff payroll | Provident fund, state insurance and wage rules | Keep payroll lite and exportable; do not become a full payroll product |
| User-generated content (IT Act intermediary rules) | Community forums and marketplace listings | Moderation tools, takedown and grievance contact |
| CCTV and biometric data | High-risk personal data | No facial recognition; limited retention; integrate with partners rather than store video |
| Consumer protection and marketplace rules | Commerce between residents and vendors | Terms, dispute flow, seller verification |
| Karnataka Apartment (Ownership and Management) Bill 2026, and RERA defect liability | Builder handover within 60 days of occupancy certificate, one association per project, maintenance by super built-up area, structural audits after 30 years; RERA gives a 5-year defect liability period | Handover vault, Defect Shield, billing simulator, structural audit scheduler (section 36); configurable rules until the Bill is notified (OQ-17) |
