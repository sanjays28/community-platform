# CommunityOS: BRD and PRD, Complete Product Lifecycle

!!! warning "Archived copy of an online document (exported 12 November 2026)"
    This page is a read-only copy of the online document. It is the combined BRD and PRD (sections 1 to 49). The master copy of every requirement, decision and spec is the rest of this `docs/` folder (see `10-online-documents/README.md`). Do not edit this page; change the master files instead.
    
    Online original: <https://claude.ai/artifact/52ejLbxoumMMzKJqwK8npe>

Nov 11, 2026 · @Sanjay

This is the single reference for what CommunityOS is, why it can win, and exactly what to build across its full lifecycle: a complete apartment and association management platform for India, from a 50-flat building to a 5,000-flat township.

## How to use this document

The document has two parts. **Part A (sections 1 to 36)** is the business and product requirements: what to build and why. **Part B (sections 37 to 47)** is the engineering blueprint: how to build it, for developers and AI coding assistants. Section 48 holds the glossary and sources.

**Snapshot notice (synced 12 November 2026):** the project repository's `docs/` folder is the master copy (ADR-0001), together with the wave 1 specs (accounting rules, schema, API contract, screen specs, acceptance tests), delivery plan and operations documents. This online document was brought back in line on 12 November 2026 with the decisions made after the first export: feature control per platform and per community, villa and plotted layouts, direct UPI, the pre-launch spend plan, unit economics and multi-role rules. Those changes are in the requirement tables of sections 11, 12, 13, 15, 17 and 18 and summarised in section 49. If the two ever disagree, the repository wins.

Part A (sections 1 to 9) is the business requirements document: why the product exists, who pays, how it earns and what to build first. Part B (sections 10 to 36) is the product requirements: what every module must do, precisely enough to build and test.

### Who reads what

| Reader | Start with | Then |
| --- | --- | --- |
| Founder, investor, partner | Sections 1, 2, 5, 8, 32 | 9, 33, 35 |
| Product manager, analyst | Sections 7, 10, 11, then the module sections | 26, 27, 28, 34 |
| Designer | Sections 10, 25, 26 | Screens listed in each module section |
| Backend and frontend engineers | The module sections, 29, 30, 31 | The separate *System Architecture & Technical Design Specification* |
| QA | Acceptance rules and business rules in each module | 30 |
| Sales and support | Sections 3, 5, 6, 33 | 12, 13 |

### Conventions

| Item | Convention |
| --- | --- |
| Requirement IDs | Module prefix plus number: `PLT` platform, `RES` residents, `GATE` gate and security, `FIN` finance, `COM` community, `HLP` helpdesk, `FAC` facilities, `STF` staff and vendors, `GOV` governance, `IOT` smart infrastructure, `MKT` marketplace, `ANL` analytics and organisation, `INT` integrations, `APP` apps and channels, `NFR` non-functional. Example: `FIN-12` |
| Priority | **P0** the module cannot go live without it. **P1** expected by customers in the first year. **P2** valuable, can wait for evidence |
| Suggested wave | **W1** to **W4** is a recommended build order from section 8. It is a proposal: the founder chooses what to pick and when |
| Evidence labels | **DOC** vendor documentation read. **ADV** vendor-advertised claim. **USER** user review. **INF** inference. **NV** not verified. Used where this document makes a claim about a competitor |
| Currency and dates | Indian rupees (Rs); dates in the Indian financial year (April to March) where it matters |
| Estimates | Every effort, cost and revenue figure is an assumption unless a source is cited, and is marked as one |

### How the pieces relate

This document defines **what** and **why**. The companion *CommunityOS: Complete System Architecture & Technical Design Specification* defines **how** for the finance-led core (Python with FastAPI, Next.js, PostgreSQL, modular monolith, row-level-security tenancy). Section 31 lists what changes in that specification now that the scope is the full platform.

## 1. Executive summary

CommunityOS is a complete, multi-tenant platform that runs an Indian residential community end to end: gate security, finance, helpdesk, facilities, communication, governance and services, for a 50-flat building as well as a 5,000-flat township.

### 1.1 The opportunity in four facts

1. **The category is proven and large.** Three incumbents each advertise roughly 25,000 or more communities and millions of homes (section 2). MyGate alone reports FY26 revenue of Rs 232 crore, up 34 percent.
2. **Software subscriptions are not where the money is.** Analysts size India's whole property management software market at about USD 92 million in 2025, which is small. The incumbents earn through payments, advertising and marketplace, smart devices and white-label deals. The opportunity is the platform plus the revenue layers on top of it (section 5).
3. **Incumbent positions leave openings.** Residents and committees complain about advertising, platform fees, opaque pricing, install friction and shallow accounting (section 6). Each is a product opportunity, not a reason to stay out.
4. **Compliance is moving.** India's data protection rules and the RBI's payment rules are raising the bar for vendors that handle resident data and money, which favours a product built for them from the start.

### 1.2 The product

Thirteen modules on one platform, delivered through a resident app, a guard app, an admin web console, WhatsApp and a PWA:

- **Run the gate:** visitors, deliveries, daily help, vehicles, guards, emergencies.
- **Run the money:** billing, collections, reconciliation, expenses, ledger, audit-ready reports.
- **Run the community:** notices, polls, events, documents, directory.
- **Run the building:** helpdesk, maintenance, assets, amenities, parking, utilities, staff, vendors.
- **Run the governance:** meetings, resolutions, elections, NOCs, compliance.
- **Grow the platform:** smart devices, marketplace, analytics, builder and facility-company dashboards, public API.

### 1.3 Why this can win (hypotheses to prove)

| # | Hypothesis | How it is tested |
| --- | --- | --- |
| H1 | Treasurers will switch for accounting that an auditor accepts without rework | Pilot books reproduced to the paisa; auditor review |
| H2 | Residents pay faster when the bill is explainable and the link opens without an install | Link-to-payment conversion in the pilot |
| H3 | Transparent per-unit pricing with no resident-side fees is a sales advantage | Interview and pricing tests |
| H4 | A privacy-first stance appeals, though ADDA already claims it | Win/loss notes |
| H5 | Builders and facility-management companies will pay for a white-label multi-society console | 5 to 10 buyer interviews |
| H6 | Small societies and tier 2 and tier 3 cities are underserved by premium-oriented incumbents | Pipeline and conversion by city tier |

### 1.4 How it earns

A per-unit subscription as the base, plus payment-linked fees, a marketplace, smart-device and hardware partnerships, white-label licences for builders and facility companies, and fintech-adjacent products (section 5). Revenue figures in this document are assumptions until the pilot proves them.

### 1.5 What we recommend and what the founder decides

The full catalogue is documented so any module can be picked at any time. The recommended order (section 8) puts a revenue-generating core first: finance, communication and helpdesk, then residents and facilities, then the gate with native apps, then smart devices and marketplace. The founder owns the decisions listed in section 35, chiefly the build order, the team and budget, the first customer segment, and which revenue layers to turn on.

## 2. Market opportunity and why now

The incumbents show that Indian housing societies will adopt and pay for a society platform, and that a blended revenue of roughly Rs 400 per home per year is achievable at scale once payments, advertising and devices are layered on a subscription. The total number of societies in India is not established by any source I could open, so the size of the long tail is the first thing to measure.

### 2.1 What the incumbents report

All figures are vendor-advertised (ADV) or press-release reproductions unless marked. Dates are as published; none was audited by me.

