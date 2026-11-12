# 5. Revenue model and pricing

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 5. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

The base is a transparent per-unit subscription; the larger upside comes from layers that incumbents already monetise, each of which can be switched on, or deliberately left off, as a positioning choice. All prices and percentages here are hypotheses for pilot testing.

## 5.1 Revenue opportunities, ranked by fit and ease

| # | Stream | How it works | Evidence the market does it | Fit with our stance | Effort | Wave |
| --- | --- | --- | --- | --- | --- | --- |
| R1 | **Per-unit subscription** | Society pays per unit per month, tiered by modules, with a per-society minimum | All incumbents | Core | Low | W1 |
| R2 | **Payment-linked revenue** | Gateway convenience fee or revenue share on online collections, set by the society and shown before payment | MyGate publishes a [platform fee on app payments](https://mygate.com/blog/mygate/introduction-of-platform-fee-on-mygate-app-payments/) (DOC) | High if transparent and optional | Medium | W1 |
| R3 | **Implementation and onboarding fees** | One-time setup, data migration, training; higher for large communities | Common for ERP products (INF) | High | Low | W1 |
| R4 | **Accounting as a service** | Partner chartered accountants run monthly books and audit preparation on the platform, paid per society | Not found among incumbents (NV) | Very high; fits the treasurer pain | Medium | W2 |
| R5 | **Add-ons and credits** | WhatsApp or SMS credits, extra storage, advanced analytics, dedicated support, SLA tiers | Standard SaaS | High | Low | W2 |
| R6 | **White-label licence** | Builders, facility companies and association managers run many societies under their brand | MyGate white-labelled a UAE-hosted platform for [Alef Group](https://me.mygate.com/case-study-page) (ADV) | High | Medium | W2 to W3 |
| R7 | **Smart devices and hardware partnerships** | Resale or referral margin on smart locks, RFID, barriers, ANPR, EV chargers, plus installation | MyGate sells smart locks (ADV) | Medium: adds logistics and support | High | W3 to W4 |
| R8 | **Marketplace commissions** | Home services, resident classifieds, local vendors; commission per order | MyGate and NoBrokerHood operate marketplaces (ADV) | Medium | High | W4 |
| R9 | **Sponsored brand placement** | Brands pay for hyperlocal reach; society shares revenue | NoBrokerHood advertises 5,000+ brands reaching 50 lakh+ households (ADV) | Possible later; opt-in per society and labelled | Medium | Decision O-3 in section 35 |
| R10 | **Financial products through licensed partners** | Society insurance, deposits for corpus funds, credit for major repairs, resident services; referral fees | Not verified among incumbents (NV) | Medium; needs regulated partners | High | W4 |
| R11 | **Vendor and workforce marketplace** | Verified guard agencies, housekeeping and technicians; lead fees | Partly in incumbent marketplaces (INF) | Medium | Medium | W4 |
| R12 | **Benchmark insights** | Anonymised cost and collection benchmarks for facility companies | Not found (NV) | Low until scale; privacy risk | Medium | W4 |

Ordering logic: W1 streams need only the finance and community modules. R4 and R6 exploit gaps in how incumbents sell. R7 to R11 depend on the resident base and trust built first.

## 5.2 Proposed subscription tiers

Prices per unit per month, excluding GST. Hypotheses to test; competitor prices are not used here because they were not verified.

| Tier | Modules included | Price (Rs per unit per month) | Society minimum (Rs per month) |
| --- | --- | --- | --- |
| **Essential** | Platform, residents, finance, community, helpdesk | 10 to 12 | 2,500 |
| **Complete** | Essential plus gate, facilities, staff and vendors, governance | 15 to 20 | 4,000 |
| **Enterprise** | Complete plus IoT, analytics, API, dedicated support and SLA, white label options | Custom | Custom |

Pricing principles:

- A public price list, no quote-only pricing for the first two tiers.
- No fee charged to residents by default. If the society chooses to pass the gateway fee on, it is shown before payment.
- Direct UPI into the society's own account is the default way to pay (FIN-38, ADR-0006), so most payments carry no gateway fee at all. Payment-linked revenue (R2) therefore depends on optional gateway use and later on bank partnerships, not on taxing resident payments.
- No advertising by default.
- Annual prepayment discount, and a price lock for the committee's term.
- A free pilot period of up to three months for the first societies in exchange for data access and a reference.

## 5.3 Unit economics sketch

Assumptions: 250 units on the Complete tier at Rs 8 (so the Rs 2,500 society minimum applies); five WhatsApp utility messages per unit per month at Rs 0.30 blended; infrastructure about Rs 1,000 per society per month at a few hundred societies (derived from the architecture specification's estimate of Rs 1.5 to 6 lakh a month for 100 to 1,000 societies); support two hours per society per month at Rs 500 an hour.

| Line | Monthly Rs |
| --- | --- |
| Subscription (minimum applies) | 2,500 |
| WhatsApp messages (250 x 5 x 0.30) | -375 |
| Infrastructure | -1,000 |
| Support (2 hours) | -1,000 |
| Contribution before payment-linked revenue | 125 |

Pricing is set at **Rs 10 to 20 per unit per month** (founder decision, November 2026), in the upper half of the observed market range of about Rs 7 to 25, and justified by Open Books, the Handover and Defect Shield and managed accounting rather than by a lower price. At 1,000 units and Rs 15, subscription is Rs 15,000 a month against roughly Rs 1,500 of messages, Rs 2,000 of infrastructure and Rs 2,000 of support, leaving about Rs 9,500. A 250-unit society at Rs 10 pays Rs 2,500, which is why the society minimum matters: support time does not shrink with society size. **Viability still depends on keeping support hours per society low through self-serve onboarding and controlled message volume, and is improved by payment-linked revenue (R2), add-ons (R5) and accounting services (R4).** All inputs are assumptions; validate them with real quotes and pilot data (open question OQ-3).

## 5.4 Decisions this section forces

1. Ad-free by default, or sponsored placement with revenue share? (Section 35, O-3.)
2. Does the company ever take a fee on resident payments, or is the gateway fee the society's decision only?
3. Which of R4, R6 and R7 does the founder want to pursue, since each changes the team and the risk profile?
