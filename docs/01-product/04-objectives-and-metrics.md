# 4. Business objectives and success metrics

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 4. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

The business succeeds if societies pay for it, keep paying, and collect more money faster through it than without it. All targets below are proposals to be recalibrated after the pilot; none is a forecast.

## 4.1 North star and guardrails

| Measure | Definition | Why |
| --- | --- | --- |
| **North star: verified collections per month** | Rupees of resident payments verified and applied through the platform in a month | It grows only when societies bill, residents pay and the money reconciles, which is the core value |
| Guardrail: incorrect auto-verifications | Payments auto-verified wrongly | Must stay at zero; one error destroys trust in the ledger |
| Guardrail: uptime of gate services | Availability of visitor approval and guard app | A gate outage is a security incident |
| Guardrail: cross-tenant incidents | Any exposure of one society's data to another | Must stay at zero |
| Guardrail: support load | Support hours per society per month | Controls the unit economics of small societies |

## 4.2 Objectives by horizon

| Objective | Month 0 to 6 | Month 6 to 12 | Month 12 to 24 | Month 24 to 36 |
| --- | --- | --- | --- | --- |
| Prove the core with real money | Pilot society runs one real cycle | 10 paying societies | 100 societies | 400 to 1,000 societies |
| Units under management | Pilot size | 2,000 | 20,000 | 100,000 to 250,000 |
| Collection improvement | Shadow-mode parity | Collection within agreed days improves by a measurable margin against each society's baseline | Same, across cohort | Same |
| Residents reached without an install | Measure | 60 percent or more open invoices from a link | 70 percent | 75 percent |
| Revenue model | Pricing tested | Subscription live | Payment-linked and add-on revenue live | Marketplace, devices, white label if justified |
| Gate security | Not started | Design and partner selection | Pilot at one or two societies | Generally available |
| Quality | Zero ledger errors in shadow mode | Zero incorrect auto-verifications | Same | Same |
| Retention | n/a | Gross logo retention 90 percent or more | 90 percent or more | 92 percent or more |
| Unit economics | Cost per society mapped | Support hours per society falling | Gross margin on subscription 70 percent or more | CAC payback within 12 months |

## 4.3 Product success metrics by module

| Module | Metric | Target (proposal) |
| --- | --- | --- |
| Finance | Treasurer time to issue and review a monthly run | Less than half the baseline |
| Finance | Share of bank credits matched with high or medium confidence | 80 percent or more |
| Finance | Days to collect 80 percent of dues | Shorter than baseline by a stated margin |
| Gate | Time from visitor arrival to approval decision | Median under 20 seconds |
| Gate | Visitor entries logged against entries made | 99 percent or more |
| Helpdesk | Median resolution time against SLA | Within SLA for 90 percent of tickets |
| Facilities | Amenity bookings made in the app against all bookings | 80 percent or more |
| Community | Weekly active residents | 40 percent or more of households |
| Governance | Meetings with notice, quorum and minutes recorded in the platform | 80 percent or more |
| Platform | Onboarding time per society | Under 5 working days; under 6 founder hours |

## 4.4 Business risks the objectives are designed to expose early

The objectives put cheap, early tests ahead of expensive builds: a pilot with real money before gate hardware, ten paying societies before a sales team, and a measured need before native apps and marketplace.
