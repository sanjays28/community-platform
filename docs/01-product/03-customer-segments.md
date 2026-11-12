# 3. Customer segments and stakeholders

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 3. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

The product serves six customer segments with one platform; they differ in size, buyer, price sensitivity and which modules decide the sale. The segment sizes below are working definitions, not market statistics.

## 3.1 Segments

| Segment | Typical size | Who decides and pays | What wins the sale (hypothesis) | Modules that matter most | Main risk |
| --- | --- | --- | --- | --- | --- |
| **S1 Small society or building** | 20 to 100 units | A volunteer committee; pays from the maintenance fund | Low price, quick setup, clean maintenance billing, WhatsApp reminders | Finance, community, helpdesk | Low revenue per customer; support cost |
| **S2 Mid-size apartment complex** | 100 to 500 units | Committee with a treasurer and often a facility manager | Collection rate, reconciliation, visitor security, amenities | Finance, gate, helpdesk, facilities | Strong incumbent presence; switching friction |
| **S3 Large community** | 500 to 2,000 units | Committee plus professional facility manager | Reliability, depth, audit-ready accounts, role control, uptime | All modules, integrations | Long sales cycle; scale and SLA expectations |
| **S4 Township or mixed-use campus** | 2,000+ units; multiple towers, clubs, retail | Management company or builder-controlled body | Multi-entity structure, gate throughput, device integration, white label | Gate, IoT, facilities, analytics, API | Custom demands; hardware dependencies |
| **S5 Villa, plotted or layout community** | 30 to 800 plots | Layout association | Gate and road security, common-area billing, plot-wise accounting | Gate, finance, helpdesk | Different data model (plots, not flats) |
| **S6 Specialised residential** | Senior living, co-living, student hostels, gated rental communities | Operator company | Care, attendance, rent and deposit billing, occupancy | Resident lifecycle, finance, helpdesk | Different workflows; keep out of version 1 |

## 3.2 Buyer roles inside a society

| Role | Interest |
| --- | --- |
| **Economic buyer** | The committee, usually the president and treasurer; budget comes from the maintenance fund |
| **Daily user** | Treasurer, secretary, facility manager, guards, residents |
| **Influencers** | Residents who raise the idea, the auditor, neighbouring societies, builders |
| **Blockers** | A committee member with a rival vendor, residents opposed to fees or data collection, the incumbent vendor |

Society decisions need a general-body or committee vote in many cases. The product must make a case that a committee can present in a meeting: a one-page comparison, a price, a pilot plan, a data-protection note.

## 3.3 Legal forms the product must support

Indian housing associations take several legal forms, and governance rules differ by state (cooperative housing societies, apartment owners associations, registered societies and builder-maintained bodies). The platform therefore treats legal form and state as configuration for bye-laws, meeting rules, voting thresholds and document templates. The exact legal requirements per state need review by a lawyer familiar with housing law before the governance module is finalised (open question OQ-12).

## 3.4 Wider stakeholders

| Stakeholder | Relationship to CommunityOS |
| --- | --- |
| Builders and developers | Run communities before handover; potential white-label customers; source of leads at project launch |
| Facility-management companies | Operate many societies; buy a multi-society console |
| Security agencies and guards | Daily users of the gate module; agency owners may resell |
| Vendors and service providers | AMC, housekeeping, lift, water and pest-control contractors; maintenance workflows and marketplace |
| Banks and payment partners | Collection accounts, virtual accounts, gateway and settlement |
| WhatsApp and messaging providers | A critical channel dependency |
| Hardware partners | Boom barriers, RFID, ANPR cameras, smart locks, EV chargers |
| Auditors and accountants | Read ledgers and reports; influence the accounting design |
| Regulators and authorities | Data protection authority, RBI (payments), police verification processes, state registrars, RERA |
| Resident federations and associations | Distribution channel and credibility |
