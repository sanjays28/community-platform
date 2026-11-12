# 34. Metrics and analytics plan

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 34. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

Metrics are grouped so that each wave has a few that decide whether to proceed. Targets are set after the first pilot; this section defines what is measured and how.

## 34.1 North-star and business metrics

| Metric | Definition | Why it matters | Source |
| --- | --- | --- | --- |
| Homes under management | Units in active paying societies | Scale and revenue base | PLT |
| Share of dues collected on platform | Value of dues paid through gateway, virtual account or verified claim divided by total dues billed | Shows trust and unlocks payment-linked revenue | FIN |
| Net revenue per home | Total platform revenue divided by homes, per month | Unit economics | PLT, FIN, MKT |
| Gross margin per society | Revenue less messaging, hosting, support and payment costs | Whether small societies pay back | PLT, INT |
| Logo and revenue retention | Societies and revenue renewed after twelve months | Product value | PLT |
| Payback per society | Acquisition and onboarding cost divided by monthly gross margin | Whether growth is affordable | Finance |

## 34.2 Product and engagement metrics

| Metric | Definition | Module |
| --- | --- | --- |
| Days to first bill | Contract date to first published demand | PLT, FIN |
| Resident activation | Residents who log in or pay at least once in the first month, divided by units | RES, FIN |
| Collection rate | Collected divided by billed in the period | FIN |
| Reconciliation time | Treasurer minutes per month on reconciliation | FIN |
| Auto-match rate | Bank credits matched without manual action | FIN |
| Ticket SLA compliance | Tickets resolved within target | HLP |
| Resident satisfaction | Rating on closed tickets and periodic survey | HLP, COM |
| Notice read rate | Read divided by delivered | COM |
| Approval response time | Median seconds from gate request to resident answer | GATE |
| No-answer rate | Gate requests with no resident answer | GATE |
| Offline entry share | Gate entries recorded while offline | GATE |
| Feature adoption | Share of societies using each module | All |

## 34.3 Operations and quality metrics

| Metric | Definition |
| --- | --- |
| Availability | Uptime of core and gate paths against NFR-01 and NFR-02 |
| Error budget burn | Failed requests against allowance, per service |
| Message delivery | Delivered share by channel and provider |
| Message cost per society | Monthly provider cost, by notification type |
| Support load | Tickets and minutes per society per month, by cause |
| Incident count | Severity-one and severity-two incidents with time to resolve |
| Ledger invariants | Number of invariant check failures (target zero) |
| Isolation test pass rate | Cross-society tests passing (target 100 percent) |

## 34.4 Instrumentation plan

- An event taxonomy is defined per module (for example bill\_published, payment\_verified, visitor\_approved) with named properties and no personal data in event payloads.
- Product analytics uses first-party events stored in the platform; a third-party tool may be added later with a data processing agreement.
- Dashboards for the founder: weekly business review, wave gate scorecard, society health list. Dashboards for the team: errors, latency, queue depth, message cost.
- Every wave gate in section 32 maps to metrics here, and the review records the decision with the numbers at the time.

## 34.5 Review cadence

| Cadence | Forum | Content |
| --- | --- | --- |
| Daily | Team stand-up | Errors, incidents, pilot issues |
| Weekly | Product and pilot review | Adoption, collection, support causes, next fixes |
| Monthly | Business review | Unit economics, funnel, costs, risks (section 9) |
| End of wave | Gate review | Scorecard against the gate criteria and decision to proceed, adjust or stop |