| Company | Reported scale | Reported revenue and funding | Source and evidence |
| --- | --- | --- | --- |
| **MyGate** | 27,000+ societies and 5 million+ homes; a vendor-cited report claims an 82 percent share of its category | FY26 revenue Rs 232 crore (up 34 percent); raised USD 23.6 million in June 2026 on top of USD 80 million earlier; target 10 million homes | [MyGate about page](https://mygate.com/about-us) (ADV); [funding report](https://www.pulse.bot/entrepreneurship/news/mygate-secures-225-cr-to-fuel-footprint-expansion-928a0f8c-4dfc-423f-b5b6-b5eb29ab9801/) (secondary, ADV) |
| **NoBrokerHood** | 25,000+ societies, 50 lakh+ households; claims 45 percent of the gated-community market in major metros | Over 5,000 brands advertised on the platform; PCI-DSS level 1 and ISO 27001 claimed | [Outlook Business press feature](https://www.outlookbusiness.com/spotlight/news-wire/from-gated-communities-to-connected-ones-how-india-s-premium-societies-are-becoming-hyperlocal-marketplaces) (sponsored, ADV) |
| **ADDA** | Site claims 25,000+ communities and 7.5 million+ users across 8 countries; a 2024 business-press report said its India client base exceeds 3,500 communities | Profitable per its CEO; planned Rs 15 crore India expansion in 2024 | [ADDA why page](https://ind.adda.io/why-adda) (ADV); [Business Standard, Nov 2024](https://business-standard.com/companies/news/adda-to-invest-rs-15-cr-for-expansion-in-india-s-society-management-market-124110100520_1.html) (press) |

The 25,000 and 3,500 figures for ADDA disagree. Either the 25,000 counts maintenance collection accounts across countries, or the two sources count different things. Treat all three "communities" numbers as marketing until a demo or customer reference confirms them (NV).

### 2.2 What the numbers imply

- **Blended revenue per home is about Rs 400 a year at the leader.** Rs 232 crore over about 5.7 million homes is roughly Rs 407 per home per year, about Rs 34 a month (INF: derived from two figures with different dates and definitions). That blends subscription, payment fees, advertising, devices and services. A pure subscription of Rs 5 to Rs 8 per unit per month is Rs 60 to Rs 96 a year, so subscription alone is a minority of the blended figure.
- **The software-only market is small.** Ken Research sizes India's property management software at [USD 92 million in 2025, growing 4.3 percent a year](https://www.kenresearch.com/india-property-management-software-market). This covers institutional and landlord software too, so it understates society spend, but it confirms that subscription revenue is not the prize.
- **The prize is the layers on top.** NoBrokerHood explicitly monetises brands through the app; MyGate reports advertiser demand rising and sells smart locks; both process large payment volumes. MyGate's own [site](https://mygate.com/?p=1049397) cites Rs 27,775 crore raised across nearly 4 crore invoices (undated, ADV).
- **Three players claim similar scale.** At 25,000 or more claimed communities each, this suggests heavy overlap or inflated counts. The addressable pool is therefore either much larger than the combined claims or already crowded. Which one is true is unknown.

### 2.3 Unknowns to close before committing capital

| Unknown | How to close it |
| --- | --- |
| Total number of housing societies and units in India, by size and city tier | Municipal and RERA registries, a market report, or a sampling study in 3 cities |
| Share of societies still on spreadsheets or no software | Door-to-door or RWA federation survey in two cities |
| Real churn and switching cost between incumbents | Interviews with 10 committees that switched |
| Willingness to pay by society size | Pricing interviews and pilot offers |
| Payment volume per unit per month | Pilot data |

### 2.4 Illustrative revenue scenarios

These are planning scenarios, not forecasts. Every input is an assumption until the pilot gives real data.

| Scenario (year 3) | Societies | Units | Blended revenue per unit per year (Rs) | Annual revenue |
| --- | --- | --- | --- | --- |
| Conservative | 400 | 100,000 | 150 | Rs 1.5 crore |
| Base | 1,000 | 250,000 | 250 | Rs 6.25 crore |
| Stretch | 3,000 | 750,000 | 400 | Rs 30 crore |

The stretch case needs a blended Rs 400 per unit, which is the leader's rough current figure after years of layering revenue. A new entrant should plan on the base case and treat the rest as upside.

### 2.5 Why now

- **Regulation favours trustworthy vendors.** Data protection rules apply in phases from 2027, and payment rules push platforms away from holding funds, which rewards a design that does neither (architecture specification, sections 11 and 14).
- **WhatsApp is now the default channel for residents, and business messaging is productised through providers.**
- **Incumbent advertising and platform fees are creating an opening** for a transparent alternative built around money and trust (section 36).
- **Large new township supply, and growing tier 2 and tier 3 cities**, add societies faster than incumbents can serve them (INF: MyGate reports expansion into Nashik, Lucknow and Mohali).

## 3. Customer segments and stakeholders

The product serves six customer segments with one platform; they differ in size, buyer, price sensitivity and which modules decide the sale. The segment sizes below are working definitions, not market statistics.

### 3.1 Segments

| Segment | Typical size | Who decides and pays | What wins the sale (hypothesis) | Modules that matter most | Main risk |
| --- | --- | --- | --- | --- | --- |
| **S1 Small society or building** | 20 to 100 units | A volunteer committee; pays from the maintenance fund | Low price, quick setup, clean maintenance billing, WhatsApp reminders | Finance, community, helpdesk | Low revenue per customer; support cost |
| **S2 Mid-size apartment complex** | 100 to 500 units | Committee with a treasurer and often a facility manager | Collection rate, reconciliation, visitor security, amenities | Finance, gate, helpdesk, facilities | Strong incumbent presence; switching friction |
| **S3 Large community** | 500 to 2,000 units | Committee plus professional facility manager | Reliability, depth, audit-ready accounts, role control, uptime | All modules, integrations | Long sales cycle; scale and SLA expectations |
| **S4 Township or mixed-use campus** | 2,000+ units; multiple towers, clubs, retail | Management company or builder-controlled body | Multi-entity structure, gate throughput, device integration, white label | Gate, IoT, facilities, analytics, API | Custom demands; hardware dependencies |
| **S5 Villa, plotted or layout community** | 30 to 800 plots | Layout association | Gate and road security, common-area billing, plot-wise accounting | Gate, finance, helpdesk | Different data model (plots, not flats) |
| **S6 Specialised residential** | Senior living, co-living, student hostels, gated rental communities | Operator company | Care, attendance, rent and deposit billing, occupancy | Resident lifecycle, finance, helpdesk | Different workflows; keep out of version 1 |

### 3.2 Buyer roles inside a society

| Role | Interest |
| --- | --- |
| **Economic buyer** | The committee, usually the president and treasurer; budget comes from the maintenance fund |
| **Daily user** | Treasurer, secretary, facility manager, guards, residents |
| **Influencers** | Residents who raise the idea, the auditor, neighbouring societies, builders |
| **Blockers** | A committee member with a rival vendor, residents opposed to fees or data collection, the incumbent vendor |

Society decisions need a general-body or committee vote in many cases. The product must make a case that a committee can present in a meeting: a one-page comparison, a price, a pilot plan, a data-protection note.

### 3.3 Legal forms the product must support

Indian housing associations take several legal forms, and governance rules differ by state (cooperative housing societies, apartment owners associations, registered societies and builder-maintained bodies). The platform therefore treats legal form and state as configuration for bye-laws, meeting rules, voting thresholds and document templates. The exact legal requirements per state need review by a lawyer familiar with housing law before the governance module is finalised (open question OQ-12).

### 3.4 Wider stakeholders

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

## 4. Business objectives and success metrics

The business succeeds if societies pay for it, keep paying, and collect more money faster through it than without it. All targets below are proposals to be recalibrated after the pilot; none is a forecast.

### 4.1 North star and guardrails

| Measure | Definition | Why |
| --- | --- | --- |
| **North star: verified collections per month** | Rupees of resident payments verified and applied through the platform in a month | It grows only when societies bill, residents pay and the money reconciles, which is the core value |
| Guardrail: incorrect auto-verifications | Payments auto-verified wrongly | Must stay at zero; one error destroys trust in the ledger |
| Guardrail: uptime of gate services | Availability of visitor approval and guard app | A gate outage is a security incident |
| Guardrail: cross-tenant incidents | Any exposure of one society's data to another | Must stay at zero |
| Guardrail: support load | Support hours per society per month | Controls the unit economics of small societies |

### 4.2 Objectives by horizon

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

### 4.3 Product success metrics by module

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

### 4.4 Business risks the objectives are designed to expose early

The objectives put cheap, early tests ahead of expensive builds: a pilot with real money before gate hardware, ten paying societies before a sales team, and a measured need before native apps and marketplace.

## 5. Revenue model and pricing

The base is a transparent per-unit subscription; the larger upside comes from layers that incumbents already monetise, each of which can be switched on, or deliberately left off, as a positioning choice. All prices and percentages here are hypotheses for pilot testing.

### 5.1 Revenue opportunities, ranked by fit and ease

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

### 5.2 Proposed subscription tiers

Prices per unit per month, excluding GST. Hypotheses to test; competitor prices are not used here because they were not verified.

| Tier | Modules included | Price (Rs per unit per month) | Society minimum (Rs per month) |
| --- | --- | --- | --- |
| **Essential** | Platform, residents, finance, community, helpdesk | 10 to 12 | 2,500 |
| **Complete** | Essential plus gate, facilities, staff and vendors, governance | 15 to 20 | 4,000 |
| **Enterprise** | Complete plus IoT, analytics, API, dedicated support and SLA, white label options | Custom | Custom |

Pricing principles:

- A public price list, no quote-only pricing for the first two tiers.
- No fee charged to residents by default. If the society chooses to pass the gateway fee on, it is shown before payment.
- No advertising by default.
- Annual prepayment discount, and a price lock for the committee's term.
- A free pilot period of up to three months for the first societies in exchange for data access and a reference.

### 5.3 Unit economics sketch

Assumptions: 250 units on the Complete tier at Rs 8 (so the Rs 2,500 society minimum applies); five WhatsApp utility messages per unit per month at Rs 0.30 blended; infrastructure about Rs 1,000 per society per month at a few hundred societies (derived from the architecture specification's estimate of Rs 1.5 to 6 lakh a month for 100 to 1,000 societies); support two hours per society per month at Rs 500 an hour.

| Line | Monthly Rs |
| --- | --- |
| Subscription (minimum applies) | 2,500 |
| WhatsApp messages (250 x 5 x 0.30) | -375 |
| Infrastructure | -1,000 |
| Support (2 hours) | -1,000 |
| Contribution before payment-linked revenue | 125 |

Pricing is set at **Rs 10 to 20 per unit per month** (founder decision, November 2026), in the upper half of the observed market range of about Rs 7 to 25, and justified by Open Books, the Handover and Defect Shield and managed accounting rather than by a lower price. At 1,000 units and Rs 15, subscription is Rs 15,000 a month against roughly Rs 1,500 of messages, Rs 2,000 of infrastructure and Rs 2,000 of support, leaving about Rs 9,500. A 250-unit society at Rs 10 pays Rs 2,500, which is why the society minimum matters: support time does not shrink with society size. **Viability still depends on keeping support hours per society low through self-serve onboarding and controlled message volume, and is improved by payment-linked revenue (R2), add-ons (R5) and accounting services (R4).** All inputs are assumptions; validate them with real quotes and pilot data (open question OQ-3).

**First unit economics model (12 November 2026, founder-cfo skill).** Cost per flat is about Rs 1.5 to 1.8 a month, so the variable margin is healthy at any price in the range. Messaging is not the risk (about 7.6 messages per flat cost about Rs 1.3). Fixed infrastructure is: the planned production setup costs about Rs 34,700 a month and needs about 2,600 billed flats to break even at Rs 15, while a lean setup for the first societies (about Rs 11,300 a month) breaks even at about 850 flats. Direct UPI (FIN-38) and asking societies to pay our invoice by NEFT or UPI remove the 2.36% gateway fee. Details, scenarios and how to re-run: repository `docs/02-business/unit-economics/` and section 49.4.

### 5.4 Decisions this section forces

1. Ad-free by default, or sponsored placement with revenue share? (Section 35, O-3.)
2. Does the company ever take a fee on resident payments, or is the gateway fee the society's decision only?
3. Which of R4, R6 and R7 does the founder want to pursue, since each changes the team and the risk profile?

## 6. Competitive landscape and positioning as opportunities

The incumbents have broad suites, so the strategy is to match their baseline where customers expect it and win through the gaps they leave. Evidence labels: **DOC** documentation read, **ADV** vendor-advertised, **USER** user review, **INF** inference, **NV** not verified. Nothing here was tested hands-on; each ADV claim describes what a vendor publishes.

### 6.1 Who is in the market

| Player | Origin and stance | Strengths (ADV unless noted) | Gaps and openings |
| --- | --- | --- | --- |
| **MyGate** | Gate-first (2016); now "society ERP" | Scale; visitor management with pre-approval; polls; marketplace; parking module; smart locks; boom-barrier pass; complaints with escalation matrix; accounting with AI bank reconciliation (June 2026 changelog, DOC); white-label for builders (UAE case study) | Platform fee on app payments (DOC); advertiser and marketplace monetisation raises privacy and ad concerns (INF); quote-driven sales for large deals (INF) |
| **ADDA** | Community and accounting (2009); ad-free, "DPDP certified" claims | Visitor approvals; helpdesk; amenity booking; maintenance autopay; panic alert; elevator integration; large-community offering for 500+ homes | Third-party integrations requested by users (USER, [Techjockey](https://www.techjockey.com/brand/apartment-adda)); conflicting scale claims; positions against free products |
| **NoBrokerHood** | Gate-first (2018) from the NoBroker group; free-to-start entry | Scale claims; amenities with booking rules, class schedules and attendance; payments; reconciliation with virtual accounts; PCI-DSS level 1 and ISO 27001 claimed; brand monetisation | Advertising on the platform; WhatsApp dispatch is advertised, so the WhatsApp angle is contested |
| **ApnaComplex** | Accounting-led | Collection gateway with per-unit virtual accounts (DOC) | Narrower suite; dated position (INF) |
| **Bhupe, DGate** | Newer or regional | Not verified | NV: could not be retrieved |
| **WhatsApp-native newcomers** (Torvi, Nandy) | Landing pages only | WhatsApp-first workflow | Unproven depth and scale (NV) |
| **SocietyKit, others** | Smaller accounting-first tools | Low entry price points | Breadth and reliability unknown (NV) |

### 6.2 Feature baseline: what customers will assume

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

### 6.3 Opportunities the gaps create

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

### 6.4 Where not to fight first

Do not open by competing on gate hardware, marketplace scale or advertising reach. These depend on installed base and capital. Treat them as phase-two or partnership plays, entered when the base exists.

### 6.5 Positioning statements (hypotheses)

- For committees: "The only society platform whose books your auditor accepts, with payments that reconcile themselves."
- For residents: "See what you owe and why, pay in one tap from WhatsApp, and get a receipt."
- For builders and operators: "Run every society under your brand from one console."

## 7. Product map: modules, channels and platform

![Product map: 13 modules, 5 channels, 1 platform foundation](diagrams/product-map.svg)

Every module is reached through the same five channels and rests on one platform foundation, so a feature built once (a notification, a role, an audit entry) works across all thirteen modules.

### 7.1 Module index

| Prefix | Module | One-line purpose | Main users | PRD section |
| --- | --- | --- | --- | --- |
| PLT | Platform, tenancy and onboarding | Create and configure societies, users, roles, subscriptions | Platform staff, admins | 12 |
| RES | Resident and unit lifecycle | Know who lives where, and manage move-in, move-out and tenancy | Admins, residents | 13 |
| GATE | Gate and security | Control who and what enters, with logs, approvals and emergencies | Guards, residents, security heads | 14 |
| FIN | Finance and accounting | Bill, collect, reconcile, spend and report | Treasurer, auditor, residents | 15 |
| COM | Community and communication | Inform, consult and connect residents | Committee, residents | 16 |
| HLP | Helpdesk and maintenance | Resolve complaints and keep assets maintained | Residents, facility staff | 17 |
| FAC | Facilities and utilities | Amenities, parking, water and power metering, inventory | Residents, facility managers | 18 |
| STF | Staff, vendors and domestic help | Manage the people and companies who serve the society | Facility managers, guards, vendors | 19 |
| GOV | Governance and compliance | Meetings, resolutions, elections, NOCs, rules and fines | Committee, members | 20 |
| IOT | IoT and smart infrastructure | Connect barriers, locks, meters and sensors | Facility managers | 21 |
| MKT | Marketplace and services | Home services, classifieds, vendors, commerce | Residents, vendors | 22 |
| ANL | Analytics, admin console and organisation layer | Dashboards, benchmarks, multi-society control | Committee, builders, operators | 23 |
| INT | Integrations and public API | Connect gateways, messaging, accounting tools and partners | Developers, partners | 24 |

## 8. Prioritisation: what to build and when

Finance is the revenue engine and the gate is the daily-use anchor, so the real choice is which comes first; the balanced route starts with finance plus a lightweight visitor flow, then builds the full gate once the base exists. The founder decides; this section gives the evidence.

### 8.1 Module scoring

![Module priorities: value against effort, 13 modules](diagrams/module-priorities.svg)

Scores are my judgement on a 1 to 5 scale (effort: 5 is heaviest) and should be challenged in review.

| Module | Customer value | Revenue potential | Effort | Differentiation vs incumbents | Depends on | Suggested wave |
| --- | --- | --- | --- | --- | --- | --- |
| PLT Platform | 5 | 4 | 3 | Medium: self-serve onboarding, transparent pricing | None | W1 |
| RES Residents | 4 | 2 | 2 | Medium: absentee owners, villas and plots | PLT | W1 |
| FIN Finance | 5 | 5 | 4 | High: auditor-grade books, honest payment states | PLT, RES | W1 |
| COM Community | 3 | 2 | 2 | Low | PLT, RES | W1 |
| HLP Helpdesk | 4 | 3 | 2 | Medium | PLT, RES | W1 |
| FAC Facilities | 3 | 3 | 3 | Low | FIN, RES | W2 |
| STF Staff and vendors | 3 | 2 | 3 | Low | PLT | W2 |
| GOV Governance | 3 | 2 | 2 | Medium: handover, state rules | PLT, COM | W2 |
| ANL Analytics and organisations | 3 | 4 | 3 | High for builders and operators | All data modules | W2 |
| INT Integrations | 3 | 3 | 3 | Medium | Stable API | W2 |
| GATE Gate and security | 5 | 4 | 5 | Low at first: matches incumbents | PLT, RES, STF, native apps | W3, with a lite flow in W1 |
| IOT Smart infrastructure | 3 | 4 | 5 | Low | GATE, INT | W4 |
| MKT Marketplace | 3 | 4 | 4 | Low | RES, FIN, installed base | W4 |

### 8.2 Three possible sequences

| Option | Order | Strengths | Weaknesses | Choose if |
| --- | --- | --- | --- | --- |
| **A. Finance-led** | Finance, community, helpdesk first; gate in W3 | Earliest revenue; lowest hardware risk; matches the existing design | Weaker daily-use pull; residents open it monthly | Cash is tight and accounting is the wedge |
| **B. Gate-led** | Platform, residents and full gate with native apps first; finance in W2 | Daily engagement, as incumbents win | Heaviest build first; head-on fight with incumbents; hardware dependence; revenue arrives late; a gate failure is a security incident | Funded, strong mobile team, a builder partner for distribution |
| **C. Balanced (recommended)** | Finance, community, helpdesk and residents first, plus a lightweight visitor flow (QR or OTP pre-approval, guard web page); full gate in W3 | Earliest revenue and a daily-use hook; tests gate demand cheaply | The lite flow is limited; gate is built in two steps | Default choice |

### 8.3 Recommended waves

Effort is in person-months and is an assumption.

| Wave | Contents | Effort (person-months) | Exit gate |
| --- | --- | --- | --- |
| **W1 Core** | PLT, RES, FIN, COM, HLP, ANL basics, WhatsApp, PWA, admin web | 28 to 36 | Pilot runs a real billing cycle; 10 paying societies in reach |
| **W2 Operate and sell to operators** | Visitor lite, FAC, GOV, INT v1, accounting-as-a-service, resident native app | 20 to 26 | 100 societies; first builder or operator pilot |
| **W3 Gate** | Full GATE, STF, guard app, hardware adapters v1, core IOT devices and meters, marketplace service booking pilot | 25 to 32 | Gate live at two societies for three months without a severity-one incident |
| **W4 Scale and layers** | Remaining IOT and MKT, fintech partners, white label, extra native features | 15 to 20 | Each item backed by measured need |
| **Total** |  | **88 to 114** |  |

This total is higher than the rough range given in conversation because native apps and quality assurance are now counted explicitly. A team of four to six engineers plus a designer, a QA engineer and a product owner would take roughly 18 to 24 months for W1 to W3. These are assumptions; section 32 refines them.

### 8.4 Dependencies and long-lead items

- **GATE** depends on correct unit and party data (RES), guard accounts (STF), and native apps with reliable push.
- **FAC** needs charges and payments (FIN) and resident data (RES).
- **IOT** needs GATE and a stable integration layer.
- **MKT** needs an installed base and payments.
- **ANL and white label** need data from every module they summarise.
- **Long-lead items to start early:** payment gateway onboarding, WhatsApp number and templates, bank statement samples, hardware partner agreements, app store accounts, and legal opinions on data protection, police verification and state housing law.

## 9. Assumptions, constraints, risks and compliance

The plan rests on ten assumptions that have not been verified, faces six hard constraints, and carries fourteen named risks; the compliance items at the end need a lawyer or chartered accountant before the related modules are finalised.

### 9.1 Assumptions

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

### 9.2 Constraints

- **Team size and cash** limit how many modules can run in parallel.
- **Payment regulation:** the platform must not hold or route resident funds without the right authorisation.
- **Data protection law** applies to resident, visitor and staff data, with phased obligations.
- **Gate reliability:** gate services have far higher uptime expectations than billing.
- **Third-party dependence:** messaging provider, gateway, banks, hardware vendors and app stores set rules and lead times.
- **Housing law varies by state**, so governance features must be configurable, not hard-coded.

### 9.3 Risk register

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

### 9.4 Compliance and legal landscape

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

## 10. Personas, roles and permissions

The platform has seventeen roles across six groups. Each user holds one or more roles per society, and one person can hold roles in several societies (a resident who is also treasurer of another association).

### 10.1 Personas

| Persona | Group | Main goals | Main frustrations today | Primary channel |
| --- | --- | --- | --- | --- |
| Resident owner | Residents | Pay dues easily, see where money goes, get issues fixed, control visitors | Chasing receipts, no answers on complaints, strangers at the gate | Resident app, WhatsApp |
| Tenant | Residents | Pay rent-linked dues, raise requests, get gate access | Unclear who pays what, no voice in decisions | Resident app, WhatsApp |
| Absentee owner | Residents | Know dues, tenant status and repairs from far away | No visibility, delayed information | WhatsApp, email |
| Family member or co-resident | Residents | Invite guests, book facilities, receive notices | Sharing one login | Resident app |
| President or chairperson | Committee | Run the society smoothly, avoid disputes | Disputes over money, low participation | Admin web, app |
| Secretary | Committee | Notices, meetings, minutes, complaints | Manual coordination | Admin web, app |
| Treasurer | Committee | Accurate books, collections, audit readiness | Spreadsheets, reconciliation, late payers | Admin web |
| Facility or society manager | Operators | Daily operations, vendors, staff, tickets | Paper registers, no accountability trail | Admin web, app |
| Security guard | Operators | Log visitors fast, avoid mistakes, hand over shifts | Slow registers, unclear instructions | Guard app |
| Security supervisor | Operators | Roster, incidents, patrols | No live view | Guard app, admin web |
| Service staff (housekeeping, gardener, technician) | Operators | Clear tasks, proof of work, attendance | Informal records | Staff app or QR |
| Vendor or contractor | External | Receive work orders, quotes, payment status | Delayed approvals | Link, WhatsApp |
| Domestic help | External | Quick entry, verified identity | Repeated gate checks | Pass or card |
| Auditor or accountant | External | Verify books and evidence | Missing support documents | Read-only portal |
| Builder or developer | Platform customers | Handover, maintenance during transition, brand | Fragmented tools across projects | Console |
| Facility-management company | Platform customers | Run many societies from one console | Per-site tools | Multi-society console |
| Platform support and admin | Platform | Onboard, support, monitor | Manual diagnosis | Internal console |

### 10.2 Role and permission matrix

Legend: **F** full manage, **C** create or edit, **A** approve, **V** view, **O** own records only, **R** raise or request, none means no access. Committee roles can be configured per society, so the matrix shows defaults.

| Capability | Resident | President | Secretary | Treasurer | Manager | Guard | Auditor | Platform support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| View own dues and receipts | O | O | O | O | none | none | none | V (audited) |
| Society ledger and reports | V (summary if enabled) | V | V | F | V | none | V | V (audited) |
| Create demands and run billing | none | A | none | C | none | none | none | none |
| Approve payment verification | none | none | none | A | none | none | none | none |
| Expenses and vendor payments | none | A | C | C | R | none | V | none |
| Notices and circulars | V | A | F | C | C | V | none | none |
| Complaints and tickets | R, O | V | C | V | F | R | none | V |
| Visitor invitations | C, O | C | C | C | C | none | none | none |
| Gate log and entry decisions | V, O | V | V | V | V | F | none | none |
| Facility bookings | R, O | A | A | V | F | V | none | none |
| Meetings, minutes, polls | V, vote | F | F | C | V | none | V | none |
| Staff, roster, payroll lite | none | V | V | C | F | V (roster) | V | none |
| Documents library | V (public) | F | F | C | C | none | V | none |
| Society settings, roles, units | none | A | C | none | C | none | none | C (support) |
| Audit log | none | V | V | V | V | none | V | V |
| Data export and erasure | O | A | none | none | none | none | none | C (workflow) |

### 10.3 Permission rules

- **Least privilege by default.** A new role starts with view access to nothing outside its job.
- **Maker-checker on money.** The person who creates a demand, expense or adjustment cannot approve it. A society may relax this only with a recorded decision.
- **Delegation with an end date.** A committee member can delegate a capability to another person for a period; the audit log shows both names.
- **Platform support access is time-boxed.** Support staff see a society only through a consented session with a reason; every view is logged.
- **Cross-society roles.** Facility-management and builder consoles see only societies that have granted them access, and each grant lists the scopes.
- **Role change effects.** Removing a role takes effect at the next request; pending approvals owned by that person are reassigned, not dropped.

## 11. Product-wide requirements

These requirements apply to every module. Module sections refer to them instead of repeating them. Prefix **GEN**.

| ID | Requirement | Priority | Wave |
| --- | --- | --- | --- |
| GEN-01 | **Multi-tenancy.** Every record belongs to one society; no query returns another society's data. Enforced at the database layer, not only in code. | P0 | W1 |
| GEN-02 | **Hierarchy.** Society, optional phases or towers, blocks, floors, units. A builder or FM company may own many societies. | P0 | W1 |
| GEN-03 | **Languages.** English at launch; the interface is translatable from day one. Hindi, Kannada, Tamil, Telugu, Marathi, Malayalam and Bengali are added by demand. Resident-facing messages use each resident's preferred language. | P1 | W1 to W2 |
| GEN-04 | **Notifications.** One service sends push, WhatsApp, SMS, email and in-app messages with templates, quiet hours, preferences, retries and delivery status. | P0 | W1 |
| GEN-05 | **Search.** Global search across units, residents, tickets, notices, documents and ledger entries, respecting permissions. | P1 | W2 |
| GEN-06 | **Audit trail.** Every create, change, approval and deletion of business data records who, when, from where, and the before and after values. The log cannot be edited. | P0 | W1 |
| GEN-07 | **Import and export.** Bulk import from spreadsheets with a dry-run and error report; export of any list to CSV and any report to PDF. | P0 | W1 |
| GEN-08 | **Attachments.** Photos, documents and voice notes with size limits, virus scanning and per-society storage accounting. | P0 | W1 |
| GEN-09 | **Configurable workflows.** Approval chains, escalation timers and statuses for tickets, expenses and bookings are configurable per society within guard rails. | P1 | W2 |
| GEN-10 | **Time and money.** All times stored in UTC and shown in the society's time zone; all money in integer paise with rupee display and Indian digit grouping. | P0 | W1 |
| GEN-11 | **Soft delete and retention.** Records are archived, not erased, unless a privacy request or retention rule requires erasure, which then follows a documented workflow. | P0 | W1 |
| GEN-12 | **Accessibility.** Large-text mode, sufficient contrast, screen-reader labels, and simple flows for elderly users and guards. | P1 | W2 |
| GEN-13 | **Offline tolerance.** The guard app and staff app queue actions offline and sync with conflict rules. Other apps show cached read-only data. | P0 for GATE | W2 to W3 |
| GEN-14 | **Feature flags and plans.** Modules and limits switch on per society by plan, with a trial and grace period. Switched-off features are closed on the server at every entry point, with instant kill switch, impact preview and a friendly not-available page (PLT-23, ADR-0007). | P0 | W1 |
| GEN-15 | **Idempotency.** Any action that moves money or sends a notification is safe to retry without duplication. | P0 | W1 |
| GEN-16 | **Consent and privacy.** Consent records for personal data collection, a privacy dashboard for each user, and a request workflow for access, correction and erasure. | P0 | W1 |
| GEN-17 | **Public API and webhooks.** Documented REST API with scoped keys and outbound webhooks for events. | P2 | W3 |
| GEN-18 | **Help and onboarding.** In-product tours, a checklist per role, a help centre and a support chat. | P1 | W2 |
| GEN-19 | **Observability for support.** Support staff can trace a user report to the request, job and message log with consent and audit. | P1 | W1 |
| GEN-20 | **Data portability.** A society can export all its data in open formats when it leaves. | P0 | W1 |
| GEN-21 | **Low-literacy, elderly and shared-phone friendly.** Resident flows (see dues, pay, report a payment, raise a request) take three steps or fewer; navigation pairs every label with an icon; text size setting up to 200% without breaking layouts; Kannada-first where the society chooses it; picture-led help and short voice or video explanations; works on a phone shared by a family (quick sign-out, no sensitive data on the lock screen). | P1 | W1 (text size, icons, three-step flows); W2 (voice and video help) |
| GEN-22 | **Help content in Kannada and English.** Short videos (under 90 seconds) and WhatsApp-shareable picture guides for each resident task and each committee task, plus a printable poster for the society notice board. Written and recorded before the first pilot. | P1 | W1 |

### 11.1 Notification principles

- Transactional and safety messages always go through; promotional and community messages respect opt-out and quiet hours.
- Every notification type has an owner module, a template, a channel order and a fallback.
- Reminders are batched into a daily digest unless the type is time critical (visitor at gate, security alert, payment due today).

### 11.2 Language principles

- Strings are stored in message catalogues, never hard-coded.
- Notices written by a committee can carry translations per language; the system offers machine suggestions marked as unverified.
- Numbers, dates and currency follow Indian conventions.

## 12. Module 1: Platform and administration (PLT)

**Purpose.** The foundation every other module stands on: accounts, societies, roles, plans, billing of the platform itself, onboarding and support tools.

**Users.** Platform admin, society admin, committee, support staff, builder and FM company owners.

### 12.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| PLT-01 | Sign-up and login | Phone number with one-time code as the default; email option for committee and auditors; device trust and session list | P0 | W1 |
| PLT-02 | Society creation | Guided setup: name, address, legal form, registration number, GST details, bank details, financial year | P0 | W1 |
| PLT-03 | Hierarchy builder | Phases, towers, blocks, floors, units with types, area, ownership share | P0 | W1 |
| PLT-04 | Roles and permissions | Default roles per section 10, custom roles, per-module toggles, delegation with end date | P0 | W1 |
| PLT-05 | Invitations and joining | Invite by link or code; join request with approval by admin; unit claim with proof | P0 | W1 |
| PLT-06 | Plans and entitlements | Essential, Complete, Enterprise tiers; module flags; trial, grace, suspension and reactivation | P0 | W1 |
| PLT-07 | Platform billing | Invoices to societies for subscription and add-ons with GST; payment by bank transfer or online | P0 | W1 |
| PLT-08 | Onboarding wizard | Checklist from empty society to first bill, with import of units and residents | P0 | W1 |
| PLT-09 | Support console | Search society, user or unit; consented impersonation view; trace of messages and jobs; case notes | P1 | W1 |
| PLT-10 | Society settings | Branding, languages, notification defaults, fiscal calendar, holidays, quiet hours | P1 | W1 |
| PLT-11 | Multi-society console | One login across many societies with a switcher; portfolio dashboard for FM companies and builders | P1 | W3 |
| PLT-12 | White label | Custom name, logo, colours, domain and app store listing for builders and FM firms | P2 | W4 |
| PLT-13 | Admin analytics | Society health score, activation, usage and churn signals for the platform team | P1 | W2 |
| PLT-14 | Data migration | Import from other platforms and spreadsheets with mapping templates for common competitor exports | P1 | W2 |
| PLT-15 | Tenant lifecycle | Offboarding, export bundle, retention timer and certified deletion | P0 | W1 |
| PLT-16 | Feature release control | Platform-wide switch per feature (on, off as a kill switch, early-access rollout to chosen societies), in-app announcement of changes. Moved to wave 1 as part of feature control (ADR-0007) | P0 | W1 |
| PLT-17 | Developer portal | API keys, webhooks, sandbox society | P2 | W3 |
| PLT-18 | Owner console for features | Owner switches any catalogue feature for one community or many (bulk), with reason, start date and optional end date; sees each community's features with their source and history; usage per feature (ADR-0007, S-04, S-05) | P0 | W1 |
| PLT-19 | Community types | Apartment, villa layout, plotted layout, mixed township, under-construction, government housing; chosen at setup; sets unit types, billing basis and default features; changeable by the owner (S-06) | P0 | W1 |
| PLT-20 | Add-ons and free trials | Features sold separately per unit per month with an optional free trial that ends automatically; shown on the platform invoice; started by the committee (A-49) or the owner (S-05) | P1 | W1 |
| PLT-21 | Committee self-service and requests | Committee switches self-service features within what is allowed and requests others; requests reach the owner as leads (A-49, S-07) | P1 | W1 |
| PLT-22 | Phases and sub-communities | Phases or clusters inside one community with their own committee, budget and billing, rolling up to the association (large villa layouts and townships) | P1 | W2 |
| PLT-23 | Safe feature switching | A switched-off feature is closed on the server, not only hidden: every entry point refuses it (API, public pay links, files, search, exports, jobs, notifications), except provider webhooks and finance history reads. A platform kill switch takes effect on every server within 2 seconds. Before any switch is applied, the owner or committee sees its impact (which other features turn off with it, how many communities and active users are affected) and confirms. People who reach a switched-off feature see a friendly "not available in your community" page, never an error (ADR-0007, feature-control spec sections 9 and 10) | P0 | W1 |

### 12.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a society admin I can set up my society in one sitting so that I can send the first bill the same week | A new society with 100 units imported from a spreadsheet reaches a published first demand within 60 minutes of focused work; import errors are listed by row with fixes |
| As a resident I can join using my phone number so that I do not need an email | Joining by link needs only name, unit and phone; admin sees a request with the proof attached; approval triggers a welcome message |
| As platform support I can see what a resident saw so that I can solve their problem | Support must enter a reason and the society admin sees the access in their audit log; the session expires in 30 minutes |
| As an FM company owner I can switch between societies so that I do not need separate logins | The switcher lists only granted societies; actions are labelled with the society name |
| As the platform owner I can switch any feature off for everyone at once during an incident so that harm stops immediately | After the kill switch is confirmed, the next request to that feature on any server is refused within 2 seconds; committees see "Paused by the platform"; switching it back on restores everything |
| As the platform owner or a committee member I can see what a switch will affect before I apply it so that I never break a community by surprise | The impact preview lists every dependent feature that will also switch off, the number of communities and active users affected, and any scheduled date for money features; nothing changes until I confirm |
| As a resident who opens a link to a switched-off feature I see a clear message so that I know whom to ask | A friendly page says the feature is not available in my community and to ask my committee; committee members see who switched it off and a link to the Features page |

### 12.3 Business rules

- A unit has at most one primary owner record at a time; joint owners are separate linked records. Tenancy periods cannot overlap for the same unit unless marked as separate portions.
- Only the society admin can transfer admin rights, and at least two admin-capable people must exist before the first bill.
- A society in suspension keeps read access to its data for export, with no new messages sent.
- Plan limits apply to units, not people; moving units between plans is prorated monthly.
- A feature switched off for a community is refused on the server at every entry point; hiding it on screen is never the only control (PLT-23).
- A platform kill switch is never served from a cache: every server learns of it within 2 seconds.
- No switch is applied without an impact preview and a confirmation; switches that turn off dependent features say so in plain words.

### 12.4 Key screens

Sign-in and join, society setup wizard, hierarchy tree, unit directory, role editor, plan and billing page, settings, support console, portfolio dashboard, owner console (platform features, community features, community types, requests and trials), committee Features page, "not available in your community" page.

### 12.5 Data entities

User, Society, Phase, Tower, Block, Unit, UnitMembership (owner, tenant, family), Role, RoleAssignment, Plan, Subscription, Invoice (platform), Invitation, Session, AuditEvent, SupportAccessGrant.

### 12.6 Integrations

OTP delivery (SMS and WhatsApp), email delivery, payment gateway for platform invoices, GST e-invoicing partner (later), identity provider for committee single sign-on (later).

## 13. Module 2: Residents, units and directory (RES)

**Purpose.** The master record of who lives where, who owns what, and how to reach them. Every other module reads from it.

**Users.** Committee, manager, residents, guards (limited view).

### 13.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| RES-01 | Unit master | Unit number, type, area, parking slots, meter numbers, status (occupied, vacant, rented, under renovation) | P0 | W1 |
| RES-02 | Owner and tenant records | Owner, co-owners, tenant, occupants with relationship, contact, move-in and move-out dates | P0 | W1 |
| RES-03 | Ownership transfer | Workflow for sale or inheritance: NOC check, dues clearance, transfer fee, new owner KYC, ledger carry-over rules | P0 | W2 |
| RES-04 | Tenant onboarding and exit | Agreement upload, police verification record, deposit tracking, NOC and dues clearance on exit | P1 | W2 |
| RES-05 | Move-in and move-out | Booking of lift and time slot, deposit, checklist, damage notes | P1 | W2 |
| RES-06 | Resident directory | Searchable directory with per-person privacy settings (hide phone, show to committee only) | P0 | W1 |
| RES-07 | Family and occupants | Add family members with their own login, ages for facility rules, emergency contacts | P1 | W2 |
| RES-08 | Vehicles | Registered vehicles per unit with plate, type, sticker or tag number, parking slot | P0 | W1 |
| RES-09 | Pets | Pet registry with vaccination date and society pet rules | P2 | W3 |
| RES-10 | Parking management | Slot master, allocation, visitor parking, EV bays, waiting list, violations and fines | P1 | W2 |
| RES-11 | Emergency data | Voluntary emergency contact and special-assistance flag, visible to security and committee only during an incident | P2 | W3 |
| RES-12 | Document vault per unit | Sale deed copy, agreement, NOC, KYC, with access limited to owner and committee | P1 | W2 |
| RES-13 | Communication preferences | Language, channels, quiet hours, digest, per-category opt-in | P0 | W1 |
| RES-14 | Bulk operations | Bulk import, bulk edit, merge duplicates, de-activate on move-out | P0 | W1 |
| RES-15 | Resident verification | Optional ID check on joining, with documents stored under privacy rules | P1 | W2 |
| RES-16 | Account recovery | Change phone number with verification by committee or alternate channel | P1 | W2 |
| RES-17 | Assisted actions (on behalf of a resident) | An officer or manager can do common resident actions for a resident without a smartphone: report a payment, raise a request, record acknowledgement of a notice, update contact details. Every such action records who entered it for whom; the resident is told by SMS where possible. Voting on behalf is never allowed (only formal proxies under GOV-04) | P1 | W2 (OQ-19) |
| RES-18 | Villas and plots | Unit types villa and plot with plot area and built status (vacant plot, under construction, built); labels and columns follow the community type; plot-area billing basis with different charges for vacant plots (FIN, fin.plot\_billing) | P0 | W1 |
| RES-19 | Construction and renovation approvals | For villa and plotted layouts: owner submits house plans against the layout's architectural rules; committee review and approval; contractor and vehicle entry passes; working hours and debris rules; deposit and refund; site photos and completion check. Sold as an add-on | P1 | W2 |

### 13.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a treasurer I can see the current responsible payer of each unit so that bills go to the right person | The directory shows owner, tenant and the billing contact chosen per unit; changes are dated and kept in history |
| As a committee member I can process an ownership transfer so that the ledger stays correct | Transfer cannot complete while dues are open unless a recorded exception is approved; the previous owner's history stays readable |
| As a resident I can hide my phone number from the directory so that I control my privacy | Hidden numbers do not appear to other residents; committee and guards still reach me through the platform for official purposes |
| As a tenant I can register my vehicle so that the guard recognises it | The vehicle appears on the guard app for that unit after approval, and is removed on move-out |

### 13.3 Business rules

- A unit always has exactly one billing contact. Defaults to the owner, with a tenant override recorded by date.
- Move-out is blocked while dues, deposits or open damage claims exist, unless the committee approves an exception.
- Parking slots belong to a unit or to the society pool; a slot cannot be allocated to two units at once.
- Directory data shown to other residents follows each person's privacy settings; committee views are logged.
- Records of former residents are retained for the period set by the retention policy, then minimised.

### 13.4 Key screens

Unit list and detail, resident profile, family and vehicle editor, tenant onboarding wizard, ownership transfer wizard, move-in booking, parking map, import wizard, directory.

### 13.5 Notifications and reports

- **Notifications:** join request, approval, transfer started, tenant agreement expiring, vehicle approval, move-in reminder.
- **Reports:** resident list, tenant list with agreement expiry, vehicle list, parking allocation, vacancy report, move-in and move-out register.

### 13.6 Data entities and integrations

Unit, UnitMembership, Person, Family relation, Vehicle, Pet, ParkingSlot, ParkingAllocation, Transfer, TenantAgreement, MoveRequest, Document, ConsentRecord. Integrations: identity verification partner (later), e-signature for agreements (later).

## 14. Module 3: Gate, visitors and security (GATE)

**Purpose.** Control and record every entry and exit of people, vehicles and goods, tell residents who is at the door, and give security staff fast, reliable tools. This is the module residents see daily, and the one with the strictest reliability bar.

**Users.** Guards, security supervisor, residents, committee, manager.

### 14.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| GATE-01 | Visitor pre-approval | Resident creates a guest pass: name, phone, date and time window, number of people, vehicle; shares a QR or code | P0 | W2 |
| GATE-02 | Walk-in visitor entry | Guard logs name, phone, purpose, unit and photo; resident gets an approve or deny request within seconds | P0 | W2 |
| GATE-03 | Approval channels | Push, WhatsApp, phone call or IVR fallback when the app is not opened; deny with reason; auto-rule when no answer (configurable) | P0 | W2 |
| GATE-04 | QR or code verification | Guard scans QR or types the code; pass validity, single or multiple entry, expiry | P0 | W2 |
| GATE-05 | Frequent visitors | Saved guests (family, friends) with standing permission and schedule | P1 | W2 |
| GATE-06 | Delivery and cab handling | Quick log by company; resident pre-authorises delivery for a time; leave-at-gate option; cab plate recorded | P0 | W2 |
| GATE-07 | Domestic help and staff entry | Registered workers with ID card or QR, attendance by gate scan, per-unit assignment, blocked list | P0 | W3 |
| GATE-08 | Vendor and contractor entry | Work permit with unit, scope, period and material list; entry time limits | P1 | W3 |
| GATE-09 | Resident vehicle recognition | Sticker, RFID tag or plate recognition for resident entry and exit; boom barrier integration | P1 | W3 |
| GATE-10 | Visitor vehicle and parking | Plate capture, visitor parking slot assignment, overstay alerts | P1 | W3 |
| GATE-11 | Blacklist and watchlist | Block persons or plates; alert guard on entry; reason and audit | P1 | W3 |
| GATE-12 | Overstay and exit tracking | Exit scan or log; alert when visitor exceeds expected time | P1 | W3 |
| GATE-13 | SOS and panic | Resident SOS button alerts guards, committee and chosen contacts with location (unit); guard SOS to supervisor | P0 | W3 |
| GATE-14 | Guard patrol | Checkpoint tags (NFC or QR), routes, schedules, missed-checkpoint alerts, patrol reports | P1 | W3 |
| GATE-15 | Shift handover | Digital log book: shift notes, open issues, key and equipment handover | P1 | W3 |
| GATE-16 | Incident reporting | Record incident with photos and people involved; escalate to committee; export for police | P1 | W3 |
| GATE-17 | Gate dashboard | Live count of people and vehicles inside, pending approvals, alerts | P1 | W3 |
| GATE-18 | Multi-gate support | Separate gates for residents, visitors, service and goods, each with its own rules | P1 | W3 |
| GATE-19 | Guard app offline mode | Entry log, QR check of cached passes, resident list and delivery logging continue offline and sync later | P0 | W3 |
| GATE-20 | Notice board at gate | Show pending deliveries, notices and alerts on a gate tablet | P2 | W4 |
| GATE-21 | Intercom replacement | In-app voice or video call from gate tablet to resident | P2 | W4 |
| GATE-22 | Camera events | Receive motion or line-crossing events from partner CCTV and link to incidents | P2 | W4 |
| GATE-23 | Security agency view | Agency supervisor sees guard attendance, performance and incidents across their sites | P2 | W4 |
| GATE-24 | Entry statistics | Peak hours, average wait, no-answer rate, guard performance | P2 | W3 |

### 14.2 Lite visitor flow (wave 2)

The full gate system is wave 3. Wave 2 delivers only what a society can run without hardware or a dedicated guard device:

- Resident pre-approval with QR or code (GATE-01, GATE-04)
- Walk-in approval request from a shared guard phone or browser (GATE-02, GATE-03 without IVR)
- Delivery logging (GATE-06 basic)
- Entry log export

This is enough to prove demand and gather feedback before the native guard app, offline mode and hardware adapters.

### 14.3 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a resident I can approve a visitor in a few seconds so that the guard is not stuck waiting | Notification reaches the resident within 5 seconds in 95 percent of cases; one tap approves or denies; guard sees the answer in under 2 seconds |
| As a resident I can send a guest a pass so that they enter without a call | The guest gets a QR link by WhatsApp or SMS; guard scan shows photo, name and unit; pass expires on time |
| As a guard I can keep logging entries when the internet drops so that the gate does not stop | The app allows entry using cached passes and resident list, flags unsynced records, and syncs within a minute of reconnection with no duplicates |
| As a resident I can press SOS so that help arrives quickly | Guards and chosen contacts are notified within 3 seconds with unit number; the event stays open until a guard marks it handled |
| As a committee member I can see who entered last night so that I can investigate a complaint | Search by date, unit, person, vehicle and gate returns results in under 3 seconds with photos where captured |

### 14.4 Business rules

- No entry without one of: pre-approved pass, resident approval, standing permission or a committee-defined exception.
- If a resident does not respond, the society's rule decides: wait, call, deny, or allow for known categories (such as food delivery). The default is call, then deny.
- Visitor photos and plate images are kept for the retention period set by the society (default 90 days) and then deleted. Facial recognition is not used.
- A blocked person cannot be admitted by the guard without supervisor override with a reason.
- Every override, manual entry and deleted record is audited.
- Guards see only the data needed at the gate: unit, resident first name, pass details and vehicle. They do not see ledgers, complaints or documents.

### 14.5 Key screens

Resident: pass creator, approval prompt, frequent visitors, my staff, SOS, entry history. Guard: scan, walk-in form, pending list, delivery quick log, patrol, handover, incident. Admin: gate dashboard, entry search, watchlist, staff registry, gate settings, reports.

### 14.6 Notifications, reports, entities and integrations

- **Notifications:** visitor at gate, approval result, pass used, delivery arrived, staff entered or exited, overstay, SOS, blocked person attempt, incident filed.
- **Reports:** entry log, visitor frequency, vehicle log, delivery log, staff attendance, patrol, incident register, guard performance.
- **Entities:** Gate, VisitorPass, VisitorEntry, DeliveryEntry, StandingPermission, StaffProfile, StaffAttendance, VehicleRecord, WatchlistEntry, PatrolRoute, Checkpoint, PatrolScan, ShiftLog, Incident, SosEvent.
- **Integrations:** push gateway, WhatsApp provider, telephony or IVR provider, barrier and RFID hardware through partner adapters, ANPR cameras through partner adapters, NFC tags, partner CCTV systems.

### 14.7 Reliability targets

Gate approval and entry flows target 99.9 percent monthly availability in wave 3, with a degraded offline mode. Detailed targets are in section 30.

## 15. Module 4: Finance and accounting (FIN)

**Purpose.** Run the society's money end to end: billing, collection, reconciliation, expenses, vendor payments, budgets, audit-ready books and statutory reports. The platform records and verifies; it does not hold resident funds. The technical design (double-entry ledger in integer paise, claim, evidence, verification and allocation model) is in the architecture specification, section 8, and is carried forward in section 31.

**Users.** Treasurer, president, secretary, manager, residents, auditor.

### 15.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| FIN-01 | Chart of accounts | Default chart for apartment societies and associations, editable, with account groups and opening balances | P0 | W1 |
| FIN-02 | Charge heads | Maintenance, sinking fund, repair fund, parking, amenity, water, electricity share, late fee, interest, one-off levies | P0 | W1 |
| FIN-03 | Rate rules | Charge by flat rate, per unit area, by unit type, by occupancy status, slab, with effective dates | P0 | W1 |
| FIN-04 | Demand generation | Monthly, quarterly or custom cycles; preview, approve and publish; adjustments and waivers with approval | P0 | W1 |
| FIN-05 | Invoices and receipts | Numbered, GST-aware where applicable, PDF and shareable link, in resident language | P0 | W1 |
| FIN-06 | Opening balances and arrears | Import of unit-wise dues with aging; carry-forward rules | P0 | W1 |
| FIN-07 | Online payment | UPI, cards, net banking through a gateway with direct settlement to the society account; payment link by WhatsApp | P0 | W1 |
| FIN-08 | Offline payment claims | Resident or treasurer records bank transfer, cheque or cash with reference and proof; goes to verification | P0 | W1 |
| FIN-09 | Bank statement import and matching | Upload statement; auto-match by reference, amount and virtual account; exceptions queue | P0 | W1 |
| FIN-10 | Virtual accounts per unit | Unique account number per unit through a banking partner for automatic matching | P1 | W2 |
| FIN-11 | Payment allocation | Allocate a payment across open demands by rule (oldest first, specific head) with manual override | P0 | W1 |
| FIN-12 | Advance payments and credits | Hold advances; apply to future demands; refunds with approval | P0 | W1 |
| FIN-13 | Late fee and interest | Configurable grace period, flat or percentage, simple or compound, waiver workflow | P0 | W1 |
| FIN-14 | Reminders and dunning | Scheduled messages by aging bucket in the resident's language; escalation to committee list | P0 | W1 |
| FIN-15 | Expenses | Record expense with bill, vendor, head, approval chain, payment status, TDS where applicable | P0 | W1 |
| FIN-16 | Vendor payments | Payment advice file, mark paid with reference, partial payments, advances | P1 | W2 |
| FIN-17 | Budgets | Annual budget by head, versus actual, variance alerts, revisions with approval | P1 | W2 |
| FIN-18 | Fixed deposits and investments | Register FDs, maturity alerts, interest accrual, renewals | P1 | W2 |
| FIN-19 | Fund accounting | Sinking, repair and corpus funds tracked separately with allowed uses | P0 | W1 |
| FIN-20 | Journal entries and adjustments | Manual entries with maker-checker, reason and attachments | P0 | W1 |
| FIN-21 | Financial statements | Trial balance, income and expenditure, receipts and payments, balance sheet, ledger and day book | P0 | W1 |
| FIN-22 | Period close | Month and year close with locks, reopen with approval and log | P0 | W2 |
| FIN-23 | Auditor portal | Read-only access with drill-down from report to entry to document, query threads, export bundle | P1 | W2 |
| FIN-24 | Tax support | GST registers where the society is registered, TDS on contractors, Form 26Q data export, income tax computation inputs | P1 | W2 |
| FIN-25 | Accounting exports | Tally, Zoho Books and CSV exports of vouchers and masters | P1 | W2 |
| FIN-26 | Resident statement | Each resident sees demands, payments, credits, balance and history; downloadable | P0 | W1 |
| FIN-27 | Defaulter management | Aging list, notices, legal notice templates, payment plans, lien rules where bye-laws allow | P1 | W2 |
| FIN-28 | Utility billing | Water and electricity sub-meter readings, tariff slabs, bill by unit; DG and common metering allocations | P1 | W3 |
| FIN-29 | Corpus and one-time fees | Transfer fee, membership, renovation deposit, parking purchase | P1 | W2 |
| FIN-30 | Collection dashboard | Billed, collected, outstanding, collection rate, trend, top defaulters, cash position | P0 | W1 |
| FIN-31 | Recurring payments | Mandates (UPI AutoPay, e-NACH) for automatic dues, with failure handling | P2 | W3 |
| FIN-32 | Petty cash | Float, vouchers, replenishment, reconciliation | P1 | W2 |
| FIN-33 | Payment disputes and chargebacks | Track disputed payments, hold reminders, resolve and reverse | P1 | W2 |
| FIN-34 | Multi-bank and multi-entity | Several bank accounts per society; several entities in an FM company portfolio | P1 | W3 |
| FIN-35 | Cash flow forecast | Expected collections and payments over the coming months | P2 | W4 |
| FIN-36 | Accounting-as-a-service | Platform-employed or partner accountant runs books for societies that want it | P2 | W3 |
| FIN-37 | Collector mode for cash dues | A collector role (a committee member or staff) gets a phone-friendly list of units with dues for a collection round; records cash on the doorstep and the resident gets a receipt at once (WhatsApp or SMS); works with a weak connection and syncs later; collected cash sits in a per-collector cash-in-hand balance until the collector hands it to the treasurer or deposits it in the bank, and the handover is confirmed by the receiver; daily collection report; limits per collector. Posting rules need chartered accountant review before build | P1 | W2 (pull into W1 if interviews show most dues are paid in cash, OQ-18) |
| FIN-38 | Direct UPI collection (no gateway fee) | Pay page and dues page show a UPI link and QR for the society's own UPI ID with the exact amount and a unique reference; resident reports the UTR after paying; confirmation by bank statement auto-match; nothing shown as paid before a bank record; gateway stays optional. Design: specs/payments/direct-upi.md, ADR-0006 | P0 | W1 |
| FIN-39 | Automatic UPI confirmation through the society's bank | Bank credit notification or UPI collection API per bank, with the society's consent, so direct UPI payments confirm within minutes without statement import | P1 | W2 (OQ-20) |

### 15.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a treasurer I can generate this month's maintenance bills for all units so that I do not build them in a spreadsheet | Preview shows each unit's amount and the total; publishing produces numbered invoices and sends messages; totals match the preview exactly |
| As a resident I can pay by UPI from a WhatsApp link so that I do not need to install an app | One tap opens the payment page showing the amount and unit; success shows a receipt within 10 seconds |
| As a treasurer I can upload the bank statement and see matched and unmatched credits so that reconciliation takes minutes | At least 90 percent of credits with a reference are matched automatically in pilot data; every unmatched line can be matched by search in two clicks |
| As a president I can approve an expense before payment so that nothing is paid without my knowledge | Expenses above the society's limit cannot be marked paid without approval; the approver is recorded |
| As an auditor I can trace any figure in the balance sheet to the underlying documents so that I can sign off | Every number is a link to the account ledger, then to the entry, then to the voucher and attachment |

### 15.3 Business rules

- All balances derive from posted ledger entries. Nothing edits a balance directly.
- A posted entry is never changed; corrections are reversing entries with a reason.
- A payment is a claim until verified. Verification can be automatic (bank match) or manual (treasurer), and the method is recorded.
- A closed period rejects new entries dated within it unless reopened by an approver with a logged reason.
- Late fee runs after the grace period and never applies to amounts under dispute.
- The same person cannot create and approve the same demand, expense or adjustment.
- The platform never receives funds on behalf of a society. Gateway and virtual account flows settle directly to the society's account.

### 15.4 Key screens

Billing run, demand preview, invoice detail, collections dashboard, payment claims queue, bank reconciliation, expense entry and approval, vendor ledger, budgets, fund summary, financial statements, period close, auditor portal, resident statement and pay screen.

### 15.5 Notifications and reports

- **Notifications:** bill generated, payment due, payment received, payment failed, claim approved or rejected, overdue reminder (by bucket), receipt, expense awaiting approval, budget overrun, FD maturity, period closed.
- **Reports:** demand register, collection register, aging, defaulters, receipts and payments, income and expenditure, balance sheet, trial balance, ledger, day book, bank reconciliation, fund statement, vendor ledger, budget versus actual, TDS, GST, cash flow.

### 15.6 Data entities and integrations

Account, JournalEntry, Posting, ChargeHead, RateRule, BillingCycle, Demand, DemandLine, Invoice, PaymentClaim, Evidence, Verification, Allocation, Receipt, BankAccount, BankStatementLine, VirtualAccount, Expense, Vendor, VendorBill, Budget, Fund, FixedDeposit, PeriodLock, Mandate. Integrations: payment gateway, banking partner for virtual accounts and statements, account aggregator or statement parsing, Tally and Zoho Books exports, GST and TDS filing partners (later).

## 16. Module 5: Communication and community (COM)

**Purpose.** Replace scattered WhatsApp groups with a structured channel for official notices and a safe space for neighbours to talk, trade and organise.

**Users.** Committee, secretary, manager, residents.

### 16.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| COM-01 | Notices and circulars | Rich-text notice with attachments, audience (all, tower, floor, owners, tenants, committee), schedule, expiry, read receipts | P0 | W1 |
| COM-02 | Multi-channel delivery | One notice goes by app, WhatsApp, SMS or email by resident preference, with delivery report | P0 | W1 |
| COM-03 | Notice acknowledgement | Required acknowledgement for important notices; reminder to those who have not read | P1 | W2 |
| COM-04 | Emergency broadcast | One-tap alert to all residents across all channels (water cut, fire, lift outage) | P0 | W2 |
| COM-05 | Digital notice board | Pinned notices, categories, archive, search | P0 | W1 |
| COM-06 | Community feed | Posts, photos and comments among residents, with moderation and report tools | P1 | W3 |
| COM-07 | Groups and interest clubs | Sports, kids, seniors, cultural; membership, posts and events | P2 | W3 |
| COM-08 | Events | Create event, RSVP, calendar, reminders, ticketing and contribution collection, photos after the event | P1 | W3 |
| COM-09 | Polls and surveys | Quick poll, multi-question survey, anonymous option, result view rules | P1 | W2 |
| COM-10 | Directory messaging | Message a neighbour without exposing phone number, with opt-out | P2 | W3 |
| COM-11 | Lost and found | Post items, claim, close | P2 | W3 |
| COM-12 | Classifieds | Resident-to-resident buy, sell and give-away listings | P2 | W3 |
| COM-13 | Recommendations | Neighbourhood recommendations for services, with ratings among residents | P2 | W4 |
| COM-14 | Carpool and ride share | Offer and request rides between residents | P2 | W4 |
| COM-15 | Resident feedback | Periodic satisfaction survey, NPS, comments to committee | P1 | W3 |
| COM-16 | Content moderation | Rules, report button, hide and remove, moderator log, banned words, appeals | P1 | W3 |
| COM-17 | Translation | Notices translated to selected languages with committee review | P1 | W3 |
| COM-18 | Mentions of committee | Residents can address a post to the committee and get a tracked reply | P2 | W3 |
| COM-19 | Announcement templates | Reusable templates for common notices such as water cut, lift maintenance, fumigation, festival timings | P1 | W2 |
| COM-20 | Society newsletter | Monthly digest compiled from notices, events and achievements | P2 | W4 |

### 16.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a secretary I can post one notice that reaches every resident on their preferred channel so that nobody says they missed it | The notice dashboard shows delivered, read and failed counts per channel; failures fall back to the next channel |
| As a resident I can see old notices so that I can refer to a decision | The notice board searches by keyword and date and keeps archive for at least 5 years |
| As a committee member I can send an emergency alert in one step so that residents are warned immediately | The alert needs a confirmation step, reaches app and WhatsApp within 30 seconds for 95 percent of residents, and is logged |
| As a resident I can post in the community feed without being abused so that it remains pleasant | A reported post is hidden for review after a threshold, and moderators see the history of the poster |

### 16.3 Business rules

- Official notices can be posted only by roles allowed by the society; residents cannot post to official channels.
- Marketing messages from third parties are never sent through notices. Sponsored content appears only in labelled placements if the society enables it (see decision O-3 in section 35).
- A community post can be removed by moderators with a recorded reason; the author sees the reason.
- Anonymous polls store votes without linking identity, but eligibility is checked per unit to prevent duplicates.
- Emergency broadcast ignores quiet hours but is limited to roles that hold the permission.

### 16.4 Key screens

Notice composer, audience picker, delivery report, notice board, community feed, event page, poll builder, poll results, survey builder, moderation queue, group page.

### 16.5 Notifications, reports, entities and integrations

- **Notifications:** new notice, reminder to acknowledge, emergency alert, event invitation, poll opened or closing, comment or reply, moderation outcome.
- **Reports:** notice reach and read rate, poll and survey results, engagement by group, moderation log, event attendance.
- **Entities:** Notice, NoticeAudience, NoticeDelivery, Acknowledgement, Post, Comment, Reaction, Group, Event, Rsvp, Poll, PollVote, Survey, SurveyResponse, ModerationAction, Listing, LostFoundItem, RideOffer.
- **Integrations:** WhatsApp provider, SMS gateway, email provider, push gateway, translation service, calendar export (ICS).

## 17. Module 6: Helpdesk and maintenance (HLP)

**Purpose.** Give residents one place to raise problems and see them fixed, and give managers the workflow, vendors and evidence to fix them on time.

**Users.** Residents, manager, committee, technicians, vendors.

### 17.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| HLP-01 | Raise a ticket | Category, description, photos or voice note, unit or common area, urgency | P0 | W1 |
| HLP-02 | Categories and routing | Plumbing, electrical, lift, security, housekeeping, parking, noise, others; auto-assign to team or vendor | P0 | W1 |
| HLP-03 | Status workflow | New, assigned, in progress, waiting, resolved, closed, reopened; configurable | P0 | W1 |
| HLP-04 | SLA and escalation | Target times per category and priority; escalation to manager and committee; breach report | P0 | W2 |
| HLP-05 | Conversation thread | Residents, staff and committee comment with attachments; internal notes | P0 | W1 |
| HLP-06 | Resident confirmation and rating | Resident confirms resolution and rates; reopen within a window | P0 | W1 |
| HLP-07 | Common-area issues | Report with location tag and photo; duplicate detection and merge | P1 | W2 |
| HLP-08 | Work orders | Convert a ticket to a work order with vendor, cost estimate, approval, completion proof | P1 | W2 |
| HLP-09 | Vendor directory | Approved vendors with category, rates, documents, ratings, contract period | P1 | W2 |
| HLP-10 | Quotes and comparison | Request quotes from vendors, compare, approve, convert to purchase order | P1 | W3 |
| HLP-11 | Preventive maintenance | Schedules for lifts, pumps, generators, fire equipment, STP, water tanks, pest control; checklists and reminders | P1 | W3 |
| HLP-12 | Asset register | Equipment with location, make, serial number, purchase date, warranty, AMC, service history, QR tag | P1 | W3 |
| HLP-13 | AMC and contract tracker | Contracts with renewal dates, scope, cost and alerts | P1 | W3 |
| HLP-14 | Inventory and spares | Consumables and spares with stock levels, reorder alerts, issue to work orders | P2 | W3 |
| HLP-15 | Complaints against residents | Noise, parking, pets, rule violations; evidence; warning, fine and escalation workflow | P1 | W3 |
| HLP-16 | Fines and penalties | Rule-based fines posted to the unit ledger with approval and appeal | P1 | W3 |
| HLP-17 | Suggestion box | Anonymous or named suggestions to the committee with status | P2 | W3 |
| HLP-18 | Helpdesk analytics | Volume by category, time to resolve, SLA compliance, repeat issues, vendor performance | P1 | W2 |
| HLP-19 | Technician app view | Assigned tasks, accept, update, complete with photo, parts used | P1 | W3 |
| HLP-20 | Emergency issue flow | High-priority issues (water leak, power failure) notify the on-duty team immediately | P0 | W2 |
| HLP-21 | Warranty and defect claims | For new buildings, track builder-liability defects with deadlines and evidence for claims | P2 | W4 |
| HLP-22 | Insurance register | Policies for building, equipment and staff with expiry and claim log | P2 | W4 |
| HLP-23 | Location-tagged layout requests | Streetlight, road, drain, borewell and common-area requests pinned on a layout map or location list instead of a flat number, so field staff find them (villa and plotted layouts) | P1 | W2 |

### 17.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a resident I can report a leak with a photo so that the right person is called | The ticket reaches the assigned person in under a minute; I get a ticket number and see status changes |
| As a manager I can see every ticket past its SLA so that I can act today | The overdue view lists tickets by age and category with the assignee; one click reassigns or escalates |
| As a committee member I can review vendor performance so that renewals are based on facts | Vendor page shows tickets handled, time to close, rating and repeat-issue count for any period |
| As a technician I can close a task with a photo so that the manager sees proof | Completion requires at least one photo or note; the resident is asked to confirm |

### 17.3 Business rules

- A ticket cannot be closed by staff without a resolution note; the resident gets 3 days (configurable) to confirm or reopen before it closes automatically.
- Safety categories (fire, lift entrapment, gas, electrical hazard) start at the highest priority and cannot be lowered without a reason.
- Fines apply only for rules in the society's published rule set, need committee approval and are posted to the ledger as a separate charge head with appeal window.
- A work order above the society's approval limit needs the configured approvers before a vendor starts.
- Complaints against a resident are visible only to the committee and the person complained about, not to the whole society.

### 17.4 Key screens

Resident: raise ticket, my tickets, ticket thread. Manager: ticket board, assignment, SLA view, work orders, vendor directory, asset register, maintenance calendar. Technician: task list. Committee: analytics, complaints against residents, fine approvals.

### 17.5 Notifications, reports, entities and integrations

- **Notifications:** ticket raised, assigned, updated, resolved, reopened, SLA warning and breach, work order approval, maintenance due, contract expiring, fine imposed.
- **Reports:** ticket summary, SLA compliance, vendor performance, asset list and warranty expiry, maintenance compliance, repeat issues, complaints and fines, spend by category.
- **Entities:** Ticket, TicketComment, Category, SlaPolicy, WorkOrder, Quote, Vendor, VendorContract, Asset, MaintenanceSchedule, ChecklistRun, SparePart, StockMovement, Complaint, Fine, Suggestion, InsurancePolicy.
- **Integrations:** push and WhatsApp for updates, QR tags for assets, vendor payment through FIN, optional telephony for emergency calls.

## 18. Module 7: Facilities and amenities (FAC)

**Purpose.** Let residents book and use shared amenities fairly, and let the society manage rules, fees, upkeep and usage.

**Users.** Residents, manager, committee, amenity staff.

### 18.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| FAC-01 | Amenity catalogue | Clubhouse, hall, gym, pool, courts, guest rooms, terrace, BBQ, co-working, EV charger, with photos, rules, capacity and hours | P0 | W2 |
| FAC-02 | Slot booking | Calendar with slots, duration, capacity, advance window, per-unit and per-day limits | P0 | W2 |
| FAC-03 | Pricing and payment | Free, fixed, hourly or deposit-based fees posted to the unit ledger or paid at booking | P0 | W2 |
| FAC-04 | Approval rules | Auto-approve, manager approval, committee approval for events; conflict detection | P1 | W2 |
| FAC-05 | Cancellation and refund | Policy windows, partial refunds, no-show fee | P1 | W2 |
| FAC-06 | Blackouts and maintenance | Block dates for repairs, society events or weather; notify affected bookings | P1 | W2 |
| FAC-07 | Check-in and usage | QR check-in at the amenity, attendance, capacity control | P2 | W3 |
| FAC-08 | Access control | Entry to gym, pool or clubhouse through app QR or RFID, with eligibility (dues clear, age, membership) | P2 | W3 |
| FAC-09 | Memberships | Paid membership for gym, pool, club; plans, renewal, freeze, family add-ons | P2 | W3 |
| FAC-10 | Guest room and hall rental | Rental to residents with security deposit, inventory checklist, handover and damage claims | P1 | W3 |
| FAC-11 | Coaching and classes | Schedule classes, enrolment, instructor, fees, attendance | P2 | W4 |
| FAC-12 | Waitlist | Join waitlist for full slots; automatic offer on cancellation | P2 | W3 |
| FAC-13 | Amenity feedback | Rate use, report issues from the booking, create tickets | P2 | W3 |
| FAC-14 | Utilisation analytics | Utilisation by amenity and hour, revenue, cancellations, peak times | P2 | W3 |
| FAC-15 | Rules acceptance | Resident accepts amenity rules at first booking; recorded | P1 | W2 |
| FAC-16 | EV charging | Charger inventory, session logging, tariff, billing to the unit | P2 | W4 |
| FAC-17 | Visitor and external use | Optional paid use by non-residents or outside groups with approval | P2 | W4 |
| FAC-18 | Parking booking | Short-term booking for visitor or event parking | P2 | W3 |
| FAC-19 | Water management | Borewell and tanker schedules, tank levels, water meter readings per house and usage-based water charges (villa and plotted layouts; IoT meters later). Sold as an add-on | P1 | W2 |

### 18.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a resident I can book the clubhouse for Saturday evening so that I can host a party | I see available slots, the fee and deposit, the rules and accept them; confirmation is immediate for auto-approved slots |
| As a manager I can block the pool for cleaning so that no one books it | Existing bookings in the block are listed with a one-click notify and refund option |
| As a treasurer I can see amenity income so that I can reconcile it | Bookings and fees appear as ledger entries and in an amenity income report |

### 18.3 Business rules

- A booking is confirmed only when the fee is posted to the ledger or paid, unless the amenity is free.
- Residents with dues above a threshold set by the society cannot book paid amenities (configurable, with override).
- A slot cannot exceed its capacity; overlapping bookings are rejected by the system, not by convention.
- Deposits are refunded on a checked handover; deductions need a reason and evidence.

### 18.4 Key screens

Amenity list, booking calendar, booking detail, manager approval queue, amenity setup, usage dashboard, membership manager, handover checklist.

### 18.5 Notifications, reports, entities and integrations

- **Notifications:** booking confirmed, approval needed, reminder, cancellation, refund, waitlist offer, blackout notice.
- **Reports:** bookings by amenity, utilisation, revenue, cancellations and no-shows, deposits held and refunded, member list.
- **Entities:** Amenity, Slot, Booking, BookingFee, Deposit, Membership, Waitlist, Blackout, AccessEvent, ClassSession, ChargerSession.
- **Integrations:** payment gateway, QR and RFID readers, EV charger network protocols (through partners), calendar export.

## 19. Module 8: Staff, security workforce and HR lite (STF)

**Purpose.** Manage the people who work for the society or inside it: employees, contract security, housekeeping, gardeners, technicians and domestic helps registered at the gate. Keep it light; this is not a full payroll product.

**Users.** Manager, committee, treasurer, security supervisor, staff, residents (for their own domestic help).

### 19.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| STF-01 | Staff master | Employees and contract workers with role, agency, ID documents, photo, phone, emergency contact, joining date | P0 | W3 |
| STF-02 | Agency contracts | Security, housekeeping and gardening agencies with contract, headcount, rates, SLA and renewal | P1 | W3 |
| STF-03 | Roster and shifts | Weekly roster, shift swaps, approvals, coverage warnings | P1 | W3 |
| STF-04 | Attendance | Gate-scan, app check-in or manual with approval; late, absent, overtime | P0 | W3 |
| STF-05 | Leave management | Leave balances, requests, approvals | P2 | W3 |
| STF-06 | Payroll lite | Salary structure, attendance-based computation, deductions, payslip, bank advice file, statutory fields as inputs | P1 | W3 |
| STF-07 | Statutory support | Provident fund and state insurance contribution registers and challan data export | P2 | W4 |
| STF-08 | Task assignment | Daily tasks per staff with checklists and photo proof | P1 | W3 |
| STF-09 | Performance and complaints | Resident feedback on staff, warnings, commendations | P2 | W4 |
| STF-10 | Training and compliance | Fire drill, first aid, background verification and uniform records | P2 | W4 |
| STF-11 | Domestic help registry | Residents register maids, cooks, drivers; society verifies; shared helps across units supported | P0 | W3 |
| STF-12 | Domestic help attendance and rating | Attendance via gate scan; residents mark leave; optional rating; wage tracking for the resident's convenience | P1 | W3 |
| STF-13 | Background verification | Optional partner-run verification with consent | P2 | W4 |
| STF-14 | Staff app | Simple mobile view for tasks, attendance, payslips and notices | P1 | W3 |
| STF-15 | Uniform and equipment | Issue and return of uniforms, radios, torches, keys | P2 | W4 |
| STF-16 | Exit and settlement | Notice, dues, final settlement, gratuity input, exit checklist | P2 | W4 |

### 19.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a manager I can see today's attendance for all staff so that I can fill gaps | The view shows present, absent and late staff by role with replacement suggestions from the roster |
| As a resident I can register my maid once and have the gate recognise her so that she is not stopped each day | After society verification, her QR or card works at the gate for my unit and any others I add |
| As a treasurer I can produce a salary advice file so that I can pay staff by bank transfer | The file totals match the payroll register and contain only approved, attendance-closed staff |

### 19.3 Business rules

- Staff documents and photos are visible only to the manager, committee and the supervisor, not to residents.
- Domestic help data entered by a resident belongs to that resident until the society verifies; a helper may be linked to many units with each unit's consent.
- Payroll lite computes from attendance and structure; statutory deductions are supplied as configured rates and are not legal advice. Statutory filing remains outside the product until a partner is integrated.
- Contract agency staff are tracked for attendance and performance but paid through the agency invoice, not through society payroll.

### 19.4 Key screens

Staff list and profile, roster calendar, attendance board, leave approvals, payroll run, payslip, agency contract, domestic help registry, task board.

### 19.5 Notifications, reports, entities and integrations

- **Notifications:** roster published, shift swap request, absence alert, leave outcome, payslip ready, helper registered or verified, contract expiry.
- **Reports:** attendance, overtime, payroll register, headcount against contract, agency invoice reconciliation, domestic help list, training records.
- **Entities:** StaffMember, Agency, AgencyContract, Shift, RosterEntry, AttendanceRecord, LeaveRequest, SalaryStructure, PayrollRun, Payslip, StaffTask, DomesticHelp, HelpAssignment, VerificationRecord.
- **Integrations:** gate scan from GATE, bank advice file format, background verification partner (later), statutory filing partner (later).

## 20. Module 9: Governance and compliance (GOV)

**Purpose.** Help committees run the society by its bye-laws: meetings, resolutions, elections, documents, registers and statutory filings, with a record that survives changes of committee.

**Users.** President, secretary, committee, members (residents), auditor.

### 20.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| GOV-01 | Committee setup | Committee members, designations, terms, powers, quorum and signing authority | P0 | W2 |
| GOV-02 | Meeting scheduler | General body, annual general and committee meetings; notice period rules by state template; agenda | P1 | W2 |
| GOV-03 | Minutes and action items | Minutes with resolutions, owners and due dates; approval and circulation | P1 | W2 |
| GOV-04 | Attendance and quorum | Mark attendance, proxy support, quorum check, member eligibility | P1 | W2 |
| GOV-05 | Voting | Online or hybrid voting on resolutions with eligibility (one vote per unit or by share), secrecy options, result certificate | P1 | W3 |
| GOV-06 | Elections | Nomination, scrutiny, withdrawal, poll, result, handover; election officer role | P2 | W3 |
| GOV-07 | Bye-law library | Society bye-laws and state template versions, searchable | P1 | W2 |
| GOV-08 | Rule set | Published house rules (pets, noise, parking, renovation) linked to fines in HLP | P1 | W2 |
| GOV-09 | Document library | Registration certificate, deed, plan approvals, occupancy certificate, insurance, audit reports, with access levels and expiry alerts | P0 | W2 |
| GOV-10 | Registers | Member register, share register, nominee register, transfer register, loan register in statutory formats | P1 | W3 |
| GOV-11 | Compliance calendar | Annual returns, audit deadlines, fire NOC renewals, lift licence, insurance, pollution board, labour registers | P1 | W3 |
| GOV-12 | Statutory filing support | Prepare data and drafts for filings; submission through partner or by the society | P2 | W4 |
| GOV-13 | Resolutions register | Searchable list of past resolutions and their effects | P1 | W2 |
| GOV-14 | Dispute handling | Record disputes between members or with the society, hearing dates, orders, link to legal documents | P2 | W4 |
| GOV-15 | Legal notices | Templates for default, violation and recovery notices with delivery proof | P2 | W3 |
| GOV-16 | Handover pack | One-click export of records for the incoming committee | P1 | W3 |
| GOV-17 | Builder handover support | Checklist and document pack for the transition from builder to association, with defect claims in HLP | P2 | W4 |
| GOV-18 | Sub-committees | Finance, security, facility, cultural committees with members and minutes | P2 | W3 |
| GOV-19 | Member consent flows | Collect consent from members on proposals (for example paid amenities) with record | P2 | W3 |
| GOV-20 | Transparency page | Selected financial summaries and decisions shown to all members | P1 | W2 |

### 20.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a secretary I can call the annual general meeting with proper notice so that decisions are valid | The scheduler warns when the notice period is too short for the configured rules and sends the agenda to all eligible members |
| As a member I can vote on a resolution from my phone so that I do not need to attend in person | One vote per eligible unit, a result summary, and an exported certificate with counts |
| As an incoming secretary I can see all decisions of the last three years so that I do not repeat disputes | The resolutions register is searchable and linked to minutes and documents |

### 20.3 Business rules

- Meeting notice rules, quorum, voting weight and eligibility come from a rule template per state and society type, editable by the society; the platform ships templates but does not certify their legal correctness.
- Minutes become final only after approval in the next meeting or by the authority named in the bye-laws; the draft and final versions are both kept.
- A resolution that changes charges or rules can trigger a linked change in FIN or GOV-08 only after final approval.
- Documents carry an access level (public to members, committee, admin) and are never visible to guards or vendors by default.
- Votes cannot be changed after the poll closes; audit data shows counts without exposing secret ballots.

### 20.4 Key screens

Committee page, meeting planner, agenda builder, minutes editor, voting booth, results certificate, election manager, bye-law library, compliance calendar, document library, registers, handover pack.

### 20.5 Notifications, reports, entities and integrations

- **Notifications:** meeting notice and reminder, agenda update, minutes circulated, vote open and closing, result, compliance due, document expiring, action item due.
- **Reports:** attendance, resolutions, action item status, compliance status, document expiry, election results, register extracts.
- **Entities:** CommitteeTerm, CommitteeMember, Meeting, Agenda, Minute, ActionItem, Resolution, Vote, Election, Candidate, ByeLaw, HouseRule, Document, Register, ComplianceItem, LegalNotice, Dispute.
- **Integrations:** e-signature, video meeting links, statutory portals through partners (later), document storage.

## 21. Module 10: Smart infrastructure and IoT (IOT)

**Purpose.** Connect the society's physical systems to the platform so that readings, alarms and controls appear next to tickets, bills and notices. The platform integrates with partner hardware; it does not manufacture devices in the first three waves.

**Users.** Manager, committee, technicians, residents (own-unit data).

### 21.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| IOT-01 | Device registry | Register devices with type, location, vendor, protocol, status and owner | P1 | W3 |
| IOT-02 | Adapter framework | Standard adapter interface so each hardware vendor integrates once; tested with a simulator | P1 | W3 |
| IOT-03 | Smart water meters | Unit-wise readings by hourly or daily pull; consumption trend; leak and anomaly alerts; billing feed to FIN-28 | P1 | W3 |
| IOT-04 | Smart electricity meters | Grid and DG readings, load and cost per unit, tariff slabs, prepaid option through partner | P1 | W3 |
| IOT-05 | Water tank and sump levels | Level sensors with low and overflow alerts, pump auto-control through partner | P2 | W3 |
| IOT-06 | Lift monitoring | Status, fault and entrapment alerts from lift controllers where an interface exists | P2 | W4 |
| IOT-07 | Generator and power | DG run hours, fuel level, auto-start events, changeover logs | P2 | W4 |
| IOT-08 | Street and common lighting | Schedules and dimming, fault alerts | P2 | W4 |
| IOT-09 | Fire systems | Alarm and panel status events from partner systems, test logs, maintenance reminders; no replacement of certified panels | P2 | W4 |
| IOT-10 | Environmental sensors | Air quality, noise, STP parameters | P2 | W4 |
| IOT-11 | Smart locks and access | Smart locks for common rooms and optionally for homes, with temporary codes for guests and service staff | P2 | W4 |
| IOT-12 | Barrier and RFID control | Boom barrier, turnstile and RFID reader integration used by GATE | P1 | W3 |
| IOT-13 | CCTV integration | Event ingest and clip links from partner video systems; no video storage or face recognition by the platform | P2 | W4 |
| IOT-14 | Rules engine | If-then rules: alert when X, create ticket when Y, notify group Z | P1 | W3 |
| IOT-15 | Alert management | Severity, deduplication, acknowledgement, escalation, on-call schedule | P1 | W3 |
| IOT-16 | Energy dashboard | Common-area consumption, solar generation, cost and carbon estimates | P2 | W4 |
| IOT-17 | Device health | Offline detection, battery status, calibration reminders | P1 | W3 |
| IOT-18 | Resident device control | Optional control of unit-level devices (lights, geysers) through a partner platform | P2 | W4 |
| IOT-19 | Hardware marketplace | Catalogue of approved devices with quotes, installation partners and warranty tracking | P2 | W4 |
| IOT-20 | Edge gateway option | Supported gateway design for sites with poor connectivity, with local buffering | P2 | W4 |

### 21.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a manager I can see which flats use unusual water so that I can find leaks early | The consumption view flags units beyond a threshold or with night-time flow, and can open a ticket with the reading |
| As a technician I get an alert when the sump is low so that the pump does not run dry | Alert reaches the on-call person within a minute, repeats until acknowledged and escalates after the configured time |
| As a treasurer I can bill water by actual usage so that heavy users pay more | Readings feed into the bill using the configured tariff, with an audit trail from reading to charge |

### 21.3 Business rules

- Every device type is supported through an adapter with a documented contract and a simulator; no one-off integrations.
- Alerts from safety devices (fire, lift entrapment, gas) are never silently suppressed by deduplication; they always notify.
- Meter-based billing needs at least a configured reading source and a fallback for missing readings (estimate with flag).
- Devices are owned by the society; the data stays with the society and is exported when it leaves.
- Unit-level device data is visible to that unit and to the committee only in aggregate unless the resident opts in.

### 21.4 Key screens

Device list and map, device detail, consumption dashboard, alert centre, rule builder, on-call schedule, energy dashboard, adapter setup.

### 21.5 Notifications, reports, entities and integrations

- **Notifications:** threshold alerts, device offline, leak suspected, low tank, power outage, rule-triggered messages, calibration due.
- **Reports:** consumption by unit and by common area, anomalies, uptime by device, alert response time, energy cost, DG usage.
- **Entities:** Device, DeviceType, Adapter, Reading, Alert, AlertRule, OnCallSchedule, MeterAssignment, Tariff, EdgeGateway.
- **Integrations:** meter and sensor vendors through adapters, MQTT or HTTP ingest, LoRaWAN or NB-IoT networks through partners, CCTV and fire panel partners.

### 21.6 Hardware strategy

The first three waves integrate with at least two vendors per device class through the adapter layer. Reselling hardware is a revenue option (stream R7 in section 5) but a business decision, not a platform dependency. A white-label or own-brand device is considered only after demand is proven across at least 20 societies.

## 22. Module 11: Marketplace and services (MKT)

**Purpose.** Turn the society's captive, trusted audience into a local commerce and services channel that earns revenue (streams R8, R9 and R11 in section 5) and saves residents time, without compromising privacy or trust.

**Users.** Residents, local vendors and service providers, brands, committee (as gatekeeper), platform operations.

### 22.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| MKT-01 | Service directory | Verified local providers (plumber, electrician, carpenter, tutor, pest control, salon at home) with ratings from residents | P1 | W3 |
| MKT-02 | Service booking | Request, quote or fixed price, schedule, visitor pass created automatically, payment, rating | P1 | W3 |
| MKT-03 | Provider onboarding | KYC, documents, service area, price list, verification by platform or society | P1 | W3 |
| MKT-04 | Provider ledger and payouts | Provider earnings, platform commission, payout cycle, tax documents | P1 | W3 |
| MKT-05 | Grocery and daily needs | Society-level partner stores, bulk ordering windows, delivery to gate or door | P2 | W4 |
| MKT-06 | Bulk and group buying | Group orders for water cans, gas, milk, groceries, with minimum quantity and cut-off | P2 | W4 |
| MKT-07 | Sponsored placements | Labelled brand placements in defined slots, with society opt-in, audience targeting by society and category, no personal data shared | P2 | W4 |
| MKT-08 | Offers and coupons | Vendor offers for residents with redemption tracking | P2 | W4 |
| MKT-09 | Rental and resale | Furniture and appliance rental partners, sell-your-home leads with society consent | P2 | W4 |
| MKT-10 | Tenant and owner services | Rental listings, agreement, police verification and move services through partners | P2 | W4 |
| MKT-11 | Home insurance, utilities and finance leads | Partner referrals, with explicit resident consent per lead | P2 | W4 |
| MKT-12 | Society purchases | Procurement marketplace for housekeeping supplies, repairs and equipment with quotes | P2 | W4 |
| MKT-13 | Dispute and refund | Resident raises a dispute; evidence from both sides; platform or society decision | P1 | W3 |
| MKT-14 | Provider scorecard | Ratings, repeat bookings, complaints, response time | P1 | W3 |
| MKT-15 | Revenue share reporting | Society share of marketplace revenue, shown in the ledger as other income | P1 | W4 |
| MKT-16 | Marketplace analytics | Demand by category, conversion, average order, provider utilisation | P2 | W4 |

### 22.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a resident I can book a verified plumber for tomorrow morning so that I do not call strangers | I see price, rating and slots; booking creates a gate pass for the provider; I pay or confirm after the job |
| As a committee member I can choose which brands may advertise so that residents are not spammed | Sponsored slots are off by default; the committee approves categories and sees every active placement |
| As a provider I can see my earnings and payout dates so that I trust the platform | Earnings update after each job, with commission and payout status visible and downloadable |

### 22.3 Business rules

- The marketplace never sends residents' contact details to a provider without a booking and consent. Brands never receive resident-level data; they receive aggregated reach and engagement only.
- Sponsored content is labelled, limited in frequency and subject to the society's category blocklist (for example no alcohol, tobacco or gambling).
- Providers must pass verification before they receive bookings; the society can add its own blocklist or approved list.
- Platform commission and fees are shown to the provider before acceptance. Prices shown to residents include all fees.
- Marketplace funds flow through a licensed payments partner. The platform does not hold money outside that arrangement.
- Decision O-3 (ad-free versus sponsored) in section 35 must be settled before MKT-07 is built.

### 22.4 Key screens

Resident: services, provider page, booking, order tracking, offers. Provider: jobs, earnings, profile. Committee: marketplace settings, approvals, revenue share. Platform: provider verification, disputes, commissions.

### 22.5 Notifications, reports, entities and integrations

- **Notifications:** booking requested, accepted, reminder, job complete, payment, rating request, dispute update, offer relevant to category (opt-in only).
- **Reports:** orders and revenue, commissions, provider performance, dispute rate, sponsored reach, society revenue share.
- **Entities:** Provider, ProviderDocument, ServiceCategory, Listing, Booking, Quote, Order, Payout, Commission, Dispute, Rating, Offer, Placement, Campaign.
- **Integrations:** payments partner with split settlement, KYC partner, logistics partners for delivery, maps, SMS and WhatsApp.

## 23. Module 12: Analytics, reporting and insights (ANL)

**Purpose.** Give every role a clear view of how the society is doing, and give the platform team and operators the evidence to improve. Module reports are defined in each module; this module provides the shared engine, dashboards and cross-module insights.

**Users.** Committee, manager, FM company, builder, auditor, platform team.

### 23.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| ANL-01 | Role dashboards | Home dashboards for president, treasurer, secretary, manager and resident with the metrics each role needs | P0 | W1 |
| ANL-02 | Report engine | Parameterised reports with filters, grouping, totals, export to PDF, CSV and spreadsheet, and scheduled delivery | P0 | W1 |
| ANL-03 | Report catalogue | The reports in section 28, versioned, each with owner module and permission | P0 | W1 |
| ANL-04 | Society health score | Composite of collection rate, ticket resolution, resident engagement, compliance status and financial health | P1 | W2 |
| ANL-05 | Alerts on metrics | Threshold alerts such as collection below target, SLA breach rate, budget overrun | P1 | W2 |
| ANL-06 | Custom report builder | Choose fields and filters from approved datasets to build and save reports | P2 | W3 |
| ANL-07 | Portfolio analytics | Cross-society view for FM companies and builders with benchmarks and drill-down | P1 | W3 |
| ANL-08 | Benchmarking | Anonymous comparison with similar societies on cost per unit, collection rate and complaint resolution | P2 | W4 |
| ANL-09 | Predictive insights | Defaulter risk, likely maintenance failures, energy anomalies; always explained and advisory | P2 | W4 |
| ANL-10 | Natural-language questions | Ask a question about the society's data and get an answer with the source report, within the asker's permissions | P2 | W4 |
| ANL-11 | Data export and warehouse | Scheduled export to the customer's own storage or BI tool | P2 | W4 |
| ANL-12 | Product analytics | Feature usage, funnels, retention and onboarding drop-off for the platform team | P0 | W1 |
| ANL-13 | Operations analytics | Support volume, message volume and cost, gateway success rate, job failures | P1 | W2 |
| ANL-14 | Annual report | Auto-compiled yearly report for general body meetings: finances, activity, issues, achievements | P2 | W3 |

### 23.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a president I see on one screen whether collection, complaints and compliance are on track so that I know where to act | The dashboard loads in under 3 seconds and each tile opens the underlying report |
| As an FM company owner I can compare my fifteen societies so that I can find the ones in trouble | Portfolio view ranks societies by chosen metric and flags outliers with the reason |
| As a treasurer I can schedule the monthly collection report to go to the committee so that I do not send it by hand | The report is generated on the chosen day, delivered by email and WhatsApp and stored in the document library |

### 23.3 Business rules

- Dashboards and reports follow the same permissions as the underlying data; a person never sees a figure they could not open as a record.
- Benchmarks use only anonymised, aggregated data from societies that opt in, with a minimum cohort size to prevent identification.
- Predictive outputs are labelled advisory, show the inputs they used and never trigger penalties or access changes automatically.
- Natural-language answers cite the report or records used and refuse questions outside the asker's permissions.

### 23.4 Key screens

Role dashboards, report library, report viewer, scheduler, portfolio dashboard, benchmark view, alert rules, health score breakdown.

### 23.5 Entities and technical notes

Entities: Dashboard, Widget, ReportDefinition, ReportRun, ReportSchedule, Metric, MetricSnapshot, AlertRule, BenchmarkCohort. Heavy reports read from replicas or pre-aggregated tables so that they do not slow the transaction path; the first waves use database views and materialised summaries, with a warehouse only when volume demands it.

## 24. Module 13: Integrations and ecosystem (INT)

**Purpose.** Connect the platform to the outside world in a controlled, observable way: messaging, payments, banks, accounting tools, government and partner systems, and customer-built extensions.

**Users.** Platform engineering, society admins (for setup), partners and developers.

### 24.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| INT-01 | Provider interface pattern | Every external service sits behind an internal interface with at least one fallback or a no-op mode | P0 | W1 |
| INT-02 | Messaging providers | WhatsApp business provider, SMS gateway, email service, push service, with templates, delivery receipts and cost tracking | P0 | W1 |
| INT-03 | Payment gateway | Collection links, refunds, settlement reports and webhook handling | P0 | W1 |
| INT-04 | Banking partner | Virtual accounts, statement feed or upload, and payout files | P1 | W2 |
| INT-05 | Accounting exports | Tally, Zoho Books, CSV vouchers and masters | P1 | W2 |
| INT-06 | Telephony and IVR | Calls for visitor approval and emergencies with fallbacks | P1 | W3 |
| INT-07 | Hardware adapters | Barriers, RFID, ANPR, meters, sensors through the IOT adapter framework | P1 | W3 |
| INT-08 | E-signature and KYC | Agreement signing and identity verification through partners | P2 | W3 |
| INT-09 | Maps and geocoding | Society location, vendor distance, directions | P2 | W3 |
| INT-10 | Public API | Versioned REST API with scoped keys, rate limits and usage reports | P2 | W3 |
| INT-11 | Webhooks | Outbound events (payment received, ticket closed, visitor entered) with signing and retries | P2 | W3 |
| INT-12 | Integration marketplace | Catalogue of certified integrations with install flows and permission scopes | P2 | W4 |
| INT-13 | Government and statutory portals | Filing aids and data export for GST, TDS, registrar filings; submission through partners | P2 | W4 |
| INT-14 | Single sign-on | SSO for enterprise customers and FM companies | P2 | W4 |
| INT-15 | Bulk import connectors | Importers for common competitor and spreadsheet formats | P1 | W2 |
| INT-16 | Integration health | Dashboard of provider status, failure rates, costs and alerts | P1 | W2 |
| INT-17 | Sandbox | Test society with fake data and provider mocks for developers and partners | P2 | W3 |
| INT-18 | Calendar and email sync | ICS feeds and optional calendar integration for meetings and bookings | P2 | W3 |

### 24.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a platform engineer I can swap the WhatsApp provider without changing module code so that a vendor change does not stall releases | Only the provider adapter and configuration change; module tests pass unchanged |
| As a treasurer I can export vouchers for my accountant so that the books flow into Tally | The export imports into a reference Tally setup with ledgers mapped, and totals match the platform trial balance |
| As a partner developer I can read ticket events through webhooks so that I can build an integration | Events arrive signed, retry with back-off, and can be replayed from the portal |

### 24.3 Business rules

- No module calls an external service directly; calls go through the integration layer, which records requests, responses, cost and failures.
- Credentials are stored encrypted, scoped per provider and rotated on a schedule; society admins never see raw secrets.
- Webhooks and APIs enforce per-key rate limits and scopes, and every access is logged.
- Partners receive only the data fields their scope allows. Personal data sharing needs a recorded legal basis and processor agreement.
- Integration failures degrade gracefully: the user sees a clear state, and retries run in the background without duplicates.

### 24.4 Key screens

Integration settings, provider status, message log and cost, webhook manager, API keys, partner marketplace, sandbox.

### 24.5 Entities

Provider, ProviderConfig, ExternalCall, MessageLog, WebhookEndpoint, WebhookDelivery, ApiKey, ApiUsage, Partner, PartnerInstall.

## 25. Apps and channels (APP)

The modules reach people through seven channels. Each channel has a clear job, so that no feature has to be built five times.

### 25.1 Channel overview

| Channel | Who uses it | Role in the product | Technology direction | Wave |
| --- | --- | --- | --- | --- |
| Admin web app | Committee, treasurer, manager, auditor, FM company, platform support | Full-featured work surface: billing, ledger, reports, configuration | Responsive web (Next.js and TypeScript) | W1 |
| Resident web and PWA | Residents | Pay, view dues, raise tickets, read notices without installing anything | Installable web app | W1 |
| WhatsApp | Residents, absentee owners, vendors | Reach, reminders, payment links, simple actions and replies | Business provider behind an interface | W1 |
| Resident native app | Residents | Real-time gate approvals, SOS, biometric login, push, amenity booking | React Native with Expo | W2 to W3 |
| Guard app | Guards, supervisors | Fast entry logging, QR scan, offline mode, patrol, handover | React Native with Expo, offline store | W3 |
| Staff and vendor view | Technicians, housekeeping, vendors | Tasks, proof of work, attendance | Lightweight web or app view | W3 |
| Gate tablet | Gate cabin | Display of approvals, notices and alerts; optional video call | Kiosk mode web or native | W4 |

### 25.2 Channel principles

- **Web first for money and configuration, native for gate and alerts.** Payment, billing and reports are best on a large screen; real-time approvals and SOS need native push and reliability.
- **WhatsApp as a reach layer, not a system of record.** Every action begun in WhatsApp lands in the same workflow as the app, and every message is logged.
- **One API, many clients.** All channels use the same versioned API; no channel has private business rules.
- **Offline where it matters.** Guard and staff apps queue work offline. Resident apps cache read-only data.
- **Low-end devices matter.** Apps must run on budget Android phones with limited storage and slow networks.

### 25.3 Channel requirements

| ID | Requirement | Channel | Pri | Wave |
| --- | --- | --- | --- | --- |
| APP-01 | Mobile-first responsive layouts; admin screens usable on a phone for approvals | Web | P0 | W1 |
| APP-02 | Installable PWA with home-screen prompt, push where supported | Resident PWA | P1 | W1 |
| APP-03 | WhatsApp conversational flows: pay dues, check balance, raise ticket, approve visitor, with menu fallbacks | WhatsApp | P1 | W1 to W2 |
| APP-04 | Native resident app with biometric lock, push, deep links and in-app update prompt | Native | P0 for gate | W3 |
| APP-05 | Guard app with large touch targets, one-hand use, high-contrast mode, local-language labels | Guard | P0 | W3 |
| APP-06 | Guard app local store with sync queue, conflict rules and clear sync status | Guard | P0 | W3 |
| APP-07 | Account switching between societies and roles | All | P1 | W2 |
| APP-08 | App-store listings, release channels and crash reporting | Native | P0 | W3 |
| APP-09 | White-label builds for builder and FM partners | Native | P2 | W4 |
| APP-10 | Accessibility: dynamic text, screen-reader labels, contrast, voice notes for low-literacy users | All | P1 | W2 |
| APP-11 | Kiosk and tablet mode for gate and clubhouse | Tablet | P2 | W4 |
| APP-12 | Smart-TV or lobby display for notices | Display | P2 | W4 |

### 25.4 Channel decisions

The move from PWA-first to native for gate features is described in section 31. The choice between a single React Native codebase and separate resident and guard apps is an open question (section 35): sharing code lowers cost, while separate apps simplify permissions and store listings.

## 26. End-to-end journeys

The drawing shows the stages a society passes through and the modules each stage uses. The tables below follow the seven journeys that cross the most modules; each is a test script for acceptance in its wave.

![Society lifecycle: 6 stages, modules per stage](diagrams/society-lifecycle.svg)

### 26.1 Society onboarding to first bill (PLT, RES, FIN)

| Step | Actor | System behaviour | Module |
| --- | --- | --- | --- |
| 1 | Sales or admin | Creates the society, picks a plan, starts the trial | PLT |
| 2 | Admin | Builds the hierarchy or imports units from a spreadsheet; errors listed by row | PLT, RES |
| 3 | Admin | Imports owners, tenants and contacts; invites committee with roles | RES, PLT |
| 4 | Treasurer | Loads the chart of accounts, opening balances and arrears | FIN |
| 5 | Treasurer | Defines charge heads and rate rules; previews the first demand | FIN |
| 6 | President | Approves the first billing run | FIN |
| 7 | System | Publishes invoices and sends messages in each resident's language | FIN, COM |
| 8 | Resident | Opens the link, pays or records a payment claim | FIN |

### 26.2 Monthly billing and collection (FIN, COM)

| Step | Actor | System behaviour |
| --- | --- | --- |
| 1 | System | Opens the cycle, applies late fees from the previous cycle after grace |
| 2 | Treasurer | Reviews the preview, adjusts, requests approval |
| 3 | President | Approves; the system locks the demand set |
| 4 | System | Sends invoices; schedules reminders by aging bucket |
| 5 | Resident | Pays online or offline; evidence attached for offline payments |
| 6 | System or treasurer | Matches bank credits, verifies claims, allocates payments, issues receipts |
| 7 | Treasurer | Resolves exceptions, closes the month, publishes the collection report |
| 8 | Auditor | Reviews on the portal with drill-down |

### 26.3 Visitor at the gate (GATE, RES, COM)

| Step | Actor | System behaviour |
| --- | --- | --- |
| 1 | Visitor | Arrives with a pass or without one |
| 2 | Guard | Scans the pass or logs a walk-in with photo and unit |
| 3 | System | Checks the watchlist, pass validity and standing permissions |
| 4 | System | Asks the resident by push, then WhatsApp, then call, per the society rule |
| 5 | Resident | Approves or denies |
| 6 | Guard | Admits or turns away; logs vehicle and parking if needed |
| 7 | System | Writes the entry, notifies the resident, starts overstay timer |
| 8 | Guard | Logs exit; the entry closes |

### 26.4 Complaint to closure (HLP, FIN, COM)

| Step | Actor | System behaviour |
| --- | --- | --- |
| 1 | Resident | Raises a ticket with a photo |
| 2 | System | Categorises, assigns, starts the SLA clock, notifies the assignee |
| 3 | Manager | Creates a work order and requests quotes where needed |
| 4 | Committee | Approves cost above the limit |
| 5 | Technician or vendor | Completes the work with proof |
| 6 | Resident | Confirms or reopens; rates |
| 7 | Treasurer | Books the expense against the work order; vendor paid through FIN |
| 8 | System | Feeds vendor scorecard and helpdesk analytics |

### 26.5 Annual governance cycle (FIN, GOV, COM)

| Step | Actor | System behaviour |
| --- | --- | --- |
| 1 | Treasurer | Drafts next year's budget from actuals |
| 2 | Committee | Reviews and approves for presentation |
| 3 | Secretary | Schedules the annual general meeting; notice goes to all eligible members |
| 4 | Members | Vote online or attend; quorum is checked |
| 5 | Secretary | Publishes minutes and resolutions; action items assigned |
| 6 | Treasurer | Closes the year; period lock applied |
| 7 | Auditor | Audits through the portal; exports the bundle |
| 8 | Secretary | Files returns using prepared data; compliance calendar updated |

### 26.6 Resident lifecycle (RES, FIN, GATE)

| Stage | Key events |
| --- | --- |
| Joining | Invite, unit claim, approval, welcome message, preferences |
| Living | Dues, notices, tickets, bookings, visitors, domestic help, vehicle |
| Change | Add family, change phone, switch from owner to landlord |
| Transfer or exit | Dues clearance, deposit settlement, move-out booking, access removed, history retained |

### 26.7 Society as a customer (platform view)

| Stage | Key events | Signal to watch |
| --- | --- | --- |
| Discover | Demo, pilot, price quote | Demo to trial rate |
| Trial | Onboarding checklist, first bill | Days to first bill |
| Activate | First collection through the platform | Share of dues collected on platform |
| Expand | More modules, gate, marketplace | Modules per society |
| Renew | Annual plan renewal | Renewal rate, support load |
| Advocate | Referral, case study | Referrals per society |
| Churn risk | Falling logins, missed bills, unpaid platform invoice | Health score (ANL-04) |

## 27. Notifications catalogue

Every notification type has an owner module, an audience, a channel order and a priority. Channel order is the default and each society or resident can change it within the limits of the priority class. Class **T** means transactional or safety, always sent. Class **S** means service updates, which respect quiet hours and digest. Class **C** means community or promotional, which are opt-in and never sent in quiet hours.

| Notification | Module | Audience | Default channels | Class |
| --- | --- | --- | --- | --- |
| Invitation to join | PLT | Invitee | WhatsApp, SMS | T |
| One-time code | PLT | User | SMS, WhatsApp | T |
| Join request pending | PLT | Admin | App, email | S |
| Bill generated | FIN | Payer | WhatsApp, app, email | T |
| Payment due soon | FIN | Payer | WhatsApp, app | S |
| Payment received and receipt | FIN | Payer | WhatsApp, app | T |
| Payment failed | FIN | Payer | App, WhatsApp | T |
| Overdue reminder (by bucket) | FIN | Payer | WhatsApp, SMS | S |
| Claim approved or rejected | FIN | Claimant | App, WhatsApp | T |
| Expense awaiting approval | FIN | Approver | App, email | S |
| Budget overrun | FIN | Committee | App, email | S |
| Period closed | FIN | Committee, auditor | Email | S |
| Visitor at gate | GATE | Resident | Push, WhatsApp, call | T |
| Pass used or delivery arrived | GATE | Resident | Push | S |
| Staff entered or exited | GATE | Employer unit | Push | S |
| Overstay alert | GATE | Resident, guard | Push | T |
| SOS | GATE | Guards, committee, contacts | Push, call, SMS | T |
| Blocked person attempt | GATE | Supervisor, committee | Push | T |
| Emergency broadcast | COM | All residents | Push, WhatsApp, SMS | T |
| New notice | COM | Audience | By preference | S |
| Acknowledgement reminder | COM | Unread audience | WhatsApp, app | S |
| Poll or vote open or closing | COM, GOV | Eligible members | App, WhatsApp | S |
| Event invitation | COM | Audience | App | C |
| Ticket raised, assigned, updated, resolved | HLP | Resident, assignee | App, WhatsApp | S |
| SLA warning or breach | HLP | Manager, committee | App | S |
| Urgent issue | HLP | On-duty team | Push, call | T |
| Maintenance or contract due | HLP | Manager | App, email | S |
| Fine imposed | HLP | Resident | App, WhatsApp | T |
| Booking confirmed or changed | FAC | Resident | App, WhatsApp | S |
| Blackout notice | FAC | Affected bookers | App, WhatsApp | T |
| Roster published or shift swap | STF | Staff | App, SMS | S |
| Payslip ready | STF | Staff | App, SMS | S |
| Helper registered or verified | STF | Resident | App | S |
| Meeting notice and reminder | GOV | Members | WhatsApp, email, app | T |
| Minutes circulated | GOV | Members | App, email | S |
| Compliance or document expiry | GOV | Committee | App, email | S |
| Device offline or threshold alert | IOT | Manager, on-call | Push, call | T |
| Leak suspected | IOT | Unit, manager | Push, WhatsApp | T |
| Booking confirmed or complete | MKT | Resident, provider | App, WhatsApp | S |
| Relevant offer | MKT | Opted-in residents | App | C |
| Scheduled report ready | ANL | Subscribers | Email, app | S |
| Webhook failure | INT | Platform team | Email, chat | S |
| Trial ending or invoice due | PLT | Society admin | Email, WhatsApp | T |

### 27.1 Cost control

Messaging is the largest variable cost after support (section 5). The platform therefore applies these controls: one message per event with the channel chosen by preference, digest of non-urgent items, deduplication of repeated reminders, a per-society monthly message budget with warnings, and a monthly cost report by notification type (ANL-13).

## 28. Reports catalogue

All reports are produced by the report engine (ANL-02), respect role permissions, and export to PDF and CSV. **Pri** is the priority of the report; **Wave** is when it ships with its module.

| Report | Module | Main audience | Key filters | Pri | Wave |
| --- | --- | --- | --- | --- | --- |
| Unit and resident list | RES | Committee, manager | Tower, status, owner or tenant | P0 | W1 |
| Tenant agreement expiry | RES | Manager | Date range | P1 | W2 |
| Vehicle and parking allocation | RES | Manager, guard | Tower, slot type | P1 | W2 |
| Demand register | FIN | Treasurer | Cycle, head, tower | P0 | W1 |
| Collection register | FIN | Treasurer, committee | Date, mode, head | P0 | W1 |
| Aging and defaulters | FIN | Treasurer, committee | Bucket, tower | P0 | W1 |
| Receipts and payments | FIN | Treasurer, auditor | Period | P0 | W1 |
| Income and expenditure | FIN | Committee, auditor | Period, comparison | P0 | W1 |
| Balance sheet and trial balance | FIN | Treasurer, auditor | As-of date | P0 | W1 |
| Ledger and day book | FIN | Treasurer, auditor | Account, date | P0 | W1 |
| Bank reconciliation | FIN | Treasurer, auditor | Account, period | P0 | W1 |
| Fund statement | FIN | Committee | Fund, period | P0 | W1 |
| Vendor ledger and payables | FIN | Treasurer | Vendor, status | P1 | W2 |
| Budget versus actual | FIN | Committee | Head, period | P1 | W2 |
| TDS and GST summaries | FIN | Treasurer, accountant | Period, section | P1 | W2 |
| Utility consumption and billing | FIN, IOT | Treasurer, manager | Unit, period | P1 | W3 |
| Entry log and visitor history | GATE | Committee, manager | Date, unit, gate | P0 | W2 |
| Delivery and vehicle log | GATE | Manager | Date, gate | P1 | W2 |
| Staff and domestic help attendance | GATE, STF | Manager | Date, role | P1 | W3 |
| Patrol and incident register | GATE | Supervisor, committee | Date, severity | P1 | W3 |
| Guard performance | GATE | Supervisor, agency | Guard, period | P2 | W3 |
| Notice reach and read rate | COM | Secretary | Notice, audience | P1 | W2 |
| Poll and survey results | COM, GOV | Committee | Poll | P1 | W2 |
| Moderation log | COM | Committee | Period | P2 | W3 |
| Ticket summary and SLA compliance | HLP | Manager, committee | Category, period | P0 | W2 |
| Vendor performance | HLP | Committee | Vendor, period | P1 | W2 |
| Asset and warranty expiry | HLP | Manager | Asset type, date | P1 | W3 |
| Complaints and fines | HLP | Committee | Period | P1 | W3 |
| Amenity utilisation and income | FAC | Manager, treasurer | Amenity, period | P1 | W2 |
| Attendance and overtime | STF | Manager | Staff, period | P1 | W3 |
| Payroll register | STF | Treasurer | Month | P1 | W3 |
| Agency headcount reconciliation | STF | Manager | Agency, month | P2 | W3 |
| Meeting attendance and resolutions | GOV | Secretary | Period | P1 | W2 |
| Compliance status and document expiry | GOV | Committee | Category, date | P1 | W3 |
| Election results | GOV | Committee | Election | P2 | W3 |
| Device uptime and alert response | IOT | Manager | Device type, period | P1 | W3 |
| Consumption anomalies | IOT | Manager | Unit, period | P1 | W3 |
| Marketplace orders and commission | MKT | Platform, committee | Category, period | P2 | W4 |
| Society revenue share | MKT, FIN | Treasurer | Period | P2 | W4 |
| Society health score | ANL | Committee, platform | Society | P1 | W2 |
| Portfolio comparison | ANL | FM company, builder | Metric | P1 | W3 |
| Annual report | ANL | Committee | Year | P2 | W3 |
| Audit log extract | PLT | Admin, auditor | User, action, date | P0 | W1 |
| Message volume and cost | INT, ANL | Platform | Society, type | P1 | W2 |

### 28.1 Report standards

- Every financial report shows the date and time of generation, the period, the basis (accrual or cash) and the reporting entity.
- Every figure in a financial report links to its supporting entries, so an auditor can drill down.
- Reports that must match each other (for example the aging total and the receivable account balance) have automated reconciliation checks that run before release.

## 29. Data model overview

This is a map, not a schema. The detailed ledger and payment tables are in the architecture specification (section 8); the rest are designed per module as each wave starts.

### 29.1 Conventions

- Every table has a society identifier and row-level security keyed on it. Platform-level tables (plans, providers, partners) are the exception and are not readable by society users.
- Primary keys are time-sortable unique identifiers. Money is integer paise with a currency code. Times are UTC.
- Business tables carry created and updated stamps and the actor. Deletion is by archive flag unless a privacy workflow requires erasure.
- State changes that matter (approvals, payments, entries) write an append-only event row as well as updating current state.
- High-volume tables (visitor entries, device readings, message logs, audit events) are partitioned by time and have retention jobs.

### 29.2 Entity map by module

| Module | Core entities | Key relationships | Volume class |
| --- | --- | --- | --- |
| PLT | User, Society, Phase, Tower, Unit, Role, RoleAssignment, Plan, Subscription, AuditEvent | Society has many Units; User has role assignments per Society | Low, audit high |
| RES | Person, UnitMembership, Vehicle, Pet, ParkingSlot, Transfer, TenantAgreement, MoveRequest | Unit has many memberships over time; Vehicle belongs to Unit | Low to medium |
| GATE | Gate, VisitorPass, VisitorEntry, DeliveryEntry, StaffAttendance, WatchlistEntry, PatrolScan, Incident, SosEvent | Entry belongs to Gate and Unit; Pass belongs to Unit and creator | Very high |
| FIN | Account, JournalEntry, Posting, ChargeHead, RateRule, Demand, Invoice, PaymentClaim, Evidence, Verification, Allocation, Receipt, Expense, Vendor, Budget, Fund | Posting belongs to JournalEntry and Account; Allocation links Receipt to Demand | Medium, ledger grows steadily |
| COM | Notice, NoticeDelivery, Acknowledgement, Post, Comment, Event, Poll, PollVote, Listing | Notice has many Deliveries per recipient and channel | High (deliveries) |
| HLP | Ticket, TicketComment, SlaPolicy, WorkOrder, Quote, Asset, MaintenanceSchedule, Complaint, Fine | Ticket may create WorkOrder; WorkOrder links Vendor and Expense | Medium |
| FAC | Amenity, Slot, Booking, Deposit, Membership, Waitlist, Blackout | Booking belongs to Amenity and Unit; fee links to Demand | Medium |
| STF | StaffMember, Agency, AgencyContract, RosterEntry, AttendanceRecord, PayrollRun, Payslip, DomesticHelp, HelpAssignment | DomesticHelp links to many Units; Attendance links to Gate scans | Medium to high |
| GOV | CommitteeTerm, Meeting, Minute, Resolution, Vote, Election, Document, Register, ComplianceItem | Resolution links Meeting and effects in FIN or rules | Low |
| IOT | Device, Adapter, Reading, Alert, AlertRule, MeterAssignment, Tariff | Reading belongs to Device; MeterAssignment links Device and Unit | Very high (readings) |
| MKT | Provider, Listing, MarketBooking, Order, Payout, Commission, Dispute, Placement, Campaign | Order belongs to Provider and Unit; Payout aggregates Orders | Medium |
| ANL | ReportDefinition, ReportRun, MetricSnapshot, Dashboard, BenchmarkCohort | Snapshots derived from other modules | Medium |
| INT | ProviderConfig, ExternalCall, MessageLog, WebhookEndpoint, WebhookDelivery, ApiKey | ExternalCall references the triggering record | Very high |

### 29.3 Cross-module links

| From | To | Link |
| --- | --- | --- |
| HLP WorkOrder | FIN Expense | Work order cost becomes a vendor bill and expense |
| HLP Fine, FAC Booking fee, MKT revenue share | FIN Demand or JournalEntry | Charges post to the unit ledger or other income |
| GATE VisitorEntry | RES Unit, Vehicle | Entry references unit and recognised vehicle |
| STF DomesticHelp | GATE StaffAttendance | Gate scans become attendance records |
| IOT Reading | FIN Demand (utility) | Meter readings feed utility charges |
| IOT Alert | HLP Ticket | Rule can create a ticket from an alert |
| GOV Resolution | FIN RateRule, GOV HouseRule | Approved resolution can change a rate or a rule |
| COM Notice | All modules | Any module can request a notice through the notification service |

### 29.4 Retention and privacy classes

| Class | Examples | Default retention | Notes |
| --- | --- | --- | --- |
| Financial records | Ledger, invoices, receipts, evidence | At least 8 years, per accounting practice, to be confirmed with an accountant | Never erased on request while the legal period runs; minimised afterwards |
| Identity and contact | Names, phones, documents | While a relationship exists, then minimised | Consent and purpose recorded |
| Visitor and vehicle | Visitor name, phone, photo, plate | 90 days default, set by society | Photos deleted first; summary counts kept |
| Staff | Documents, attendance, payroll | Employment plus statutory period | Access limited to manager and committee |
| Operational | Tickets, bookings, notices | 5 years, then archived | Searchable archive |
| Device and telemetry | Readings, alerts | Raw 13 months, aggregates kept | Raw data downsampled |
| Logs | Message logs, audit events, external calls | Audit 8 years, others 13 months | Audit log is append-only |

Retention periods are proposals pending legal advice (section 9.4).

## 30. Non-functional requirements (NFR)

Targets are proposals to be validated in pilot. Gate targets apply from wave 3; other targets apply from wave 1.

| ID | Area | Requirement | Target |
| --- | --- | --- | --- |
| NFR-01 | Availability: core | Billing, payments, tickets, notices | 99.5 percent monthly |
| NFR-02 | Availability: gate | Visitor approval, QR verification, entry log | 99.9 percent monthly, with offline fallback |
| NFR-03 | Latency: interactive | Typical page or API read | 95th percentile under 500 ms; heavy reports under 5 s |
| NFR-04 | Latency: gate approval | Request to resident notification | 95th percentile under 5 s |
| NFR-05 | Latency: gate decision | Resident tap to guard screen | 95th percentile under 2 s |
| NFR-06 | Scale | Per platform design point | 2,000 societies and 400,000 units without re-architecture; 10 times with sharding or read replicas |
| NFR-07 | Concurrency | Billing day and festival peak | 20 times normal write rate for one hour without errors |
| NFR-08 | Durability | Financial and audit data | No loss of acknowledged writes; point-in-time recovery to any second in the last 7 days |
| NFR-09 | Backup and recovery | Full backup daily, restore tested monthly | Recovery point objective 5 minutes, recovery time objective 4 hours for core, 1 hour for gate |
| NFR-10 | Security: access | Authentication and authorisation | Role checks on every request; multi-factor for committee and platform staff |
| NFR-11 | Security: tenancy | Cross-society isolation | Enforced in the database; isolation tests are a release gate |
| NFR-12 | Security: data | Encryption | In transit and at rest; field-level encryption for identity documents; secrets in a vault |
| NFR-13 | Security: assurance | Testing | Dependency scanning on every build; annual external penetration test; threat model per module |
| NFR-14 | Privacy | DPDP alignment | Consent records, purpose limits, access, correction and erasure workflow, breach process, data residency in India |
| NFR-15 | Auditability | Business actions | Complete, tamper-evident audit trail for money, access and configuration |
| NFR-16 | Observability | Logs, metrics, traces | Trace from user report to request, job and message; alerts on error budgets |
| NFR-17 | Usability | Task time | New resident pays first bill within 3 minutes of opening the link; guard logs a walk-in within 20 seconds |
| NFR-18 | Accessibility | Standards | Meets WCAG 2.1 AA for web; large-text and voice support in mobile apps |
| NFR-19 | Device support | Mobile | Android 8 and above on 2 GB devices; iOS two latest major versions; app size under 50 MB |
| NFR-20 | Network resilience | Weak connectivity | Resident app usable on 3G; guard app fully usable offline for core entry flows |
| NFR-21 | Localisation | Languages | Interface in 8 languages by wave 3; right-to-left not required |
| NFR-22 | Maintainability | Code health | Module boundaries enforced by automated checks; migration tests; documented runbooks |
| NFR-23 | Deployability | Release | Automated pipeline, zero-downtime migrations, rollback in under 15 minutes |
| NFR-24 | Cost | Infrastructure per society | Within the unit economics in section 5; monitored monthly |
| NFR-25 | Data portability | Exit | Full export in open formats within 7 days of request |
| NFR-26 | Compliance evidence | Audits | Ability to produce access, change and incident logs for customers on request |
| NFR-27 | Message reliability | Delivery | Each notification attempted at least once, no duplicates on retry, status tracked |
| NFR-28 | Time accuracy | Clocks | Server time synchronised; guard devices warn when device time is wrong |

### 30.1 Gate service continuity

| Failure | Behaviour |
| --- | --- |
| Internet down at the gate | Guard app uses cached residents, passes and rules; entries queue and sync later; the resident is called by phone if telephony works |
| Platform outage | Guards fall back to a printed or exported cached list and a paper register; entries are keyed in after recovery |
| Messaging provider down | Push and phone call replace WhatsApp; failures are shown to the guard |
| Guard device lost | Remote sign-out and wipe of cached data; second device takes over the gate |
| Power cut | Gate tablet and router on a backup supply; the society is told to provide this as a deployment condition |

### 30.2 Capacity planning notes

The 2,000 societies and 400,000 units design point is a planning figure for the first two years, not a forecast. Visitor entries are the largest write source, assumed at 10 to 30 per unit per month until pilots measure it, so entries are partitioned by month from the first gate release.

## 31. Architecture overview, version 2

The first architecture specification (finance-first) remains the baseline: a modular monolith in Python (FastAPI), PostgreSQL 16 with row-level-security multi-tenancy, a Postgres outbox and job queue, a double-entry ledger, a Next.js web client and a WhatsApp provider behind an interface. Covering the full scope changes eleven things. Each change needs an ADR before its wave starts, and the first specification should be revised into a version 2 before wave 3.

### 31.1 Changes from the first specification

| # | Area | First specification | Version 2 | Reason | Needed by |
| --- | --- | --- | --- | --- | --- |
| 1 | Clients | PWA first (ADR 9) | Add React Native apps (Expo) for residents and guards; PWA stays for payment and light use | Gate needs reliable push, background behaviour, camera and offline storage | W2 resident, W3 guard |
| 2 | Real-time | Polling and Postgres notifications | Add Redis for pub/sub, presence and short-lived state; Postgres stays the system of record and the job queue | Visitor approvals and alerts need sub-second fan-out (revises ADR 4) | W2 |
| 3 | Offline | Not required | Offline store and sync protocol for guard and staff apps, with conflict rules and idempotency keys | Gate cannot stop when the internet drops | W3 |
| 4 | Availability | Single region, business hours support | Multi-zone hosting, health checks, on-call rota, status page; separate priority path for gate endpoints | Gate target of 99.9 percent | W3 |
| 5 | Hardware | None | Adapter layer with device simulators; ingestion by MQTT or HTTP; per-device-class interface | Barriers, RFID, ANPR, meters, sensors | W3 |
| 6 | Telephony | None | Provider interface for calls and IVR with fallbacks | Visitor approval when the app is not opened | W3 |
| 7 | Data volume | Moderate | Time partitioning for entries, readings, messages and audit events; retention jobs; downsampling; read replica for reports | Gate and IoT data are one to two orders of magnitude larger | W3 |
| 8 | Privacy | Standard personal data | Enhanced controls for visitor photos, plates and staff identity: field encryption, purpose tags, short retention, access logs, no facial recognition | DPDP exposure and trust | W2 |
| 9 | Media | Document attachments | Image pipeline: resize, strip location data, virus scan, lifecycle rules, object storage with signed URLs | Photos at gate, tickets, listings | W2 |
| 10 | Extensibility | Internal modules only | Public API, webhooks, partner sandbox, integration marketplace, white-label configuration | Ecosystem and enterprise customers | W3 to W4 |
| 11 | Search and analytics | Database queries | Full-text search (PostgreSQL first), materialised summaries, a warehouse only when needed | Global search and portfolio analytics | W2 to W4 |

### 31.2 Principles carried forward

- **Modular monolith first.** Modules have owned tables and public interfaces. Gate and IoT ingestion may be split into separate deployable services once load or reliability needs justify it, without changing module contracts.
- **Ledger discipline.** All money is integer paise in a double-entry ledger. Marketplace and payroll postings use the same ledger.
- **Provider interfaces.** No module calls an external provider directly.
- **Multi-tenancy in the database.** Row-level security remains the defence in depth for tenant isolation.
- **Idempotent, observable jobs.** Every outbound effect is queued, retried safely and traceable.

### 31.3 Logical view

| Layer | Contents |
| --- | --- |
| Clients | Admin web, resident PWA, resident app, guard app, staff view, gate tablet, WhatsApp |
| Edge | CDN, API gateway with rate limits and authentication, WebSocket gateway for real-time |
| Application | Modular monolith with the thirteen modules; shared kernel for tenancy, audit, permissions, notifications |
| Workers | Job runners for notifications, billing runs, imports, reports, retention, device ingestion |
| Data | PostgreSQL primary and replica, Redis, object storage, search index (later) |
| Integrations | Messaging, payments, banking, telephony, hardware adapters, partners |
| Operations | Logging, metrics, tracing, alerting, secrets, deployment pipeline |

### 31.4 Decisions needed (ADR queue)

| ADR | Decision | Before |
| --- | --- | --- |
| 12 | One React Native codebase or separate resident and guard apps | Wave 2 build |
| 13 | Redis introduction and the real-time protocol (WebSocket, push-only or both) | Wave 2 build |
| 14 | Offline sync design for the guard app | Wave 3 build |
| 15 | Partitioning and retention scheme | First gate release |
| 16 | Hardware adapter contract and simulator | Wave 3 build |
| 17 | Hosting and region topology for the gate path | Wave 3 build |
| 18 | Marketplace payments model (split settlement, licensed partner) | Wave 4 build |
| 19 | Public API versioning and webhook signing | Wave 3 build |

The first specification's eleven ADRs keep their numbers; ADR 4 and ADR 9 are marked revised by items 2 and 1 above.

## 32. Delivery plan

The plan follows sequence option C from section 8 (balanced): finance, community and helpdesk first, a lite visitor flow in wave 2, and the full gate in wave 3. The bands are not to scale; wave length depends on team size. Effort figures are the section 8 estimates.

![Delivery roadmap: 4 waves, 4 gates, not to scale](diagrams/delivery-roadmap.svg)

### 32.1 Waves in detail

| Wave | Deliverables | Exit gate | Main risks |
| --- | --- | --- | --- |
| W1 Core | Platform and onboarding (PLT), residents and units (RES), finance (FIN), notices and polls (COM-01 to COM-05, COM-09), helpdesk basics (HLP-01 to HLP-06), role dashboards and report engine (ANL-01 to ANL-03, ANL-12), WhatsApp reminders, resident PWA, admin web | A pilot society runs a full billing cycle with reconciliation and auditor-accepted exports | Ledger correctness (PR5), onboarding time (PR10), treasurer trust (PR13) |
| W2 Operate | Lite visitor flow (GATE-01 to GATE-04 basics), facilities (FAC), governance (GOV core), integration layer v1 (INT-01 to INT-05), accounting-as-a-service pilot, resident native app, imports from competitor formats | 100 societies live and a first builder or FM-company pilot | Support load (PR1), Redis and real-time introduction (section 31) |
| W3 Gate | Full GATE, guard app with offline mode, staff and domestic help (STF), hardware adapters v1 with core IOT device and meter features, telephony and IVR, marketplace service booking pilot (MKT-01 to MKT-04), public API | Gate live at two societies for three months with no severity-one incident | Gate reliability (PR4), hardware partners (PR14), scope growth (PR11) |
| W4 Layers | Remaining IOT, marketplace extensions and sponsored placements (subject to O-3), fintech partner features, white label, benchmarking and predictive insights, integration marketplace | Each item backed by measured demand from the earlier waves | Decision O-3, regulatory fit (PR9) |

### 32.2 Team assumption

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

### 32.3 Cost model

Engineering cost is effort multiplied by the loaded monthly cost of a person. The loaded cost is not known yet, so the plan states the sensitivity instead of a guess: for every Rs 1 lakh of loaded monthly cost per person-month, the 88 to 114 person-months in section 8 cost Rs 88 to Rs 114 lakh. Add infrastructure, messaging, third-party fees, security testing and legal costs, which are tracked as separate lines (open question OQ-3 in section 35 covers validating them against real quotes).

### 32.4 Critical path and dependencies

- Tenancy, permissions and audit (PLT) precede everything.
- The ledger (FIN) precedes billing, expenses, fines, bookings with fees, payroll and marketplace payouts.
- The notification service precedes every module that sends messages.
- Real-time infrastructure and the native resident app precede the full gate.
- Hardware adapters and partner agreements have long lead times and must start before W3.
- Legal advice (section 9.4) and the state-law templates (OQ-12) must be in hand before GOV and payroll ship.

### 32.5 Quality and release strategy

- Each wave ends with a pilot, not a launch: a few real societies, weekly feedback, a go or no-go review against the gate.
- Release trains every two weeks for web and every four weeks for mobile; hotfix path for the gate.
- Test layers: unit tests for rules, ledger invariants as property tests, tenant isolation tests as a release gate, end-to-end journeys from section 26, and a device lab for the guard app.
- Feature flags allow a module to be shipped dark and enabled per society.

### 32.6 What can be cut if time or money runs short

In order of cutting: wave 4 items, predictive and benchmarking features, marketplace beyond service booking, IOT beyond meters, custom report builder, community feed extras, then GATE-21 to GATE-23. The core of wave 1 and the lite visitor flow are not cut.

## 33. Go-to-market and pilot plan

The goal is to win societies on what they feel most (money clarity and collection, then helpdesk, then gate), and to reach large buyers (builders, FM companies) once the product is proven in real societies. Figures here are targets, not forecasts.

### 33.1 Positioning

| Buyer | Message | Proof needed |
| --- | --- | --- |
| Small association (under 100 units) | Simple, affordable, books your auditor accepts, nothing to install for residents | Price page, a 60-minute setup claim, a sample audit pack |
| Mid-size society (100 to 500 units) | One system for money, complaints, notices and visitors, with transparency to every owner | Pilot references, collection-rate improvement, resident adoption |
| Large township or gated community | Control across phases, staff, gate and facilities with enterprise reporting | Gate reliability data, integrations, security review |
| Builder or developer | Branded management platform for handover and years of maintenance | White-label demo, handover pack, portfolio dashboard |
| FM company | One console for all the sites you run, with SLA proof | Portfolio analytics, vendor and staff tools, API |

### 33.2 Sales motions

| Motion | Who | How | Stage |
| --- | --- | --- | --- |
| Founder-led pilot | Societies the founder can reach personally | Weekly visits, white-glove onboarding, price waived or discounted for the pilot | W1 |
| Committee referrals | Treasurers and secretaries of pilot societies | Referral credit; case studies from collection data | W1 to W2 |
| Auditor and accountant channel | Chartered accountants serving societies | Free auditor portal, partner margin on accounting-as-a-service | W2 |
| Inbound content | Committee-focused guides: bye-laws, AGM checklists, sinking fund rules, audit prep | Search and WhatsApp communities | W1 onward |
| Switching campaign | Societies on competitor products or spreadsheets | Import tools, side-by-side transparency report, migration help | W2 |
| Builder and FM sales | Direct enterprise sales | Pilot site, then portfolio contract | W2 to W3 |
| Local partnerships | Security agencies, lift and generator vendors, resident welfare federations | Co-marketing, bundled trials | W3 |
| Pre-possession and new projects (lead Bangalore motion) | Under-construction buyer groups, builders, newly handed-over societies | Construction Tracker, Handover and Defect Shield and Open Books as one bundle; convert to a full society at possession (section 36.6) | W2 |

### 33.3 Pilot design

| Item | Plan |
| --- | --- |
| Count | 3 to 5 pilot societies in wave 1, spread across size (about 60, 200 and 500 units) and legal form |
| Selection | Committee that wants to change, a motivated treasurer, willingness to share data and feedback |
| Duration | At least 3 full billing cycles |
| Support | Weekly review call, a named support contact, onboarding done by the team |
| Commercial | Free or discounted during the pilot, with a clear conversion offer written in advance |
| Measures | Days to first bill, share of dues paid through the platform, time to reconcile, tickets resolved on time, resident login rate, treasurer satisfaction, support hours per week |
| Exit criteria | Treasurer stops the parallel spreadsheet; auditor accepts the exports; pilot society agrees to pay |

### 33.4 Funnel and targets

The funnel stages are lead, demo, trial, first bill, first collection on the platform, paying, renewed. The wave gates in section 32 set the society counts. Conversion and sales cycle targets are set after the first pilot, because assumed rates would be guesses.

### 33.5 Onboarding as a product

- Target days from contract to first bill is a tracked metric (section 34).
- Every manual onboarding step is logged, so the slowest step is the next automation.
- A resident-adoption plan accompanies each society: notice posters, WhatsApp announcement, a drop-in session, and a first-month incentive for on-platform payment where the society agrees.

### 33.6 Pricing approach

Start from the tiers in section 5: Essential, Complete and Enterprise, priced per unit per month with a minimum per society. Pilot pricing is deliberately lower and written down. Payment-linked and add-on revenue is introduced only after trust is built. Price changes are tested with new societies first.

### 33.7 Competitive responses

- **Incumbent price cut:** hold the value story (accounting quality, transparency, service) and offer migration support, not a price war.
- **Incumbent copies a feature:** compete on depth and support where pilots show incumbents are weakest; this is a hypothesis to test, not a finding.
- **Free tools:** keep a free starter tier of limited features if acquisition data justifies it.

## 34. Metrics and analytics plan

Metrics are grouped so that each wave has a few that decide whether to proceed. Targets are set after the first pilot; this section defines what is measured and how.

### 34.1 North-star and business metrics

| Metric | Definition | Why it matters | Source |
| --- | --- | --- | --- |
| Homes under management | Units in active paying societies | Scale and revenue base | PLT |
| Share of dues collected on platform | Value of dues paid through gateway, virtual account or verified claim divided by total dues billed | Shows trust and unlocks payment-linked revenue | FIN |
| Net revenue per home | Total platform revenue divided by homes, per month | Unit economics | PLT, FIN, MKT |
| Gross margin per society | Revenue less messaging, hosting, support and payment costs | Whether small societies pay back | PLT, INT |
| Logo and revenue retention | Societies and revenue renewed after twelve months | Product value | PLT |
| Payback per society | Acquisition and onboarding cost divided by monthly gross margin | Whether growth is affordable | Finance |

### 34.2 Product and engagement metrics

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

### 34.3 Operations and quality metrics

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

### 34.4 Instrumentation plan

- An event taxonomy is defined per module (for example bill\_published, payment\_verified, visitor\_approved) with named properties and no personal data in event payloads.
- Product analytics uses first-party events stored in the platform; a third-party tool may be added later with a data processing agreement.
- Dashboards for the founder: weekly business review, wave gate scorecard, society health list. Dashboards for the team: errors, latency, queue depth, message cost.
- Every wave gate in section 32 maps to metrics here, and the review records the decision with the numbers at the time.

### 34.5 Review cadence

| Cadence | Forum | Content |
| --- | --- | --- |
| Daily | Team stand-up | Errors, incidents, pilot issues |
| Weekly | Product and pilot review | Adoption, collection, support causes, next fixes |
| Monthly | Business review | Unit economics, funnel, costs, risks (section 9) |
| End of wave | Gate review | Scorecard against the gate criteria and decision to proceed, adjust or stop |

## 35. Open questions and decisions needed

Decisions (D) belong to the founder. Open questions (OQ) need research or evidence from pilots or advisers. Each has an owner type and the date by which it blocks work.

### 35.1 Founder decisions

| ID | Decision | Options | Recommendation | Blocks |
| --- | --- | --- | --- | --- |
| D-1 | Wave sequence | A finance-led, B gate-led, C balanced (section 8) | C | W1 planning |
| D-2 | First target segment | Small associations, mid-size societies, large townships, builders and FM companies | Mid-size societies for pilots; small associations through self-serve; enterprise from W2 | Pilot selection |
| D-3 | Team and funding | 4 to 6 engineers over 18 to 24 months, self-funded, partner-funded or external funding | Decide funding runway before the gate-build commitment | W2 hiring |
| D-4 | Own hardware or partners | Partner adapters only, resell partner hardware, own-brand device | Partners only until 20 societies are live on gate | W3 |
| D-5 | Marketplace entry | Services only, add commerce and brand placements, or defer | Services first (MKT-01 to MKT-04) | W3 |
| D-6 | Company structure and brand | Product name, entity, trademark, domain, data protection officer | Settle before the first paid pilot | W1 |
| O-3 | Ad-free versus sponsored | Ad-free promise, opt-in sponsored placements with society control, open advertising | Keep ads as an option for later; decide once the resident base and trust are established | MKT-07, COM policy |
| D-7 | Free tier | None, limited free tier for tiny associations, free trial only | Free trial first; decide a free tier with acquisition data | Pricing page |
| D-8 | Single app or two apps | One React Native app with role switch, or separate resident and guard apps | Separate builds from shared code (ADR 12) | W2 build |

### 35.2 Open questions

| ID | Question | How to resolve | Owner | Needed by |
| --- | --- | --- | --- | --- |
| OQ-1 | Which part of the product do committees pay for first? | Interviews and pilot willingness to pay | Founder | Before W1 pricing |
| OQ-2 | How many small societies will self-serve profitably? | Pilot data on onboarding and support hours | Founder, support lead | End of W1 |
| OQ-3 | Are the cost assumptions (messaging, gateway, hosting, support, hardware partners) realistic? | Quotes from providers, a measured pilot month | Technical lead, finance | Before pricing is published |
| OQ-4 | Which payment partners and bank partners support direct settlement and virtual accounts at acceptable fees and onboarding time? | Partner calls, written terms | Founder, technical lead | Before W1 build of FIN-07 and FIN-10 |
| OQ-5 | What does a WhatsApp business provider cost per message category at expected volumes, and how are templates approved? | Provider quotes, sample templates | Technical lead | Before W1 reminders |
| OQ-6 | Which hardware vendors have usable APIs for barriers, RFID, ANPR and meters? | Vendor review and a test rig | Technical lead | Before W3 |
| OQ-7 | What privacy position is acceptable for visitor photos and plates? | Lawyer review, resident survey in pilots | Founder, counsel | Before W2 gate lite |
| OQ-8 | Do auditors accept the platform's exports and drill-down? | Review with two or three chartered accountants | Treasurer of a pilot society | Before W1 exit |
| OQ-9 | What are the retention periods we must apply to financial, visitor and staff data? | Counsel and accountant advice | Counsel | Before W1 launch |
| OQ-10 | Is the gate a deciding feature for mid-size societies, or a hygiene feature? | Pilot interviews, demo reactions | Founder | Before committing to W3 date |
| OQ-11 | How strong is lock-in to incumbents (data, habits, resident installs) and what migration help is enough? | Switching pilot, interviews | Founder | W2 |
| OQ-12 | How do cooperative, apartment owners and society laws differ by target state, and which templates are needed? | Legal memo for the first two or three states | Counsel | Before GOV build |
| OQ-13 | Which tax and statutory features are required for societies of different forms (GST registration, TDS)? | Chartered accountant memo | Accountant | Before FIN-24 |
| OQ-14 | What verification do domestic help and tenants need in each target state? | Police and legal guidance | Counsel | Before STF-11, RES-04 |
| OQ-15 | Which cities first, and how many languages at launch? | Pilot pipeline and founder network | Founder | W1 |
| OQ-16 | Do construction-tracking or buyer-community tools already serve Indian under-construction projects, and will builders or buyer groups pay for the Construction Tracker? | Market scan of construction and snag-list apps; interviews with two builders and three to five buyer groups | Founder | Before W2 build of USP-06 |
| OQ-17 | Has the Karnataka Apartment (Ownership and Management) Bill 2026 received assent and been notified, and in what final form? | Check the Gazette and get a legal memo | Counsel | Before USP-04 and USP-21 |

### 35.3 Founder actions that cost little and settle a lot

- Sit in on a billing cycle and an annual general meeting at two societies.
- Watch demos of the main competitors and note where the committee workflow breaks.
- Interview six to ten treasurers and secretaries on collection, reconciliation and audit pain.
- Ask two chartered accountants to review the sample audit pack.
- Get written quotes from one WhatsApp provider, one gateway and one banking partner.

## 36. Differentiators and USPs

This section records what CommunityOS will do that the incumbents do not. It is based on a competitor review in November 2026 of NoBrokerHood, MyGate, ADDA and ApnaComplex, plus smaller players (SocietyRun, SocietyBee, MySocietyClub, EstateDeck, Azore, Nemmadi). Every competitor capability is as advertised on vendor pages, help centres and app stores; none was tested hands-on. "Open" below means no evidence was found, not proof of absence. Validate the top three USPs with 10 to 15 Bangalore committees before building (section 36.9).

### 36.1 What is already table stakes

The incumbents already advertise all of the following, so CommunityOS builds them (sections 12 to 25) but does not headline them:

- Visitor and gate management, guard app in several languages, offline mode, parking, amenity booking.
- Billing formulas, double-entry accounting, virtual account per flat, automatic bank reconciliation, Tally export, GST and TDS support.
- Sinking and corpus fund segregation, budget caps, maker-checker vendor payments, auditor read-only access.
- Assets, AMC and preventive maintenance, inventory, prepaid meters, CCTV and barrier integrations.
- An AI assistant over the society's own documents (MyGate Ask Society, in beta), voice complaints (ADDA), free tiers.

Copying a NoBrokerHood-style list of solution pages would buy nothing. The open ground is elsewhere.

### 36.2 Strategic position

**Incumbents compete on daily convenience. CommunityOS competes on protecting the owners' money and their property value.**

Three facts from 2026 make this position timely:

1. **Incumbents are focused on engagement and new revenue lines.** MyGate announced a merger with the out-of-home advertising network AdOnMo on 21 October 2026, described by the parties as extending "beyond in-app ads to advertising in housing societies". NoBrokerHood shows "Advertise with Us" in its main navigation. MyGate's FAQ states that the resident pays the gateway convenience fee.
2. **Karnataka is regulating apartments.** The Karnataka Apartment (Ownership and Management) Bill 2026 passed both houses in August 2026 and, as of late August, awaited assent and notification. It sets builder handover duties within 60 days of the occupancy certificate (15 categories of records, deposits with interest, audited statement), fines for promoters, one association per project, maintenance by super built-up area, and structural audits after 30 years with re-certification every 5 years.
3. **Data protection obligations are arriving.** The DPDP Rules were notified on 14 November 2025 with an 18-month phase-in, so full compliance falls around May 2027. The association is the data fiduciary; app vendors are processors.

Sales message: do not attack features. Frame CommunityOS as **"the system that protects your owners' money and property value"**.

### 36.3 USP portfolio

Status is against Indian incumbents: **Open** means no evidence found anywhere; **Partial** means pieces exist; **New** means an idea from the founder not covered by the competitor review.

| Rank | USP and solution page | Promise | Status | Main segment | Wave |
| --- | --- | --- | --- | --- | --- |
| 1 | **Society Open Books** and **Fraud Shield** | Every rupee, bill and approver visible to every owner, with automatic red flags for duplicate bills, split purchases and related-party vendors | Partial (open books) and Open (fraud flags) | All, mid-size first | W1 and W2 |
| 2 | **Builder Handover and Defect Shield** | Track every document, deposit, deadline and defect the builder owes, and generate the claim pack | Open | New projects, builders | W2 |
| 3 | **Construction Tracker** (pre-possession) | Buyers see real construction progress, evidence and dates before they get the keys | New (not checked against competitors) | Under-construction projects, builders, buyer groups | W2 |
| 4 | **Society Reserve Fund Planner** and **Structural Audit Scheduler** | Know what lifts, paint, waterproofing and pumps will cost over 30 years, and set the sinking fund that avoids surprise levies | Open | Mid-size, large, ageing buildings | W2 to W3 |
| 5 | **Society Report Card** | A verified health score the society can choose to share with buyers, tenants and banks | Open | All, builders, portals | W3 |
| 6 | **Society Spend Benchmark**, **Society Buying Club**, **Vendor Trust Score** | See what similar societies pay, buy together at their price, and avoid vendors with poor records elsewhere | Open (benchmark, buying club), Partial (vendor score) | All | W3 to W4 |
| 7 | **Zero-Fee Payments and DPDP-Native Privacy** | No convenience fee on dues, money settled straight to the association's bank, and privacy built for the DPDP Act from day one | Partial (zero-fee routing and DPDP claims exist at NoBrokerHood, ApnaComplex and ADDA) | All | W1 |
| 8 | **Society Audit in a Box** (Karnataka first) | Certified monthly close and audit-ready year end by a vetted chartered accountant network, for a fixed fee | Partial (ADDA network, Maharashtra) | Small, mid-size | W2 |
| 9 | **Apartment Law Copilot** and **Dispute Resolution** | Answers on Karnataka apartment law and the society's bye-laws, super built-up area billing simulation, quorum-valid meetings, mediation when talks fail | Partial (document-only AI exists) | All, Bangalore first | W3 |
| 10 | **Senior Safe Circle** | Daily one-tap or voice-call check-in for elderly residents, with alerts to family and guards when missed | Open | Mid-size, large | W3 |
| 11 | **Absentee Owner Desk** | For NRI and out-of-town owners: dues, tenant verification, rent and photo inspections inside the society's own system | Partial (sold separately by NoBroker, not linked to society records) | Owners, NRIs | W4 |

Not used as headlines: voice and regional language, maker-checker, free tier. They are built as standard. Pay-for-results is a sales offer for large townships (a share of verified savings), not a brand USP.

### 36.4 Requirements

Each requirement has an owning module so that it is built inside that module's code and data. Effort is in person-months and is an assumption, on top of the section 8 totals.

| ID | Feature | Description | Owner | Pri | Wave | Effort |
| --- | --- | --- | --- | --- | --- | --- |
| USP-01 | Open Books view | Every owner sees every posted expense, receipt and journal with the bill image, approver and vendor; society chooses detail level by general body resolution | FIN | P0 | W1 | 1 to 2 |
| USP-02 | Fraud Shield rules | Flags duplicate or near-duplicate bills, purchases split to stay under approval limits, round-figure cash payments, vendor bank account or phone matching a committee member or resident, unusual vendor concentration | FIN, ANL | P1 | W2 | 2 to 3 |
| USP-03 | Flag review workflow | Flags go to a named reviewer (auditor or a non-signing committee member), with outcome recorded; wording is "needs review", never "fraud" | FIN | P1 | W2 | included |
| USP-04 | Handover vault | Checklist of the 15 record categories, deposits and interest reconciliation, audited statement check, 60-day clock from the occupancy certificate, reminders and escalation letters | GOV | P0 | W2 | 1 to 2 |
| USP-05 | Defect Shield | Owners and the association log defects with photos and location; tracks the RERA 5-year defect liability period per item, builder response times, and generates a claim pack (timeline, evidence, letters) | HLP | P0 | W2 | 1 to 2 |
| USP-06 | Construction Tracker | Project timeline by tower and milestone, dated photos and videos, architect or engineer stage certificates, planned versus actual dates, delay alerts | New BLD area in builder console (PLT-11) | P1 | W2 | 3 to 4 |
| USP-07 | Payment-milestone link | Construction-linked demand letters shown beside the stage evidence that triggered them, so buyers see proof before paying; integrates with the builder's own billing | BLD | P2 | W3 | 1 |
| USP-08 | RERA progress mirror | Shows the project's registration details and quarterly progress filings from the state RERA portal next to the builder's own updates | BLD, INT | P2 | W3 | 1 |
| USP-09 | Pre-possession buyer community | Buyer directory, notices, polls, questions to the builder with tracked answers, site-visit booking | BLD, COM | P1 | W2 | 1 |
| USP-10 | Snag list and possession scheduler | Unit inspection checklists, snag tickets to the builder, possession slot booking, key handover record | BLD, HLP | P1 | W2 | 1 to 2 |
| USP-11 | Convert to society | At handover the project becomes a society in CommunityOS with units, owners, documents and open defects carried over | PLT, BLD | P0 | W2 | 1 |
| USP-12 | Reserve Fund Planner | Component inventory (lifts, pumps, DG, paint, waterproofing, roads, transformers), life and cost library, 30-year funding projection, recommended sinking fund rate, special-levy warnings | FIN, HLP | P1 | W2 to W3 | 2 to 3 |
| USP-13 | Structural Audit Scheduler | 30-year and 5-yearly structural audits, fire and lift certifications, engineer directory, reports stored in GOV | GOV | P1 | W2 | 0.5 |
| USP-14 | Society Report Card | Score from collection rate, reserves against plan, audit status, ticket resolution, compliance, disputes; published only with society consent and controls on what is shown | ANL | P1 | W3 | 2 to 3 |
| USP-15 | Spend Benchmark | Cost per unit for AMC, security, housekeeping, diesel, electricity against anonymised similar societies; minimum cohort size | ANL | P1 | W3 | 2 |
| USP-16 | Buying Club | Pooled tenders for insurance, diesel, AMCs, supplies and security; transparent margin shown to the society | MKT | P2 | W4 | 3 to 4 |
| USP-17 | Vendor Trust Score | Vendor performance across consenting societies: completion time, repeat issues, ratings, disputes | HLP, MKT | P2 | W3 | 1 to 2 |
| USP-18 | Zero-fee payments and privacy | Zero-fee UPI collection to the association account, no resale of resident data, consent ledger, auto-deletion of former residents' data, DPDP report for the committee | PLT, FIN, INT | P0 | W1 | 1 to 2 |
| USP-19 | Audit in a Box | Fixed-fee monthly close and year-end pack through vetted chartered accountants, quality reviews, service levels | FIN, PLT | P1 | W2 | 1 (mostly operations) |
| USP-20 | Apartment Law Copilot | Answers grounded in the Karnataka Act, the society's bye-laws and resolutions, always citing the source and labelled "not legal advice" | GOV, ANL | P2 | W3 | 2 to 3 |
| USP-21 | Super built-up area billing simulator | Shows each unit's change if maintenance moves to super built-up area, for the general body to decide | FIN | P1 | W2 | 0.5 |
| USP-22 | Mediation desk | Structured complaint, response, mediator assignment from a panel, agreed outcome recorded | GOV | P2 | W4 | 1 |
| USP-23 | Senior Safe Circle | Daily check-in by tap or automated call, missed check-in alerts to family then guard, opt-in only | GATE, COM | P1 | W3 | 1 |
| USP-24 | Absentee Owner Desk | Owner portal with dues, tenant status, gate history for the unit, requested photo inspections through partners, rent collection through a licensed partner | RES, MKT | P2 | W4 | 3 to 4 |

Total additional effort: about **27 to 39 person-months**, partly overlapping existing items (FIN-23, HLP-21, GOV-17, ANL-08, MKT-12). Treat it as an assumption until the team has measured its velocity in wave 1.

### 36.5 Construction Tracker: reaching projects before possession

**Idea (founder).** Reach communities before they exist as societies: give buyers in under-construction projects a place to see real progress, and turn that project into a CommunityOS society at handover. Every incumbent starts after possession; this starts before it.

**Two operating modes.**

| Mode | Who runs it | Who pays | Value |
| --- | --- | --- | --- |
| Builder mode | Builder posts milestones, photos, stage certificates and demand letters | Builder (per project per month) | Fewer buyer calls and site visits, trust, smoother handover, a branded experience |
| Buyer group mode | Buyers' association runs it independently, posting site photos, tracking RERA filings and delays | Buyers (small fee per unit) or free, converting at handover | Collective voice, evidence for delay claims, ready-made association at possession |

The product must make clear which mode a project is in. In buyer group mode, builder posts are labelled as the builder's claims.

**Lifecycle.**

| Stage | What happens in CommunityOS | Modules |
| --- | --- | --- |
| Booking to construction | Buyer community, construction timeline, photos, stage evidence, demand letters beside evidence, RERA mirror | BLD, COM |
| Pre-possession | Snag inspections, possession slots, defect tickets, document checklist | BLD, HLP |
| Possession and handover | Convert to society, handover vault, 60-day clock, defect liability timer starts | PLT, GOV, HLP |
| Living | Full society platform; Defect Shield runs for 5 years | All |

**Business rules.**

- Every progress update carries a date, an author and, for photos, capture time. Edited updates keep their history.
- Stage certificates are shown as uploaded documents; CommunityOS does not certify construction progress itself.
- Delay calculations show planned versus actual dates only. Any compensation question is pointed to the buyer's own legal advice and RERA.
- Buyer data stays with the buyers' community; a builder sees only what buyers share in builder mode.

**Why it wins.** It acquires a society at the cheapest moment, before an incumbent arrives; it creates years of history (defects, documents) that make switching later unattractive; and it opens a builder revenue line. It has not been checked against construction-tracking tools in the market, so verify before claiming it as unique (open question OQ-16).

### 36.6 Wedge and moat sequence

1. **Wedge:** new and recently handed-over Bangalore projects. Offer the Construction Tracker, Handover and Defect Shield and Open Books as one bundle. Owner anxiety is highest and switching cost is lowest at this moment.
2. **Clean data:** Open Books and the Reserve Planner produce structured, trusted financial and asset data.
3. **Network data:** that data feeds the Spend Benchmark and the Report Card, which improve with every society added.
4. **Revenue:** benchmarks lead to the Buying Club and Audit in a Box, which fund a free tier for small associations.
5. **Lock-in through value:** years of defect history, reserve plans and report-card history are hard to recreate elsewhere, while data export (GEN-20) stays open.

### 36.7 Effect on the rest of this document

| Item | Change |
| --- | --- |
| Decision O-3 (section 35) | Unchanged: advertising (R9, MKT-07) stays an option for later; nothing in this section depends on it |
| Revenue model (section 5) | New lines: builder subscriptions (Construction Tracker), buyer group fees, reserve plan reports, benchmark reports, Buying Club margin, Audit in a Box fees, family add-on (Senior Safe Circle) |
| Prioritisation (section 8) | Wave 1 gains USP-01 and USP-18; wave 2 gains the handover, defect and construction bundle. Effort rises by the section 36.4 total |
| Compliance (section 9.4) | Add the Karnataka Apartment Bill 2026 and RERA defect liability; legal review before USP-04, USP-05, USP-20 and USP-21 |
| Go-to-market (section 33) | Add the pre-possession and new-project motion as the lead Bangalore channel |
| Product map (section 7) | Builder and pre-possession (BLD) is a new area under the builder console; promote it to a full module if builders adopt it |

### 36.8 Risks specific to these USPs

| Risk | Mitigation |
| --- | --- |
| Committees resist open books or a public score | General body resolution to enable; detail levels; report card is opt-in and private by default |
| Fraud flags cause accusations or defamation claims | Neutral wording, private review first, documented rules, no public display of flags |
| Builders resist the Defect Shield and buyer group mode | Offer builder mode with real benefits; buyer mode does not depend on builder consent |
| Reserve planner or law copilot seen as professional advice | Clear labels, citations, referral to registered engineers and lawyers |
| Benchmarks start empty | Launch in Bangalore only; publish once a cohort is large enough; seed with pilot data under consent |
| Buying Club creates conflicts of interest | Margin shown on every quote; society chooses the vendor |
| Incumbents copy the cheaper USPs | Speed in Bangalore and data network effects that grow with every society added |
| Karnataka Bill delayed or changed | Build features as configurable rules; the value holds under RERA alone |

### 36.9 Validation plan

- Show the three lead USPs (Open Books, Handover and Defect Shield, Construction Tracker) as clickable mock-ups to 10 to 15 Bangalore committees and 3 to 5 under-construction buyer groups.
- Ask two builders whether they would pay for builder mode, and at what price.
- Book demos of MyGate, NoBrokerHood and ADDA to confirm the "Open" status of each USP before marketing claims are made.
- Get a legal view on the Karnataka Bill status, RERA claim packs and the law copilot boundary.

**Sources for this section:** the competitor solution pages and reports listed in section 48.2, under "Differentiator research".

## 37. Engineering blueprint (Part B): read this first

Sections 1 to 36 say **what** to build. Sections 37 to 47 say **how** to build it: the stack, the code layout, the rules every piece of code follows, the database, the apps, the hosting, security, testing, operations, how to work with AI coding assistants, and a sprint-by-sprint plan for wave 1. They are written so that a developer, or an AI assistant given a section and a requirement ID, can produce consistent code without guessing.

### 37.1 How to use Part B

1. Pick a requirement ID from sections 11 to 25 or 36 (for example FIN-04).
2. Read its module section for the business rules and acceptance criteria.
3. Read sections 38 to 40 for where the code goes and how it must be written.
4. Give the AI assistant the template in section 46 with those three pieces.
5. Review the output with the checklist in section 46.4, then run the tests (section 44).

### 37.2 Design goals

| Goal | What it means in practice |
| --- | --- |
| Correct money | Double-entry ledger, integer paise, no balance ever edited directly, every change audited |
| Isolation | One society can never see another's data, enforced in the database as well as the code |
| Scale | Start small and cheap, grow to hundreds of thousands of homes by adding machines, not rewriting code |
| Simplicity | One backend codebase (modular monolith), one database engine, few moving parts until load requires more |
| AI-friendly | Strict, repeated patterns, typed everything, generated API clients, tests beside code, so AI output can be checked mechanically |
| Replaceable vendors | Every outside service behind an interface (section 24) |

### 37.3 Technology stack

Use the latest stable release of each item at project start and pin exact versions in lock files. Upgrade deliberately, one item at a time, with tests passing.

| Layer | Choice | Why | Alternatives rejected |
| --- | --- | --- | --- |
| Backend language | Python 3.12 or later | Readable, strong typing with type hints, large talent pool, good AI support | Node.js (decided earlier in favour of Python) |
| Web framework | FastAPI | Async, automatic OpenAPI documentation, Pydantic validation | Django (heavier, less natural for API-first) |
| Validation and settings | Pydantic v2, pydantic-settings | One way to define request, response and config shapes | Marshmallow |
| ORM and migrations | SQLAlchemy 2 (async, with asyncpg) and Alembic | Mature, explicit SQL control, versioned migrations | Raw SQL only (slower to build safely) |
| Database | PostgreSQL 16 or later | Transactions for money, row-level security, JSON, full-text search, partitioning | MySQL (weaker RLS), MongoDB (no multi-row transactions fit for ledgers at this simplicity) |
| Job queue | Postgres-backed queue (Procrastinate library, or the in-house SKIP LOCKED design in the architecture specification) | No extra infrastructure in wave 1; jobs commit atomically with data (outbox) | Celery with RabbitMQ (more to run) |
| Cache and real-time | Redis 7 (from wave 2) | Pub/sub for gate approvals, rate limits, short-lived codes | Kafka (overkill) |
| Package and tooling | uv (packages), Ruff (lint and format), mypy or Pyright (types), pytest, Hypothesis (property tests) | Fast, consistent, enforced in CI | pip and Poetry |
| Web frontend | Next.js (App Router) with React and TypeScript | Server rendering for fast first load on low-end phones, one framework for admin and resident web | Plain React SPA |
| Web UI kit | Tailwind CSS and shadcn/ui components | Copy-in components you own; no lock-in | Material UI |
| Forms and data | React Hook Form with Zod; TanStack Query | Typed forms, server-state caching and retries | Redux for server data |
| API client | Generated from the backend OpenAPI file (openapi-typescript with openapi-fetch, or Orval) | Frontend types always match backend; AI cannot invent fields | Hand-written fetch calls |
| Mobile | React Native with Expo (Expo Router, EAS Build and Updates) | One TypeScript codebase for Android and iOS, shares types and logic with web | Flutter (second language), native Kotlin and Swift (two teams) |
| Mobile offline store | expo-sqlite with a small sync layer (guard app) | Reliable local queue for gate entries | Realm |
| Push | Firebase Cloud Messaging and Apple Push, through Expo Notifications | Standard, free at this scale | Third-party push vendors |
| Hosting | AWS Mumbai region (ap-south-1) | Data stays in India, managed Postgres and Redis, mature | Single VPS (no failover) |
| Infrastructure as code | Terraform | Repeatable environments, reviewable changes | Manual console setup |
| CI/CD | GitHub Actions | Close to the code, cheap | Jenkins |
| Errors and monitoring | Sentry (errors), OpenTelemetry with Grafana or CloudWatch (metrics, logs, traces) | Trace a user complaint to the failing line | Logs only |

### 37.4 Honest note on skills and risk

The founder is a frontend developer and plans to use AI assistants for backend, database, mobile and infrastructure work. This is workable for most of the product because Part B fixes the patterns. Three areas carry risks that AI output can hide and a non-specialist will not see in review:

1. **The ledger and payment flows (FIN).** A subtle bug loses or misstates money.
2. **Tenant isolation and authentication.** A gap leaks one society's data to another.
3. **Infrastructure and security settings.** One wrong setting exposes the database or files.

Recommendation: engage an experienced backend engineer, at least part-time or as a paid reviewer, to review every change in these three areas before release, and commission an external security test before the first paying society. Budget for this from wave 1. Everything else can be built with AI assistance under the rules in section 46.

## 38. Repository and code structure

One repository (a monorepo) holds the backend, web app, mobile apps, shared packages and infrastructure. One repository means one pull request can change an API and its clients together, and AI assistants can see everything they need.

### 38.1 Top-level layout

```text
communityos/
  CLAUDE.md                 rules for AI assistants (section 46.1)
  README.md                 how to run everything locally
  docs/
    adr/                    architecture decision records, one file each
    runbooks/               operational how-tos (section 45)
  backend/                  Python FastAPI modular monolith
  web/                      Next.js app: admin web and resident web
  mobile/
    resident/               Expo app for residents
    guard/                  Expo app for guards (offline-first)
  packages/
    api-client/             TypeScript client generated from backend OpenAPI
    ui/                     shared design tokens and components
    i18n/                   translation catalogues (en, kn, hi, ta, te, ml, mr, bn)
  infra/
    terraform/              AWS infrastructure per environment
    docker/                 Dockerfiles and local docker-compose
  .github/workflows/        CI and deployment pipelines
```

JavaScript workspaces are managed with pnpm; the backend uses uv. A single `make` (or `just`) file at the root offers the common commands: `setup`, `dev`, `test`, `lint`, `migrate`, `gen-client`.

### 38.2 Backend layout

The backend is one deployable application split into modules matching sections 12 to 24. Each module has the same internal layers. A module may call another module only through that module's `service.py` public functions or by reacting to its events, never by importing its models or touching its tables.

```text
backend/
  pyproject.toml
  alembic/                  migrations (one folder, numbered revisions)
  app/
    main.py                 creates the FastAPI app, mounts module routers
    core/                   shared kernel
      config.py             settings from environment variables
      db.py                 engine, session, tenant context (SET LOCAL)
      auth.py               token checks, current user
      permissions.py        role and capability checks
      tenancy.py            society context resolution
      audit.py              audit event writer
      errors.py             error types and handlers
      idempotency.py        idempotency key handling
      outbox.py             event outbox and publisher
      jobs.py               job queue registration
      money.py              Paise type and helpers
      pagination.py         cursor pagination helpers
      notify.py             notification service interface
    integrations/           provider interfaces and adapters (section 24)
      messaging/  payments/  banking/  storage/  telephony/
    modules/
      plt/  res/  gate/  fin/  com/  hlp/  fac/  stf/  gov/  iot/  mkt/  anl/  bld/
  tests/
    conftest.py             test database, factories, tenant fixtures
    isolation/              cross-society isolation tests (release gate)
```

Every module folder looks like this:

```text
modules/fin/
  __init__.py
  router.py        HTTP endpoints only: parse input, call service, return schema
  schemas.py       Pydantic request and response models
  service.py       business rules and transactions; the module's public API
  repository.py    database queries for this module's tables only
  models.py        SQLAlchemy table models
  events.py        events this module publishes and handlers it subscribes to
  jobs.py          background jobs (billing run, reminders)
  permissions.py   capabilities this module defines (for example fin.demand.approve)
  tests/
    test_service.py   rules and acceptance criteria
    test_api.py       endpoint behaviour
    test_invariants.py property tests (ledger only)
```

**Layer rules.**

| Layer | May do | Must not do |
| --- | --- | --- |
| router | Validate input with schemas, check permission, call one service function, map result to response | Contain business rules, run SQL, call other modules |
| service | Apply business rules, open a transaction, call own repository, call other modules' services, publish events | Know about HTTP, return database models to routers |
| repository | Read and write this module's tables | Commit transactions, apply business rules |
| models | Define tables, columns, constraints | Contain logic |
| jobs and events | Call own service functions | Bypass service rules |

An automated import check (import-linter) enforces these boundaries in CI, so a shortcut written by an AI assistant fails the build instead of slipping in.

### 38.3 Web app layout

```text
web/
  app/
    (auth)/login/            sign-in and join
    (admin)/[societyId]/     committee and manager screens, one folder per module
      fin/billing/  fin/collections/  fin/reports/  hlp/tickets/  com/notices/ ...
    (resident)/[societyId]/  resident screens: dues, pay, tickets, notices, visitors
    api/                     only for web-specific needs (for example auth cookies)
  components/                shared components built on packages/ui
  features/                  feature folders mirroring backend modules (hooks, forms, tables)
  lib/                       api client setup, auth helpers, formatting (rupees, dates)
  messages/                  links to packages/i18n
  tests/                     Playwright end-to-end tests for the journeys in section 26
```

### 38.4 Mobile layout

```text
mobile/resident/
  app/                       Expo Router screens (tabs: Home, Pay, Visitors, Helpdesk, More)
  features/                  same feature folders as web where logic is shared
  lib/                       api client, secure storage, push registration, deep links
mobile/guard/
  app/                       screens: Scan, Walk-in, Pending, Deliveries, Patrol, Handover
  offline/                   local database schema, sync queue, conflict rules
  lib/                       device registration, camera, printer and hardware bridges
```

### 38.5 Naming conventions

| Item | Convention | Example |
| --- | --- | --- |
| Python files and functions | snake\_case | `create_demand_run` |
| Python classes | PascalCase | `DemandRun` |
| Database tables | snake\_case, singular, module prefix | `fin_demand`, `res_unit` |
| API paths | plural nouns, kebab-case | `/v1/societies/{society_id}/demand-runs` |
| Permissions | module.object.action | `fin.demand.approve` |
| Events | module.object.past\_tense | `fin.payment.verified` |
| TypeScript components | PascalCase files | `DemandPreviewTable.tsx` |
| Translation keys | module.screen.label | `fin.billing.publishButton` |
| Requirement references | in commit messages and test names | `test_fin_04_preview_matches_published_total` |

## 39. Backend conventions

Every endpoint, service and job follows these rules. When an AI assistant writes backend code, give it this section.

### 39.1 API design

| Rule | Detail |
| --- | --- |
| Base path | `/v1/...`; society data always under `/v1/societies/{society_id}/...` |
| Format | JSON, field names in snake\_case |
| Money | Integer paise in fields ending `_paise` (for example `amount_paise: 150000` is Rs 1,500). Never floats. Clients format for display |
| Time | ISO 8601 in UTC (`2026-11-12T04:30:00Z`); dates without time as `YYYY-MM-DD` |
| IDs | UUID version 7 (time-ordered) as strings |
| Lists | Cursor pagination: `?limit=50&cursor=<opaque>`; response has `items` and `next_cursor`. Default 50, maximum 200 |
| Filters and sort | Explicit query parameters (`status=open&sort=-created_at`); no free-form query language |
| Create and act | `POST` for create and for actions with a verb path (`POST .../demand-runs/{id}/approve`) |
| Update | `PATCH` with only changed fields; include `version` for optimistic locking on editable records |
| Delete | Archive, not delete (`POST .../archive`), unless the privacy workflow requires erasure |
| Versioning | Inside v1, changes are additive only (new optional fields, new endpoints). Removing or renaming a field requires v2 and a deprecation period |
| Documentation | FastAPI generates OpenAPI; every endpoint has a summary, description, examples and the requirement IDs it serves |

**Error format.** Every error, from any module, has this shape:

```json
{
  "error": {
    "code": "fin.demand_run.already_published",
    "message": "This billing run is already published.",
    "details": {"demand_run_id": "0193..."},
    "request_id": "req_7f3a..."
  }
}
```

| HTTP status | Use for |
| --- | --- |
| 200 / 201 | Success (201 when something was created) |
| 400 | Malformed input the schema could not catch |
| 401 | Not signed in or token expired |
| 403 | Signed in but lacks the capability or the record belongs to someone else |
| 404 | Not found, including records in another society (never reveal that they exist) |
| 409 | Conflict: version mismatch, duplicate, wrong state (for example approving a run twice) |
| 422 | Validation failure, with field-level details |
| 429 | Rate limited |
| 500 | Unexpected error; logged with the request id; never shows internals |

### 39.2 Authentication

- **Sign-in:** phone number and one-time code by SMS or WhatsApp; email and password optional for committee and auditors. Codes are 6 digits, valid 5 minutes, 5 attempts, rate-limited per number and per IP.
- **Tokens:** a short-lived access token (JWT, 15 minutes) and a long-lived refresh token (random, stored hashed, 30 days, rotated on every use, revoked on reuse).
- **Web:** tokens in secure, httpOnly, SameSite cookies; CSRF protection on state-changing requests.
- **Mobile:** tokens in the device's secure storage (Keychain or Keystore), with an optional biometric unlock.
- **Step-up for money:** approving payments, demands, adjustments and payouts asks for a fresh one-time code if the last one was more than 15 minutes ago.
- **Devices:** each session records device and last use; users and admins can sign out any device. Guard devices are registered to a gate and can be wiped remotely.

### 39.3 Authorisation

- Permissions are **capabilities** named `module.object.action` (section 38.5). Roles (section 10) are bundles of capabilities, stored as data so societies can customise them.
- Every endpoint declares its capability with a dependency: `Depends(require('fin.demand_run.approve'))`.
- Record-level rules sit in the service: a resident may read only their own unit's demands; maker-checker means the approver cannot be the creator.
- Permission checks happen on the server only. The frontend hides buttons for convenience, never for security.

### 39.4 Tenancy (society isolation)

1. A request to `/v1/societies/{society_id}/...` passes through a dependency that confirms the user holds a role in that society.
2. The same dependency opens the database transaction and runs `SET LOCAL app.society_id = '<id>'` and `SET LOCAL app.user_id = '<id>'`.
3. Every society-owned table has a row-level security policy keyed on `app.society_id` (section 40.3). The application connects with a database role that **cannot bypass** row-level security.
4. Platform tables (plans, providers) live in a separate schema the application role can read but societies cannot query through society endpoints.
5. Cross-society views (FM company and builder consoles) call a separate service that loops over the societies the user is granted, setting the context for each, rather than switching security off.
6. Background jobs carry `society_id` in their payload and set the same context before touching data.

### 39.5 Transactions and idempotency

- One service call equals one database transaction. Routers never commit.
- Anything that moves money or sends messages accepts an `Idempotency-Key` header (a UUID from the client). The first result is stored for 24 hours; a repeat with the same key returns the same result without doing the work again.
- Editable records carry a `version` integer. An update with an old version gets 409, so two committee members cannot overwrite each other.
- Long work (billing 2,000 units, imports, reports) runs as a job: the endpoint creates the job and returns `202 Accepted` with a job id the client polls or subscribes to.

### 39.6 Events, outbox and jobs

- When a service changes state that other modules care about, it writes an event row to the `outbox` table **in the same transaction** (for example `fin.payment.verified`).
- A dispatcher reads the outbox and runs the subscribed handlers as jobs. Handlers must be idempotent, because a job can run more than once.
- Jobs retry with exponential back-off (for example 30 seconds, 2, 10, 30 minutes, then hourly up to 24 hours) and then move to a dead-letter list shown in the support console.
- External calls (messages, gateway, bank) are always made from jobs, never inside a web request's transaction.

### 39.7 Worked example: approve a billing run (FIN-04)

**Schema** (`modules/fin/schemas.py`):

```python
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class DemandRunApproveIn(BaseModel):
    version: int                      # optimistic lock

class DemandRunOut(BaseModel):
    id: UUID
    status: str                       # draft | pending_approval | approved | published
    unit_count: int
    total_paise: int
    approved_by: UUID | None
    approved_at: datetime | None
    version: int
```

**Router** (`modules/fin/router.py`): thin, no rules.

```python
from uuid import UUID
from fastapi import APIRouter, Depends, Header
from app.core.permissions import require
from app.core.tenancy import SocietyContext, society_context
from . import service
from .schemas import DemandRunApproveIn, DemandRunOut

router = APIRouter(prefix='/v1/societies/{society_id}/demand-runs', tags=['fin'])

@router.post('/{run_id}/approve', response_model=DemandRunOut,
             summary='Approve a billing run (FIN-04)')
async def approve_run(
    run_id: UUID,
    body: DemandRunApproveIn,
    ctx: SocietyContext = Depends(society_context),
    _=Depends(require('fin.demand_run.approve')),
    idempotency_key: str = Header(alias='Idempotency-Key'),
):
    return await service.approve_run(ctx, run_id, body.version, idempotency_key)
```

**Service** (`modules/fin/service.py`): rules, transaction, audit, event.

```python
from app.core.errors import Conflict, Forbidden, NotFound
from app.core.audit import audit
from app.core.outbox import publish
from app.core.idempotency import once
from . import repository as repo

async def approve_run(ctx, run_id, version, idempotency_key):
    async with ctx.transaction() as tx:              # sets SET LOCAL app.society_id
        async with once(tx, idempotency_key, 'fin.approve_run') as cached:
            if cached:
                return cached
            run = await repo.get_run_for_update(tx, run_id)   # SELECT ... FOR UPDATE
            if run is None:
                raise NotFound('fin.demand_run.not_found')
            if run.version != version:
                raise Conflict('fin.demand_run.stale_version')
            if run.status != 'pending_approval':
                raise Conflict('fin.demand_run.wrong_status', status=run.status)
            if run.created_by == ctx.user_id:          # maker-checker rule
                raise Forbidden('fin.demand_run.self_approval')
            run = await repo.mark_approved(tx, run, ctx.user_id)
            await audit(tx, ctx, 'fin.demand_run.approved', run_id, before='pending_approval', after='approved')
            await publish(tx, 'fin.demand_run.approved', {'run_id': str(run_id)})
            return run
```

**Test** (`modules/fin/tests/test_service.py`): named after the requirement and rule.

```python
async def test_fin_04_creator_cannot_approve_own_run(society, treasurer):
    run = await make_pending_run(society, created_by=treasurer)
    with pytest.raises(Forbidden):
        await service.approve_run(ctx_for(treasurer, society), run.id, run.version, new_key())

async def test_fin_04_approval_is_idempotent(society, president, treasurer):
    run = await make_pending_run(society, created_by=treasurer)
    key = new_key()
    first = await service.approve_run(ctx_for(president, society), run.id, run.version, key)
    second = await service.approve_run(ctx_for(president, society), run.id, run.version, key)
    assert first.id == second.id and await count_audit('fin.demand_run.approved') == 1
```

### 39.8 Limits, timeouts and logging

- Rate limits per user and per IP on sign-in, search and message-sending endpoints (Redis-backed from wave 2; database-backed before that).
- Request timeout 15 seconds; database statement timeout 5 seconds for web requests, longer for named jobs.
- Logs are structured JSON with `request_id`, `society_id`, `user_id`, module, route, status and duration. Phone numbers, names, documents, tokens and amounts linked to people are never logged in clear text.

## 40. Database design

Section 29 maps the entities. This section fixes how tables are written so that every module looks the same. The SQL below is the reference for wave 1; module tables added later copy its patterns.

### 40.1 Table conventions

| Rule | Detail |
| --- | --- |
| Names | `<module>_<entity>`, singular, snake\_case (`fin_demand`) |
| Primary key | `id uuid` (version 7, generated by the application) |
| Tenant column | `society_id uuid not null` on every society-owned table, first in composite indexes |
| Standard columns | `created_at`, `created_by`, `updated_at`, `updated_by`, `version int`, `archived_at` (null when active) |
| Money | `bigint` paise with a `_paise` suffix; currency fixed to INR in wave 1 |
| Status fields | `text` with a `check` constraint listing allowed values |
| Foreign keys | Always declared; include `society_id` in composite foreign keys so a row can never point into another society |
| Personal data | Columns tagged in the model (`info={'pii': True}`) so export, erasure and log scrubbing find them |
| JSON | `jsonb` only for genuinely flexible data (settings, provider payloads), never for fields that are queried or reported |

### 40.2 Core schema (wave 1 reference)

```sql
-- Platform and residents
create table plt_society (
  id uuid primary key,
  name text not null,
  legal_form text not null check (legal_form in ('cooperative','apartment_owners','rwa','company','other')),
  state_code text not null,                 -- for state law templates, e.g. 'KA'
  timezone text not null default 'Asia/Kolkata',
  fy_start_month smallint not null default 4,
  plan text not null,
  created_at timestamptz not null default now(),
  version int not null default 1
);

create table plt_user (
  id uuid primary key,
  phone_e164 text unique not null,
  email text unique,
  display_name text not null,
  preferred_language text not null default 'en',
  created_at timestamptz not null default now()
);

create table plt_role_assignment (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  user_id uuid not null references plt_user(id),
  role_key text not null,                   -- treasurer, resident, guard ...
  valid_from date not null default current_date,
  valid_to date,
  unique (society_id, user_id, role_key, valid_from)
);

create table res_unit (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  block text, floor text, number text not null,
  unit_type text not null,
  carpet_area_sqft numeric(10,2),
  super_built_up_sqft numeric(10,2),
  status text not null check (status in ('occupied','vacant','rented','renovation')),
  version int not null default 1,
  unique (society_id, block, number),
  unique (society_id, id)                   -- target for composite foreign keys
);

create table res_unit_membership (
  id uuid primary key,
  society_id uuid not null,
  unit_id uuid not null,
  user_id uuid not null references plt_user(id),
  kind text not null check (kind in ('owner','co_owner','tenant','occupant')),
  is_billing_contact boolean not null default false,
  valid_from date not null,
  valid_to date,
  foreign key (society_id, unit_id) references res_unit(society_id, id)
);

-- Ledger: double entry, integer paise
create table fin_account (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  code text not null,
  name text not null,
  kind text not null check (kind in ('asset','liability','equity','income','expense')),
  unit_id uuid,                              -- set for per-unit receivable sub-ledgers
  unique (society_id, code),
  unique (society_id, id)
);

create table fin_journal_entry (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  entry_date date not null,
  source text not null,                      -- demand, receipt, expense, adjustment, reversal
  source_id uuid,
  memo text,
  reverses_entry_id uuid,                    -- corrections are reversals, never edits
  posted_at timestamptz not null default now(),
  posted_by uuid not null,
  unique (society_id, id)
);

create table fin_posting (
  id uuid primary key,
  society_id uuid not null,
  entry_id uuid not null,
  account_id uuid not null,
  amount_paise bigint not null check (amount_paise <> 0),   -- debit positive, credit negative
  foreign key (society_id, entry_id) references fin_journal_entry(society_id, id),
  foreign key (society_id, account_id) references fin_account(society_id, id)
);
create index on fin_posting (society_id, account_id);

-- Every journal entry must balance to zero, checked at commit
create function fin_check_entry_balanced() returns trigger language plpgsql as $$
begin
  if (select coalesce(sum(amount_paise),0) from fin_posting where entry_id = new.entry_id) <> 0 then
    raise exception 'journal entry % does not balance', new.entry_id;
  end if;
  return null;
end $$;
create constraint trigger fin_posting_balanced
  after insert or update on fin_posting
  deferrable initially deferred
  for each row execute function fin_check_entry_balanced();

-- Postings are append-only
revoke update, delete on fin_posting, fin_journal_entry from app_user;

-- Shared kernel tables
create table core_outbox (
  id bigserial primary key,
  society_id uuid,
  event_type text not null,
  payload jsonb not null,
  created_at timestamptz not null default now(),
  dispatched_at timestamptz
);
create index on core_outbox (created_at) where dispatched_at is null;

create table core_audit_event (
  id bigserial,
  society_id uuid,
  actor_user_id uuid,
  action text not null,
  object_type text not null,
  object_id uuid,
  before jsonb,
  after jsonb,
  ip inet,
  occurred_at timestamptz not null default now(),
  primary key (id, occurred_at)
) partition by range (occurred_at);

create table core_idempotency_key (
  key text not null,
  scope text not null,
  society_id uuid,
  response jsonb,
  created_at timestamptz not null default now(),
  primary key (key, scope)
);
```

### 40.3 Row-level security

Applied to every society-owned table by a migration helper, so no table is forgotten:

```sql
alter table res_unit enable row level security;
alter table res_unit force row level security;
create policy tenant_isolation on res_unit
  using (society_id = current_setting('app.society_id')::uuid)
  with check (society_id = current_setting('app.society_id')::uuid);
```

- The application connects as `app_user`, which owns no tables and has no `bypassrls`. Migrations run as a separate `migrator` role.
- A CI test lists every table with a `society_id` column and fails if it lacks the policy.
- The isolation test suite (section 44) creates two societies and checks that every endpoint returns 404 for the other society's records.

### 40.4 Balances and reports

- Account and unit balances are computed from postings. For speed, a `fin_account_balance` table holds running totals updated in the same transaction as each posting, and a nightly job recomputes from postings and alerts on any difference (ledger invariant check, section 34.3).
- Heavy reports read from a read replica (from wave 2) or from summary tables refreshed by jobs.

### 40.5 Migrations

- Alembic revisions, one per change, reviewed like code. Every migration has an upgrade and a tested downgrade where possible.
- **Expand, then contract.** To rename or change a column: add the new column, write to both, backfill in batches, switch reads, and remove the old column in a later release. This keeps the app running during deployment (zero downtime).
- No locking operations on large tables during the day: create indexes `concurrently`, add columns without defaults that rewrite the table, backfill in batches of a few thousand rows.

### 40.6 Large tables and retention

| Table | Partitioning | Retention job |
| --- | --- | --- |
| `gate_visitor_entry` | Monthly range on `entered_at` | Photos deleted after the society's setting (default 90 days); rows summarised after the retention period |
| `iot_reading` | Monthly range on `read_at` | Raw rows 13 months, then hourly and daily aggregates only |
| `com_notice_delivery`, `int_message_log` | Monthly range | 13 months |
| `core_audit_event` | Monthly range | 8 years (financial actions), 13 months (others) |

New monthly partitions are created ahead of time by a scheduled job; dropping an old partition is the fast way to delete expired data.

### 40.7 Indexing rules

- Every query used by a list screen has a matching index starting with `society_id`.
- Full-text search uses PostgreSQL `tsvector` columns with GIN indexes (wave 2); a separate search engine only if measured need appears.
- Query plans for the ten most used screens are checked with `explain analyze` on a database seeded to the 400,000-unit design point (section 42) before each wave's release.

## 41. Web and mobile frontend

### 41.1 Shared rules for every client

| Rule | Detail |
| --- | --- |
| One source of API truth | The backend's OpenAPI file generates `packages/api-client`. Run `make gen-client` after any backend change; CI fails if the generated client is out of date. Never hand-write request or response types |
| Server state | TanStack Query for all API data: query keys include `societyId`; mutations invalidate the matching keys; retries only for safe reads |
| Local state | React state or a small store (Zustand) for UI-only state; never copy server data into a global store |
| Forms | React Hook Form with Zod schemas; show server validation errors (422 details) against the right field |
| Money and dates | Formatting helpers only (`formatPaise(150000)` gives Rs 1,500.00 with Indian grouping; dates in the society's time zone). No `parseFloat` on money |
| Idempotency | Every payment, approval and message-sending mutation sends an `Idempotency-Key` generated when the form opens, so double taps are safe |
| Errors | Map `error.code` to a translated message; show the `request_id` in a "details" toggle for support |
| Permissions | Read the user's capabilities from `/v1/me` per society to hide actions; the server still enforces them |
| Translations | All text from `packages/i18n` catalogues; keys `module.screen.label`; English is the fallback; no hard-coded strings (lint rule) |
| Accessibility | Labels on every input, focus states, minimum touch target 44 by 44 points, contrast checked in CI with axe |
| Low-end devices | Keep JavaScript bundles small, lazy-load heavy screens (reports, charts), images resized by the backend |

### 41.2 Web app (Next.js)

- **Two experiences, one app:** admin (committee, manager, auditor) and resident, under separate route groups with their own layouts and navigation.
- **Rendering:** server components for first load of lists and dashboards; client components for interactive tables, forms and live updates.
- **Auth:** httpOnly cookies set by the backend; middleware redirects signed-out users; the society id in the URL is checked against `/v1/me`.
- **Tables:** one shared data-table component (sorting, filters, column choice, CSV export through the backend) so every list behaves the same.
- **Payment pages:** the resident pay page must work without sign-in from a WhatsApp link carrying a short-lived signed token, load fast on 3G, and hand off to the gateway's hosted checkout. The page never sees card data.
- **Testing:** component tests with Vitest and Testing Library; journey tests with Playwright (section 26 journeys).

### 41.3 Resident mobile app (Expo)

- Tabs: Home (dues, notices, alerts), Pay, Visitors, Helpdesk, More (bookings, directory, documents, settings).
- Push notifications registered on sign-in; tokens sent to `/v1/me/devices`; tapping a notification deep-links to the right screen.
- Visitor approval works from the notification itself (approve or deny actions) without opening the app where the OS allows.
- Releases through EAS Build to the Play Store and App Store; over-the-air updates (EAS Update) for JavaScript-only fixes, with a minimum supported version check forcing an update when an API change requires it.

### 41.4 Guard app (Expo, offline-first)

The guard app must keep the gate working without internet (GATE-19, NFR-02).

| Part | Design |
| --- | --- |
| Local database | SQLite on the device: residents and units (names, unit numbers only), active passes, standing permissions, watchlist, today's expected deliveries |
| Sync down | Full snapshot on shift start, then changes every 30 seconds when online (`GET .../gate/sync?since=<cursor>`) |
| Actions offline | Entry, exit, walk-in log, delivery log, pass scan against local data; each action gets a client-generated id and timestamp |
| Sync up | A queue sends actions in order with their client ids; the server treats the client id as an idempotency key, so retries never duplicate |
| Conflicts | Server wins on reference data (a pass cancelled online beats the local copy); guard actions are never discarded, but entries made with a pass later found cancelled are flagged for the supervisor |
| Status | A clear banner: online, offline with N unsent entries, or sync error |
| Security | Device registered to one gate; data encrypted at rest; remote wipe; auto sign-out at shift end |
| Usability | Large buttons, one-hand use, local-language labels, voice prompts for low-literacy guards, works on 2 GB Android phones |

### 41.5 Real-time updates

- Wave 1: polling every 15 to 30 seconds on screens that need freshness.
- Wave 2 onward: a WebSocket endpoint backed by Redis pub/sub sends small events (`gate.request.created`, `gate.request.decided`, `ticket.updated`); clients then refetch through the normal API. Events never carry personal data.
- Push notifications remain the main channel for residents, because sockets close when the app is in the background.

### 41.6 Design system

- Tokens (colours, spacing, type scale, radius) live in `packages/ui` and feed both Tailwind (web) and the mobile theme, so screens look consistent.
- A component catalogue (Storybook for web) documents each component with its states; AI assistants are told to reuse catalogue components rather than create new ones.
- Every screen has loading, empty, error and permission-denied states designed up front.

## 42. Infrastructure, environments and scaling

### 42.1 Environments

| Environment | Purpose | Data | Who deploys |
| --- | --- | --- | --- |
| Local | Each developer's machine with Docker Compose (Postgres, Redis, mail and SMS catchers, object-storage emulator) | Seed data from scripts | Developer |
| Dev | Shared integration of the main branch | Synthetic data | CI on every merge |
| Staging | Production copy for final checks and load tests | Synthetic or anonymised data only, never real resident data | CI on release tag, after approval |
| Production | Live societies | Real data, India region | CI on release tag, after staging sign-off |

Staging and production run in separate AWS accounts so a mistake in one cannot touch the other.

### 42.2 Production architecture on AWS (Mumbai, ap-south-1)

| Component | Service | Notes |
| --- | --- | --- |
| Web app | Vercel (India edge) or AWS (CloudFront with containers) | Choose one in wave 1; both serve Next.js. Keep all data calls to the API in India |
| API | Containers on ECS Fargate behind an Application Load Balancer | Stateless; scale by adding tasks; at least 2 tasks in different zones |
| Workers | Separate ECS service running job and outbox consumers | Scaled on queue depth |
| Database | Amazon RDS for PostgreSQL, Multi-AZ | Automatic failover; RDS Proxy for connection pooling; read replica from wave 2 |
| Redis | Amazon ElastiCache, Multi-AZ (wave 2) | Pub/sub, rate limits, short-lived codes; never the only copy of data |
| Files | S3 with private buckets, signed URLs, lifecycle rules; CloudFront for public assets | Virus scan on upload; images resized |
| Secrets | AWS Secrets Manager | Rotated; never in code or environment files in the repo |
| Email and SMS | Providers behind interfaces (section 24) |  |
| DNS and TLS | Route 53, AWS Certificate Manager | TLS 1.2 or later everywhere |
| Backups | RDS point-in-time recovery (at least 14 days), daily snapshot copied to the Hyderabad region (ap-south-2) | Restore tested monthly (NFR-09) |

### 42.3 Sizing method

Capacity is planned with simple formulas, then confirmed by load tests. All inputs are assumptions until measured.

```text
peak requests per second = peak active users x requests per user per minute / 60 x spike factor
API tasks needed         = peak requests per second / measured requests per second per task, plus 50% headroom
database connections     = API tasks x pool size per task (kept under the RDS Proxy limit)
```

**Worked example at the design point (400,000 units, section 30):**

| Input | Assumption | Result |
| --- | --- | --- |
| App users | 2.5 per unit | 1,000,000 users |
| Peak hour (billing day evening) | 10% of users active | 100,000 users in the hour |
| Requests per active user | 20 in a 5-minute session | 2,000,000 requests in the hour, about 560 per second on average |
| Spike factor within the hour | 3 | about 1,700 requests per second at the top |
| One API task (async FastAPI, database-bound) | 150 requests per second, to be measured | about 12 tasks, 18 with headroom |
| Gate entries | 20 per unit per month | 8 million a month, peak about 10 writes per second; small for PostgreSQL |

The conclusion: at the design point the load is moderate for PostgreSQL and stateless containers. The real risks are slow queries, missing indexes and too many database connections, which section 40.7 and the load tests address, not raw machine size.

### 42.4 Scaling stages

| Stage | Size (assumed) | Setup | Trigger to move on |
| --- | --- | --- | --- |
| 1 Pilot | Up to 50 societies, about 10,000 users | 2 API tasks, 1 worker, RDS Multi-AZ small instance, no Redis | Paying customers beyond pilot, or CPU above 60% at peak |
| 2 Growth | Up to 1,000 societies, about 250,000 users | Autoscaling 2 to 8 API tasks, 2 to 4 workers, larger RDS, read replica for reports, Redis, CloudFront | Database CPU above 60% at peak or replica lag hurting reports |
| 3 Scale | Up to 5,000 societies, about 1,000,000 users | Gate and IoT ingestion split into their own services (same code base, separate deployment), several read replicas, partitioned large tables, dedicated reporting database | Single primary database nearing its limits after tuning |
| 4 Large | Beyond the design point | Shard by society (each society lives wholly in one database cluster; a directory maps society to cluster), or distributed PostgreSQL (Citus) | Only when measured; most products never need it |

Because every table carries `society_id` and every request runs in one society's context (section 39.4), sharding later is a routing change, not a rewrite. This is the main reason for the tenancy rules.

### 42.5 Load and resilience testing

- Tool: k6 or Locust, scripts kept in the repository.
- Scenarios: billing-day evening (payments and receipts), morning gate rush, monthly billing run for 2,000 societies, notice blast to 100,000 residents, report generation.
- Data: staging seeded to the design point with synthetic societies.
- Pass criteria: the latency and error targets in section 30 at 1.5 times the expected peak.
- Before each wave release: one load test and one failure drill (database failover, worker crash, messaging provider down).

### 42.6 Deployment

1. A pull request merges to `main` after review and green CI.
2. CI builds container images, runs migrations against dev, deploys to dev, and runs smoke tests.
3. A release tag deploys to staging; end-to-end and load tests run; a person approves.
4. Production deploy: migrations (expand phase only) run first, then a rolling update of API and worker tasks; health checks gate each step; automatic rollback on failed health checks.
5. Mobile: EAS Build for store releases, EAS Update for JavaScript-only fixes, staged rollout (10%, 50%, 100%).
6. Feature flags turn new features on per society (GEN-14), so code can ship before it is switched on.

### 42.7 Cost control

- Measure cost per society per month (infrastructure, messaging, storage) from wave 1 and compare with the unit economics in section 5.
- Autoscale down at night; use savings plans or reserved instances only after usage is stable.
- Storage lifecycle rules move old files to cheaper tiers and delete expired visitor photos.
- Message budgets per society (section 27.1) are the largest controllable cost.

## 43. Security and privacy engineering

A checklist every release must pass. Items marked **Gate** block a release if they fail.

### 43.1 Application security

| Item | Requirement | Gate |
| --- | --- | --- |
| Tenant isolation | Isolation test suite passes; every society table has its RLS policy (section 40.3) | Gate |
| Authorisation | Every endpoint declares a capability; an automated test lists endpoints without one and fails | Gate |
| Input validation | All input through Pydantic or Zod schemas; file uploads checked for type, size and malware | Gate |
| Injection | No string-built SQL; ORM or bound parameters only; lint rule flags raw SQL outside approved files | Gate |
| Web protections | CSRF tokens on cookie sessions, strict Content Security Policy, secure headers, CORS limited to own domains | Gate |
| Secrets | No secrets in code or images; secret scanning in CI (gitleaks); rotation documented | Gate |
| Dependencies | Automated dependency updates (Dependabot or Renovate); vulnerability scan on every build; critical issues fixed within 7 days | Gate for critical |
| Payment pages | Gateway-hosted checkout only; webhooks verified by signature; amounts always taken from the server, never from the client | Gate |
| Rate limits | On sign-in, OTP, search, exports, message sending | Gate |
| Admin and support access | Multi-factor sign-in; consented, time-boxed society access with audit (PLT-09) | Gate |

### 43.2 Data protection (DPDP)

- **Roles:** the association is the data fiduciary; CommunityOS is the processor under a data processing agreement signed at onboarding.
- **Minimisation:** collect only fields a feature needs; visitor phone numbers and photos optional where the society allows (section 14.4).
- **Encryption:** TLS in transit; database and storage encrypted at rest; identity document numbers and documents encrypted at field level with keys in AWS KMS.
- **Consent ledger:** each consent (purpose, version, time, channel) recorded and withdrawable; features check consent before use.
- **Rights requests:** access, correction and erasure workflow with deadlines tracked (GEN-16); erasure respects legal retention for financial records (section 29.4).
- **Retention jobs:** automatic deletion per section 40.6, with a monthly report.
- **Breach response:** documented plan (section 45.4) including notification duties, with a contact person named.
- **Data residency:** production data and backups stay in India.

### 43.3 Infrastructure security

- Database, Redis and workers in private subnets; only the load balancer is public.
- Least-privilege IAM roles per service; no shared administrator keys; access to production through single sign-on with multi-factor and an audit trail.
- S3 buckets private by default with public access blocked at the account level.
- Web application firewall in front of the load balancer with managed rule sets and rate rules.
- Infrastructure changes only through Terraform pull requests, reviewed.

### 43.4 Assurance

- Threat model per module before its build starts (what can go wrong, who could attack, how it is prevented).
- External penetration test before the first paying society and once a year after.
- A reviewer with backend security experience approves changes to `core/auth`, `core/tenancy`, `core/permissions`, the FIN module and `infra/` (section 37.4).

## 44. Testing, quality and release

### 44.1 Test layers

| Layer | Tool | What it covers | Where it runs |
| --- | --- | --- | --- |
| Static checks | Ruff, mypy or Pyright, ESLint, TypeScript compiler, import-linter | Style, types, module boundaries | Every commit |
| Unit tests | pytest; Vitest | Business rules in services, helpers, components | Every commit |
| Property tests | Hypothesis | Ledger invariants: every entry balances; balances equal the sum of postings; allocations never exceed payments; reversals restore balances | Every commit (FIN) |
| API tests | pytest with HTTPX against a real PostgreSQL (testcontainers) | Endpoints, permissions, error codes, idempotency | Every commit |
| Isolation tests | pytest | Two societies; every endpoint must hide the other's records | Every commit, release gate |
| Contract check | OpenAPI diff | No breaking change inside v1 (removed or renamed fields fail) | Every pull request |
| End-to-end | Playwright (web), Maestro (mobile) | Journeys in section 26 | Nightly and before release |
| Load and failure | k6 or Locust; failure drills | Section 42.5 | Before each wave release |
| Accessibility | axe in Playwright | Contrast, labels, keyboard use | Nightly |

### 44.2 Test data

- Factories create societies, units, residents and ledgers in a few lines, so every test sets up its own data.
- A seed script builds demo societies (60, 200 and 500 units) with a year of history for local work and demos.
- No real resident data is ever copied to local, dev or staging.

### 44.3 Coverage expectations

- FIN, `core/auth`, `core/tenancy` and `core/permissions`: every business rule and acceptance criterion has a named test; line coverage at least 90%.
- Other modules: every acceptance criterion in the module section has a test; line coverage at least 75%.
- Coverage is a floor, not the goal; reviewers check that tests assert behaviour, not just run code.

### 44.4 Definition of done (for any requirement)

1. Code follows sections 38 to 41, passes all static checks.
2. Every acceptance criterion of the requirement has a passing test named with the requirement ID.
3. Permissions, audit events, notifications and translations are in place where the module section asks for them.
4. OpenAPI documentation updated; API client regenerated; no breaking change inside v1.
5. Migrations follow expand then contract; tested on a copy of staging data.
6. Loading, empty and error states built on every new screen.
7. Reviewed and approved by a second person (and by the specialist reviewer for sensitive areas, section 43.4).
8. Feature flag in place if the feature is not ready for all societies.
9. Release note written in plain language for committees.

### 44.5 Release process

- Two-week release train for web and backend; mobile store releases every four weeks; hotfix path for gate and payment issues.
- Every release has a checklist (section 43 gates, test results, migrations, rollback plan) signed off in the release pull request.
- Pilot societies receive features first through flags; general release after one billing cycle without severity-one issues.

## 45. Observability and operations

### 45.1 What is collected

| Signal | Tool | Content |
| --- | --- | --- |
| Errors | Sentry (backend, web, mobile) | Stack trace, request id, release version, society id; personal data scrubbed |
| Logs | Structured JSON to CloudWatch or Grafana Loki | One line per request and per job (section 39.8) |
| Metrics | OpenTelemetry to Prometheus-compatible storage (Grafana) or CloudWatch | Request rate, latency (p50, p95, p99), error rate per route; queue depth and job age; database connections, CPU, slow queries; message delivery and cost |
| Traces | OpenTelemetry | A request followed through API, database, jobs and provider calls |
| Business health | Dashboards from ANL-13 | Payments verified per hour, notices delivered, gate approvals per minute, ledger invariant status |
| Uptime | External checks every minute on sign-in, pay page, gate approval and API health | Public status page |

### 45.2 Alerts

| Alert | Condition (starting point, tune after pilot) | Severity |
| --- | --- | --- |
| Gate path errors | Error rate above 1% for 5 minutes or approval latency p95 above 5 seconds | 1 |
| Ledger invariant | Any failure of the nightly or on-write check | 1 |
| Isolation | Any 403 or 404 pattern suggesting cross-society probing, or any RLS error | 1 |
| API errors | 5xx rate above 2% for 10 minutes | 2 |
| Job backlog | Oldest unprocessed job older than 10 minutes (payments, gate) or 60 minutes (others) | 2 |
| Database | CPU above 80% for 15 minutes, storage above 80%, replica lag above 60 seconds | 2 |
| Messaging | Delivery success below 95% for a provider for 15 minutes | 2 |
| Payment webhooks | No webhook received for 30 minutes during business hours | 2 |
| Cost | Daily message or infrastructure spend 50% above the 7-day average | 3 |

Severity 1 pages the on-call person at any hour (from wave 3, a rota); severity 2 during the day; severity 3 is a daily review item.

### 45.3 Runbooks

Each runbook in `docs/runbooks/` states: symptoms, first checks, fix steps, how to confirm recovery, who to tell. Wave 1 needs at least:

- Payment received but not showing (webhook delay, reconciliation, manual verification).
- Messages not delivering (provider status, template rejection, fallback switch).
- Billing run stuck or wrong (pause, inspect, reverse with entries, never edit).
- Database failover and restore from backup to a point in time.
- Rolling back a release and a migration.
- Suspected data exposure (section 45.4).
- Society onboarding import failures.

### 45.4 Incident management

1. Declare: whoever notices opens an incident channel and names an incident lead.
2. Stabilise: stop the harm first (feature flag off, rollback, block access) before diagnosing.
3. Communicate: affected committees told within the time promised in their contract; status page updated.
4. Data incidents: preserve logs, assess what data and whose; follow the DPDP breach plan and legal advice on notification.
5. Review: within 5 working days, a blameless write-up with causes and follow-up tasks tracked to completion.

### 45.5 Support tooling

- Support console (PLT-09) shows a society's recent requests, jobs, messages and errors by request id, with consented access.
- Every error message shown to users includes a short reference that support can search.

## 46. Building with AI coding assistants

This section is how the founder, and anyone else, should use AI assistants (Claude Code or similar) to build CommunityOS safely. The assistant is fast but does not remember earlier sessions and can produce plausible code that breaks a rule. The defence is fixed rules, small tasks, tests first and human review.

### 46.1 The repository rules file (`CLAUDE.md`)

Keep this file at the root of the repository. AI assistants read it at the start of every session.

```text
# CommunityOS rules for AI assistants

No regression and no breaking change is allowed.

Product reference: the BRD/PRD (sections 1 to 36) and engineering blueprint (sections 37 to 47).
Always name the requirement ID you are implementing (for example FIN-04).

Backend
- Python, FastAPI, SQLAlchemy 2 async, Alembic, PostgreSQL. Follow the module layout in section 38.2.
- Routers are thin. Business rules live in service.py. Repositories touch only their own module's tables.
- A module never imports another module's models or repository. Use its service functions or events.
- Money is integer paise (bigint). Never float. Ledger postings are append-only; corrections are reversals.
- Every society table has society_id and a row-level security policy. Never disable or bypass RLS.
- Every endpoint declares a capability with require(...). Maker-checker rules stay in services.
- Money and messaging endpoints accept an Idempotency-Key.
- External calls only from jobs, through integration interfaces.
- Errors use the shared error format and codes module.object.reason.
- Never log personal data, tokens or secrets.

Database
- New tables follow section 40.1. Migrations are expand-then-contract. No destructive change in one step.

Frontend
- Use the generated api-client only. Regenerate after backend changes. Never hand-write API types.
- TanStack Query for server data, React Hook Form with Zod for forms, components from packages/ui.
- All text via i18n keys. Format money with formatPaise and dates with the society time zone.

Tests
- Write or update tests first. Name tests after the requirement and rule.
- Run lint, type checks and the full test suite before saying a task is done. Report the results.

Never
- Change existing public API fields, migrations already merged, or tests to make them pass, without saying so explicitly.
- Add a new library without stating why and asking first.
- Touch auth, tenancy, permissions, FIN or infra without flagging the change for specialist review.
```

### 46.2 How to break work into tasks

- One task = one requirement or one part of it (for example "FIN-04 preview endpoint only"). Small tasks are easier to review and roll back.
- Order inside a feature: database migration, then service with tests, then endpoint with tests, then regenerate the client, then web screen, then mobile screen.
- Start each session by asking the assistant to read the relevant module section, sections 38 to 41 and `CLAUDE.md`, and to restate the plan before writing code.
- End each session with a commit that names the requirement ID and a short summary.

### 46.3 Prompt templates

**New feature or endpoint**

```text
Task: implement <REQUIREMENT ID> <short name>, part: <which part>.
No regression and no breaking change is allowed.

Context to read first: CLAUDE.md, BRD/PRD section <module section number> (requirement table, user stories,
business rules), engineering sections 38, 39, 40 (and 41 if UI).

Do, in this order:
1. Restate the business rules and acceptance criteria you will implement. Ask me if anything is unclear.
2. Write the tests first, named after the requirement ID.
3. Add the migration (expand only) and models, following section 40.1.
4. Implement repository, service (rules, transaction, audit, outbox event), schemas and router.
5. Run lint, type checks and all tests. Show me the results.
6. List every file you changed and anything you were unsure about.

Do not change existing endpoints, fields or merged migrations.
```

**Screen (web or mobile)**

```text
Task: build the <screen name> screen for <REQUIREMENT ID> in <web admin | web resident | resident app | guard app>.
No regression and no breaking change is allowed.

Read first: CLAUDE.md, BRD/PRD section <n> key screens and user stories, engineering section 41.
Use only the generated api-client and components from packages/ui.
Include loading, empty, error and permission-denied states. All text through i18n keys (English values now).
Add component tests and, if it is part of a section 26 journey, update the Playwright test.
Show me the test results and a list of changed files.
```

**Bug fix**

```text
Bug: <what happens>, expected: <what should happen>, steps: <how to reproduce>, request id: <if known>.
No regression and no breaking change is allowed.

1. Write a failing test that reproduces the bug.
2. Find the root cause and explain it to me in plain language before changing code.
3. Fix with the smallest change. Do not refactor unrelated code.
4. Run the full test suite and show results.
```

**Database change**

```text
Task: <describe change> for <REQUIREMENT ID>.
No regression and no breaking change is allowed.
Follow section 40.5 expand-then-contract. Write the migration for the expand step only, with a batched
backfill if needed, and the downgrade. Explain locking impact on large tables. Add the RLS policy for any
new society table and confirm the RLS coverage test passes.
```

**Review request (ask a second AI session to review)**

```text
Review this change against CLAUDE.md and sections 38 to 44 of the blueprint.
No regression and no breaking change is allowed.
Check especially: tenant isolation, permissions, money handling in paise, idempotency, audit events,
breaking API changes, missing tests for acceptance criteria, personal data in logs.
List problems by severity with file and line. Do not rewrite the code.
```

### 46.4 Review checklist for the founder

Use this even without backend expertise; each item can be checked by reading the diff and test output.

| Check | How to verify |
| --- | --- |
| Tests were written and pass | Test output shown; new test names include the requirement ID |
| The task did not grow | Changed files match the task; no unrelated refactors |
| No breaking API change | Contract check in CI is green; no field renamed or removed |
| No float money | Search the diff for `float`, `Decimal` on money fields, `parseFloat` |
| Every new table has `society_id` and RLS | RLS coverage test green |
| Every new endpoint has `require(` | Endpoint permission test green |
| No secrets or personal data in logs | Search the diff for `print(`, `logger.` with names or phones |
| No new library without reason | `pyproject.toml` and `package.json` changes explained |
| Sensitive area flagged | Changes in auth, tenancy, permissions, FIN or infra sent to the specialist reviewer |

### 46.5 What not to delegate fully

- Final approval of ledger, payment, tenancy, authentication and infrastructure changes (specialist review, section 37.4).
- Legal wording, consent text and tax logic (lawyer or chartered accountant).
- Production data access and incident decisions.

## 47. Wave 1 build plan, sprint by sprint

Wave 1 (section 32) delivers the core: platform, residents, finance, notices, helpdesk basics, dashboards, WhatsApp reminders, the resident web app and the admin web app, plus Open Books (USP-01) and zero-fee payments with privacy controls (USP-18). The plan below uses two-week sprints. Durations assume the section 32.2 team; with fewer people, keep the order and stretch the dates. Backend and frontend work on the same sprint goal in parallel: backend builds the endpoint, frontend builds the screen against the generated client.

### 47.1 Before sprint 0

| Task | Why | Reference |
| --- | --- | --- |
| Engage a part-time senior backend reviewer | Review of ledger, tenancy, auth, infrastructure | Section 37.4 |
| Get quotes and sandbox accounts: payment gateway, WhatsApp provider, SMS, email | Needed by sprints 6 and 7 | OQ-3, OQ-4, OQ-5 |
| Line up 3 to 5 pilot societies and one chartered accountant | Real data and audit acceptance | Section 33.3, OQ-8 |
| Legal advice on retention, consent text and data processing agreement | Needed by sprint 12 | OQ-9 |
| Set up AWS accounts, GitHub organisation, domain, Sentry | Sprint 0 depends on it | Section 42 |

### 47.2 Sprints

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

### 47.3 Parallel tracks during wave 1

- **Design:** screens for the next sprint are designed one sprint ahead, using the key screens listed in each module section.
- **Translations:** English first; Kannada and Hindi catalogues added from sprint 9 for resident-facing screens.
- **Content:** help-centre articles and onboarding checklists written alongside each feature (GEN-18).
- **Wave 2 preparation:** from sprint 10, ADRs 12 and 13 (mobile app structure, Redis and real-time) and the Handover and Defect Shield design (section 36).

### 47.4 After wave 1

Repeat the same pattern for each later wave: list the requirements from section 32.1, order them by the dependencies in section 32.4, split them into sprints with a "done when" line taken from each requirement's acceptance criteria, and keep the definition of done (section 44.4) unchanged.

## 48. Glossary and sources

### 48.1 Glossary

| Term | Meaning |
| --- | --- |
| ADR | Architecture decision record: a short written decision with reasons |
| AGM | Annual general meeting of members |
| AMC | Annual maintenance contract |
| ANPR | Automatic number plate recognition |
| BRD / PRD | Business requirements document / product requirements document |
| Demand | A charge raised against a unit for a period or purpose |
| DPDP | India's Digital Personal Data Protection Act and rules |
| FM company | Facility-management company running many sites |
| Gate | Entry and exit point of a society, or the GATE module |
| IVR | Interactive voice response (automated phone call) |
| Ledger | Double-entry record of all financial postings |
| NOC | No-objection certificate |
| Paise | One hundredth of a rupee; the unit in which money is stored |
| PWA | Progressive web app: a website that installs like an app |
| RLS | Row-level security in the database |
| SLA | Service-level agreement or target |
| Society / association | Residents' body: cooperative society, apartment owners' association or resident welfare association |
| TDS | Tax deducted at source |
| Unit | A flat, villa or other residence |
| Wave | A delivery phase (W1 to W4) |
| Evidence labels | DOC document-based, ADV vendor advertised, USER user stated, INF inference, NV not verified |

### 48.2 Sources

All competitor figures are vendor-advertised or press-reported and were not independently verified. Where sources conflict, the doc says so.

- MyGate, about page: https://mygate.com/about-us
- MyGate funding report: https://www.pulse.bot/entrepreneurship/news/mygate-secures-225-cr-to-fuel-footprint-expansion-928a0f8c-4dfc-423f-b5b6-b5eb29ab9801/
- Outlook Business on societies becoming hyperlocal marketplaces: https://www.outlookbusiness.com/spotlight/news-wire/from-gated-communities-to-connected-ones-how-india-s-premium-societies-are-becoming-hyperlocal-marketplaces
- ADDA, why ADDA: https://ind.adda.io/why-adda
- Business Standard on ADDA expansion: https://business-standard.com/companies/news/adda-to-invest-rs-15-cr-for-expansion-in-india-s-society-management-market-124110100520\_1.html
- Ken Research, India property management software market: https://www.kenresearch.com/india-property-management-software-market
- MyGate page: https://mygate.com/?p=1049397
- MyGate platform fee notice: https://mygate.com/blog/mygate/introduction-of-platform-fee-on-mygate-app-payments/
- MyGate case studies: https://me.mygate.com/case-study-page
- ADDA listing on Techjockey: https://www.techjockey.com/brand/apartment-adda
- Earlier competitor sources are listed in section 20.6 of the architecture specification.

**Differentiator research (section 36), November 2026:**

- NoBrokerHood solution pages: https://www.nobrokerhood.com/solutions/society-accounting-system and https://www.nobrokerhood.com/solutions/apartment-management-software
- MyGate Ask Society: https://mygate.com/blog/feature-in-focus/ask-society/
- MyGate changelog: https://mygate.com/changelogs/
- MyGate FAQ (convenience fee): https://mygate.com/faqs/
- MyGate and AdOnMo merger: https://inc42.com/buzz/eternal-to-swap-adonmo-stake-for-mygate-shares-in-proposed-merger-deal/ and https://www.mxmindia.com/news/adonmo-merges-with-community-management-firm-mygate/
- ADDA ERP and accounting partners: https://ind.adda.io/association-erp and https://ind.adda.io/partners
- ADDA on DPDP for housing societies: https://adda.io/blog/2026/02/dpdp-act-for-housing-societies-guide-for-rwas/
- ApnaComplex pricing: https://www.apnacomplex.com/common\_public/pricing
- Karnataka Apartment Bill 2026 explained: https://nemmadi.in/karnataka-apartment-ownership-management-bill-2026-explained/ and https://www.thenewsminute.com/amp/story/karnataka/karnatakas-new-apartment-bill-explained-what-changes-for-flat-owners
- DPDP Rules 2025: https://en.wikipedia.org/wiki/Digital\_Personal\_Data\_Protection\_Rules,\_2025
- Reserve study software (global reference): https://boardstack.app/resources/best/best-reserve-study-software-2026/
- NoBroker NRI services review: https://66mgroad.com/guides/nobroker-nri-services-review

### 48.3 Related documents

- CommunityOS: Complete System Architecture and Technical Design Specification (baseline for section 31).
- CommunityOS: Product Requirements Document (PRD), first version. Finance-first and superseded by this document.

## 49. Decisions and changes since the first export (12 November 2026)

This section summarises what was decided after the documents were exported to the repository. The full text lives in the repository: architecture decision records in `docs/05-delivery/decisions/`, specs in `docs/04-specs/`, and the dated discussion records in `docs/09-discussions/`.

### 49.1 Architecture decisions added

| ADR | Decision | Status |
| --- | --- | --- |
| ADR-0005 | One configuration for brand, theme, languages, plans, features and community presets in `config/platform/`, checked against JSON schemas in CI. The product name is decided later and can be changed or white-labelled without code changes; code never hard-codes the brand name or raw colours (brand lint blocks it) | Proposed |
| ADR-0006 | Direct UPI collection to the society's own UPI ID with statement matching; the payment gateway stays as an option | Proposed |
| ADR-0007 | Feature control: the platform owner and the committee switch features per platform and per community, enforced on the server at every entry point, with switch safety (kill switch within 2 seconds, impact preview, friendly not-available page) | Proposed |

### 49.2 Feature control (PLT-16, PLT-18 to PLT-23, GEN-14)

- **Who decides, in order:** core features are always on; then the platform state (on, off, early-access rollout); then the plan and paid add-ons; then the community type preset; then the owner's override for that community; then the committee's own choice for self-service features; then dependencies (a feature is off if something it needs is off).
- **Closed on the server, not only hidden.** Every API operation declares the feature it belongs to. A switched-off feature is refused with error `plt.feature_not_enabled`, naming the feature and the reason. This covers public pay links, files, search, exports, background jobs and notifications. Two exceptions: payment provider webhooks are never blocked (money already moved), and finance features can stay readable for history.
- **Switch safety.** A platform kill switch reaches every server within 2 seconds (broadcast plus a short cache, with a database fallback). Every switch first shows an impact preview (dependent features, communities and active users affected) and needs a confirmation; a stale preview is refused. Residents who reach a switched-off feature see a "not available in your community" page.
- **Owner console:** platform features, community features with source and history, community types, add-ons and trials, and committee requests (screens S-01 to S-07). Committee Features page: A-49.

### 49.3 Villa and plotted layouts (PLT-19, PLT-22, RES-18, RES-19, HLP-23, FAC-19)

Community types (apartment, villa layout, plotted layout, mixed township, under-construction, government housing) are chosen at setup and set unit types, labels, billing basis and default features. Villas and plots carry plot area and built status, and dues can be billed on plot area with different charges for vacant plots. Wave 2 adds phases and sub-communities, construction approvals, location-tagged layout requests and water management (the last two sold as add-ons).

### 49.4 Money: direct UPI, unit economics and spend (FIN-37 to FIN-39)

- **Direct UPI (FIN-38, wave 1).** The pay page shows a UPI link and QR for the society's own UPI ID with the exact amount and a unique reference. The resident reports the UTR; the payment is confirmed only when the bank statement matches. No gateway fee for the society. The gateway stays available. Automatic confirmation through the society's bank comes in wave 2 (FIN-39, OQ-20).
- **Collector mode for cash (FIN-37)** is wave 2 unless interviews show most dues are paid in cash (OQ-18).
- **Unit economics** (see 5.3): break-even at Rs 15 is about 2,600 billed flats on the planned AWS setup and about 850 flats on a lean setup. One-off launch costs are about Rs 1.8 lakh in total.
- **Spend before launch (D-10, decided: option A).** Free tiers until launch; the Claude subscription is the only regular cost. Open the AWS account only around sprint 13, because its free plan closes after 6 months. Business registration at sprint 12.

### 49.5 Roles and accessibility

- A person can hold several roles; their capabilities are the union of those roles. Someone who benefits from a payment or approval can never approve it themselves. Platform staff have separate roles: support, finance and admin, and only the platform admin can switch features (`plt.features.manage`).
- Resident flows take three steps or fewer, with icons beside labels, text up to 200%, Kannada-first where chosen and help videos (GEN-21, GEN-22). Officers can act for residents without a smartphone, with a full record of who entered what (RES-17).

### 49.6 Open decisions and questions added

| ID | Question | Status |
| --- | --- | --- |
| D-9 | Infrastructure for the first societies: planned setup from the start, or lean setup until a trigger such as 1,500 billed flats | Open: decide after the pilot society is confirmed |
| D-10 | How the cash need is funded and when spending starts | Decided: option A, free tiers until launch |
| D-11 | Support promise and pilot terms (hours, languages, response times, refunds, exit) | Open: before the pilot agreement |
| OQ-18 | Share of dues paid in cash and who collects it | Before sprint 11 |
| OQ-19 | How many residents have no smartphone | Before sprint 12 |
| OQ-20 | Which banks give a free merchant UPI ID to an association, and which offer credit notification APIs | Before sprint 10 |

### 49.7 Delivery and tooling

- Project management: GitHub Issues with a GitHub Projects board, one issue per backlog ticket; weekly update template and stage gates in the gstack operating model.
- New wave 1 tickets cover the configuration package, feature entitlements and API enforcement, switch safety, the owner console, community types and plot billing, and direct UPI (`docs/05-delivery/backlog/wave-1.md`).
- Tools: gstack as the engineering team, plus the feature-forge, the-fool and founder-cfo skills in the repository. Planned: the Impeccable design skill at sprint 1 and a security auditor agent in phase 0.
- Parked ideas (not planned): a switching kit for societies leaving another app, and questions for RGHCL as a buyer (`docs/09-discussions/parked-ideas.md`).
