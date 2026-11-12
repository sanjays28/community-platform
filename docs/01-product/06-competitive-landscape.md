# 6. Competitive landscape and positioning as opportunities

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 6. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

The incumbents have broad suites, so the strategy is to match their baseline where customers expect it and win through the gaps they leave. Evidence labels: **DOC** documentation read, **ADV** vendor-advertised, **USER** user review, **INF** inference, **NV** not verified. Nothing here was tested hands-on; each ADV claim describes what a vendor publishes.

## 6.1 Who is in the market

| Player | Origin and stance | Strengths (ADV unless noted) | Gaps and openings |
| --- | --- | --- | --- |
| **MyGate** | Gate-first (2016); now "society ERP" | Scale; visitor management with pre-approval; polls; marketplace; parking module; smart locks; boom-barrier pass; complaints with escalation matrix; accounting with AI bank reconciliation (June 2026 changelog, DOC); white-label for builders (UAE case study) | Platform fee on app payments (DOC); advertiser and marketplace monetisation raises privacy and ad concerns (INF); quote-driven sales for large deals (INF) |
| **ADDA** | Community and accounting (2009); ad-free, "DPDP certified" claims | Visitor approvals; helpdesk; amenity booking; maintenance autopay; panic alert; elevator integration; large-community offering for 500+ homes | Third-party integrations requested by users (USER, [Techjockey](https://www.techjockey.com/brand/apartment-adda)); conflicting scale claims; positions against free products |
| **NoBrokerHood** | Gate-first (2018) from the NoBroker group; free-to-start entry | Scale claims; amenities with booking rules, class schedules and attendance; payments; reconciliation with virtual accounts; PCI-DSS level 1 and ISO 27001 claimed; brand monetisation | Advertising on the platform; WhatsApp dispatch is advertised, so the WhatsApp angle is contested |
| **ApnaComplex** | Accounting-led | Collection gateway with per-unit virtual accounts (DOC) | Narrower suite; dated position (INF) |
| **Bhupe, DGate** | Newer or regional | Not verified | NV: could not be retrieved |
| **WhatsApp-native newcomers** (Torvi, Nandy) | Landing pages only | WhatsApp-first workflow | Unproven depth and scale (NV) |
| **SocietyKit, others** | Smaller accounting-first tools | Low entry price points | Breadth and reliability unknown (NV) |

## 6.2 Feature baseline: what customers will assume

| Capability | MyGate | ADDA | NoBrokerHood |
| --- | --- | --- | --- |
| Visitor pre-approval and gate logging | ADV | ADV | ADV |
| Accounting and online collection | DOC | ADV | DOC |
| Bank reconciliation | DOC (2026) | ADV | DOC |
| Helpdesk and escalation | ADV | ADV | NV |
| Amenity booking | NV | ADV | ADV |
| Polls and notices | ADV | ADV | NV |
| Marketplace | ADV | ADV (Discover) | ADV |
| Advertising | ADV | Ad-free (ADV) | ADV |
| Smart locks and boom barriers | ADV | NV | NV |
| Elevator integration | NV | ADV | NV |
| White label for builders or operators | ADV | NV | NV |
| Data protection certification claimed | NV | DPDP (ADV) | PCI-DSS, ISO 27001 (ADV) |

Interpretation: every suite has gate, accounting, collection and reconciliation. A new product cannot sell on having these. It sells on how well they work and on what the incumbents do not do.

## 6.3 Opportunities the gaps create

| # | Opportunity | Evidence | What we build | Module |
| --- | --- | --- | --- | --- |
| OP1 | **Treasurer-grade accounting that an auditor accepts** | Reconciliation is advertised everywhere, so quality is the differentiator (INF) | Double-entry ledger, versioned allocation, explainable invoices, audit trail | Finance |
| OP2 | **Honest payment states** | A resident's claim and a bank credit are different facts (design insight) | Claim, evidence, verify, apply; no "paid" before verification | Finance |
| OP3 | **No-install resident access** | Install friction is a hypothesis to test | WhatsApp link plus PWA | Apps |
| OP4 | **Transparent pricing, no resident-side fees** | MyGate's platform fee is documented | Public price list; optional pass-through | Platform |
| OP5 | **Privacy-first by default** | ADDA's stance shows demand; claims overlap | Opt-in only brand features; DPDP-ready design and consent records | Platform |
| OP6 | **Builder and facility-company console** | MyGate sells white label; others NV | Multi-society console, custom branding, delegated roles | Analytics and org |
| OP7 | **Open API and integrations** | Users ask for integrations (USER) | Public API, webhooks, Tally export | Integrations |
| OP8 | **Small societies and tier 2 and 3 cities** | Incumbents lead with premium communities (INF) | Self-serve onboarding, low minimum price, regional languages | Platform |
| OP9 | **Accounting as a service with partner CAs** | Not found among incumbents (NV) | CA workspace, audit pack, managed books | Finance |
| OP10 | **Absentee-owner experience** | Under-served group (INF) | Owner statements, tenant-payment visibility, remote verification | Residents |
| OP11 | **Committee-term handover and governance continuity** | Rotation causes record loss (hypothesis) | Handover workflow, role terms, archives | Governance |
| OP12 | **Villa, layout and mixed-use communities** | Platforms are flat-centric (INF) | Plot and parcel model, road-wise gates and billing | Registry |

## 6.4 Where not to fight first

Do not open by competing on gate hardware, marketplace scale or advertising reach. These depend on installed base and capital. Treat them as phase-two or partnership plays, entered when the base exists.

## 6.5 Positioning statements (hypotheses)

- For committees: "The only society platform whose books your auditor accepts, with payments that reconcile themselves."
- For residents: "See what you owe and why, pay in one tap from WhatsApp, and get a receipt."
- For builders and operators: "Run every society under your brand from one console."
