# CommunityOS: Complete System Architecture & Technical Design Specification

!!! warning "Archived copy of an online document (exported 12 November 2026)"
    This page is a read-only copy of the online document. It is the system architecture and technical design review (the repository version is `03-engineering/architecture-spec-v1.md` and the specs in `04-specs/`). The master copy of every requirement, decision and spec is the rest of this `docs/` folder (see `10-online-documents/README.md`). Do not edit this page; change the master files instead.
    
    Online original: <https://claude.ai/artifact/RVQe3HDqnsRpoKBvnd79m5>

Nov 11, 2026 · @Sanjay

**Sync notice (12 November 2026):** the project repository's `docs/` folder is the master copy (ADR-0001). Since this review, three architecture decisions (ADR-0005 to ADR-0007) and several product changes were added that affect parts of it; they are summarised in the last section of this document, "Addendum: decisions after this review". Where this document and the repository disagree, the repository wins.

## 1. Executive summary and decisions for founder approval

CommunityOS should launch as a **modular monolith** on FastAPI and PostgreSQL, with one shared schema protected by row-level security, an append-only financial ledger, and WhatsApp as a replaceable channel. It should never hold residents' money. This is the smallest architecture one developer can ship, that a pilot association can trust with its books, and that does not need a rewrite at 1,000 associations.

**Evidence limits you should know about.** I could not log into any competitor product. No demo accounts, invitations or app sessions were available, and bypassing logins is out of bounds. Everything below about competitors comes from vendor pages, review sites, help centres and a vendor changelog. Two of the six named competitors, Bhupe and DGate, could not be reached at all in this session (their sites were not fetchable and searches returned nothing usable), so they are marked Not verified. Evidence labels used throughout:

| Label | Meaning |
| --- | --- |
| DOC | Stated on the vendor's own documentation, help centre or changelog that I read |
| ADV | Vendor marketing claim, not independently verified |
| USER | Reported by users on review sites or forums |
| INF | My architectural inference |
| NV | Not verified, evidence insufficient |

### 1.1 Headline recommendations

1. **Architecture:** modular monolith, one deployable API, one worker process type, strict module boundaries enforced by import rules and tests. Extract nothing until a measured trigger fires (section 6).
2. **Tenancy:** shared database, shared schema, `association_id` on every tenant table, enforced by PostgreSQL row-level security plus application scoping. Keep a clean path to a dedicated database for one large enterprise customer later (section 7).
3. **Money model:** integer paise, a double-entry journal, and append-only invoices and payment evidence. Issued invoices are never edited; changes are credit notes and adjustments (sections 10 and 11).
4. **Payments:** CommunityOS is a record-keeper and orchestrator, not a payment institution. Funds settle directly into the association's own bank account. Payment evidence is separate from payment claims and from verified payments.
5. **WhatsApp:** a channel behind an outbox and a provider interface. Residents get a no-install experience (WhatsApp message plus a secure web page), but the system of record is the database.
6. **API:** versioned REST with OpenAPI, cursor pagination, idempotency keys, and short-lived access tokens plus rotating refresh tokens so the same API serves web and future mobile.
7. **Async work:** PostgreSQL transactional outbox plus a Postgres-backed job queue at the start. Add Redis when you need rate limiting, caching or higher job throughput. No Kafka, no RabbitMQ, no microservices at launch.
8. **Frontend:** Next.js and TypeScript for the committee console and resident pages. All business rules live in the backend.
9. **Mobile:** ship the resident pages as a PWA first; build native apps (React Native with Expo recommended) only once push notifications and offline needs are proven by pilot data.
10. **Scope discipline:** the MVP is the money loop for one association: expenses, allocation, invoices, payments, evidence, reconciliation, receipts, reminders. Visitor and gate management is deliberately out of scope.

### 1.2 Where this brief needs to be challenged

- **"WhatsApp-first" is not a moat on its own.** Competitors already have resident apps with payment, receipts and reminders, and at least two small WhatsApp-native newcomers publish landing pages (Torvi, Nandy; ADV, unverified). Detail in sections 3 to 5. The defensible position is the combination: no-install residents, owner-aware billing for absentee owners, and an evidence-based ledger that committees can defend in an AGM.
- **Reconciliation is no longer a gap, it is table stakes.** NoBrokerHood documents per-flat virtual account numbers and bank statement parsing (DOC). ApnaComplex documents a per-unit virtual account and a collection gateway (DOC). MyGate's June 2026 changelog describes AI-assisted bank statement upload and matching (DOC). We must match this and differentiate on explainability and on associations that collect by direct UPI, cheque and NEFT without a gateway.
- **A seven-mode allocation engine is not an MVP feature.** Billing formulas by area, flat rate, BHK and hybrid are already offered by ADDA and NoBrokerHood (DOC). Build a small declarative rule model that expresses all seven modes from a few primitives, with versioning and snapshots. Do not build a scripting language.
- **Do not become a payment aggregator.** Holding or pooling resident funds pulls you into RBI payment-aggregator regulation (INF; confirm with a lawyer before any design that touches funds). Use a licensed gateway with direct settlement, and treat bank statements as the source of truth.
- **Native mobile apps in Phase 2 are a cost, not a given.** Competitors win on app-based gate security. We are not competing there. A PWA plus WhatsApp covers the resident job for a long time.
- **One developer cannot build 24 architecture areas at once.** The roadmap in section 18 sequences them and states what is deferred in every stage.

### 1.3 Decisions that need founder approval

| ID | Decision | Recommended default | Why it is yours to decide |
| --- | --- | --- | --- |
| D1 | Confirm modular monolith, Next.js, FastAPI, PostgreSQL | Yes | Locks the team's learning path and hiring |
| D2 | Payment collection model | Phase A: payment links via a licensed gateway with direct settlement plus manual UPI and cheque evidence. Phase B: per-flat virtual accounts via a bank partner | Commercial partner, fees, legal exposure |
| D3 | WhatsApp access | Start with a Business Solution Provider that offers the Cloud API; abstract behind our own interface | Per-message cost, template approvals, vendor lock-in |
| D4 | Hosting region and cloud | An India region (Mumbai) on one major cloud or a good Indian host, managed PostgreSQL | DPDP exposure, cost, ops burden |
| D5 | Accounting depth | Double-entry journal internally from day one, simple UI, Tally export. Full financial statements in Stage 5 | Determines whether you compete with ADDA's 150+ reports (ADV) |
| D6 | Pricing model | Per-unit per-month, no ad revenue, no resident fees | Business model and gateway fee pass-through |
| D7 | Data role under India's DPDP Act | Treat the association as data fiduciary and CommunityOS as processor, with a signed data processing agreement | Legal structure |
| D8 | Resident identity | Verified mobile number as the primary identity, OTP over WhatsApp with SMS fallback, committee-approved unit linking | Security versus onboarding friction |
| D9 | Approval policy defaults | Expenses above a configurable amount need a second committee approver | Governance culture varies by association |
| D10 | Languages at launch | English plus the pilot association's local language for WhatsApp templates | Template approval work per language |
| D11 | Data retention | Financial records retained at least eight years after the financial year closes, subject to your CA's and lawyer's advice | Legal and storage cost |
| D12 | Pilot association | One association of 150 to 500 units with an engaged treasurer | Everything in Stage 6 depends on it |

## 2. Critical review of requirements and missing architectural requirements

The brief is strong on structure and weak in six areas that will hurt a real pilot: Indian society accounting rules, migration of existing books, who is billed when owner and occupant differ, insider fraud by committee members, legally sequential documents, and the economics of WhatsApp messaging. Each is a requirement the architecture must carry from day one because retrofitting any of them into a ledger or tenant model is expensive.

### 2.1 Requirements missing from the brief

| # | Missing requirement | Why it changes the architecture | Where handled |
| --- | --- | --- | --- |
| M1 | Fund accounting (sinking fund, corpus fund, repair fund, general fund) and Indian financial year (April to March) | Charge heads must map to funds and ledger accounts; periods need open, closed and locked states | Sections 10, 11 |
| M2 | Migration of arrears and opening balances from Excel, Tally or another app | Adoption depends on it; needs an importer with a dry-run, an opening-balance journal and unit matching | Sections 11, 18 (Stage 1 and 2) |
| M3 | Who is billed: owner, tenant or both. Absentee and NRI owners | Billing party and notification contacts must be separate from occupancy; foreign phone numbers and out-of-city owners are normal | Sections 9, 10 |
| M4 | Insider fraud and four-eyes control (treasurer marks a payment verified, edits a record, deletes an expense) | Maker-checker workflow, immutable history and role separation are structural, not features | Sections 9, 14 |
| M5 | Gap-free sequential numbering of invoices and receipts per association per financial year | Needs a serialised counter allocated at issue time inside the same transaction | Section 10 |
| M6 | WhatsApp economics and rules: opt-in, approved templates, per-message charges, 24-hour customer service window | Notification design must budget messages, batch where possible, and fall back to SMS or web link | Section 13 |
| M7 | Non-occupancy and variable charges, parking, meter-based utilities (water, DG, EV) | Charge heads need quantity inputs and per-unit attributes, even if metering is deferred | Section 11 |
| M8 | Dispute handling on invoices and payments | Disputes need a state, comments, evidence and resolution by credit note, never by editing | Section 11 |
| M9 | Committee handover and officer terms | Roles are time-bounded assignments, not flags on a user; handover needs a checklist and snapshot | Section 9 |
| M10 | Platform support access to tenant data | Support staff need time-limited, logged, tenant-approved access; otherwise isolation is a promise only | Sections 7, 14 |
| M11 | Mobile number recycling and SIM swap risk | Identity cannot be a phone number alone; needs re-verification, device and session controls | Sections 9, 14 |
| M12 | Data export and exit rights, plus erasure requests that conflict with financial retention | Per-tenant export; field-level pseudonymisation after retention rules allow | Sections 14, 15 |
| M13 | Multiple bank accounts and cash handling per association | Payment evidence and journal need a bank account dimension; cash receipts need a receipt book | Sections 10, 11 |
| M14 | Accessibility and language for elderly and non-technical users | Plain templates, local languages, large-type resident pages, no login wall for viewing a bill | Sections 5, 12 |
| M15 | Regulatory boundary: no custody of funds | Dictates payment architecture (settlement directly to the association) | Section 11 |

### 2.2 Requirements in the brief that I would change

- **"Potentially millions of residents."** Load is small and bursty. A 1,500-unit association produces roughly 1,500 invoices and a few thousand messages a month. Even 10,000 associations of 500 units is 5 million invoices a month, spread over a few days, which a queue handles easily. Scale risk is operational (support, templates, WhatsApp costs, data correctness), not throughput. Section 15 shows the staged numbers and what actually breaks.
- **"Provider-independent payment architecture."** Keep it, but only as a thin interface with two real adapters at first (gateway webhook and bank statement import). Abstracting five providers before you have two is waste.
- **"Event-driven architecture."** Keep as an internal pattern (outbox and domain events inside the monolith). Do not buy a broker.
- **"Feature flags and usage tracking."** Needed for plans, but implement as a database table and a function, not a platform.
- **"Enterprise-level administration."** Model an optional `organization` above `association` now (one nullable column and one table) so a builder or facility management company can own many associations later. Build no UI for it yet.

### 2.3 Unresolved product questions

These change data models, so they must be answered, or deliberately defaulted, before Stage 2.

1. Allocation of a partial payment across line items: interest first, then oldest principal first, then newer? Which funds first? (Default proposed in section 11.)
2. Late fee rule: simple or compounding, on principal only or on total, grace days, monthly or daily, caps. (Default: simple monthly percentage on overdue principal, configurable per association.)
3. Are advance payments and prepaid credits allowed, and do they roll across financial years?
4. May a tenant pay on the owner's behalf, and does a tenant payment discharge the owner's liability? (Default: yes, payer is recorded separately from liable party.)
5. Are bills per unit or per owner when one person owns several units?
6. Who sees whose phone number and balance? Neighbour transparency versus privacy is a committee-by-committee decision. (Default: committee sees all balances, residents see only their own unit, with an optional anonymised defaulter summary.)
7. Do you need GST handling for maintenance above the statutory per-member threshold? (INF: the rules are subtle; ask a chartered accountant before building. The model supports tax lines per charge head.)
8. Does the association want to publish accounts to all residents? (Strong trust signal; supported by a read-only resident ledger view.)
9. WhatsApp group posting is not the same as 1:1 business messaging. The standard business API is 1:1; do not promise group announcements until verified against Meta's current documentation.

## 3. Competitor landscape and product by product investigation

The incumbents are full-stack society ERPs that started from gate security or accounting and now cover billing, payments, bank reconciliation, helpdesk and amenities. All four reachable incumbents document automated bank or gateway reconciliation, so CommunityOS cannot sell reconciliation as a novelty. Access level for every product below was **public pages only**: no logins, no demos, no app sessions. Nothing here is "verified through actual product access".

### 3.1 Landscape at a glance

| Product | Origin and scale (as claimed) | Core strength | Payment and reconciliation (DOC unless noted) | WhatsApp | Evidence of access |
| --- | --- | --- | --- | --- | --- |
| [MyGate](https://mygate.com/society-accounting-software/) | Began with visitor management, now a 250+ feature ERP; vendor says 27,000+ communities (ADV) | Gate security plus accounting under one app | Payment links and in-app UPI; platform fee on app payments since Oct 2025; June 2026 AI bank statement reconciliation | NV (no WhatsApp item in the June 2026 changelog) | Vendor pages, help centre, changelog, reviews |
| [ADDA](https://ind.adda.io/society-billing-software) | Since 2009; vendor says 25,000+ societies and DPDP and ISO 27001 certification (ADV) | Accounting depth, no ads, formula billing | In-app UPI, cards, net banking; real-time match to invoices; bank reconciliation screen | Not listed as a feature on its billing page (email and SMS reminders) | Billing page read in full, pricing page, blog |
| [NoBrokerHood](https://www.nobrokerhood.com/solutions/society-accounting-system) | Part of NoBroker; large install base (third-party figures, unverified) | Billing formats, Tally export, per-flat virtual accounts | VAN per flat, bank statement parsing with suspense ledger, UPI, net banking, cards | Page lists WhatsApp, SMS and email for bill dispatch and reminders (ADV) | Accounting page read in full, reviews |
| [ApnaComplex](https://eks.apnacomplex.com/collection-gateway) | Since 2010; owned by ANAROCK group (third-party listing) | Double-entry accounting, collection gateway | Unique virtual bank account per unit; NEFT and IMPS only; no cheque or cash stated | NV | Collection gateway page read in full, reviews |
| Bhupe | NV | NV | NV | NV | Site not fetchable here; searches returned nothing usable |
| DGate | NV | NV | NV | NV | Site not fetchable here; searches returned unrelated products |

### 3.2 MyGate

- **What it is (DOC, ADV):** a community ERP and resident app that grew from gate management. Its accounting page describes member-wise billing with adjustments, arrears and interest, structured ledgers for flats and vendors, and fund management. A feature page describes expense tracking with categorisation and approval workflows.
- **Reconciliation (DOC):** the admin help centre says online payouts carry a short narration of building prefix, flat number and receipt number, and accountants cross-check the bank UTR against admin reports. The June 2026 changelog adds an AI-assisted bank statement upload in CSV, XLSX or XLS that matches by amount, date and UTR, with a review step for unmatched items.
- **Payments (DOC):** a nominal platform fee is charged on payments made in the app, announced 15 October 2025. The notice does not say who pays or how much. The help centre says gateway fees are imposed by gateway providers and banks.
- **Governance clues (DOC):** units can be marked billing inactive; resident registrations require admin approval; community documents are viewable only inside the app.
- **Reported friction (USER):** reviewers praise the finance module, and others find the interface cluttered for non-technical users and note that full use needs a smartphone. One reviewer complained about ads being mistaken for security notifications. A rival, ADDA, publishes extensive anti-ad marketing; treat that as competitor-sourced, not neutral.
- **Pricing (ADV):** contact-sales; listing sites show "free version" and per-feature models. No public price card found.

### 3.3 ADDA

- **What it is (DOC):** a subscription-only ERP, no ads. Plans named Connect, Manage and Govern with 250+, 550+ and 1,250+ features, all "pricing on request", priced by unit count. Claims 150+ reports, GST-ready reports and an action audit log (ADV).
- **Billing (DOC):** recurring formula-based invoices by square footage, fixed amounts or custom parameters, with separate logic per apartment type or slab; multi-head billing; advance payments carried into future invoices; configurable penalty rules matched to bye-laws.
- **Payments and reconciliation (DOC):** UPI, cards and net banking in the app; payments reconciled to invoices in real time; a bank reconciliation screen uses the gateway's date of bank transfer. The billing page itself says bank statement matching is not described in detail.
- **Messaging (DOC):** reminders by email and SMS. WhatsApp is not presented as an ADDA feature on the page I read.
- **Reported friction (USER):** reviewers praise accounting and support, with one noting new features could arrive faster. Third-party blog summaries call it complex for smaller societies; low-confidence.
- **Pricing (ADV):** no public price. A third-party blog estimated ₹4 to ₹10 per flat per month; treat as unreliable.

### 3.4 NoBrokerHood

- **Billing (DOC, ADV):** area-based, flat-rate, BHK-wise or hybrid bills; the vendor cites "350+ formula variations".
- **Reconciliation (DOC):** a unique virtual account number per flat routes NEFT, IMPS and UPI transfers to the flat ledger. Bank statements are uploaded and matched in bulk, and unmapped credits go to a suspense ledger.
- **Governance (DOC):** vendor payments can need digital sign-off by both Treasurer and Secretary; budget caps can block vouchers; a read-only login exists for external Chartered Accountants; Tally export as XML or Excel with head-to-ledger mapping; late fees as simple or compound interest.
- **Messaging (ADV):** bills and reminders via WhatsApp, SMS and email.
- **Reported friction (USER):** small review samples. Reviewers on Techjockey and SoftwareSuggest report slow support, accounting dashboard issues for larger societies, visitor message failures and weak complaint handling. Samples are under ten reviews each, so these are signals, not facts.
- **Pricing (ADV):** none on the page; a free demo and a trial migration audit are offered.

### 3.5 ApnaComplex

- **Accounting (DOC):** double-entry with bank, petty cash, member and non-member income and reconciliation modules (2010 vendor blog; may be dated).
- **Collection gateway (DOC, ADV):** every flat, villa or shop receives a unique virtual bank account number; members add it as a beneficiary and transfer by NEFT or IMPS; funds settle into the society's existing bank account; reconciliation and receipts are automatic; the vendor claims zero convenience charge, zero setup cost and no minimum balance. The page itself lists limits: one transfer can cover only one unit, only NEFT and IMPS are described, and it states no safeguard for a wrong account number.
- **Reported friction (USER):** slow support (2021), a UI described as complex, one reviewer says rates are 30 to 40 percent above rivals (2023, single review), and one G2 reviewer moved to MyGate for a more familiar interface. Very small samples.
- **Pricing (ADV):** on request.

### 3.6 Bhupe and DGate

I was unable to fetch either vendor's site in this session, and web searches for each returned only unrelated or generic results. I will not infer features from their names. **Action for you:** open both sites yourself, note pricing and reconciliation behaviour, and send me the notes or URLs so section 4 can be updated. Until then both are NV in every matrix.

### 3.7 Other competitors identified

| Product | What the evidence says | Label |
| --- | --- | --- |
| [Torvi](https://torvi.pages.dev/) | Landing page describes a WhatsApp-native assistant: dues query, one-tap UPI link, WhatsApp receipt. Hosted on a free pages domain, so likely very early | ADV, unverified |
| [Nandy](https://nandy-landing.pages.dev/) | Landing page describes AI reconciliation of UPI, cheque and bank transfers plus resident Q&A | ADV, unverified |
| SocietyKit, Society Notebook, HyperSoft, SocietyRun, Paperbit, Society Kingdom SMS | Smaller Indian tools listed on Techjockey. Published starting prices on that site include ₹1,000 per month (SocietyKit), ₹120 per year (Paperbit) and ₹10 per user per month (Society Kingdom SMS) | USER listing, prices unverified |
| Unitify, Buildium | International property tools. Unitify publishes per-apartment pricing from free to $0.5 per apartment per month on its Base plan; Buildium lists an Essential plan from $62 per month | DOC for price pages; different market assumptions (cards, ACH) |

The two WhatsApp-native newcomers matter strategically: they show the idea is already being tried, and they will not be the last. Section 5 treats this honestly.

## 4. Workflow comparison, UX benchmarking, pricing and verified pain points

On paper the four reachable incumbents cover the same financial workflows. The gaps that remain are in how payments that did not come through a gateway are handled, how trust is built with residents and auditors, and how much of the product a small committee must learn. "Not described" below means the vendor page I read did not mention it. It does not mean the product lacks it.

### 4.1 Workflow comparison

| Workflow | MyGate | ADDA | NoBrokerHood | ApnaComplex |
| --- | --- | --- | --- | --- |
| Expense approval | Approval workflows on expense tracking (ADV) | Not described | Treasurer plus Secretary sign-off, budget caps that block vouchers (DOC) | Not described |
| Allocation and billing formulas | Maintenance rules set once; adjustments, arrears, interest (DOC) | Formula billing by area, fixed amount or custom parameter, per apartment type or slab (DOC) | Area, flat-rate, BHK, hybrid; "350+ formula variations" (ADV) | Not described |
| Versioned policy and per-run snapshot | Not described | Not described | Not described | Not described |
| Late fees | Interest on arrears (DOC) | Rules matched to bye-laws, applied automatically (DOC) | Simple or compound (DOC) | Not described |
| Payment instructions | In-app, payment link by SMS or email (vendor blog) | In-app UPI, cards, net banking | In-app, plus per-flat virtual account | Per-unit virtual account for NEFT and IMPS, plus separate card and net banking gateway |
| Verifying direct bank transfers | UTR cross-check against admin reports; AI statement upload (June 2026) | Not described in detail | Statement upload matched in bulk; unmatched to suspense ledger | Automatic through virtual account |
| Resident-reported payments (screenshot, cash, cheque) | Not described | Not described | Not described | Cheque and cash not mentioned on the gateway page |
| Receipts | Immediate digital receipts (vendor blog) | Instant digital receipts, dues cleared automatically | Instant digital receipt automation (ADV) | Automatic by email or SMS (ADV) |
| Overdue visibility | Dues and ageing reports, by bill plan (changelog) | Ageing and unit-level view, downloadable | Ageing list by flat | Not described |
| Reports and audit | Collection by income head, bulk statements (changelog) | 150+ reports, action log (ADV) | Trial balance, balance sheet, income and expenditure, day book, read-only login for external CA (DOC) | Reconciliation and double-entry modules (2010 blog) |
| Accounting export | Not described | GST-ready reports (ADV) | Tally XML or Excel with head mapping (DOC) | Not described |
| Resident onboarding and approval | Admin approves unregistered residents (changelog) | Not described | Not described | Not described |
| Committee handover | Vendor claims data is preserved across changeovers (ADV, via review-site text) | Not described | Not described | Not described |

**What the table says:** the strongest verified controls are NoBrokerHood's dual sign-off, budget caps and read-only CA login, and ApnaComplex's per-unit virtual account. **Nobody I could read describes versioned allocation policies with a stored snapshot per billing run, a separate state for resident-reported payments, or a structured committee handover.** Those are real candidates for differentiation, but "not described" is weak evidence; confirm in a demo before relying on it.

### 4.2 UX and usability benchmarking

I could not benchmark the interfaces. Step counts, navigation depth, performance and Android versus iOS differences need hands-on use, and I had no access. Reporting invented step counts would be worse than reporting none. Verified-by-text observations only:

- MyGate: a changelog describes simplified card entry and a redesigned transaction history, which suggests payment friction was real enough to fix (INF). Reviewers say the interface can feel cluttered and that full use needs a smartphone (USER).
- ApnaComplex: a collection page says each virtual account works for one unit only and describes no protection against a transfer to the wrong account (DOC, limitation). Reviewers call the UI complex (USER).
- NoBrokerHood: reviewers cite slow support and accounting issues in larger societies (USER, small samples).

**Action for you (one hour of work, high value):** request the free demos that NoBrokerHood and ApnaComplex offer, and ask MyGate and ADDA for sandbox access. Time each task below, and I will fold the results into section 5. CommunityOS's targets are in the last column.

| Task | Persona | CommunityOS target |
| --- | --- | --- |
| See this month's bill and pay it | Resident, non-technical | 2 taps from the WhatsApp message, no login |
| Report a cash or cheque payment | Resident | Under 60 seconds, 1 screen |
| Record an expense with a bill photo and send for approval | Treasurer | Under 90 seconds |
| Run a monthly billing cycle for 400 units | Treasurer | Preview, approve, issue in under 5 minutes of attention |
| Reconcile a bank statement of 300 lines | Treasurer | Under 10 minutes with clear exceptions |
| Answer "why is my bill this amount?" | Committee member | Open the invoice, see the policy version and line calculation |
| Hand over to a new treasurer | Outgoing and incoming | Under 30 minutes with a checklist |
| Explain a defaulter list to the AGM | Secretary | One exportable report |

These targets are design goals, not measurements.

### 4.3 Pricing analysis

| Vendor | What is public | Notes |
| --- | --- | --- |
| MyGate | No price card. Contact-sales. A platform fee on app payments since 15 October 2025; amount and payer not stated | Listing sites show a free version and per-feature models |
| ADDA | Three plans (Connect, Manage, Govern) with "pricing on request", priced by unit count. Claims zero convenience fee on UPI, cards and net banking | One blog estimated ₹4 to ₹10 per flat per month; unreliable |
| NoBrokerHood | No price. Free demo and a trial migration audit. Claims a zero convenience fee option | A vendor FAQ mentions tier-based pricing for a 100-flat complex without numbers |
| ApnaComplex | No price. Claims zero setup cost, no minimum balance and no member convenience charge on the collection gateway | One 2023 review says rates were 30 to 40 percent above rivals |
| Small Indian tools | Published entry prices on a listing site: ₹120 per year (Paperbit), ₹1,000 per month (SocietyKit), ₹10 per user per month (Society Kingdom SMS) | Different scope; mostly accounting and notices |

**Implications for CommunityOS pricing (INF, to be validated with 5 to 10 treasurers):** buyers see quote-based pricing and fee ambiguity as friction. A public per-unit price and a clear rule on who pays gateway fees would be a visible difference. A working hypothesis is ₹5 to ₹8 per unit per month with a per-association minimum, no ads, and no fee on residents. At 400 units and ₹6 that is about ₹2,400 a month per association. Section 13.6 shows that, at the assumed ₹0.15 to ₹0.50 per message, WhatsApp fees could take roughly 10 to 50 percent of that revenue before BSP fees, so unit economics hold only if message volume is designed, not left to grow.

### 4.4 Verified customer pain points

I separate problems that appear in more than one independent source from single complaints. "Independent" excludes a rival's marketing.

| Pain point | Status | Evidence |
| --- | --- | --- |
| Bank credits carry no flat identifier, so treasurers cannot match them | **Recurring, vendor-admitted** | ApnaComplex sales page says statements lack the flat number; MyGate admin help says payouts need UTR cross-checking; NoBrokerHood and MyGate built statement parsing and AI matching in response |
| Slow or weak customer support | **Recurring** | Multiple reviewers across NoBrokerHood (two sites) and ApnaComplex (two sources); small samples |
| Interface complexity for non-technical committee members and residents | **Recurring** | MyGate (GetApp summary), ApnaComplex (G2 and a third-party guide); the third-party guide is low quality |
| Residents must install and use an app; smartphone required | **Recurring but thin** | One MyGate summary plus a generic guide advising fallbacks for non-smartphone users |
| Ads or spam mixed with financial notices | **Reported by users, amplified by a rival** | A Capterra reviewer on MyGate; ADDA markets heavily against ads, so weigh as competitor-sourced |
| Accounting reliability at larger societies | **Plausible, thin** | Two NoBrokerHood review pages from one aggregator |
| High pricing | **Isolated** | One ApnaComplex review, 2023 |
| Difficult committee transitions | **Not verified** | Only a vendor claim of preserving data across changeovers |
| Poor absentee-owner handling | **Not verified** | No source found for any vendor |
| Unclear permissions and financial accountability | **Not verified directly**; NoBrokerHood's dual sign-off suggests demand | No complaints found, only features |

The two **Not verified** rows about handover and absentee owners are exactly where your brief hopes to differentiate. They are also where I have the least evidence. Interview treasurers before betting the roadmap on them.

## 5. Differentiation strategy, feature prioritisation and what to build, match or avoid

Be brutal about this: **none of your three headline ideas is differentiated by itself.** WhatsApp-first, reconciliation and a multi-mode allocation engine all exist in some form at an incumbent or a newcomer. The defensible position is a specific combination that incumbents' apps, built around gate security and resident installs, are structurally slow to copy: a ledger that explains itself, payments with honest evidence states, and a resident experience that needs no install.

### 5.1 Is each proposed differentiator real?

| Proposed idea | Verdict | Reasoning |
| --- | --- | --- |
| WhatsApp-first residents | **Partly** | NoBrokerHood advertises WhatsApp dispatch of bills and reminders (ADV). Torvi and Nandy are WhatsApp-native newcomers (ADV, unverified). A one-way notification is not a moat. A complete two-way loop (view bill, pay, report a payment, get a receipt, ask why) without an app, which works for absentee owners, is harder to copy and still unproven |
| Reconciliation and payment verification | **No, match it** | Per-flat virtual accounts, statement parsing and AI matching are documented at three incumbents |
| Flexible allocation (equal, area, fixed, percentage, weighted) | **No, match it** | ADDA and NoBrokerHood document formula billing. What no one I read describes is a versioned policy with a frozen eligibility snapshot per run |
| Versioned policies and explainable invoices | **Yes, but invisible at demo time** | Reduces disputes and AGM friction. Buyers will not ask for it, so it must be shown as "tap any amount to see why" |
| Resident-reported payment as a first-class state | **Yes, narrow** | No vendor page I read describes it. Easy to copy once seen, but valuable in societies that still collect by direct UPI, cheque and cash |
| Committee handover | **Unproven demand** | Only a vendor claim exists. Worth a light version (time-bound officer roles plus a checklist) |
| Absentee-owner handling | **Unproven demand, plausible** | No complaints found. MyGate tracks rental agreement expiry, which hints owners and tenants are separate concerns, but nobody documents owner-centric billing |
| No ads, no resident fees | **Not new** | ADDA already markets ad-free. It is a differentiator against MyGate only |
| Simplicity for small and mid-sized associations | **Partly** | ADDA has a small-to-mid page. Winning here means fewer concepts on screen, not fewer features in the database |

### 5.2 Feature by feature: problem, incumbents, friction, our answer, architecture needed

| Feature | How incumbents address it | Friction found | CommunityOS approach | Architecture it requires |
| --- | --- | --- | --- | --- |
| Bill explanation | Invoices with heads and formulas | Residents ask why amounts differ; not described as solved | Every line links to its policy version, inputs and arithmetic | Immutable invoice lines, versioned allocation policies, run snapshots (sections 10, 11) |
| Matching bank credits | Virtual accounts, statement parsing, AI matching | Credits lack flat identifiers; wrong-account transfers have no stated safeguard | Matching engine with ranked, explainable candidates; unmatched credits sit in a workbench, never silently guessed | Transaction evidence table, match proposals, suspense account, reversible allocations |
| Cash, cheque and direct UPI | Mostly gateway-centric | Direct payments are not described | Resident or treasurer reports; evidence attached; verification by an authorised person against statement | Payment claim, evidence and verification as separate records with a state machine |
| Resident access | Resident app | Install friction, smartphone dependency (USER) | Magic-link web pages plus WhatsApp conversation; PWA later | Tokenised resident sessions, channel abstraction, responsive Next.js |
| Owner and tenant | Roles on units; tenant tracking | Owner-centric billing not documented | Liable party, payer and contacts are distinct; absentee owners get statements | Party-unit relationships with validity periods; billing party on the invoice |
| Expense control | Dual sign-off and budget caps at NoBrokerHood | Not described elsewhere | Maker-checker with thresholds, attachments mandatory above a limit | Approval workflow module, immutable audit |
| Auditability | Read-only CA login at NoBrokerHood; action logs | Not described elsewhere | CA role, period locks, exportable audit pack | Append-only audit log, period close, export service |
| Handover | Not described | Not verified | Officer terms with start and end dates; handover checklist and frozen snapshot | Role assignments with effective dating, snapshot export |
| Communication cost and trust | Ads in some apps (USER) | Ads next to financial notices | Ad-free, WhatsApp utility templates only for billing | Notification service with category policy and budget limits |

### 5.3 Prioritised plan: build better, match, avoid

| Bucket | Items | Stage |
| --- | --- | --- |
| **Build better** | Explainable invoices; payment claim and evidence lifecycle; unmatched-credit workbench; WhatsApp full resident loop; absentee-owner statements; officer terms and handover | 2 to 5 |
| **Match (table stakes)** | Formula billing with late fees; online payments with zero or transparent fees; instant receipts; ageing and defaulter reports; statement import and matching; dual approval; CA read-only access; Tally export; per-flat virtual accounts as a later option | 2 to 5 (virtual accounts: after pilot) |
| **Defer** | Helpdesk lite, polls, document vault, amenity booking, meter-based utilities | After Stage 6 |
| **Deliberately avoid** | Visitor and gate management and hardware; domestic help attendance; marketplace, classifieds and ads; social feeds; becoming a payment aggregator; chasing 1,000+ features; cross-border payments | Not planned |

Why avoid gate management: it is MyGate's and ADDA's installed base advantage, needs hardware, guards and 24 hour support, and none of that helps a treasurer close the books. Associations can keep their existing gate app and use CommunityOS for money.

### 5.4 Positioning in one sentence

"The accounting and payments layer for associations: residents never install anything, every rupee on every bill can be explained, and every payment is either verified or honestly labelled as not yet." This is a hypothesis to test with treasurers, not a settled claim.

### 5.5 Architecture changes that came directly from the research

1. **Payment evidence is a first-class domain** with its own states (claim, evidence, verification, allocation), because incumbents document statement parsing and suspense ledgers but not claim handling.
2. **Bank statement import is built before gateway integration**, since every incumbent had to add it and it also serves societies that never use a gateway.
3. **Virtual accounts are modelled now** as a payment instrument type on a unit, even though they ship after the pilot.
4. **A suspense account in the journal** for credits not yet matched, mirroring NoBrokerHood's design and standard accounting practice.
5. **Maker-checker as a platform capability** (any action can require a second approver), not just for expenses.
6. **A CA / auditor role** with read-only access and downloadable audit packs.
7. **Tally-compatible export** as an early deliverable, because competitors list it as a retention feature.
8. **Billing party separate from contacts and occupants**, with effective dating.
9. **Per-tenant notification budgets and category policy**, because WhatsApp is now billed per delivered template.
10. **Policy versions and run snapshots** (already in the brief) elevated from nice-to-have to the core of the demo story.

## 6. Architecture style, module boundaries and extraction criteria

Use a **modular monolith with hexagonal modules and an internal transactional outbox**. One codebase, one database, one API deployment, and one worker deployment built from the same image. Modules own their tables and expose a small service interface; nothing reaches into another module's tables or internals.

### 6.1 Why this style fits

| Concern | Modular monolith | Microservices |
| --- | --- | --- |
| Financial consistency | An invoice, its journal entries and its outbox event commit in one database transaction | Needs sagas, compensation and reconciliation between services for the same guarantee |
| One developer | One repo, one deploy, one debugger, one log stream | A platform to build and operate before any product work |
| Cost | One API instance, one worker, one managed PostgreSQL | Several services, a broker, service discovery, tracing, more environments |
| Future split | Possible if boundaries are enforced from day one | Already split, but boundaries are often wrong when guessed early |
| Failure modes | Bad deploy takes down everything; mitigated by health checks and rollback | Partial failures, version skew, network faults |

The real risk of a monolith is boundary erosion, not scale. The mitigation is mechanical: import rules checked in CI, no shared ORM models across modules, and events for anything that crosses a boundary asynchronously.

### 6.2 Modules, what they own and what they may call

| Module | Owns (main tables) | Exposes | May call |
| --- | --- | --- | --- |
| platform | organizations, plans, subscriptions, feature\_flags, usage\_counters | Tenant provisioning, entitlement checks | none |
| association | associations, blocks, units, unit\_attributes, settings, bank\_accounts | Unit registry, settings, fiscal calendar | platform |
| people | parties, party\_contacts, unit\_relationships, invitations | Party lookup, relationship history, billing party resolution | association |
| access | users, identities, sessions, role\_assignments, permission grants | Authentication, authorisation checks, officer terms | people, association |
| ledger | accounts, journal\_entries, journal\_lines, fiscal\_periods, sequences | Post entries, close periods, trial balance, number allocation | association |
| expenses | expenses, expense\_lines, expense\_approvals, vendors | Create, approve, post expense | ledger, documents, access |
| allocation | policies, policy\_versions, allocation\_runs, allocation\_results | Compute and freeze allocations | association, people |
| billing | charge\_heads, billing\_runs, invoices, invoice\_lines, adjustments, credit\_notes | Issue, adjust, cancel invoices | allocation, ledger, people |
| payments | payment\_instruments, payment\_claims, evidence, verifications, payment\_allocations, receipts, refunds | Report, verify, allocate, reverse payments | billing, ledger, documents |
| reconciliation | bank\_statements, statement\_lines, match\_proposals | Import, propose matches, accept | payments, ledger |
| notifications | channels, templates, consents, messages, deliveries | Send by policy, record delivery | people (read), outbox |
| documents | files, file\_versions | Signed upload and download, PDF rendering | none |
| reporting | read models, report\_jobs | Run and export reports | read-only views over others |
| audit | audit\_events | Append and query | none (everyone writes to it) |
| integrations | webhook\_endpoints, api\_keys, inbound\_events | Inbound webhook intake, outbound subscriptions | payments, notifications |

### 6.3 How modules communicate

1. **Synchronous, in-process:** a module calls another module's public service (a Python class behind a protocol). Used when the caller needs an answer inside its own transaction, for example billing asking ledger to post journal lines.
2. **Asynchronous, via the outbox:** a module writes a domain event row in the same transaction as its state change. A relay publishes the event to handlers, which run as background jobs. Used for notifications, PDF generation, report refresh and anything that must not block or fail the financial transaction.
3. **Never:** reading or writing another module's tables, sharing ORM models across modules, or importing another module's internals.

The small set of identifiers every module needs (`association_id`, `unit_id`, `party_id`, `user_id`) forms a **shared kernel**. Foreign keys to those are allowed; foreign keys between other modules' tables are allowed only from the dependent module to the owner, and are listed in the data dictionary so extraction work can be planned.

Each module follows hexagonal layers: `domain` (entities and pure rules, no framework imports), `application` (use cases and unit of work), `adapters` (SQLAlchemy repositories, provider clients), and `api` (FastAPI routers and schemas). Financial calculations live only in `domain`, which makes them testable without a database.

```text
communityos/
  apps/
    api/            FastAPI app, middleware, dependency wiring
    worker/         job runner entrypoint
  modules/
    association/    domain/ application/ adapters/ api/
    people/
    access/
    ledger/
    allocation/
    billing/
    payments/
    reconciliation/
    expenses/
    notifications/
    documents/
    reporting/
    audit/
    platform/
  shared/           tenant context, money type, ids, outbox, errors
  migrations/       Alembic
  tests/            unit/ integration/ tenancy/ contract/ e2e/
web/                Next.js app (committee console, resident pages)
```

**Enforcement:** an import-linter contract in CI fails the build if a module imports another module's `domain`, `adapters` or `api`. A tenancy test (section 16) fails if any table with `association_id` lacks a row-level security policy.

### 6.4 What can be deployed independently later

| Candidate | Why it separates cleanly | Likely first extraction trigger |
| --- | --- | --- |
| Notification delivery worker | Already asynchronous, only needs outbox rows and provider credentials | WhatsApp throughput or provider outages affect the main worker pool |
| Document and PDF rendering | CPU heavy, stateless | PDF bursts on billing day slow the API or other jobs |
| Reporting | Read-only; can run on a replica | Heavy reports slow transactional queries |
| Webhook ingestion edge | Small, public, security sensitive | Need to isolate inbound traffic or scale independently |
| Tenant-dedicated stack | Same code, separate database | A customer contractually requires isolation |

The **financial core** (ledger, billing, payments, allocation) should stay together the longest. Splitting it creates exactly the distributed consistency problems this design avoids.

### 6.5 Conditions that justify extracting a module

Extract only when at least one of these is **measured**, not predicted, and a cheaper fix has failed:

- A module's load, deployment cadence or failure rate forces unrelated modules to be slowed or rolled back (for example, two production incidents traced to notification code).
- Different scaling shape: a module needs ten times the compute of the rest and cannot be isolated with a separate worker queue.
- A separate team owns it with a different release rhythm.
- A regulatory or contractual boundary requires separate data custody or isolation.
- A third party must integrate through a stable contract the monolith cannot keep stable.

### 6.6 How to evolve without a rewrite

1. Keep the boundaries clean from the first commit (import rules, no cross-module table access).
2. Version the internal event schemas like public APIs.
3. Run background workloads by queue name so a queue can move to its own deployment with a configuration change.
4. To extract a module, first run it as a separate process against the same database, then move its tables to its own schema, then to its own database, switching callers from in-process calls to HTTP or events one at a time (the strangler pattern).
5. Record each extraction decision as an ADR with the measurement that triggered it.

## 7. Multi-tenancy and tenant isolation

Use **one PostgreSQL database with a shared schema**, `association_id` on every tenant-owned row, and **row-level security (RLS)** as a backstop to application scoping. Add a `tenant_placement` table on day one so a tenant can later be routed to a dedicated database without changing application code. This is a hybrid-ready shared model, not a commitment to a hybrid deployment.

### 7.1 Options compared

| Criterion | Shared schema + RLS | Schema per tenant | Database per tenant |
| --- | --- | --- | --- |
| Isolation strength | Logical; relies on correct policies and a non-owner app role | Stronger namespace separation; same instance and role model | Strongest; separate credentials, backups, even separate hosts |
| Operational complexity | Lowest: one migration, one backup | Migrations run N times; catalog bloat grows with N; connection and search\_path handling | Highest: N databases, N migrations, N monitors, N restore procedures |
| Cost | Lowest | Low to medium | Highest at small tenant sizes |
| Per-tenant backup, restore, export | Requires tooling (export by `association_id`) | Easier with schema dumps | Native |
| Cross-tenant analytics for the platform | Simple | Awkward | Needs a warehouse |
| Noisy neighbour risk | Present; controlled with timeouts and quotas | Present | Minimal |
| Fit for 200 to 1,500 unit associations | Excellent: row counts per tenant are small | Overkill | Wasteful |
| Path to isolating one big customer | Move tenant by export and routing | Dump schema | Already isolated |

A single association generates modest data: a 1,000-unit association issuing 12 invoices a year with about 10 lines each produces roughly 120,000 invoice lines annually (INF, order of magnitude). Even 10,000 such associations are a few billion rows over several years in the largest tables. That is within reach of partitioning on one cluster and then sharding by tenant, but it is nowhere near the problem you have today.

**Recommendation for now:** shared schema with RLS. **Recommendation for scale:** keep the option of sharding by tenant (several clusters, each shared-schema) and of a dedicated database per enterprise customer, both through `tenant_placement`.

### 7.2 Defence in depth: how isolation is enforced

1. **Request context.** Every API path under a tenant carries the association: `/v1/associations/{association_id}/...`. The access token names the user; middleware loads that user's membership for the association; no membership means 404, not 403, so ids are not probed. The resolved `TenantContext(association_id, user_id, roles, request_id)` is placed in a context variable.
2. **Database session.** On each transaction start, the session executes `SET LOCAL app.association_id = '<uuid>'`. RLS policies use that setting. The application's database role is **not the table owner and does not have BYPASSRLS**, and tables use `FORCE ROW LEVEL SECURITY`. If the setting is missing, the policy evaluates to false and returns no rows.
3. **Schema constraints.** Cross-tenant references are impossible by construction: child tables use **composite foreign keys** that include `association_id`.
4. **Repositories.** Repository base classes accept only a tenant-scoped session and add `association_id` to every insert. A lint rule forbids raw `text()` SQL outside migrations and reporting views.
5. **Background jobs.** A job envelope always includes `association_id`. The worker sets the same session variable before running a handler. A job without a tenant fails closed. Platform-wide jobs run under a separate role, are listed explicitly, and write audit events.
6. **Object storage.** Keys begin with `assoc/{association_id}/`; downloads use short-lived signed URLs minted only after an authorisation check; buckets block public access.
7. **Cache and queues.** Every cache key and rate-limit key includes the association id. A shared helper builds keys so no developer composes them by hand.
8. **Integrations.** Inbound webhooks resolve the tenant from a per-endpoint secret or provider-side identifier, never from a field inside the payload. Outbound WhatsApp messages record the tenant on every message row.
9. **Observability.** Logs, traces and metrics carry `association_id`; error reports scrub personal data; one tenant's identifiers never appear in another tenant's views of the same dashboards.
10. **Support access.** Platform staff have no standing access to tenant data. A support grant is created by an association administrator (or by break-glass with two-person approval), expires within hours, and every read is audited.
11. **Tests.** A tenancy test suite (section 16) creates two associations and attempts every read and write path, every job and every file URL across the boundary. It also fails the build if a tenant table lacks an RLS policy or an `association_id` index.

```sql
-- Tenant table pattern (illustrative)
CREATE TABLE invoices (
  association_id uuid NOT NULL,
  id             uuid NOT NULL DEFAULT gen_random_uuid(),
  unit_id        uuid NOT NULL,
  total_paise    bigint NOT NULL CHECK (total_paise >= 0),
  PRIMARY KEY (association_id, id),
  FOREIGN KEY (association_id, unit_id) REFERENCES units (association_id, id)
);
ALTER TABLE invoices ENABLE ROW LEVEL SECURITY;
ALTER TABLE invoices FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON invoices
  USING (association_id = current_setting('app.association_id', true)::uuid)
  WITH CHECK (association_id = current_setting('app.association_id', true)::uuid);
```

### 7.3 People, users and multiple associations

- **`users`** are global login identities (verified phone number, optional email). One user can belong to many associations.
- **`memberships`** link a user to an association and carry the roles that apply there.
- **`parties`** are an association's own records about a person (owner, tenant, contact). The same human has separate party rows in each association, which keeps personal data from leaking across associations and lets each association correct its own records. A `user_id` on a party links the two once the person verifies.
- A **WhatsApp number shared by many associations** needs an explicit "which association?" disambiguation step when a resident belongs to more than one; the notification module stores the active conversation context.

### 7.4 Association configuration and hierarchy

- `associations` has typed columns for hot settings (fiscal year start, currency, timezone, late fee defaults) and a validated JSONB `settings` document for the rest, versioned in the audit log.
- `blocks` belong to an association; `units` belong to a block. Block-level operations are a scope on permissions and on expenses and policies, not a separate tenant.
- `organizations` sit above associations (nullable) for builders and facility managers, with their own roles that grant access to multiple associations. Not built in the MVP beyond the table and the role type.

### 7.5 Migration, scale and cost implications

- **Migrations:** one Alembic run for everyone, using expand-then-contract changes so old and new code can overlap during deploys.
- **Noisy neighbours:** statement timeouts, per-tenant job concurrency, per-tenant API rate limits, and separate queues for bulk billing runs.
- **Large tables:** `journal_lines`, `audit_events`, `messages` and `statement_lines` are candidates for partitioning (by `association_id` hash or by month) once they pass roughly 100 million rows. Do not partition earlier.
- **Moving a tenant out:** build an **association export** tool in Stage 1. It serves data portability, support, and the future move to a dedicated database.

## 8. Technology stack evaluation and final recommendation

Your proposed stack (Next.js, TypeScript, Tailwind, FastAPI, Pydantic, SQLAlchemy, PostgreSQL, Redis, Docker) is sound. I recommend keeping it, with three changes: **start without Redis and Celery** (use PostgreSQL as the queue), **use a typed OpenAPI client generated for the frontend**, and **choose React Native with Expo for the later native apps**. The reasoning follows.

### 8.1 Backend language and framework

| Option | Dev speed | Maintainability | Fit for this product | Verdict |
| --- | --- | --- | --- | --- |
| Python + FastAPI + Pydantic v2 + SQLAlchemy 2 | High for you (intermediate Python) | Good with typing, Alembic migrations | Strong: Decimal and integer money, good PDF, CSV, bank-statement parsing libraries, OpenAPI out of the box | **Choose** |
| Django + DRF | Very high: admin, auth, ORM, migrations included | Excellent conventions | Admin is useful for platform support; multi-tenancy with RLS needs care; opinionated | Credible alternative; choose if you want a built-in admin and fewer decisions |
| NestJS (TypeScript) | High if you are frontend-strong | Good | One language across stack; weaker finance and document tooling than Python | Reasonable, not better |
| Go or Java | Slower to start | Excellent at scale | Overkill now | Revisit only for a hot path |

FastAPI gives you request validation, async I/O and automatic OpenAPI. The cost is that you assemble more yourself (auth, admin, background jobs). That is acceptable because this architecture needs specific control over tenancy and transactions anyway. **Challenge to your choice:** Django would ship the first internal admin faster; FastAPI is still the better long-term fit for a pure API consumed by web, mobile and WhatsApp. If speed to pilot matters most, build the platform support console as a few FastAPI routes and a minimal Next.js page rather than adopting Django just for its admin.

### 8.2 Data and background infrastructure

| Concern | Choice | Reason | Defer |
| --- | --- | --- | --- |
| Primary database | PostgreSQL 16 or later (managed) | Transactions, constraints, RLS, JSONB, partitioning, mature tooling | Read replicas, partitioning |
| Queue | PostgreSQL-backed queue using `FOR UPDATE SKIP LOCKED` (library such as `procrastinate`, or a small in-house runner) | The transactional outbox and the queue share one transaction and one backup; no extra infrastructure | Redis-based queue, Celery |
| Cache and rate limiting | In-process plus database initially | Few users, low read pressure | **Redis**, added when rate limiting across several API instances or caching justifies it |
| Scheduler | A scheduler table plus a periodic job tick in the worker | Monthly billing, reminders, statement pulls | Cron-as-a-service |
| Search | PostgreSQL trigram and full text | Unit and resident lookup | OpenSearch |
| Object storage | S3-compatible (bills, receipts PDFs, statements, evidence photos) | Cheap, durable | CDN for public assets only |
| Message broker | None | Outbox plus queue is enough | RabbitMQ or Kafka only if you need cross-service streaming |

**Celery versus alternatives.** Celery is mature and well known, but it brings Redis or RabbitMQ, a separate result store, and well-documented pitfalls with retries and idempotency. A Postgres queue gives you exactly-once-enqueue with your business transaction, which is the property finance workflows need. Choose Celery (with Redis) later if you outgrow Postgres throughput. Sections 13.3 and 15.4 explain the thresholds.

### 8.3 Frontend

| Concern | Choice | Reason |
| --- | --- | --- |
| Framework | Next.js (App Router) with TypeScript | Your strength; server rendering for fast resident pages on weak mobile networks |
| Styling | Tailwind CSS with a small component library (shadcn/ui or Radix primitives) | Quick, consistent, accessible |
| Data access | Generated TypeScript client from the OpenAPI schema (e.g. `openapi-typescript` plus TanStack Query) | Single source of truth for API types; no hand-written fetch code drifting from the backend |
| Forms and validation | React Hook Form + Zod for UX only | Server remains authoritative |
| Tables and reports | TanStack Table; server-side pagination | Large unit lists |
| i18n | `next-intl` | English plus local languages |
| Auth in web | Backend-issued session via secure, httpOnly, SameSite cookies handled by a thin Next.js route layer | Avoid tokens in browser storage (section 12) |

No business rule lives in the frontend. The UI may format money, but all calculations and permission decisions come from the API.

### 8.4 Mobile (later)

| Option | Pros | Cons | Verdict |
| --- | --- | --- | --- |
| PWA first | Zero store friction, one codebase, installs from WhatsApp link, push on Android and on iOS from home-screen installs | Weaker push and background behaviour on iOS than native | **Phase 1 to 2** |
| React Native + Expo | Reuses TypeScript skills and the generated API client; OTA updates; native push | Two release channels to maintain | **Recommended native route** |
| Flutter | Good performance and UI | New language; cannot share types with the web | Only if hiring changes |
| Two native apps | Best platform fit | Triple the code, slow | No |

### 8.5 Platform and tooling

| Concern | Recommendation |
| --- | --- |
| Containers | Docker for local and production images; Docker Compose locally |
| Hosting (initial) | One managed container platform or a small VM pair in an India region, managed PostgreSQL with point-in-time recovery, S3-compatible object storage. Specific provider is decision D4 |
| IaC | Terraform or Pulumi once there is more than one environment |
| CI/CD | GitHub Actions: lint, type-check, tests, build image, deploy to staging, manual promote to production |
| Errors and APM | Sentry for errors; OpenTelemetry for traces and metrics to a hosted backend (Grafana Cloud or similar) |
| Secrets | Cloud secret manager; no secrets in images or repos |
| Migrations | Alembic with expand-contract discipline |
| PDF | HTML-to-PDF via a headless renderer in a worker (WeasyPrint is simpler; headless Chromium gives better fidelity for Indic scripts, test both) |
| WhatsApp | Meta Cloud API through a BSP initially, behind our provider interface (section 13) |
| Payments | One licensed gateway with direct settlement, behind our provider interface (section 11) |

### 8.6 What is essential for the MVP, and what is deferred

| MVP essential | Deferred |
| --- | --- |
| FastAPI, PostgreSQL with RLS, Alembic | Redis, Celery or any broker |
| Postgres queue and outbox | Kafka, RabbitMQ |
| Next.js committee console and resident pages | Native apps, push notifications |
| Object storage for documents | CDN, image processing pipeline |
| Sentry plus structured logs | Distributed tracing across services, full APM |
| GitHub Actions, one staging, one production | Blue-green and canary tooling |
| One payment gateway adapter, bank statement import | Additional gateways, virtual accounts |
| WhatsApp through a BSP | Direct Cloud API integration, multiple numbers |
| Basic role-based access with resource checks | Fine-grained policy engine (OPA or Cedar) |

## 9. Domain modules, identity and authorisation

Three design rules drive this section: a person is not a login, a role is not a flag, and nothing about ownership or office-holding is ever overwritten. Each is a dated record.

### 9.1 Additional modules the architecture needs

Beyond modules A to K in the brief, these are architecturally necessary.

| Module | Why it is needed | Stage |
| --- | --- | --- |
| Approvals (maker-checker) | One generic mechanism for expense approval, payment verification above a limit, invoice cancellation, credit notes, period close and role changes | 1 to 2 |
| Import and migration | Opening balances, unit registry and resident lists from Excel or Tally; dry-run and rollback | 1 to 2 |
| Fiscal periods | Open, closed and locked periods; blocks back-dated postings | 2 |
| Disputes | A resident disputes a charge; resolved only by credit note or adjustment | 3 to 5 |
| Vendors | Payees for expenses, with approvals and basic KYC fields | 2 |
| Consent and preferences | Opt-in and opt-out per channel and purpose | 4 |
| Support console | Time-limited, audited platform access to a tenant | 1 minimal |
| Data export | Association-wide export for portability and audit | 1 |
| Notification budgeting | Per-tenant message caps by category | 4 |

### 9.2 Parties, users and unit relationships

- **User:** a global login identity with a verified phone number (and optional email).
- **Party:** an association's record of a person or organisation (name, contacts, language). Created by the committee or by import, then linked to a user on verification.
- **Unit relationship:** `(unit, party, kind, share, valid_from, valid_to)`, where kind is one of `owner`, `tenant`, `occupant`, `authorised_contact`, `property_manager`. A unit can have several owners with shares, several contacts, and a history. Rows are ended, never edited or deleted.
- **Billing party:** the party or parties liable for a unit's invoices at a given date, resolved from relationships by a documented rule (default: the current primary owner; a tenant can be set as payer, and absentee owners remain liable and are notified).
- **Ownership change:** a transfer record ends one owner relationship and starts another on a stated date. The system produces a closing statement for the outgoing owner. Whether arrears follow the unit or the person is a bye-law question (open question 5 in section 2); the model supports both through the liable party on each invoice.

### 9.3 Resident onboarding and identity verification

1. The committee imports the unit registry with owner names and phone numbers, or enters them.
2. The system sends each owner a WhatsApp invitation (approved template) with a single-use link. Consent for WhatsApp messaging is captured at this step (section 13).
3. The resident opens the link, enters the same phone number, and receives a one-time code over WhatsApp, with SMS as a fallback. A correct code creates or links the `user`.
4. If the phone matches a pre-registered party, the account links automatically. If it does not, the resident submits a **unit claim** (unit number and relationship). The treasurer or secretary approves, with the claimant's name, phone and unit shown, and the approver is recorded.
5. Tenants are invited by the owner or by the committee; their access shows only what the association allows (by default their payment history and current invoice, not the owner's other details).

**Phone numbers are not identities.** Numbers are recycled and SIMs are swapped (M11). Therefore: sessions are device-bound refresh tokens; a change of registered number requires an OTP to the new number plus either an OTP to the old number or committee approval; high-risk actions (changing payout details, adding a new payer contact on a unit with dues, changing a number linked to an owner) trigger a notification to the old number and a delay before taking effect.

**Account recovery:** a user who loses access to their number follows a committee-assisted flow. The committee verifies the person offline and approves a re-link. Platform support never re-links without the association's approval.

### 9.4 Roles and permissions

Permissions are strings of the form `resource:action` (for example `expense:approve`, `payment:verify`, `invoice:issue`). **Roles are bundles of permissions.** Role assignments are dated and scoped:

`role_assignment(user, association, scope = association | block, scope_id, role, valid_from, valid_to, granted_by)`

Role templates (fixed at launch; association-defined custom roles later):

| Role | Scope | Typical permissions |
| --- | --- | --- |
| Platform administrator | Platform | Provision tenants, plans, feature flags. No standing tenant data access |
| Association administrator | Association | Settings, units, invitations, role assignments, run import |
| President | Association | View everything, approve high-value items, approve role changes |
| Secretary | Association | Records, notices, approve unit claims, approve expenses |
| Treasurer | Association or block | Create expenses, run billing, verify payments, reconcile, close periods |
| Committee member | Association or block | View finances, approve expenses within limits, view defaulters |
| Auditor or CA | Association | Read-only on ledger, reports and audit log, export audit pack |
| Property manager | Association or block | Operational tasks assigned by the committee |
| Owner | Own units | View and pay invoices, statements, report payments, manage contacts |
| Tenant | Own unit | View current invoices, pay, receipts, as allowed by the owner or committee |
| Resident (other) | Own unit | Announcements, helpdesk |

### 9.5 Resource-level rules and separation of duties

After the role check, resource rules apply. They are enforced in the application layer by one function, `authorize(context, action, resource)`, which denies by default.

| Rule | Example |
| --- | --- |
| Ownership by relationship | A resident can read invoice X only if they hold a current relationship to the invoice's unit or are its billing party |
| Scope | A block treasurer can verify payments only for units in their block |
| Maker is not checker | The creator of an expense cannot approve it. The person who submits a payment claim cannot verify it |
| Thresholds | Expenses above a configured amount need two approvers with distinct roles (for example Treasurer plus Secretary) |
| Time | Role assignments outside their valid dates grant nothing |
| State | A closed period rejects postings; an issued invoice rejects edits |
| Last administrator | The system refuses to remove the last active association administrator |

The **Approvals module** implements maker-checker once. An action requests approval with a hash of its payload; approvers sign off; the action executes only if the payload is unchanged. Every transition is an audit event.

### 9.6 Committee handover

Handover is a workflow, not a manual role edit:

1. The association administrator creates a new committee term with the incoming officers and a handover date.
2. A checklist runs: open approvals, pending payment verifications, unmatched credits, open disputes, bank signatory changes noted, current period status.
3. On the handover date, outgoing assignments end and incoming ones start, in a single audited transaction.
4. The system freezes a **handover snapshot** (trial balance, receivables by unit, open items, audit pack) and gives both parties read access.
5. Outgoing officers lose write access immediately and keep read access only if the committee chooses.

If the association has lost all administrators, recovery is a human process: the platform verifies the request offline against the association's registration documents and reinstates an administrator under a two-person support approval, with the committee notified.

## 10. Database design, ER diagram and financial integrity

The database is the financial source of truth. Money is an integer number of paise, every movement is a balanced double-entry journal entry, issued documents are immutable, and corrections are new records that point at what they correct. Everything else in this section follows from those four rules.

### 10.1 Conventions

| Convention | Rule |
| --- | --- |
| Identifiers | UUIDv7 (time-ordered) generated in the application; primary key is `(association_id, id)` on tenant tables |
| Money | `bigint` paise. No floats and no `numeric` in tables that hold balances. Percentages are stored as basis points (integer) or as exact rational pairs; any computed rupee amount is rounded once, by a named rule |
| Rounding | Allocations use the largest remainder method so that shares always sum exactly to the amount being allocated |
| Time | `timestamptz` in UTC; business dates (`due_date`, `entry_date`) are `date` in the association's timezone (Asia/Kolkata for all current tenants) |
| Deletion | No hard deletes on business data. Rows end (`valid_to`), cancel (new status plus a reversing record) or archive |
| Enumerations | `text` columns with `CHECK` constraints, so adding a state is a normal migration |
| Currency | INR only today. Assumption A7: no multi-currency column until a foreign tenant exists |

### 10.2 Core entities and their responsibilities

| Table | Responsibility | Key points |
| --- | --- | --- |
| `organizations` | Optional parent of associations (builder, facility manager) | Nullable FK from associations |
| `associations` | Tenant root: name, registration, fiscal year start, settings | `tenant_placement` row maps it to a database |
| `blocks`, `units` | Registry of buildings and flats, with attributes (area, BHK, floor, occupancy flag, parking count) | Unit attributes are effective-dated because area or occupancy can change |
| `parties` | Association's record of a person or entity | Per association, linked optionally to a global `users` row |
| `unit_relationships` | Owner, tenant, occupant, contact, manager of a unit over time | No overlap of the primary owner for one unit (exclusion constraint) |
| `users`, `identities`, `sessions` | Global login identity, verified phone and email, device sessions | Refresh tokens stored hashed |
| `memberships`, `role_assignments` | Which user holds which role, scope and dates | Terms of office |
| `accounts` | Chart of accounts per association (bank, cash, receivables, suspense, income heads, expense categories, funds, advances) | Seeded from a template per association |
| `journal_entries`, `journal_lines` | Immutable double-entry postings | Lines carry `unit_id`, `party_id`, `fund_id` dimensions; a deferred trigger enforces debits equal credits |
| `fiscal_periods` | Open, closed, locked | Posting to a closed period is rejected |
| `number_sequences` | Gap-free numbering per association, kind and financial year | Incremented in the issuing transaction |
| `vendors`, `expenses`, `expense_lines`, `approval_requests` | Spend, supporting documents, approvals | Approved expense posts to the journal |
| `allocation_policies`, `policy_versions` | Named policy and its immutable versions (rule definitions) | A version is frozen once used |
| `billing_runs`, `allocation_results` | A run references one policy version and stores per-unit inputs and result | The eligibility snapshot is stored with the run |
| `charge_heads` | Typed charges (maintenance, sinking fund, late fee, parking, one-time) | Maps to an income account and fund |
| `invoices`, `invoice_lines` | Issued bill per billing party and unit; each line points to its allocation result | Immutable after issue |
| `adjustments`, `credit_notes` | Corrections that reference an invoice or line | Post reversing or offsetting journal entries |
| `payment_instruments` | How a unit can pay: association UPI handle, gateway link, virtual account (later) | Effective-dated |
| `payment_claims` | Resident-reported payment: amount, date, reference, attachments | Not money; a claim |
| `transaction_evidence` | Immutable record from a gateway event, bank statement line, or manual entry | Unique dedupe key per source |
| `verifications` | Who or what confirmed an evidence record, by which method | Maker-checker aware |
| `payments` | Verified money received into a bank account or cash book | Created only after verification |
| `payment_allocations` | Application of a payment to invoice lines or to advance | Reversible via new rows |
| `receipts` | Numbered receipt for a payment, with PDF reference | Immutable |
| `payment_reversals` | Refunds, bounces, chargebacks | Post reversing journal entries |
| `bank_statements`, `statement_lines`, `match_proposals` | Uploaded statements, parsed lines, ranked match candidates | Accepting a proposal creates verification and allocation |
| `messages`, `message_deliveries`, `consents`, `templates` | Outbound and inbound communication state and consent | Never a source of financial truth |
| `outbox_events`, `jobs`, `inbound_events`, `idempotency_keys` | Reliable async work and duplicate protection | Same database, same transaction |
| `audit_events` | Append-only business audit trail | Insert-only role grants |
| `files` | Document and image metadata with object keys | Content hash stored |

### 10.3 Entity relationship diagram

The diagram shows the core financial and identity model. Operational tables (jobs, idempotency keys, templates) are omitted for readability.

```mermaid
erDiagram
  ORGANIZATION ||--o{ ASSOCIATION : owns
  ASSOCIATION ||--o{ BLOCK : has
  BLOCK ||--o{ UNIT : contains
  ASSOCIATION ||--o{ PARTY : records
  UNIT ||--o{ UNIT_RELATIONSHIP : has
  PARTY ||--o{ UNIT_RELATIONSHIP : holds
  PARTY |o--o| USER : linked_to
  USER ||--o{ MEMBERSHIP : joins
  ASSOCIATION ||--o{ MEMBERSHIP : grants
  MEMBERSHIP ||--o{ ROLE_ASSIGNMENT : holds
  ASSOCIATION ||--o{ ACCOUNT : chart_of
  JOURNAL_ENTRY ||--|{ JOURNAL_LINE : contains
  ACCOUNT ||--o{ JOURNAL_LINE : posted_to
  UNIT |o--o{ JOURNAL_LINE : dimension
  VENDOR ||--o{ EXPENSE : paid_for
  EXPENSE ||--|{ EXPENSE_LINE : has
  EXPENSE ||--o{ APPROVAL_REQUEST : needs
  EXPENSE |o--o| JOURNAL_ENTRY : posts
  ALLOCATION_POLICY ||--|{ POLICY_VERSION : versioned_as
  BILLING_RUN }o--|| POLICY_VERSION : uses
  BILLING_RUN ||--o{ ALLOCATION_RESULT : produces
  UNIT ||--o{ ALLOCATION_RESULT : charged_in
  BILLING_RUN ||--o{ INVOICE : generates
  UNIT ||--o{ INVOICE : billed_for
  PARTY ||--o{ INVOICE : liable_for
  INVOICE ||--|{ INVOICE_LINE : has
  ALLOCATION_RESULT ||--o{ INVOICE_LINE : explains
  INVOICE ||--o{ ADJUSTMENT : corrected_by
  PAYMENT_CLAIM }o--o| PAYMENT : may_become
  TRANSACTION_EVIDENCE ||--o{ VERIFICATION : checked_by
  VERIFICATION ||--o| PAYMENT : confirms
  PAYMENT ||--o{ PAYMENT_ALLOCATION : applied_as
  INVOICE_LINE |o--o{ PAYMENT_ALLOCATION : receives
  PAYMENT ||--o| RECEIPT : evidenced_by
  PAYMENT ||--o{ PAYMENT_REVERSAL : reversed_by
  PAYMENT ||--|| JOURNAL_ENTRY : posts
  BANK_STATEMENT ||--o{ STATEMENT_LINE : contains
  STATEMENT_LINE ||--o{ MATCH_PROPOSAL : suggests
  STATEMENT_LINE |o--o| TRANSACTION_EVIDENCE : becomes
  PARTY ||--o{ CONSENT : gives
  PARTY ||--o{ MESSAGE : receives
  MESSAGE ||--o{ MESSAGE_DELIVERY : attempts
  ASSOCIATION ||--o{ AUDIT_EVENT : records
  ASSOCIATION ||--o{ OUTBOX_EVENT : emits
  UNIT {
    uuid association_id PK
    uuid id PK
    uuid block_id FK
    text unit_no
    int area_sqft
    text status
  }
  INVOICE {
    uuid association_id PK
    uuid id PK
    uuid unit_id FK
    uuid billing_party_id FK
    uuid billing_run_id FK
    text number UK
    bigint total_paise
    text status
    date due_date
    timestamptz issued_at
  }
  INVOICE_LINE {
    uuid id PK
    uuid invoice_id FK
    uuid charge_head_id FK
    uuid allocation_result_id FK
    bigint amount_paise
  }
  JOURNAL_LINE {
    uuid id PK
    uuid entry_id FK
    uuid account_id FK
    uuid unit_id FK
    bigint debit_paise
    bigint credit_paise
  }
  TRANSACTION_EVIDENCE {
    uuid id PK
    text source
    text external_ref UK
    bigint amount_paise
    date value_date
    jsonb raw
  }
  PAYMENT {
    uuid id PK
    uuid bank_account_id FK
    bigint amount_paise
    date received_on
    text status
  }
  POLICY_VERSION {
    uuid id PK
    uuid policy_id FK
    int version
    jsonb rules
    timestamptz frozen_at
  }
```

### 10.4 How financial consistency is maintained

1. **One transaction per business fact.** Issuing an invoice inserts the invoice and lines, allocates the invoice number, posts the journal entry and writes the outbox events in one database transaction. Either all exist or none.
2. **Balanced journal by construction.** A deferred constraint trigger checks that the sum of debits equals the sum of credits for every entry at commit. Application bugs cannot persist an unbalanced entry.
3. **Append-only history.** `journal_lines`, `transaction_evidence`, `audit_events`, `receipts` and issued invoices reject UPDATE and DELETE through triggers and revoked privileges. Corrections are new rows: reversal entries, credit notes, adjustments, reversed payments.
4. **State machines with guards.** Invoices, payments, claims, expenses and billing runs have explicit transition tables enforced in the domain layer and by `CHECK` constraints; illegal transitions raise.
5. **Idempotency everywhere money moves.** A client idempotency key table (scope, key, request hash, stored response) covers write APIs. Webhooks and statement lines dedupe on `(source, external_ref)`.
6. **Period locks.** Closing a period freezes postings dated inside it; late corrections post into the current period with a reference.
7. **Invariant checks.** A nightly job and a post-billing job verify: per-unit receivable balance in the journal equals the sum of outstanding invoice amounts; the bank account balance in the journal equals the sum of verified payments less reversals and payouts; no journal entry is unbalanced; no evidence is allocated twice. Violations raise an alert and block period close.
8. **Derived balances.** Outstanding amount is derived from the journal and allocations. A cached `outstanding_paise` column on invoices is permitted only if updated in the same transaction and covered by the invariant job.
9. **Notifications cannot affect money.** Messaging runs from the outbox. A failed WhatsApp send changes only `message_deliveries`; the invoice and ledger are already committed.

### 10.5 Indexing strategy

| Pattern | Index |
| --- | --- |
| Tenant scoping | Leading `association_id` on every composite index; PK is `(association_id, id)` |
| Open receivables | Partial index on `invoices (association_id, unit_id) WHERE outstanding_paise > 0` |
| Overdue scan | `(association_id, due_date) WHERE status = 'issued'` |
| Dedupe | Unique `(association_id, source, external_ref)` on `transaction_evidence`; unique `(provider, event_id)` on `inbound_events` |
| Statement matching | `(association_id, value_date, amount_paise)` on `statement_lines` and on `payments` |
| Unit ledger | `(association_id, unit_id, entry_date)` on `journal_lines` |
| Queue | `(run_at) WHERE status = 'queued'` on `jobs` using `SKIP LOCKED` |
| Large append-only | BRIN on time columns; partition later |
| Search | `pg_trgm` GIN on party name and unit number only |

### 10.6 Constraints worth stating explicitly

- Composite foreign keys carry `association_id` (section 7).
- An `EXCLUDE USING gist` constraint prevents overlapping primary-owner relationships for a unit.
- `CHECK` that a journal line has exactly one of debit or credit positive.
- `CHECK` that a policy version cannot change after `frozen_at` (enforced by trigger).
- `UNIQUE (association_id, kind, fiscal_year, number)` on documents that need serial numbers.
- A payment allocation total can never exceed its payment's amount (checked in the domain and by a deferred constraint).

### 10.7 Audit, migrations and retention

- **Audit:** two layers. The application writes `audit_events` for business actions (actor, role used, action, entity, reason, request id, source IP, before and after for non-financial changes). The database blocks mutation of financial tables. In Stage 5 add a per-association hash chain on audit events for tamper evidence.
- **Migrations:** Alembic, expand-then-contract, backfills as jobs, lock timeouts on DDL, a CI step that applies migrations to a copy of the previous release's schema and runs the full test suite, and no destructive change in the same release as the code that stops using the column.
- **Retention (assumption, confirm with a CA and lawyer):** financial records kept at least eight years after the financial year closes; messages 24 months; evidence files with the ledger; audit with the ledger; personal data not required for the ledger is erased or pseudonymised on valid request once retention allows. Align DPDP erasure with these legal retention needs through a documented legal-basis table.

## 11. Allocation, billing, payment and reconciliation design

This is the part of the product where a bug costs a committee real money and trust, so it is designed as a pure, deterministic calculation core with a thin shell around it.

### 11.1 Allocation engine: a rule model, not seven code paths

The brief lists seven allocation modes (equal, area-based, BHK-based, floor-based, occupancy-based, custom weights, mixed). Seven hand-written modes will drift. Every mode is the same computation with different inputs, so the engine is one function over a declarative policy.

**Model.** A policy version contains an ordered list of charge components. Each component has:

| Field | Meaning |
| --- | --- |
| `pool` | What is being recovered: a fixed total (for example a quarterly lift AMC), or a per-unit rate |
| `eligibility` | A predicate over unit attributes (block, floor range, occupancy, has\_parking, unit type), so "only Tower B pays for Tower B lift" is data, not code |
| `basis` | How shares are weighted: `equal`, `attribute(area_sqft)`, `attribute(bhk)`, `table(bhk -> weight)`, `manual(weight per unit)` |
| `multipliers` | Optional adjustments, such as vacant units pay 50 percent, ground floor exempt from lift |
| `rounding` | `largest_remainder` to the paisa, with a deterministic tie break (unit id order) |
| `caps_floors` | Minimum or maximum per unit |
| `head` | The charge head and income account the result posts to |

The seven named modes become templates that generate this rule structure. Mixed mode is simply several components in one policy, which is the real committee need (a flat rate plus an area-based sinking fund plus a parking fee).

**Properties the engine must have, each covered by property-based tests:**

- Pure function: `allocate(policy_version, unit_snapshot, period, pool_amounts) -> results`. No database access inside the calculation.
- Shares of a pool sum exactly to the pool in paise.
- Same inputs produce byte-identical outputs (determinism), so a run can be re-verified years later.
- Monotonic where it should be: with an area basis, a larger flat never pays less than a smaller one in the same eligibility group.
- Every result carries an explanation record (inputs used, formula, rounding adjustment) that the invoice line can render in plain language. This feeds the explainable-invoice positioning (section 5.4).

**Versioning and snapshots.**

1. A policy version is immutable once any billing run uses it. Changing a rule creates version N+1 with an effective-from period.
2. A billing run stores a snapshot of the eligibility inputs (area, occupancy, block, parking, status) per unit at run time, so a later change to a flat's attributes cannot alter what was billed.
3. Dry run first: every run starts as a preview with totals, per-unit amounts and a diff against the previous period (units whose amount changed and why). Issuing requires approval by a second officer (maker-checker, section 9).
4. Re-running the same period after an error creates a new run that supersedes the old; invoices from the superseded run are credited, not edited.

**Expense-driven allocation.** Where a pool comes from actual approved expenses (for example monthly electricity split by area), the run references the expense ids it consumed. An expense can be consumed by only one run per component (unique constraint) to prevent double recovery.

### 11.2 Billing and invoices

- **Billing party:** the invoice is addressed to the current billing party for the unit as of the period (usually the owner, or the tenant if the policy says so). The responsible party at issue time is stored on the invoice and never silently changed.
- **Numbering:** gap-free per association, per kind, per financial year, drawn from `number_sequences` inside the issuing transaction. Voided numbers are retained and marked, not reused. This is a hard requirement for audit and is why issuing is serialised per association (acceptable: invoice issuance is a batch operation, not a hot path).
- **Charges after issue:** late fees, interest and one-time charges are separate invoice lines or separate invoices generated by a rule, not edits to an existing invoice.
- **Late fee and interest rules:** configured per association (flat, percent per month, grace days, simple not compounding by default). Computed by a scheduled job and shown with the working. Waivers are adjustments requiring approval and a reason.
- **Corrections:** a credit note or a debit adjustment referencing the original invoice and line, each with reason code, approver and journal posting. Never an update.
- **Documents:** invoice and receipt PDFs are rendered deterministically from stored data, stored with a content hash, and regenerable. GST handling is a configuration area that needs a CA's input (open decision O6); the model carries tax lines on invoice lines from day one so it can be switched on without a schema change.

### 11.3 Payment model: claim, evidence, verification, allocation

The most common failure in this domain is treating "a resident said they paid" as "the money arrived". The model separates four facts that have different owners and different trust:

| Stage | Meaning | Created by | Affects ledger? |
| --- | --- | --- | --- |
| Claim | Resident reports a payment (amount, date, reference, screenshot) | Resident or officer on behalf | No |
| Evidence | Immutable record that something happened: gateway event, bank statement line, cash book entry | System import or authorised officer | No |
| Verification | A person or a rule confirms that evidence corresponds to money in the association's account | Treasurer, automatic rule, or maker-checker pair | Yes: creates the payment and journal entry |
| Allocation | The verified payment is applied to specific invoices or held as advance | Allocation rule or treasurer | Yes: reduces receivable, updates outstanding |

Statuses visible to residents and officers are derived from these stages: *Reported*, *Awaiting verification*, *Verified*, *Applied to INV-0042*, *Held as advance*, *Rejected (reason)*. A resident is never told "paid" until verification. This is the honest-states differentiator and it costs almost nothing extra in the schema.

**Sources of evidence, in order of trust:**

1. Gateway webhook with verified signature and a matching order created by CommunityOS (strong: the unit and invoice are known from the order).
2. Bank statement line (CSV, and later account aggregator or bank API) matched to a claim, an invoice, or a unit.
3. Officer-entered cash or cheque receipts (maker-checker above a threshold; cheque has a separate *deposited / cleared / bounced* lifecycle).
4. Resident claim with screenshot (never sufficient alone).

### 11.4 Reconciliation engine

Reconciliation is table stakes in this market (section 3: NoBrokerHood, ApnaComplex, MyGate and ADDA all advertise it), so the aim is not novelty but being right and explainable on messy Indian bank data.

**Pipeline for a statement import:**

1. **Ingest:** upload CSV or PDF-derived CSV, store the original file and hash, reject exact duplicate files, create `statement_lines` with a normalised amount, direction, value date and raw narration.
2. **Parse narration:** extract UPI reference (12-digit RRN), VPA, IMPS or NEFT reference, cheque number, and any unit token (for example `A-402`). Bank-specific parsers are plugins with sample-based tests; unknown formats fall back to manual column mapping saved per association.
3. **Candidate generation:** for each credit line, find open invoices and pending claims where unit token, amount, date window or reference match.
4. **Scoring:** deterministic weighted score with named reasons (exact amount, unit token present, reference equals claim reference, date within window, sender name similarity). No opaque model in v1.
5. **Decision bands:** high-confidence matches are auto-proposed and can be auto-verified only if the association enabled that and the amount is below its limit; medium go to a review queue with the reasons displayed; low or none go to *unidentified credits*.
6. **Unidentified credits** post to the suspense account. They stay visible on the dashboard with an age counter until resolved. Nothing disappears.
7. **Apply:** accepting a match creates the verification, payment, journal entry and allocation in one transaction.
8. **Learning without magic:** accepted manual matches create remembered rules (this VPA belongs to this unit) that the treasurer can see and disable.

**Edge cases the engine and tests must cover:**

| Case | Behaviour |
| --- | --- |
| One payment covers several invoices or several units (one owner, two flats) | Split allocation using the configured settlement order; remainder to advance |
| Partial payment | Apply per settlement order; invoice shows part-paid with remaining |
| Overpayment | Remainder held as unit advance, auto-applied to the next invoice if the policy allows, refundable only via an approved refund |
| Duplicate payment (same reference twice) | Second evidence rejected by dedupe; if genuinely two transfers, both accepted and the surplus becomes advance |
| Wrong amount versus claim | Proposal flagged with the difference; treasurer decides |
| Payment from a third party (relative, tenant's employer) | Matches on reference and amount; payer name is recorded but not required to match |
| Bounced cheque | Reversal posts the opposite entry, reinstates the receivable, optionally adds a bounce charge |
| Refund or chargeback | Reversal record, reversing journal entry, receipt voided with a pointer to the reversal |
| Late statement for a closed period | Posts into the current period with reference to the original date |
| Payment before invoice (advance) | Held as advance, applied when the invoice is issued |
| Currency or decimal oddities in CSVs | Parsed to integer paise with strict validation; any row failing validation is reported, never skipped silently |

### 11.5 Default settlement order

When a payment does not name what it pays, the order below applies. It is a per-association setting; this is the proposed default (assumption A9, confirm with committees).

1. Oldest invoice first (by due date).
2. Within an invoice: late fees and interest, then arrears components, then current maintenance, then sinking or corpus fund, then other charges.
3. Any remainder becomes advance.

The order is stored on the policy version used by the payment allocation job and recorded on every allocation, so a resident disputing how a payment was applied can be shown the rule.

### 11.6 Gateway integration boundary

- CommunityOS creates an order tied to the invoice and unit, redirects or deep links to the gateway checkout, and receives a signed webhook. It does not touch funds (decision D5, section 1).
- Settlement goes directly to the association's bank account under the gateway's own merchant onboarding for that association. Whether this requires a separate gateway merchant account per association is an open decision (O2) that depends on the chosen provider's marketplace or sub-merchant model and on the RBI payment aggregator rules (section 14 and sources).
- Convenience fees are shown before payment and recorded as separate evidence lines so the net credited amount reconciles to the bank.
- Webhook handling: verify signature, dedupe on event id, persist raw payload, return 2xx quickly, process through the outbox. A missed webhook is repaired by a scheduled poll of orders in a non-terminal state.
- A provider interface (`create_order`, `fetch_order`, `refund`, `verify_webhook`) keeps the first provider replaceable. The first integration is built against the interface plus a fake provider used in all tests.

## 12. API design and mobile readiness

The API is the product boundary. The Next.js web app, the future Android and iOS apps, the WhatsApp worker, and any later third-party integration are all clients of the same versioned HTTP API. Nothing in the web app reads the database directly.

### 12.1 Style: REST with OpenAPI, not GraphQL

| Criterion | REST + OpenAPI | GraphQL |
| --- | --- | --- |
| Fit for this domain | Resource and command oriented (invoices, payments, runs); few deeply nested reads | Strong when many clients need flexible nested reads |
| Authorisation | Check per endpoint, simple to audit | Per field and per resolver; easier to leak through nested paths |
| Caching and rate limits | Straightforward by route | Harder; query cost analysis needed |
| Idempotency for money writes | Natural with a header | Possible, but unusual and error prone |
| Tooling for a small team | FastAPI generates the schema; TypeScript and Kotlin/Swift clients generated from it | More moving parts (schema, dataloaders, N+1 control) |
| Mobile bandwidth control | Sparse fields and purpose-built summary endpoints | Native strength |

**Decision:** REST with a generated OpenAPI 3.1 contract. Screens that need aggregated data (the treasurer dashboard, the resident home) get dedicated read endpoints (`GET /v1/me/home`, `GET /v1/associations/{id}/dashboard`) rather than a generic query language. Revisit GraphQL only if three or more distinct clients demonstrably struggle with over- or under-fetching. This is ADR 8.

### 12.2 Conventions

- **Base path and versioning:** `/v1/...`. A new major version only for breaking changes; additive changes (new optional fields, new endpoints, new enum values documented as extensible) stay in v1. Clients must ignore unknown fields. A deprecation window of at least six months applies once mobile apps exist, because app store updates are slow.
- **Resource shape:** plural nouns, tenant in the path for tenant resources: `/v1/associations/{association_id}/invoices/{invoice_id}`. The path tenant is cross-checked against the token's allowed memberships and against the row-level security context.
- **Commands for non-CRUD actions:** `POST .../billing-runs/{id}:approve`, `POST .../payments/{id}:reverse`. State transitions are explicit endpoints, not PATCH on a status field.
- **Money in JSON:** `{ "amount_paise": 125000, "currency": "INR" }`. Integers only. Display formatting is the client's job.
- **Dates:** ISO 8601; business dates as `YYYY-MM-DD`, instants in UTC with `Z`.
- **Pagination:** cursor-based (`?limit=50&cursor=...`) with a stable sort including the id as a tiebreaker. Offset pagination is not offered on large collections (invoices, ledger lines, messages).
- **Filtering and sorting:** explicit allow-listed parameters per endpoint; no free-form filter expressions.
- **Error format:** RFC 9457 `application/problem+json` with `type`, `title`, `status`, `detail`, `code` (stable machine-readable), `request_id`, and `errors[]` for field-level validation. Messages for residents are localised on the client from `code`, not from server strings.
- **Request ids:** every response carries `X-Request-Id`; clients send it in bug reports.
- **Concurrency:** mutable resources return an `ETag`; updates require `If-Match` and return 412 on conflict. This prevents two officers silently overwriting each other.

### 12.3 Idempotency

All POST endpoints that create money or messages require an `Idempotency-Key` header (client-generated UUID).

1. The server stores `(association_id, user_id, key, request_hash, response, status)` for 24 hours minimum (72 for payment endpoints).
2. Same key and same hash returns the stored response. Same key with a different hash returns 422 `idempotency_key_reuse`.
3. A request in flight under the same key returns 409 with `Retry-After`.
4. Mobile clients create the key when the user taps *Pay* or *Submit*, persist it locally, and reuse it on retry, so a flaky network can never double submit.

### 12.4 Authentication, sessions and tokens

| Client | Mechanism |
| --- | --- |
| Web (Next.js) | Short-lived access token (10 to 15 minutes) in an `HttpOnly`, `Secure`, `SameSite=Lax` cookie set by the server, plus a rotating refresh token in a separate `HttpOnly` cookie scoped to the refresh path. CSRF protection via double-submit token on state-changing requests. No tokens in `localStorage` |
| Mobile (later) | Same API, access token in memory, refresh token in the platform secure store (Keychain, Keystore), refresh rotation with reuse detection, device binding via a device id registered at login |
| WhatsApp worker | Service identity (client credentials) with a narrow scope; acts for a resident only through a verified phone-to-party binding and only for the allowed intents (view dues, get payment link, report payment) |
| Third parties (later) | Per-association API keys or OAuth client credentials with scopes, hashed at rest, individually revocable, with their own rate limits |

- **Login:** phone number plus OTP as the primary method (residents), optional passkey or password for officers, mandatory second factor for treasurer and admin roles from the first release (section 14).
- **Refresh rotation:** each refresh token is single use. Reuse of an old refresh token revokes the whole session family and raises a security event.
- **Session visibility:** users can list devices and revoke sessions. Officers' role changes revoke their sessions so new permissions apply immediately.
- **Token claims are minimal:** user id, session id, expiry. Memberships and permissions are looked up per request (cached briefly) so revocation is not delayed until token expiry.

### 12.5 Rate limiting and abuse control

- Per-IP and per-account limits at the edge, plus stricter application limits on OTP send (per phone, per hour, per day), OTP verify attempts, login, payment initiation, and file upload.
- Limits keyed on `(association_id, user_id)` for authenticated routes so one noisy tenant cannot exhaust shared capacity.
- Response headers expose the limit and reset. Limits live in PostgreSQL or an in-process token bucket at first; Redis only appears when measured need appears (ADR 4).

### 12.6 File uploads

Uploads (expense bills, payment screenshots, statements) use pre-signed URLs to the object store.

1. Client requests an upload slot with declared type and size; server returns a pre-signed URL restricted to that key, size and content type, valid for minutes.
2. After upload the client confirms; a worker verifies size and magic bytes, scans (antivirus scan in Stage 3), strips image metadata, generates a thumbnail, and only then marks the file usable.
3. Downloads use short-lived signed URLs after an authorisation check. Buckets are private, and object keys include the tenant prefix.

### 12.7 Notifications and offline behaviour

- **Push (mobile):** FCM for Android and APNs for iOS behind the same channel abstraction as WhatsApp (section 13). Push payloads carry an event id and a deep link, not financial detail, because lock screens are public.
- **Offline:** the resident app caches the last-fetched home, invoices and receipts read-only with a visible *as of* timestamp. Writes that matter (submit a claim, upload proof) go into a local outbox with idempotency keys and sync on reconnect. Treasurer workflows (approvals, reconciliation) require connectivity; offline approval of money is explicitly out of scope.
- **Sync model:** no custom sync protocol. Cursor-based list endpoints plus `updated_since` filters on resident-facing resources are enough.
- **PWA first:** the first mobile experience is the Next.js app as an installable PWA (manifest, service worker for shell caching, web push on Android and on iOS 16.4+ when installed). Native apps start only when a measured need exists, such as reliable iOS push, camera-first flows, or biometric unlock (decision D9, section 1).

### 12.8 How each client uses the API

| Client | Typical calls | Notes |
| --- | --- | --- |
| Web admin | Billing runs, approvals, reconciliation queue, expense approval, reports | Heavy on lists and commands; server-side rendering for first paint, client queries after |
| Resident web / PWA | `GET /v1/me/home`, invoices, `POST .../payment-claims`, receipts download | Mobile-first layout, tiny payloads, low-bandwidth friendly |
| Android / iOS (later) | Same as resident PWA plus device registration `POST /v1/me/devices`, push tokens | Contract tested against the same OpenAPI file in CI |
| WhatsApp worker | `GET /v1/internal/residents:lookup-by-phone`, `GET .../dues`, `POST .../payment-links`, `POST .../payment-claims` | Internal scope, every call audited with channel = whatsapp |
| Third party (later) | Read invoices and payments, webhooks out | API keys, scopes, per-tenant limits, signed outbound webhooks with replay protection |

### 12.9 Example: resident reports a payment

```http
POST /v1/associations/6f1c.../payment-claims
Idempotency-Key: 0b8e4b9c-3f5a-4d7e-9b52-6c1f2f6f0a11
Content-Type: application/json

{
  "unit_id": "a2d9...",
  "amount": { "amount_paise": 350000, "currency": "INR" },
  "paid_on": "2026-11-05",
  "method": "upi",
  "reference": "431209876543",
  "invoice_ids": ["e771..."],
  "attachment_file_ids": ["f09a..."]
}
```

```http
HTTP/1.1 201 Created
ETag: "1"

{
  "id": "c4b7...",
  "status": "awaiting_verification",
  "status_label_key": "claim.awaiting_verification",
  "matched_evidence_id": null,
  "created_at": "2026-11-06T04:21:09Z"
}
```

The response says *awaiting verification*, never *paid*. A later bank statement import that matches the reference moves the claim to *verified* and *applied*, and the resident receives the receipt.

### 12.10 Backend for frontend (BFF)

A separate BFF layer is **not recommended now**. Next.js server components already give the web app a server-side composition layer, and the dedicated summary endpoints cover the mobile needs. A BFF becomes justified only if native apps need response shapes that conflict with the web, or if aggregation across several modules starts to cause latency that endpoint design cannot fix. Record that trigger in the ADR and revisit at Stage 6.

## 13. Asynchronous processing, outbox and WhatsApp architecture

### 13.1 What must be asynchronous

| Work | Why async | Latency target |
| --- | --- | --- |
| Billing run calculation and invoice generation | Hundreds to thousands of units, PDF rendering | Minutes, with progress visible |
| Invoice, receipt and statement PDFs | CPU and I/O | Seconds |
| WhatsApp, SMS, email, push sends | Third-party calls, rate limits, retries | Seconds to minutes |
| Gateway webhook processing | Must acknowledge fast, then process | Ack under 1 second, processing within seconds |
| Bank statement parsing and matching | Large files, many candidate comparisons | Under a minute for typical files |
| Reminders, late fee runs, nightly invariant checks | Scheduled | Scheduled |
| Report exports | Large queries | Minutes |
| Data export and erasure requests | Long and sensitive | Hours, tracked |

Everything else (create a claim, approve an expense, view a ledger) stays synchronous.

### 13.2 Transactional outbox

The core reliability pattern. When a business fact commits, the events that follow from it are written to `outbox_events` in the same database transaction. A separate dispatcher reads committed events and hands them to handlers.

1. Domain code appends an event (`invoice.issued`, `payment.verified`, `claim.submitted`, `billing_run.completed`) inside the transaction that changed the state.
2. The dispatcher polls with `SELECT ... FOR UPDATE SKIP LOCKED` ordered by id, marks events in progress, and runs registered handlers.
3. Handlers are idempotent and keyed by `(event_id, handler_name)`; a delivery log table makes redelivery safe.
4. Handlers either do local work (update a read model, enqueue a job) or create a `jobs` row for external effects such as sending a message.

Why this matters here: the failure it removes is "invoice committed, WhatsApp never sent" or "WhatsApp sent, transaction rolled back". Neither can occur. At scale, dispatch can move to logical decoding or a broker without changing domain code, because modules only ever call `emit(event)`.

### 13.3 Job queue on PostgreSQL

PostgreSQL is the queue at launch (a library such as procrastinate, or a small in-house table-based runner). Reasons: one fewer system to run, jobs commit atomically with business data, `SKIP LOCKED` gives safe concurrent workers, and the expected volume is well inside what a single Postgres handles. This is ADR 4; Redis, Celery and Kafka are deferred until a measured trigger fires (section 15.4).

| Aspect | Design |
| --- | --- |
| Queues | `critical` (payment webhooks, verification), `default` (PDFs, billing runs), `messages` (outbound sends, rate limited), `bulk` (exports, backfills) |
| Worker model | One worker process type, run N copies, each polling its queues by priority; `bulk` is capped so it cannot starve `critical` |
| Fairness | Per-tenant concurrency cap on `messages` and `bulk` so one association's 5,000-recipient broadcast does not delay another's payment links |
| Retries | Exponential backoff with jitter, per-job max attempts, error classification: *transient* (retry), *permanent* (fail, no retry), *rate limited* (honour provider hint) |
| Dead letters | Exhausted jobs move to `failed` status with last error and payload; an admin screen lists them with a safe retry action; an alert fires when the count crosses a threshold |
| Idempotency | Every job has a deterministic dedupe key; handlers must be safe to run twice |
| Timeouts and heartbeats | Long jobs (billing run) heartbeat; a reaper requeues jobs whose worker died |
| Scheduling | A `schedules` table with cron expressions; a single leader (advisory lock) enqueues due jobs. Schedules are per association and per kind (reminders at the association's chosen time, in IST) |
| Backpressure | Queue depth and oldest-job age are metrics with alerts; billing run submission is rejected if a run for the same period is already active |

### 13.4 Billing run as a workflow

1. **Preview:** compute allocation for all eligible units in one read-only job; store results as a draft run with the eligibility snapshot (section 11.1).
2. **Approve:** maker-checker approval records who approved which run version.
3. **Issue:** an issuing job processes units in batches (for example 200 per transaction) so one failure does not roll back the whole association. Each unit's invoice commit is atomic with its journal entry and number. The run keeps a per-unit status, and re-running resumes only the failed or missing units (resume is safe because invoice creation is keyed by `(run_id, unit_id)`).
4. **Notify:** `invoice.issued` events fan out to message jobs, respecting consent and quiet hours.
5. **Reconcile the run:** a final job checks that the invoice total equals the allocation total and that the journal balances; the run is marked complete only if so.

### 13.5 WhatsApp architecture

WhatsApp is a **channel**, not the system. All meaning lives in the core API; the WhatsApp adapter translates between messages and API calls.

```text
Resident phone  <->  WhatsApp Cloud / BSP  <->  Webhook receiver  ->  inbound_events (dedupe)
                                                                       |
                                                          Conversation service (intent routing)
                                                                       |
                                                          Core API (scoped service identity)

Core events -> outbox -> message planner (consent, quiet hours, template choice) -> messages table
            -> send job -> Provider adapter -> BSP / Cloud API -> delivery webhooks -> message_deliveries
```

**Provider strategy.** Start through a Business Solution Provider (BSP) for faster onboarding and template management, behind a `MessagingProvider` interface (`send_template`, `send_session`, `parse_webhook`, `verify_signature`). Moving to the Meta Cloud API directly, or to a second BSP, is an adapter swap. A direct connection is considered when volume makes the BSP markup material or when BSP limits block a feature (ADR 7, open decision O3).

**Number and identity model.**

- One CommunityOS-level sender number at launch (brand: CommunityOS), with the association name inside the message. A per-association sender number is an upgrade for large associations and white-label cases.
- Phone-to-party binding is created only through the verified onboarding flow (section 9). A message from an unknown number gets a generic reply and no data.
- Shared phones (a family sharing one number, or one owner with several flats) resolve to multiple parties and units; the bot asks which unit when ambiguous. It never guesses.

**Inbound intents (v1, deliberately small):** *my dues*, *pay now* (returns a payment link), *I have paid* (starts a claim: asks amount, date, reference, and a screenshot), *receipt*, *talk to committee* (creates a request for an officer). Free-text understanding is limited to keyword and menu matching initially. An LLM front end is a later optional layer behind the same intent interface, never trusted to authorise anything.

**Conversation state.** A `conversations` row per (phone, association context) with current step and expiry, stored in PostgreSQL. Every state transition is logged. Any confusing input falls back to the menu or hands over to a human, with the officer seeing the whole transcript.

**Template management.** Templates (invoice issued, reminder, receipt, payment received, verification needed, OTP) are versioned in the repository, submitted per language, and referenced by name and language code. The planner chooses the template from event type and the party's preferred language; if the template is not approved for that language, it falls back to English and logs the gap. Variable values are validated (length, no newline) before send.

**The 24-hour window.** Within 24 hours of a resident's last message, free-form session messages are allowed and priced differently from template messages. The planner prefers a session reply when the window is open and a template otherwise. Window state is tracked per (phone, sender number).

**Consent and compliance.**

- Opt-in is recorded with channel, timestamp, wording version and source (onboarding form, WhatsApp keyword, committee import with a stated lawful basis).
- STOP or equivalent immediately records opt-out per category; transactional messages the association is legally or contractually obliged to send are separated from promotional or community messages, and only the latter are blocked by an opt-out of promotions. This split needs legal confirmation (open decision O5).
- Quiet hours default 21:00 to 08:00 IST except OTPs.
- A per-party daily message cap prevents reminder storms.

**Delivery tracking and fallbacks.** `message_deliveries` stores provider id, status (accepted, sent, delivered, read, failed) and failure code. On a permanent failure for an important message (invoice), the planner falls back to SMS or email if the party has that channel and consent, and flags the party in the admin UI as unreachable. A resident with no smartphone is a first-class case: the association can print invoices from the platform and record an offline delivery.

**Failure behaviour.** If the provider is down, messages queue and retry with backoff for up to 48 hours (configurable by template type); OTPs expire sooner and fail visibly. The web app never depends on WhatsApp being up: every action available through WhatsApp is available through the web or PWA.

### 13.6 Messaging cost budgeting

WhatsApp is billed per delivered template message, by category, from Meta's rate card as relayed by BSPs. India rates move, so the figures below are planning ranges from the sources listed in section 20, to be re-checked before any pricing commitment (open decision O4).

| Category | Typical use here | Planning assumption |
| --- | --- | --- |
| Utility | Invoice issued, receipt, payment confirmation | Roughly a few tenths of a rupee per message (low single-digit paise to tens of paise range depending on source and date) |
| Authentication | OTP | Similar order of magnitude to utility, often slightly lower |
| Marketing | Announcements, community events | Several times the utility rate |
| Service (within 24-hour window) | Replies to resident messages | Free or near-free on current Meta rules for user-initiated windows |

Plus BSP platform fees, which are a monthly fee or per-message markup depending on provider.

**Budget model (per association per month).** Messages per unit per month are approximately: 1 invoice, 1 to 2 reminders, 1 receipt, plus occasional notices, so about 4 to 6 utility messages. For a 300-unit association that is 1,200 to 1,800 messages a month. At an assumed blended cost of Rs 0.15 to Rs 0.50 per message that is Rs 180 to Rs 900 a month in message fees, before BSP platform fees. This is the number that must be reconciled with pricing (section 4.3): at the working price range of Rs 5 to Rs 8 per unit per month, messaging is a material fraction of revenue, so the planner includes cost controls: batch reminders into one message, skip reminders when the resident has already claimed payment, prefer in-window replies, and let associations choose reminder cadence.

The per-message figure above is an **assumption (A11)**, not a verified quote. It must be replaced with a written BSP quote before the pricing model is finalised.

## 14. Security, privacy and threat model

The system holds names, phone numbers, flat occupancy, payment records and committee decisions for many communities. The realistic attackers are not nation states. They are an angry neighbour, a dishonest or careless officer, a vendor with access, a credential-stuffing script, and a developer mistake that exposes one tenant's data to another. The design prioritises those.

### 14.1 Assets and trust boundaries

| Asset | Why it matters |
| --- | --- |
| Ledger and payment records | Financial integrity; disputes; audit |
| Personal data (name, phone, unit, occupancy, owner/tenant status) | DPDP obligations; harassment and targeting risk |
| Bank statements and account details | Fraud, social engineering |
| Documents (bills, receipts, minutes) | Contain personal and financial information |
| Credentials, sessions, API keys, gateway and BSP secrets | Account takeover; money redirection |
| Messaging channel reputation | A banned WhatsApp number halts the product |

Boundaries: browser or phone to API; API to database; API to object store; API to gateway and BSP; webhooks inbound; operators and CI to production.

### 14.2 Threat model

| # | Threat | Likelihood / impact | Mitigations |
| --- | --- | --- | --- |
| T1 | Cross-tenant data leak through a missing filter or a bug | Medium / Critical | Row-level security with a non-owner app role and FORCE RLS, composite foreign keys, tenant context set per transaction and asserted, cross-tenant test suite that attempts every endpoint with another tenant's ids, background jobs carry tenant context explicitly |
| T2 | Insecure direct object reference (resident reads another flat's invoices) | High / High | Resource-level authorisation (section 9): permissions plus unit relationship, never just a role; deny by default; authorisation tests per endpoint generated from the OpenAPI list |
| T3 | Dishonest or compromised treasurer redirects or hides money | Medium / Critical | Maker-checker for payment verification above a threshold, expense approval, bank account changes and adjustments; separation of duties; immutable journal; audit log visible to other officers; bank account change triggers a notification to all officers with a cooling-off delay |
| T4 | Account takeover by OTP interception, SIM swap or phone reassignment | Medium / High | Rate limits and OTP lockouts; officer roles require a second factor beyond SMS OTP (passkey or TOTP); phone-number change requires re-verification plus officer approval for privileged accounts; sessions revoked on role or number change; recycled-number handling in onboarding |
| T5 | Credential stuffing and brute force | High / Medium | Rate limits, breached-password check, lockout with backoff, device-aware session alerts |
| T6 | Fake payment proof (edited screenshot) | High / Medium | A claim is never money (section 11.3); only evidence from gateway or bank counts; screenshot is supporting material only |
| T7 | Forged or replayed gateway/BSP webhook | Medium / High | Signature verification, timestamp tolerance, event id dedupe, optional source IP allow-list, webhook handlers verify state with the provider API before crediting for high-value events |
| T8 | Injection (SQL, template, command) | Low / High | Parameterised queries via the ORM, no string-built SQL, strict Pydantic validation, template engines with autoescape, no shell calls with user input |
| T9 | XSS and CSRF in the web app | Medium / High | Framework escaping, strict Content-Security-Policy, HttpOnly cookies, CSRF tokens, SameSite, sanitise any rich text (committee notices) with an allow-list sanitiser |
| T10 | Malicious file upload | Medium / Medium | Type and magic-byte checks, size limits, private buckets, no inline execution, antivirus scan (Stage 3), PDF/image re-encode where practical, content-disposition: attachment for downloads |
| T11 | Server-side request forgery via URLs supplied by users or providers | Low / High | No fetching of arbitrary user URLs; outbound allow-list for provider hosts; egress rules in production |
| T12 | Secrets leakage (repo, logs, CI) | Medium / Critical | Secrets in a managed secret store, never in git; secret scanning in CI; log redaction; separate credentials per environment; rotation procedure rehearsed |
| T13 | Insider (developer or operator) access to production data | Medium / High | Least-privilege access, no standing production database access, break-glass access with reason and audit, support impersonation read-only and time-limited with a visible banner and an audit event, production data never copied to dev without masking |
| T14 | Supply-chain compromise (dependency) | Medium / High | Lockfiles, dependency scanning and update PRs, minimal dependencies, pinned container base images, build provenance in Stage 5 |
| T15 | Data exposure through messaging (financial details on lock screens, wrong recipient) | Medium / Medium | No amounts in push text; WhatsApp content limited to what the template needs; recipient verification before sending to newly changed numbers; correct handling of shared phones |
| T16 | Denial of service / abuse | Medium / Medium | CDN and WAF rate limits, per-tenant limits, expensive endpoints behind queues |
| T17 | Harassment through the directory (stalker queries resident contact details) | Medium / High | Residents' phone numbers hidden from other residents by default; officer access limited and logged; opt-in directory only |
| T18 | Backup theft or restore into the wrong environment | Low / High | Encrypted backups with separate keys, restricted restore permission, restore into isolated environment only |
| T19 | Tenant offboarding data remnants | Low / Medium | Documented export-then-erase workflow with retention conflicts resolved in the legal-basis table |

### 14.3 Controls by layer

- **Identity:** OTP for residents; passkey or TOTP mandatory for treasurer, admin and any role that can verify payments or change bank details from the first release. Backup codes issued and stored hashed. Admin actions require recent re-authentication.
- **Authorisation:** one enforcement function; every endpoint declares its required permission in code; CI fails if an endpoint lacks a declaration.
- **Data protection:** TLS 1.2+ everywhere, HSTS; encryption at rest for database volumes, backups and object storage with provider-managed keys at launch; application-level encryption for the most sensitive fields (bank account numbers, any ID document numbers if ever collected) using envelope encryption from Stage 4. Aadhaar, PAN and similar identity numbers are **not collected** unless a specific legal need is established (assumption A12); collecting them multiplies obligations and attack value.
- **Network:** database and workers in a private network, only the load balancer public, egress restricted, administrative access through a bastion or provider-native identity access with audit.
- **Application:** secure headers, input validation, output encoding, safe error messages (no stack traces), dependency scanning.
- **Audit:** all authentication events, permission changes, financial state changes, exports, impersonation and break-glass actions are recorded in `audit_events`; officers can view their association's audit trail.
- **Monitoring:** alerts for impossible travel on officer accounts, spikes in failed OTPs, bulk exports, bank-detail changes, reconciliation anomalies, and repeated authorisation denials.

### 14.4 Privacy and DPDP readiness

India's Digital Personal Data Protection Act, 2023 and the Rules notified in November 2025 apply in phases; the consent manager and most substantive obligations for data fiduciaries start in 2027, with the core duties phased 12 to 18 months after notification (see the law-firm analysis in the sources; **confirm exact dates with counsel**, open decision O5). Building for it now is cheaper than retrofitting.

| Obligation area | Design response |
| --- | --- |
| Roles | The association is likely the data fiduciary for resident data it collects; CommunityOS acts as a processor under a data processing agreement. This split is a legal opinion to obtain, not an assumption to rely on |
| Notice and consent | Clear notice at onboarding in English and the local language; consent records with purpose, version and timestamp; separate purposes for service, payments, and communications |
| Purpose limitation and minimisation | Collect name, phone, unit relationship; do not collect more without a use. Contact preference fields are optional |
| Accuracy and correction | Residents can view and request correction of their party data |
| Erasure and retention | Request workflow with a legal-basis table: accounting records are retained for the statutory period, personal fields not needed are pseudonymised |
| Breach handling | Incident response plan with detection, triage, containment, notification to affected parties and to the regulator within the prescribed time; contact list and templates prepared in advance |
| Children's data | Not collected deliberately; occupant records for minors stay minimal (or omitted) |
| Cross-border | Data hosted in India; sub-processors (BSP, gateway, email, monitoring) listed and reviewed; avoid sending personal data to monitoring tools (Sentry scrubbing rules) |
| Grievance | Named grievance contact per association plus a platform contact |

### 14.5 Secrets, keys and webhooks

- Secrets in the cloud provider's secret manager (or a self-hosted equivalent), injected at runtime, rotated at least yearly and on any suspected exposure. Gateway and BSP credentials are per environment; production credentials are not available to developers.
- Per-association API keys (third parties) shown once, stored as hashes, scoped, revocable.
- Inbound webhooks: endpoint per provider, signature check before any parsing beyond headers, 5-minute timestamp window, event-id dedupe table, constant-time comparison, replay rejected with 200 (to stop retries) and logged.
- Outbound webhooks (later): HMAC signature, timestamp, event id, retry with backoff, subscriber-controlled secret rotation.

### 14.6 Security practice and assurance

- **Secure SDLC:** code review required, SAST and dependency scans in CI, secret scanning, container image scanning, infrastructure as code reviewed.
- **Testing:** automated cross-tenant and authorisation tests (section 16.4), a pre-launch penetration test by an external tester before the first paying association, and an annual test after that.
- **Incident response:** one-page runbook from Stage 1; severity levels; named on-call; post-incident review. For a solo or two-person team, say plainly in the plan that on-call is the founders and that the support promise must match.
- **Compliance trajectory:** ISO 27001 or SOC 2 are not needed for the pilot. They become relevant when selling to builders, large township operators or enterprises (Stage 6). Keep the evidence habit (access reviews, change logs) from the start so the audit later is cheap.

## 15. Infrastructure, scaling stages and disaster recovery

### 15.1 Environments

| Environment | Purpose | Data |
| --- | --- | --- |
| Local | Developer machine via Docker Compose (Postgres, MinIO, mail catcher, fake gateway, fake BSP) | Seed data generator |
| CI | Ephemeral; runs tests, migrations, contract checks | Generated |
| Staging | Production-like, deployed on every merge to main; used for demos and the pilot's dry runs | Synthetic only. No production copies |
| Production | Customer data | Real; separate cloud account/project and credentials |

Preview environments per pull request are optional and deferred until the team is larger than two.

### 15.2 Hosting recommendation

The goal is the smallest operational surface a two-person team can run well, in an India region, with managed Postgres and tested backups.

| Option | Strengths | Weaknesses | Verdict |
| --- | --- | --- | --- |
| Single VPS with Docker Compose and self-managed Postgres | Cheapest | Backups, upgrades and failover become your job; one box failure is an outage | Acceptable for the first demo only, not for money data |
| **Managed PaaS (container platform) + managed PostgreSQL in an Indian region** | Low ops load, automatic TLS and deploys, managed backups and point-in-time recovery | Higher unit cost than raw VMs; platform limits | **Recommended for Stages 1 to 3** |
| Kubernetes (managed) | Flexible, standard | Operational overhead is out of proportion at this size | Defer until Stage 5 at the earliest |
| Serverless functions | Scales to zero | Poor fit for long billing jobs and connection-heavy Postgres | Not recommended |

AWS (Mumbai or Hyderabad), Google Cloud (Mumbai or Delhi) and Azure (India regions) are all workable; a domestic provider is workable if its managed Postgres offers point-in-time recovery and private networking. The provider choice is open decision O8 and should be made on three tests: PITR with a verified restore, an India region, and a support option you can actually reach. The architecture assumes only containers, managed Postgres, S3-compatible storage and a secrets manager, so it is portable.

**Reference deployment at Stage 2:**

```text
CDN / WAF  ->  Load balancer  ->  web (Next.js, 2 instances)
                              ->  api (FastAPI, 2 instances)
workers (2 instances, queue-priority) ----> PostgreSQL primary + 1 standby, PITR
                                      ----> Object storage (private, versioned)
Secrets manager, logs/metrics/traces backend, error tracker
```

### 15.3 Scaling stages from 1 to 10,000 associations

The table states what changes, what breaks first, and what the team does at each stage. Numbers are engineering estimates for planning (assumption A13), to be replaced with load-test results.

Basis for the estimates: an average association has about 200 units. Peak load is the first week after invoice issue and the due date. A resident-facing request is about 10 API calls per session; a typical resident opens the app 2 to 4 times a month.

| Stage | Associations | Units (approx.) | Architecture | First bottleneck | Action |
| --- | --- | --- | --- | --- | --- |
| S1 | 1 to 10 | up to 2,000 | One API deployment, one worker deployment, one Postgres | **Human**: onboarding quality, data import errors, support load. Not compute | Invest in import tools, templates, onboarding checklist |
| S2 | 10 to 100 | up to 20,000 | Same shape, 2 instances each, standby Postgres | Billing-day concurrency (many runs at 1st of month), PDF rendering, WhatsApp provider rate limits | Stagger run scheduling, queue priorities and per-tenant caps, PDF worker pool |
| S3 | 100 to 1,000 | up to 200,000 | Autoscaled API and workers, larger Postgres, read replica for reports, connection pooler (PgBouncer) | Database connections, report queries, vacuum on large append-only tables, bank-statement import spikes | Pooler, replica for reporting, partition `journal_lines`, `audit_events`, `messages` by time or tenant hash, index review from slow-query logs |
| S4 | 1,000 to 10,000 | up to 2,000,000 | Tenant sharding via `tenant_placement`: several Postgres clusters, a control-plane database for global data (users, identities, placement) and a router in the API | Single-cluster write throughput and operational blast radius; noisy neighbours; large-tenant outliers (townships with 5,000+ units) | Move top tenants to dedicated clusters; per-cluster backup/restore drills; extract messaging and PDF rendering into separate services only if measured need |
| S5 | 10,000+ | beyond planned scope | Regional cells, optional separate extraction of ledger service | Organisation, not technology | Out of scope for this document |

**Reading the table honestly.** A well-indexed single PostgreSQL instance comfortably handles tens of thousands of requests per minute and hundreds of millions of rows. Even 1,000 associations (200,000 units) generates a trivial request volume compared with that: roughly 200,000 residents opening an app a few times a month. What stresses the system is bursty billing days, PDF generation, WhatsApp throughput and reporting queries, not steady transactions. The real risks at 10, 100 and 1,000 associations are, in order: data import and onboarding quality, support capacity, reconciliation correctness on varied bank formats, and messaging cost and reliability.

**Capacity checks to run before each stage:** a load test that issues invoices for the largest planned association (say 5,000 units) while 500 residents browse; a statement import of 10,000 lines; a 50,000-message broadcast test through a fake provider; and a restore drill timed against the recovery objectives below.

### 15.4 Triggers for adding infrastructure

| Add | Only when |
| --- | --- |
| Redis | Measured need for shared rate limiting or caching that Postgres cannot serve within latency budget, or queue throughput exceeds what `SKIP LOCKED` handles (sustained thousands of jobs per second, far beyond S3) |
| Dedicated message broker (RabbitMQ, SQS) | Multiple independent consumers need durable fan-out, or outbox dispatch becomes the bottleneck |
| Kafka | Streaming analytics or cross-service event replay is a real requirement. Not needed in this plan |
| Read replica | Reporting queries visibly affect OLTP latency (expected at S3) |
| Search engine | Postgres trigram search on names and units fails user expectations |
| Separate services | Extraction triggers in section 6.5 are met and a team owns the service |
| Kubernetes | More than a handful of independently deployed services and a platform engineer |
| Multi-region | A contractual or latency requirement, not a hope |

### 15.5 Backup, recovery and continuity

**Objectives (proposed, to be confirmed in a customer-facing SLA after the pilot):** RPO 5 minutes, RTO 4 hours for production at Stage 2. These are achievable with managed PITR and a rehearsed procedure; they are not achievable without rehearsals.

| Layer | Strategy |
| --- | --- |
| Database | Continuous WAL archiving and PITR, daily base backup, 35-day retention, cross-region copy of backups, encrypted with a separate key |
| Object storage | Versioning plus cross-region replication or a nightly copy; object lock for receipts and invoices if the provider supports it |
| Configuration | Infrastructure as code in git; secrets recoverable from the secret manager's own backup procedure |
| Restore drills | Monthly automated restore into an isolated environment followed by the invariant checks (section 10.4 item 7); a quarterly manual drill with a stopwatch |
| Application | Stateless; redeploy from the last good image; migrations are forward-compatible so rollback of code does not require rollback of schema |
| Messaging | Queued jobs survive in Postgres; after restore, reconciliation of outbound message state against provider delivery reports prevents duplicate sends |
| Payments | After a restore, replay the gateway's event list for the lost window and re-reconcile bank statements; the evidence dedupe keys make this safe |

Incident levels, communication templates and the status page are set up at Stage 2. A database corruption scenario, an accidental bulk update, and a leaked credential each have a written runbook.

### 15.6 Cost model

These are order-of-magnitude planning figures in Indian rupees, assuming a managed-PaaS pattern; they are **assumptions (A14)** to be replaced by real quotes from the chosen provider.

| Stage | Typical monthly infra | Notes |
| --- | --- | --- |
| S1 (1 to 10 associations) | Rs 8,000 to 25,000 | Smallest managed Postgres with PITR, two small containers, object storage, monitoring free tiers |
| S2 (10 to 100) | Rs 25,000 to 90,000 | Standby DB, two instances per service, paid monitoring, WAF/CDN |
| S3 (100 to 1,000) | Rs 1.5 to 6 lakh | Larger DB, replica, autoscaling, log volume grows |
| S4 (1,000 to 10,000) | Rs 8 to 30 lakh | Several clusters, heavier observability, support tooling |

Infrastructure is not the dominant cost at any stage. At S1 and S2 the dominant costs are the founders' time, WhatsApp message fees, and payment-related support. A useful sanity check: if the price lands in the working range of Rs 5 to Rs 8 per unit per month (section 4.3), an association of 200 units contributes roughly Rs 1,000 to Rs 1,600 a month in subscription before messaging costs. Ten associations therefore cover infrastructure at S1 but not a salary, which is a business-model point the founder should face before building, not after (see section 20, risk R1).

## 16. Observability, testing and delivery pipeline

### 16.1 Observability principles

Technical health is necessary but not sufficient. A system can be fast, error-free and wrong, for example by crediting the wrong flat. So observability has two layers: platform signals, and **financial-workflow signals** that detect business failures.

**Platform signals (OpenTelemetry end to end).**

| Signal | What is captured | Tooling at launch |
| --- | --- | --- |
| Logs | Structured JSON, one line per event, with `request_id`, `association_id`, `user_id`, `job_id`, no personal data in message bodies | Managed log service or a self-hosted Loki, 30 to 90 days |
| Metrics | RED metrics per route (rate, errors, duration), queue depth and oldest job age, DB connections, slow queries, worker lag | Prometheus-compatible backend with dashboards |
| Traces | Request to DB to job to provider call, linked by trace id carried through the outbox | OTel collector to a trace backend |
| Errors | Grouped exceptions with release version and tenant tag, personal data scrubbed | Sentry |
| Uptime | External synthetic checks on login, resident home, payment link creation, webhook endpoint | Managed uptime service and a public status page |

Tenant id is a dimension on logs and traces but **not** on high-cardinality metrics labels; per-tenant metrics are aggregated in a separate store to avoid metric explosions.

**Service level objectives (proposed).**

| SLO | Target |
| --- | --- |
| API availability (excluding planned maintenance) | 99.5 percent at S1/S2, 99.9 at S3+ |
| Resident home p95 latency | under 600 ms server time |
| Payment webhook ack | p99 under 1 s; processed within 60 s p95 |
| Message send latency (accepted by provider) | p95 under 2 min outside rate-limited bursts |
| Billing run for 1,000 units | under 10 minutes |
| Statement import of 5,000 lines | under 2 minutes |

### 16.2 Detecting financial and workflow failures

Each item below is a scheduled check with an alert, a dashboard tile and a runbook entry. These are the monitors that would have caught the failures this domain is notorious for.

| Monitor | Condition that alerts |
| --- | --- |
| Unbalanced journal | Any entry with debits not equal to credits (should be impossible; alert is a tripwire) |
| Receivable drift | Per unit, journal receivable balance differs from sum of outstanding invoices |
| Bank drift | Bank account ledger balance differs from verified payments minus reversals minus payouts |
| Orphan payments | Verified payment with no allocation after 24 hours |
| Aging suspense | Unidentified credits older than 7 days, with a count and total shown to the treasurer |
| Webhook gaps | Gateway orders in a non-terminal state older than 30 minutes (poll and repair) |
| Duplicate evidence | Two evidence rows with the same external reference slipping past dedupe |
| Stuck billing runs | A run in `issuing` with no heartbeat for 10 minutes |
| Message failures | Delivery failure rate per template above threshold; unreachable parties count growing |
| Invoice-to-notification gap | Issued invoices with no message attempt within 1 hour of the run completing |
| Reconciliation backlog | Review queue older than N days per association |
| Dead-letter depth | Failed jobs above threshold |
| Anomalous officer actions | Bank-detail change, mass adjustment or waiver, bulk export, or role escalation |
| Policy change drift | Billing run total differs from prior period by more than a configured percent (a common sign of a wrong rule or wrong data import) |

Results feed a **health page for the founders** and a trimmed **association health summary** that the treasurer sees (open exceptions, aging items) so problems are visible to the people who can fix them.

### 16.3 Product analytics

A small event schema (page views, key task completions, time to complete, drop-offs) with no personal data in event properties, stored in the product's own database or an EU/India-hosted analytics tool that supports self-hosting. The measures that matter for the research hypotheses in section 5: time for a treasurer to issue a monthly run, time to reconcile, share of payments auto-matched, share of residents paying through a link without installing anything, and reminder-to-payment conversion.

### 16.4 Testing strategy

Financial software is tested by what it must never do. The pyramid below is weighted accordingly.

| Layer | Scope | Tools | Gate |
| --- | --- | --- | --- |
| Unit and property-based | Allocation engine, rounding, settlement order, state machines, number formatting, narration parsers | pytest, Hypothesis | Required in CI |
| Ledger invariants | After any random sequence of operations (issue, pay, partial pay, reverse, credit, adjust) the invariants in 10.4 hold | Hypothesis stateful testing with a real Postgres | Required in CI |
| Integration | API with a real Postgres, outbox, jobs, fake gateway and fake BSP | pytest, Testcontainers | Required in CI |
| Tenant isolation | For every endpoint, call with tenant A's token and tenant B's ids; direct SQL attempts as the app role without tenant context must return zero rows | Generated from the OpenAPI document | Required in CI; failure blocks release |
| Authorisation matrix | Role x resource x action table checked against the policy table | Data-driven tests | Required in CI |
| Contract | OpenAPI schema is the contract; diff check fails on breaking changes; generated clients compile | oasdiff, TypeScript build | Required in CI |
| Migration | Apply all migrations to a database at the previous release's schema with data, run the test suite and invariants | Alembic, CI job | Required in CI |
| Parser corpus | Real (anonymised) statement samples per bank; every new format adds fixtures; parsing is snapshot-tested | pytest | Required in CI |
| Gateway/webhook replay | Recorded provider payloads including duplicates, out-of-order and malformed events | pytest | Required in CI |
| End to end | Critical journeys in a browser: onboard resident, issue invoice, pay by link, claim payment, reconcile, receipt | Playwright against staging | Run on merge; nightly full suite |
| Accessibility and low-end device | Axe checks, keyboard paths, Lighthouse budgets on throttled mobile | Playwright, Lighthouse CI | Warn at S1, gate at S2 |
| Load and soak | Scenarios in 15.3 | k6 | Before each stage |
| Security | SAST, dependency, secret and container scans; external penetration test before first paying customer | Semgrep or similar, pip-audit, npm audit, Trivy | Required in CI; pen test is a release gate for S1 paid |
| Chaos and recovery | Kill a worker mid billing run; drop the provider; restore from backup | Scripted drills | Quarterly |
| Shadow reconciliation | Run the engine against a real association's past statements and compare with the treasurer's manual result before go-live | Manual plus scripts | Pilot gate |

**Test data.** A seeded generator creates realistic associations (blocks, mixed unit types, owners vs tenants, absentee owners, vacant flats, shared phones) and months of payment history with deliberate mess: late and part payments, duplicates, wrong amounts, unit tokens typed inconsistently. The same generator feeds staging and demos so demos are not hand-built.

### 16.5 CI/CD

| Step | Detail |
| --- | --- |
| Branching | Trunk-based, short-lived branches, pull request required |
| CI on every PR | Lint, type check (mypy/pyright, tsc strict), unit and integration tests, tenant isolation tests, OpenAPI diff, migration test, security scans, build images |
| Merge to main | Deploy to staging automatically; run end-to-end suite |
| Production release | Manual approval gate; deploy API, workers and web with rolling update; migrations run as a separate step before app rollout (expand phase only); smoke tests after deploy; automatic rollback on failed health check |
| Database changes | Expand and contract. Destructive changes land at least one release after the code stops using the column. `lock_timeout` on DDL; large backfills run as jobs |
| Feature flags | Simple database-backed flags per association for staged rollout (for example auto-verification of high-confidence matches). Flags are removed after rollout |
| Release record | Each deploy tagged with git SHA, migration revision, who approved; visible in Sentry and logs |
| Supply chain | Locked dependencies, update bot, container images from a minimal base, SBOM generated in Stage 5 |
| Infrastructure | Terraform or Pulumi in git, reviewed like application code |

**Rule for money code.** Changes to the allocation engine, ledger posting, numbering, reconciliation or authorisation require two reviewers (or one reviewer plus a recorded self-review checklist while the team is two people) and cannot be merged with a decrease in the test coverage of those packages. For a team this small, say plainly that the second reviewer will sometimes be an external contractor or a trusted peer, and budget for it.

## 17. Diagram set

Thirteen diagrams cover the required views. The entity relationship diagram (diagram 4) lives in section 10.3 next to the table definitions it explains, so it is not repeated here.

| # | Diagram | Where |
| --- | --- | --- |
| 1 | System context | 17.1 |
| 2 | Container architecture | 17.2 |
| 3 | Module dependency map | 17.3 |
| 4 | Entity relationship model | 10.3 |
| 5 | Authenticated request and tenant isolation flow | 17.4 |
| 6 | Resident onboarding and verification | 17.5 |
| 7 | Billing run workflow | 17.6 |
| 8 | Payment claim and verification lifecycle | 17.7 |
| 9 | Gateway payment and webhook flow | 17.8 |
| 10 | Bank statement reconciliation pipeline | 17.9 |
| 11 | Outbox and job processing | 17.10 |
| 12 | WhatsApp message and conversation flow | 17.11 |
| 13 | Scaling stages and deployment evolution | 17.12 |

### 17.1 Diagram 1: System context

```mermaid
flowchart LR
  RES["Residents and owners"]
  OFF["Committee officers: treasurer, secretary, president"]
  SUP["Platform support staff"]
  COS["CommunityOS"]
  GW["Payment gateway"]
  BSP["WhatsApp BSP or Cloud API"]
  MSG["SMS and email providers"]
  BANK["Bank statements: CSV, later bank APIs"]
  OBJ["Object storage"]
  RES -->|"web, PWA, WhatsApp"| COS
  OFF -->|"web admin"| COS
  SUP -->|"audited support access"| COS
  COS -->|"create orders, refunds"| GW
  GW -->|"signed webhooks"| COS
  COS -->|"templates, session replies"| BSP
  BSP -->|"inbound messages, delivery status"| COS
  COS -->|"OTP fallback, notices"| MSG
  BANK -->|"uploaded by treasurer"| COS
  COS --> OBJ
```

### 17.2 Diagram 2: Container architecture

```mermaid
flowchart TB
  subgraph Clients
    WEB["Next.js web app and PWA"]
    MOB["Future Android and iOS apps"]
    WAUSER["Resident on WhatsApp"]
  end
  EDGE["CDN and WAF"]
  subgraph Backend["Modular monolith, one codebase"]
    API["FastAPI HTTP API"]
    WRK["Workers: jobs, outbox dispatcher, schedules"]
    WH["Webhook receivers: gateway, WhatsApp"]
  end
  DB[("PostgreSQL: data, outbox, job queue")]
  OBJ[("Object storage")]
  EXT["Gateway, BSP, SMS and email"]
  OBS["Logs, metrics, traces, errors"]
  WEB --> EDGE
  MOB --> EDGE
  EDGE --> API
  WAUSER --> EXT
  EXT --> WH
  WH --> DB
  API --> DB
  API --> OBJ
  WRK --> DB
  WRK --> OBJ
  WRK --> EXT
  API --> OBS
  WRK --> OBS
```

### 17.3 Diagram 3: Module dependency map

Arrows point from the depending module to the module it may import. Anything not drawn is forbidden and checked by import-linter in CI. Cross-module reads for reporting go through published query interfaces, and cross-module effects go through events.

```mermaid
flowchart TB
  subgraph Platform
    ID["identity and access"]
    TEN["tenancy and registry"]
    AUD["audit and approvals"]
    FILE["files"]
  end
  subgraph Finance
    LED["ledger"]
    ALLOC["allocation"]
    BILL["billing"]
    PAY["payments"]
    REC["reconciliation"]
    EXP["expenses"]
  end
  subgraph Engagement
    COMM["communication"]
    WA["whatsapp adapter"]
    REP["reporting"]
  end
  TEN --> ID
  AUD --> ID
  ALLOC --> TEN
  BILL --> ALLOC
  BILL --> LED
  PAY --> LED
  PAY --> BILL
  REC --> PAY
  REC --> FILE
  EXP --> LED
  EXP --> AUD
  EXP --> FILE
  COMM --> TEN
  WA --> COMM
  REP -.->|"read-only query interfaces"| LED
  REP -.-> BILL
  REP -.-> PAY
```

### 17.4 Diagram 5: Authenticated request and tenant isolation

```mermaid
sequenceDiagram
  autonumber
  participant C as Client
  participant E as Edge and rate limiter
  participant A as API
  participant Z as Authorise function
  participant D as PostgreSQL
  C->>E: Request with session cookie or token
  E->>A: Forward after rate limit check
  A->>A: Validate session and expiry
  A->>Z: authorize(context, action, resource)
  Z->>D: Load membership, roles, unit relationships
  Z-->>A: Allow or deny, deny by default
  A->>D: BEGIN, SET LOCAL app.association_id
  A->>D: Query or command, row level security applies
  D-->>A: Rows for this association only
  A->>D: Write audit event and outbox event, COMMIT
  A-->>C: Response with request id
```

### 17.5 Diagram 6: Resident onboarding and verification

```mermaid
flowchart TD
  S["Officer imports units and owner list, or resident requests to join"] --> L["Invitation link or WhatsApp keyword"]
  L --> P["Resident enters phone number"]
  P --> O["OTP sent and verified"]
  O --> M{"Phone matches a party on the unit?"}
  M -->|"Yes"| C["Confirm unit and relationship"]
  M -->|"No"| R["Create join request with unit claim"]
  R --> V["Officer reviews: ownership document or known resident"]
  V -->|"Approve"| C
  V -->|"Reject"| X["Request closed with reason"]
  C --> N["Record consent: notice version, channels, purposes"]
  N --> B["Bind phone to party, unit relationship dated"]
  B --> H["Resident home: dues, receipts, pay link"]
```

### 17.6 Diagram 7: Billing run workflow

```mermaid
flowchart TD
  A["Maker selects period and policy version"] --> B["Dry run: allocation on eligibility snapshot"]
  B --> C["Preview: totals, per unit amounts, diff vs previous period"]
  C --> D{"Checker approves?"}
  D -->|"Changes needed"| A
  D -->|"Approve"| E["Issuing job: batches of units"]
  E --> F["Per unit transaction: number, invoice, journal, outbox"]
  F --> G{"Any unit failed?"}
  G -->|"Yes"| H["Resume failed units only"]
  H --> F
  G -->|"No"| I["Run check: invoice total equals allocation total, journal balanced"]
  I --> J["Run complete"]
  J --> K["Notification fan-out through outbox"]
```

### 17.7 Diagram 8: Payment claim and verification lifecycle

```mermaid
stateDiagram-v2
  [*] --> Reported
  Reported --> AwaitingVerification: submitted with details
  AwaitingVerification --> Verified: evidence matched and confirmed
  AwaitingVerification --> Rejected: no evidence or mismatch, reason recorded
  AwaitingVerification --> Expired: no evidence after policy window
  Verified --> Applied: allocated to invoice lines
  Verified --> HeldAsAdvance: more than amount due
  HeldAsAdvance --> Applied: next invoice issued
  Applied --> Reversed: bounce, refund or chargeback
  HeldAsAdvance --> Refunded: approved refund
  Rejected --> [*]
  Expired --> [*]
  Reversed --> [*]
  Refunded --> [*]
  Applied --> [*]
```

### 17.8 Diagram 9: Gateway payment and webhook flow

```mermaid
sequenceDiagram
  autonumber
  participant R as Resident
  participant API as CommunityOS API
  participant G as Payment gateway
  participant WH as Webhook receiver
  participant DB as PostgreSQL
  participant W as Worker
  R->>API: Pay invoice, Idempotency-Key
  API->>DB: Create payment order linked to invoice and unit
  API->>G: create_order
  G-->>API: order id and checkout URL
  API-->>R: Redirect to checkout
  R->>G: Pays by UPI or card
  G->>WH: Signed webhook: payment captured
  WH->>WH: Verify signature and timestamp
  WH->>DB: Insert inbound event, dedupe on event id
  WH-->>G: 200 acknowledged
  DB-->>W: Outbox event picked up
  W->>G: Fetch order to confirm state
  W->>DB: Evidence, verification, payment, allocation, journal, receipt, in one transaction
  W->>DB: Queue receipt message
  Note over W,G: Scheduled poll repairs orders whose webhook never arrived
```

### 17.9 Diagram 10: Bank statement reconciliation pipeline

```mermaid
flowchart TD
  U["Treasurer uploads statement"] --> H["Hash file, reject exact duplicates"]
  H --> P["Parse lines, bank specific parser or saved column map"]
  P --> Q{"All rows valid?"}
  Q -->|"No"| ER["Report invalid rows, nothing skipped silently"]
  Q -->|"Yes"| N["Normalise: paise, direction, value date, references, unit token"]
  N --> D["Dedupe on source and external reference"]
  D --> G["Generate candidates: open invoices and pending claims"]
  G --> S["Score with named reasons"]
  S --> B{"Confidence band"}
  B -->|"High and auto rule enabled"| A1["Auto verify within amount limit"]
  B -->|"Medium"| A2["Review queue with reasons shown"]
  B -->|"Low or none"| A3["Unidentified credit in suspense account"]
  A1 --> AP["Create payment, allocation, journal, receipt"]
  A2 -->|"Treasurer accepts"| AP
  A3 -->|"Later identified"| AP
  AP --> L["Remember accepted pattern as visible rule"]
```

### 17.10 Diagram 11: Outbox and job processing

```mermaid
sequenceDiagram
  autonumber
  participant D as Domain code
  participant DB as PostgreSQL
  participant X as Outbox dispatcher
  participant H as Handler
  participant J as Job worker
  participant P as External provider
  D->>DB: BEGIN, change business state
  D->>DB: Insert outbox event, COMMIT together
  X->>DB: Select pending events FOR UPDATE SKIP LOCKED
  X->>H: Deliver event, key is event id and handler
  H->>DB: Local effect or enqueue job
  J->>DB: Claim job FOR UPDATE SKIP LOCKED
  J->>P: External call with idempotency key
  alt Success
    J->>DB: Mark done, store provider id
  else Transient failure
    J->>DB: Reschedule with backoff and jitter
  else Permanent failure or attempts exhausted
    J->>DB: Move to failed, alert on depth
  end
```

### 17.11 Diagram 12: WhatsApp message and conversation flow

```mermaid
sequenceDiagram
  autonumber
  participant EV as Core event
  participant PL as Message planner
  participant Q as Send job
  participant BSP as WhatsApp BSP
  participant RES as Resident
  participant CV as Conversation service
  participant API as Core API
  EV->>PL: invoice.issued via outbox
  PL->>PL: Check consent, quiet hours, daily cap, language, template
  PL->>Q: Enqueue send
  Q->>BSP: send_template
  BSP-->>RES: Message delivered
  BSP->>CV: Delivery status webhook
  RES->>BSP: Replies: I have paid
  BSP->>CV: Inbound message webhook, deduped
  CV->>CV: Resolve phone to party and unit, ask if ambiguous
  CV->>API: Create payment claim with channel whatsapp
  API-->>CV: Claim awaiting verification
  CV->>BSP: Session reply inside 24 hour window
  BSP-->>RES: Received, awaiting verification
```

### 17.12 Diagram 13: Scaling stages and deployment evolution

```mermaid
flowchart LR
  S1["S1: 1 to 10 associations. One API, one worker, one Postgres"] --> S2["S2: 10 to 100. Two instances each, standby DB, PDF worker pool"]
  S2 --> S3["S3: 100 to 1,000. Autoscale, pooler, read replica, partitioned big tables"]
  S3 --> S4["S4: 1,000 to 10,000. Tenant placement across clusters, control plane DB"]
  S1 -.->|"bottleneck: onboarding and support"| S2
  S2 -.->|"bottleneck: billing day bursts, messaging limits"| S3
  S3 -.->|"bottleneck: connections, reports, vacuum"| S4
  S4 -.->|"bottleneck: cluster blast radius, large tenants"| X["Regional cells, out of scope"]
```

## 18. Implementation roadmap

The roadmap has seven stages. Stage 0 exists because the research in section 3 could not be completed without product access, and several decisions (section 20.4) block design work. Each later stage ends with a **gate**: the next stage does not start until the gate is met, because shipping on top of an unverified ledger or an unproven reconciliation is how this kind of product fails.

**Effort estimates are assumptions (A15).** They are engineering effort in person-months for experienced developers, excluding sales, support and legal time. The team size is unknown. If one person builds this, multiply calendar time by roughly the number of people the estimate assumes, and expect the real figure to be higher, because founders also do support, sales, and compliance work. These numbers are for ordering and sizing decisions, not for promising dates.

| Stage | Theme | Effort (person-months) | Gate to leave the stage |
| --- | --- | --- | --- |
| 0 | Validate and decide | 0.5 to 1 | Pilot association committed in writing; open decisions O1 to O4 closed |
| 1 | Core: tenancy, identity, registry, ledger, billing | 3 to 4 | A real association's last 3 months reproduced in shadow mode, to the paisa |
| 2 | Payments and WhatsApp | 3 to 4 | Pilot association collects one real billing cycle through the product |
| 3 | Reconciliation, expenses, approvals, reports | 3 to 4 | Auto-match rate and treasurer time targets met on pilot data; external penetration test passed |
| 4 | Multi-association launch | 2 to 3 | 10 paying associations onboarded by the product, not by hand-editing the database |
| 5 | Scale and automation | 4 to 6 | 100 associations operated with an acceptable support ratio; restore drill passes |
| 6 | Native apps and platform | 6 to 9 | Measured need for each item; otherwise not built |

Stages 0 to 4 total roughly 12 to 16 person-months before the first ten paying associations. Treat that as the sober figure to plan cash and time against.

### Stage 0: Validate and decide

**Objectives**

- Convert the hypotheses in section 5 into evidence, and close the decisions that would otherwise force rework.
- Secure one pilot association with a willing treasurer and access to real statements, invoices and allocation rules.

**Components**

- Competitor hands-on pass for Bhupe, DGate and the products where only advertised claims were read (checklist in section 4.2).
- 10 to 15 interviews: treasurers, secretaries, absentee owners, tenants, a facility manager, a CA who audits associations.
- Collection of 3 to 6 months of real data from the pilot, anonymised: bank statements, bills, allocation rules, defaulter lists.
- Written quotes: payment gateway, WhatsApp BSP.
- Legal conversation: data fiduciary role, accounting retention, payment aggregator boundaries.
- Repository, CI skeleton, import-linter, ADR folder, design tokens and a clickable prototype of the three key screens.

**Dependencies:** founder time; access to a pilot association.

**Deliverables:** research notes with evidence labels; pilot agreement; gateway and BSP quotes; legal memo; decisions log; prototype findings.

**Risks:** no pilot willing to share real data (mitigation: pay for access with free service and a formal data handling note); interviews confirm the wedge is weaker than hoped (that is a result, not a failure; adjust positioning before writing code).

**Acceptance criteria:** at least 8 treasurer interviews logged; pilot committed; the unit economics sheet (section 15.6 and 4.3) updated with real quotes; open decisions O1 to O4 answered.

**Deferred:** all production code beyond the skeleton.

### Stage 1: Core, ledger and billing

**Objectives:** a correct financial core that can reproduce a real association's books, with an officer web app good enough to operate it.

**Components**

- Tenancy: associations, blocks, units, parties, unit relationships, row-level security, tenant context middleware, cross-tenant test suite.
- Identity: OTP login, sessions, roles, permissions, `authorize()`, audit events, officer second factor.
- Registry import: CSV/Excel import with validation report and dry run.
- Ledger: chart of accounts template, journal, balance triggers, fiscal periods, number sequences.
- Allocation engine v1: rule model with equal, area-based, BHK-based and mixed templates; versioning; dry run and preview.
- Billing: runs, invoices, credit notes, late fee rule, invoice PDF, manual payment entry (cash, cheque, bank) with maker-checker.
- Officer web app: units, parties, billing, ledger views, receivables.
- Platform: CI/CD, staging, Sentry, OpenTelemetry, secret handling, backups with PITR on managed Postgres.

**Dependencies:** Stage 0 decisions D1 to D12 confirmed; pilot data.

**Deliverables:** deployed staging and production; shadow-mode report comparing the product's output with the pilot's actual last 3 months; runbook v1; incident response one-pager.

**Risks:** allocation rules in the pilot are messier than the model (mitigation: fix the model, not the pilot, but cap exotic rules to a documented "custom weights" escape hatch); scope creep into mobile or WhatsApp; over-investing in UI polish before the ledger is proven.

**Acceptance criteria**

- All invariants in section 10.4 pass on generated and pilot data; zero unbalanced entries across property-based runs.
- Shadow-mode billing matches the pilot's actual invoices for 3 months, with every difference explained.
- Tenant isolation tests pass for every endpoint.
- A billing run for 500 units completes in under 5 minutes on staging.
- A restore from backup into an isolated environment passes invariants.

**Deferred:** gateway, WhatsApp, resident app, reconciliation, expenses, mobile.

### Stage 2: Payments and WhatsApp

**Objectives:** residents can see and pay dues without installing anything, and the committee can see the true state of each payment.

**Components**

- Payment model: claims, evidence, verification, allocation, receipts, reversals, advances (section 11.3).
- Gateway integration behind the provider interface, fake provider for tests, signed webhooks, polling repair.
- Outbox, job queue, schedules, dead-letter screen.
- Resident web/PWA: home, invoices, pay, claim, receipts, language switch (English and one regional language at first).
- Messaging: `MessagingProvider`, BSP integration, templates (invoice, reminder, receipt, OTP), consent, quiet hours, delivery tracking, fallbacks.
- Resident onboarding flow with officer approval queue.
- Observability for payment flows (section 16.2 first 8 monitors); status page.
- Standby database and written SLA draft.

**Dependencies:** Stage 1 gate; gateway merchant onboarding for the pilot (can take weeks, start in Stage 0); approved WhatsApp templates (lead time).

**Deliverables:** pilot association runs one full real billing cycle with residents paying through links; message cost report per unit; payment-funnel analytics.

**Risks:** gateway onboarding delays; WhatsApp template rejection or number quality issues; residents who ignore links (mitigation: officer-assisted claim entry, printable invoices); ambiguity over who is the data fiduciary slowing the consent copy.

**Acceptance criteria**

- At least 60 percent of pilot residents reach their invoice from the message without logging in or installing anything (measure, do not assume).
- No payment is ever shown as "paid" before verification (automated test across all code paths).
- Webhook replay, duplicate and out-of-order tests pass.
- Message cost per unit per month known from real data and within the budget in section 13.6.
- The treasurer's cycle (issue, collect, mark) takes less than half the pilot's previous effort, measured with a stopwatch.

**Deferred:** reconciliation of bank statements, expenses, conversational WhatsApp, virtual accounts, mobile apps.

### Stage 3: Reconciliation, expenses, approvals and reports

**Objectives:** close the treasurer's loop so the books agree with the bank, and make spending transparent.

**Components**

- Statement import, parsers for the pilot's banks and two more, column mapper, suspense handling, matching engine, review queue, remembered rules (section 11.4).
- Expenses: vendors, bills, approval workflow, payment recording, ledger posting, document attachments with scanning.
- Reports: receivables and aging, collection summary, ledger, trial balance, bank reconciliation statement, income and expense statement, defaulter list, per-owner statement for absentee owners.
- Maker-checker engine generalised; threshold rules per association.
- Audit trail screen; exports with audit events.
- Security hardening: antivirus scanning, stricter CSP, external penetration test and fixes.

**Dependencies:** Stage 2 gate; statement samples from at least three banks.

**Deliverables:** reconciled books for the pilot for at least two consecutive months; accountant-readable reports; penetration test report and remediation record.

**Risks:** bank format variance (mitigation: manual column mapper as the universal fallback, parser corpus); accountant resistance to export formats (mitigation: ask the pilot's CA early what they need); the pen test finds structural issues.

**Acceptance criteria**

- Auto-match rate on pilot statements at or above a threshold agreed in Stage 0 (proposed starting target: 80 percent of credits matched with high or medium confidence, 0 incorrect auto-verifications in the test set).
- Time to reconcile a month under 30 minutes for the pilot treasurer.
- Pilot's CA accepts the reports for a statutory audit cycle (or documents the gaps).
- No critical or high findings open from the penetration test.

**Deferred:** bank APIs, virtual accounts, ML-assisted matching, GST filing features, payroll.

### Stage 4: Multi-association launch

**Objectives:** onboard and operate the first ten paying associations without engineers touching the database.

**Components**

- Self-serve or concierge onboarding: association creation wizard, import tools, templates for chart of accounts and policies, data validation reports.
- Officer term handover workflow with role changes, access review, and ledger continuity (section 9).
- Support tooling: read-only impersonation with audit, tenant health page, job and webhook inspectors, message log.
- Billing and subscription for CommunityOS itself (invoicing associations), with GST on its own invoices.
- DPDP workflows: consent records, access and correction requests, erasure workflow with legal-basis table, breach runbook.
- Field-level encryption for bank details; key rotation procedure.
- Operational maturity: SLO dashboards, on-call rota, restore drills monthly, load test at the Stage 2 scaling target.
- Product copy and legal: terms, data processing agreement, privacy notice, grievance contact.

**Dependencies:** Stage 3 gate; legal memo from Stage 0; pricing decision.

**Deliverables:** 10 paying associations; documented onboarding playbook with time per association; support ratio data.

**Risks:** onboarding takes weeks per association and does not scale (this is the most likely failure at this stage; mitigation: measure and automate the slowest step first); an incident with money in a non-pilot association; sales and support consume all engineering time.

**Acceptance criteria**

- Median onboarding under 5 working days of calendar time and under 6 hours of founder effort per association (targets, to be recalibrated).
- Zero cross-tenant incidents.
- Support tickets per association per month tracked and trending down.
- A full restore drill succeeds and meets RPO/RTO.

**Deferred:** native apps, virtual accounts, public API, sharding.

### Stage 5: Scale and automation

**Objectives:** operate 100 associations economically and start reducing manual work.

**Components**

- Per-flat virtual accounts through a banking partner, if the pilot data shows they cut reconciliation work enough to justify the compliance weight (open decision O7).
- Bank connectivity (account aggregator or bank APIs) to replace statement uploads where feasible.
- Auto-verification of high-confidence matches enabled by association, with limits and daily review summary.
- Conversational WhatsApp (menu intents, claim flow, receipt retrieval).
- Public API and outbound webhooks for associations that need integration (accounting software export, access control vendors).
- Database scaling: connection pooler, read replica for reports, partitioning of large append-only tables.
- Integrity: per-association hash chain on audit events; SBOM and build provenance.
- Reporting enhancements: forecasts, budget versus actual, owner statements, committee dashboards.
- Kubernetes only if the number of independently deployed services demands it.

**Dependencies:** Stage 4 gate; at least 6 months of production data.

**Deliverables:** 100 associations; reduced support ratio; automation metrics.

**Risks:** building automation for a problem the data shows is not the bottleneck; banking partner delays and compliance burden for virtual accounts; WhatsApp policy changes.

**Acceptance criteria:** support hours per association per month below the Stage 4 baseline by a stated percentage; scaling load tests pass at 1,000 associations' worth of synthetic data; restore drill on partitioned data passes.

**Deferred:** native apps, sharding, ISO 27001.

### Stage 6: Native apps and platform

**Objectives:** add capabilities that are worth their cost only at scale.

**Components (each requires evidence of need first)**

- React Native / Expo apps for residents if PWA metrics show push, camera or biometric limits are costing payments.
- Tenant placement across multiple Postgres clusters; control-plane database; online tenant move tooling.
- Organisation features: builder or facility-management company dashboards across associations, with separate organisation-level permissions.
- Backend-for-frontend layer if native clients conflict with web response shapes (section 12.10).
- Advanced fraud and anomaly detection.
- ISO 27001 or SOC 2 if selling to enterprises or townships.
- Extraction of messaging or PDF rendering into separate services if triggers in section 6.5 fire.

**Dependencies:** Stage 5 gate; revenue that funds a larger team.

**Deliverables:** for each adopted item, a written evidence summary, a metric target set before work starts, and the shipped capability with its runbook and monitors.

**Risks:** premature platform building; a mobile codebase that doubles QA effort without increasing payments.

**Acceptance criteria:** each item ships with its metric target defined before work begins; items without measured need are dropped from the plan.

**Deferred:** multi-country support, multi-currency, marketplace and vendor services.

### 18.1 Critical path and what to cut

The critical path runs through three items that depend on third parties and have long lead times: the gateway merchant onboarding for the pilot, WhatsApp template approval and sender number setup, and obtaining real bank statements in varied formats. Start all three in Stage 0.

If time or cash runs short, cut in this order and keep the earlier items: reports beyond the basic five, second regional language, expenses approval workflow depth, conversational WhatsApp, PWA offline caching. Do **not** cut: the journal and invariants, tenant isolation tests, the evidence/verification separation, idempotency, restore drills, and the penetration test. Those are what separate a bookkeeping product from a liability.

### 18.2 Mapping to the research (build better, match, avoid)

| From section 5 | Stage |
| --- | --- |
| Match: statement import and matching, receipts, reminders, expense records, reports | 3 |
| Match: online payment link | 2 |
| Build better: honest payment states, explainable invoices, absentee-owner statements | 1 to 3 |
| Build better: no-install resident access through WhatsApp link and PWA | 2 |
| Build better: officer term handover | 4 |
| Defer: virtual accounts, bank APIs | 5 |
| Avoid: visitor management, gate hardware, marketplace, ads, aggregator licence | not planned |

## 19. Architecture decision records

Each record states the context, the decision, the alternatives rejected, the consequences accepted, and the condition that would reopen it. All are **Proposed** as of 2026-11-11 and become **Accepted** when the founder approves them (open decision O1). Once accepted, an ADR is changed only by a new ADR that supersedes it. In the repository these live as one file each under `docs/adr/`.

### ADR 1: Modular monolith with hexagonal modules

- **Context:** Small team, one product, strong consistency needs across billing, payments and ledger, and no proven need for independent scaling.
- **Decision:** One deployable backend codebase split into modules with enforced boundaries (domain, application, adapters, API). Modules talk through published interfaces and events. Import rules are checked in CI.
- **Alternatives:** microservices from day one (distributed transactions across money flows, operational load); a plain unstructured monolith (boundaries erode, extraction later becomes a rewrite).
- **Consequences:** Transactions span modules where needed; one deploy pipeline; discipline is enforced by tooling, not goodwill. Extraction is possible later along the seams (section 6.5).
- **Revisit when:** an extraction trigger in section 6.5 fires, such as a module needing a different scaling profile or a separate team owning it.

### ADR 2: Shared-schema multi-tenancy with PostgreSQL row-level security

- **Context:** Thousands of small tenants are the target. Isolation failures are the worst class of bug.
- **Decision:** One schema, `association_id` on every tenant row, composite primary and foreign keys, RLS with FORCE on every tenant table, a non-owner application role without BYPASSRLS, tenant context set per transaction. A `tenant_placement` table preserves the option to route a tenant to a dedicated database.
- **Alternatives:** database per tenant (strongest isolation, but migrations, connection counts and cost grow linearly with tenants); schema per tenant (migration and catalog bloat at thousands of tenants); application-level filtering only (one forgotten filter becomes a breach).
- **Consequences:** Cheap onboarding and uniform migrations. Every query path depends on correct context setting, so isolation tests are a release gate. Noisy-neighbour and large-tenant issues are handled by placement later.
- **Revisit when:** a customer contractually requires dedicated infrastructure, or a single tenant dominates load.

### ADR 3: Double-entry ledger with integer paise from day one

- **Context:** Shortcut designs (a balance column per unit) cannot explain themselves, cannot be audited, and break on corrections.
- **Decision:** All financial effects post to an immutable double-entry journal with a suspense account. Money is stored as `bigint` paise. Corrections are new entries. Invoices and receipts are immutable once issued. Numbering is gap-free per association, kind and financial year.
- **Alternatives:** single-entry receivables table (cheaper now, but expense, fund and bank accounting later require a rewrite); `numeric` decimals (permits sub-paisa drift); event sourcing the whole system (more machinery than the domain needs).
- **Consequences:** Slightly more design work in Stage 1. Reports, reconciliation and audit become straightforward. Developers must learn accounting vocabulary, which is a cost worth paying.
- **Revisit when:** a multi-currency tenant appears (the currency column is added then).

### ADR 4: PostgreSQL as the job queue and outbox; defer Redis, Celery, Kafka

- **Context:** Needs are transactional reliability, modest throughput and low operational overhead. The brief's expected stack included Redis and Celery.
- **Decision:** Transactional outbox and a job queue in PostgreSQL using `FOR UPDATE SKIP LOCKED`, with priority queues, per-tenant concurrency caps, retries, dead letters and schedules. Redis, Celery, RabbitMQ and Kafka are not introduced at launch.
- **Alternatives:** Redis + Celery (extra system, queue and database can disagree about whether work exists, weaker retry semantics for money-adjacent work); Kafka (large operational cost for a problem that does not exist yet); managed cloud queue (fine, but loses atomic enqueue with business data).
- **Consequences:** One fewer system to run and monitor. Enqueueing is atomic with business state. Throughput ceiling is far above planned load; the triggers for adding something are in section 15.4.
- **Revisit when:** sustained job throughput or fan-out requirements exceed what the database handles comfortably, or independent consumers need durable fan-out.

### ADR 5: Application stack: FastAPI, SQLAlchemy 2, PostgreSQL 16+, Next.js, TypeScript

- **Context:** Small team, API-first, generated clients for web and mobile, strong typing around money.
- **Decision:** FastAPI with Pydantic v2 and SQLAlchemy 2 with Alembic for the backend; Next.js with TypeScript, Tailwind and shadcn/ui for the web, with an OpenAPI-generated TypeScript client and TanStack Query. PostgreSQL 16 or later. Sentry and OpenTelemetry for observability. Docker for packaging.
- **Alternatives:** Django + DRF (strong admin and batteries, but less natural fit for typed async-first APIs and generated contracts; a legitimate alternative if the team already knows Django well); NestJS (single language, but weaker numeric and accounting libraries and testing tools for the property-based approach used here); Rails or Laravel (productive, but a poor fit for a TypeScript/OpenAPI client pipeline and for the team's skills as stated).
- **Consequences:** Two languages in the repository (Python and TypeScript), bridged by the OpenAPI contract. Hiring and skills should be checked against this choice (open decision O1).
- **Revisit when:** team skills strongly favour another stack. The architecture does not depend on the framework, only on the boundaries.

### ADR 6: Payments: never hold funds; separate claim, evidence, verification and allocation

- **Context:** Holding or routing customer funds triggers RBI payment aggregator authorisation and heavy compliance. Residents' reports of payment are frequently wrong or fraudulent.
- **Decision:** CommunityOS does not hold funds. Online collection uses a licensed gateway with settlement directly to the association's account. All payments pass through the four stages in section 11.3, and the UI never reports "paid" before verification. Per-flat virtual accounts are modelled as a payment instrument type now and offered later through a banking partner.
- **Alternatives:** become a payment aggregator (licence, net-worth and audit requirements, out of reach for the stage); pooled collection account owned by the company (same regulatory problem and worse trust); trust claims (fast, but destroys ledger reliability).
- **Consequences:** Dependence on gateway and bank partners and their onboarding times; honest status model; slightly more steps for the treasurer, offset by reconciliation automation.
- **Revisit when:** regulatory counsel advises a different structure, or volume justifies a banking partnership.

### ADR 7: WhatsApp as a channel behind a provider interface, via a BSP first

- **Context:** WhatsApp is how residents already communicate, but it is a third-party channel with policy, template and cost constraints, and others already advertise WhatsApp dispatch (section 3).
- **Decision:** All business logic lives in the core API. A `MessagingProvider` interface isolates the BSP or Meta Cloud API. Start with a BSP for onboarding speed; keep every action also available on web/PWA. Consent, quiet hours, template versions and delivery tracking are first-class tables.
- **Alternatives:** WhatsApp-only product (a policy change or number ban becomes an outage of the whole business); direct Cloud API from day one (more integration and compliance work before there is volume); SMS-first (lower engagement and its own DLT template regime).
- **Consequences:** BSP markup and a platform dependency; templates need lead time; fallbacks (SMS, email, print) required.
- **Revisit when:** BSP markup becomes material, a BSP limit blocks a needed feature, or Meta policy changes.

### ADR 8: REST with OpenAPI instead of GraphQL

- **Context:** Command-oriented domain, money writes needing idempotency, per-resource authorisation, generated clients for several platforms.
- **Decision:** Versioned REST API under `/v1` with an OpenAPI 3.1 contract, RFC 9457 errors, cursor pagination, ETag concurrency, idempotency keys, and purpose-built summary endpoints for screens.
- **Alternatives:** GraphQL (flexible reads, but authorisation per field, cost control and idempotent mutations add risk without a current need); tRPC (couples clients to the TypeScript server and excludes native apps).
- **Consequences:** A few more endpoints for aggregate screens; excellent tooling and simple security review.
- **Revisit when:** three or more clients demonstrably struggle with over- or under-fetching.

### ADR 9: PWA first; native mobile apps later and only on evidence

- **Context:** Residents mostly need to view dues, pay and receive receipts. Install friction is a competitor weakness hypothesis (section 5.4). Two native codebases double testing and release effort.
- **Decision:** Ship the resident experience as an installable PWA built from the same Next.js app, with WhatsApp links as the entry point. Build React Native / Expo apps in Stage 6 only if metrics show that push reliability, camera capture, biometrics or store presence are costing payments or retention. The API is already mobile-ready (tokens, device sessions, idempotency, push abstraction).
- **Alternatives:** native apps first (matches competitors, slows time to pilot); Flutter (acceptable, but loses the TypeScript sharing with the web); hybrid wrapper (store presence without native quality).
- **Consequences:** iOS web push limits and no store presence at launch; much faster pilot. Some committees may equate "no app" with "not serious"; this must be tested in interviews.
- **Revisit when:** the Stage 6 evidence conditions are met.

### ADR 10: Allocation as a declarative, versioned rule model with run snapshots

- **Context:** The brief lists seven allocation modes. Hand-coding each creates inconsistent rounding and unexplainable results.
- **Decision:** A single pure allocation function interprets a policy version (components, eligibility, basis, multipliers, rounding, caps). The seven modes are templates over the same structure. Policy versions are immutable once used; runs store input snapshots; results carry explanations that render on the invoice.
- **Alternatives:** one class per mode (drift, duplicated rounding bugs); a general scripting language for rules (power without safety, harder to test and explain); spreadsheets uploaded by the treasurer (flexible, but no integrity).
- **Consequences:** The model must be rich enough for real policies (an escape hatch for manual weights); testing is property-based and strong.
- **Revisit when:** pilot data show a rule type the model cannot express without hacks.

### ADR 11: Identity: global users, per-association parties, dated unit relationships and role assignments

- **Context:** One person can own a flat in one association, rent in another, and serve as treasurer in a third. Ownership and tenancy change over time, and officers rotate.
- **Decision:** `users` are global identities. `parties` are each association's own record of a person or entity, optionally linked to a user. `unit_relationships` and `role_assignments` are effective-dated and scoped. Authorisation checks both permission and relationship through one central function with deny by default.
- **Alternatives:** user belongs to exactly one association (breaks multi-association people and portability); flat "role on user" (cannot express per-unit relationships or terms of office).
- **Consequences:** More complex joins and onboarding logic; accurate history, absentee-owner statements and clean officer handover.
- **Revisit when:** not expected to change; extensions (organisation-level roles) are additive.

## 20. Assumptions, risks, technical debt, open decisions and sources

### 20.1 Assumptions register

Each assumption is something the design relies on that has not been verified. If one is wrong, the "if wrong" column says what changes.

| ID | Assumption | If wrong |
| --- | --- | --- |
| A1 | Team is one to three engineers plus the founder; no dedicated DevOps, QA or security staff | Roadmap effort and the on-call promise change; hosting choice moves further toward fully managed |
| A2 | India only at launch; English plus one regional language; INR only | Localisation, tax and currency work enter earlier |
| A3 | Target associations have 50 to 1,000 units, average about 200; townships above 3,000 units are rare early customers | Large tenants need earlier performance work and possibly dedicated placement |
| A4 | The treasurer or a small committee operates the product; the association has a bank account in its own name | Associations that pool money through a facility manager need different ownership and approval models |
| A5 | At least one pilot association will share real statements, invoices and allocation rules | Stage 0 and the shadow-mode gate cannot be met; design stays theoretical |
| A6 | Most residents have a smartphone and WhatsApp; a minority (older owners, some tenants) do not | Print, SMS and officer-assisted flows become primary rather than fallback |
| A7 | Single currency (INR); no multi-currency column | Add a currency column and exchange handling in the journal |
| A8 | Financial records must be retained for at least eight years after the financial year closes | Retention periods and storage plans change; confirm with a CA and counsel |
| A9 | Default settlement order in section 11.5 is acceptable to most committees | Make the order a required per-association choice at onboarding |
| A10 | The association is the data fiduciary and CommunityOS is a processor | Consent, notice and contractual structure change; may increase CommunityOS's own obligations |
| A11 | WhatsApp utility messages cost roughly Rs 0.15 to Rs 0.50 each blended, plus BSP fees | Unit economics and reminder defaults change; get written quotes |
| A12 | No Aadhaar, PAN or similar identity numbers need to be collected | Field-level encryption, access controls and legal obligations expand |
| A13 | Scaling estimates in section 15.3 are within a factor of three of reality | Revise stage triggers after load tests |
| A14 | Infrastructure cost ranges in section 15.6 are within a factor of two | Revise pricing floor and runway |
| A15 | Effort estimates in section 18 are within a factor of two, assuming experienced developers | Plan cash and dates against the high end, and expect it to be exceeded |

### 20.2 Risk register

Likelihood (L) and impact (I) are rated low, medium or high from judgement, not data.

| ID | Risk | L | I | Mitigation | Early warning |
| --- | --- | --- | --- | --- | --- |
| R1 | **Unit economics do not support the team.** At the working range of Rs 5 to Rs 8 per unit per month (section 4.3), a 200-unit association yields roughly Rs 1,000 to Rs 1,600 a month (section 15.6), before WhatsApp fees. Ten associations do not pay a salary | High | High | Decide the pricing model and target customer count before building; test willingness to pay in Stage 0 interviews; consider a per-association minimum, paid onboarding, or an add-on for reconciliation; keep infrastructure cost low | Pilot refuses to pay any amount; interviews anchor on free |
| R2 | **Large incumbents bundle the same features at no extra cost** (MyGate, NoBrokerHood and ADDA already advertise accounting, gateways and reconciliation) | High | High | Compete on workflow quality for treasurers and honest payment states, not feature count; avoid gate and visitor features; accept that the segment may be associations unhappy with bundled suites | Pilot's current vendor ships a feature matching the wedge |
| R3 | **Payment regulation.** Handling funds or routing settlement can drift into payment aggregator territory | Medium | High | Never hold funds (ADR 6); settlement directly to association accounts; legal review before any virtual account or pooled flow | Gateway or bank requests a structure that puts funds through CommunityOS |
| R4 | **WhatsApp dependency.** Template rejection, quality rating loss, number ban or pricing change | Medium | High | Provider interface, SMS/email/print fallbacks, web/PWA parity, conservative sending rates and consent hygiene | Quality rating drops; template rejection rate rises |
| R5 | **Onboarding does not scale.** Importing messy unit lists and statements takes weeks per association | High | High | Treat import tooling as a product, not a script; measure time per association from the pilot; automate the slowest step first | Onboarding exceeds one week or six founder hours |
| R6 | **Bank statement format variance** breaks parsing and erodes trust in matching | High | Medium | Manual column mapper, parser corpus, review queue with reasons, no silent skipping | Auto-match rate falls on a new bank |
| R7 | **Cross-tenant leak** from a missing filter or context bug | Low | Critical | RLS, composite keys, generated isolation tests as a release gate, external penetration test | Any isolation test failure; any RLS bypass in code review |
| R8 | **Small-team fragility.** Key person risk, founders on call, support consumes engineering | High | Medium | Runbooks, managed services, explicit support hours in the SLA, external reviewer for money code | Support hours exceed a set fraction of engineering time |
| R9 | **Research gaps.** Competitor findings rest on public pages and review sites; Bhupe, DGate and several products were not tested hands-on | High | Medium | Stage 0 hands-on pass and interviews; treat the positioning as hypothesis until then | Interviews contradict a hypothesis in section 5 |
| R10 | **Adoption by treasurers.** Habit, Excel, a trusted CA and a committee that distrusts new tools | Medium | High | Shadow mode, exports the CA accepts, gradual module adoption, a treasurer-first UI | Pilot treasurer keeps parallel spreadsheets after Stage 2 |
| R11 | **Regulatory shifts** (DPDP rules, RBI directions, GST treatment of association charges, WhatsApp commerce policy) | Medium | Medium | Legal memo in Stage 0; configuration over code for tax and consent; watch list | New notification or circular |
| R12 | **Financial bug in production** (wrong allocation, double credit, lost payment) | Low | Critical | Property-based tests, invariants, shadow mode, restore drills, dry-run preview with checker, feature flags | Invariant monitor fires |
| R13 | **Scope creep** into gate security, visitor management, marketplace, community social features | High | Medium | The "avoid" list in section 5 and the stage gates; any new module needs an ADR | Backlog items outside finance and communication |

### 20.3 Deliberate technical debt

Shortcuts accepted on purpose, with the condition that triggers repayment. Debt not on this list is a defect.

| Shortcut | Why acceptable now | Repay when |
| --- | --- | --- |
| No Redis, Celery or broker | Postgres queue is sufficient (ADR 4) | Triggers in section 15.4 |
| One CommunityOS-level WhatsApp sender number | Faster onboarding, fewer templates | A large association or builder requires its own sender |
| Statement upload instead of bank APIs | Works with any bank | Stage 5 evidence that upload effort limits growth |
| Keyword and menu WhatsApp intents | Predictable, cheap, safe | Support data shows free-text demand |
| Audit trail without hash chain | Database privileges plus triggers deter tampering | Stage 5 |
| No antivirus scanning on uploads before Stage 3 | Files are private, not executed, and downloads are attachment-only | Stage 3 (before external users upload at volume) |
| Provider-managed encryption keys only | Reasonable baseline | Stage 4 field-level encryption for bank details |
| Reports computed on demand from the primary database | Volume is small | Read replica at scale stage S3 |
| One regional language | Cost of translation and QA | Pilot geography expands |
| Manual penetration test annually, not continuous | Cost | Enterprise customers require more |
| Tax (GST) fields modelled but not enabled | Awaiting CA decision (O6) | Decision O6 closes |
| PWA offline caching read-only | Enough for dues and receipts | Native apps or evidence of offline writes mattering |

### 20.4 Open decisions needing founder approval

These need an answer, not more analysis. The "blocks" column says what stalls until it is decided.

| ID | Decision | Options | Recommendation | Blocks |
| --- | --- | --- | --- | --- |
| O1 | Approve decisions D1 to D12 (section 1), the ADRs in section 19, and confirm the stack fits team skills | Approve, amend, or choose Django/NestJS for the backend | Approve; if your strongest skill is Django, say so and ADR 5 will be revisited, as the boundaries do not change | Stage 0 end |
| O2 | Payment gateway provider and merchant model for associations | Provider with marketplace / sub-merchant onboarding versus one merchant account per association | Shortlist two providers and get written terms on onboarding time, fees and settlement before choosing | Stage 2 |
| O3 | WhatsApp provider | BSP versus direct Cloud API | BSP first (ADR 7); choose after quotes and template approval trial | Stage 2 |
| O4 | Pricing model and target price | Per unit per month, per association per month, tiered, plus add-ons | Do not fix a price until O2 and O3 quotes arrive; test willingness to pay in interviews | Stage 2 launch |
| O5 | Legal structure for data: fiduciary versus processor, consent categories, retention and erasure policy | Get counsel opinion | Obtain a short written opinion in Stage 0 | Stage 4 launch; consent copy in Stage 2 |
| O6 | GST and accounting treatment of association charges and of CommunityOS's own fees | Ask a CA experienced with housing societies | Obtain a written note; keep fields modelled but off | Stage 3 reports |
| O7 | Virtual accounts through a banking partner | Pursue, defer, or never | Defer to Stage 5 unless the pilot proves reconciliation burden is the top pain | Stage 5 |
| O8 | Cloud/hosting provider | Major cloud India region versus domestic provider | Choose on PITR with verified restore, India region and reachable support | Stage 1 start |
| O9 | First regional language and launch city | Based on the pilot's location and resident language | Pilot's dominant language | Stage 2 |
| O10 | Team and external review capacity for money code | Hire, contract a reviewer, or accept founder self-review with checklist | Budget for a part-time external reviewer from Stage 1 | Stage 1 |

### 20.5 Actions for the founder

1. Browse Bhupe and DGate yourself (public pages and any demo you can reach without bypassing logins) and send notes. This document marks both as **Not verified**.
2. Request demos of MyGate, ADDA, NoBrokerHood and ApnaComplex accounting modules as a prospective customer would, and run the test plan in section 4.2.
3. Interview at least eight treasurers or secretaries, two absentee owners and one CA who audits associations.
4. Confirm or amend decisions D1 to D12 and open decisions O1 to O10.
5. Start the long-lead items: gateway merchant onboarding for the pilot, WhatsApp number and template approval, and bank statement collection from the pilot.

### 20.6 Sources and evidence caveat

Evidence labels are defined in section 1. **Access caveat:** the pages below were fetched in full only for ADDA billing and pricing, the NoBrokerHood accounting page, the ApnaComplex collection gateway page, and the MyGate changelog and platform-fee pages. Every other source was read as a search-result extract. No product was logged into, no login was bypassed, and nothing in this document claims to have tested a competitor's application. Bhupe and DGate could not be retrieved and are marked **Not verified**. Competitor claims labelled DOC or ADV describe what a vendor publishes, not what the product does in practice. Prices and rates were read on or before 2026-11-11 and change often.

**Competitor and market sources**

- [MyGate: society accounting software](https://mygate.com/society-accounting-software/)
- [MyGate admin FAQ: flat numbers in bank statement transaction descriptions](https://adminfaq.mygate.com/articles/129702-is-it-possible-to-view-flat-numbers-along-with-the-transaction-description-in-our-bank-statement)
- [MyGate changelog, June 2026 (PDF)](https://mygate.com/wp-content/uploads/2026/08/Changelogs-June-26.pdf)
- [MyGate: introduction of platform fee on app payments](https://mygate.com/blog/mygate/introduction-of-platform-fee-on-mygate-app-payments/)
- [MyGate: society management system](https://mygate.com/society-management-system/)
- [ADDA: society billing software](https://ind.adda.io/society-billing-software)
- [ADDA: pricing](https://ind.adda.io/pricing)
- [ADDA blog post on payments](https://blog.ind.adda.io/?p=22650)
- [NoBrokerHood: society accounting system](https://www.nobrokerhood.com/solutions/society-accounting-system)
- [NoBrokerHood: auto reconciliation](https://www.nobrokerhood.com/blog/auto-reconciliation/)
- [ApnaComplex: collection gateway](https://eks.apnacomplex.com/collection-gateway)
- [Techjockey: NoBrokerHood listing](https://www.techjockey.com/detail/nobrokerhood)
- [SoftwareSuggest: NoBrokerHood listing](https://www.softwaresuggest.com/nobrokerhood)
- [G2: ApnaComplex reviews](https://www.g2.com/products/apnacomplex/reviews)
- [Capterra: MyGate reviews](https://www.capterra.com/p/212555/MyGate/reviews/)
- [GetApp: MyGate](https://www.getapp.com/operations-management-software/a/mygate/)
- [Torvi](https://torvi.pages.dev/) and [Nandy](https://nandy-landing.pages.dev/) (WhatsApp-native newcomers; landing pages only)
- [Unitify: pricing](https://unitify.com/pricing) (non-Indian reference)
- [Buildium: best apartment management software](https://www.buildium.com/blog/best-apartment-management-software/) (non-Indian reference)

**Regulation and platform sources**

- [RBI press release on Payment Aggregator Directions, 2025](https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=61218)
- [AZB & Partners: DPDP timelines](https://www.azbpartners.com/?p=87811)
- [Meta: WhatsApp Business pricing](https://developers.facebook.com/docs/whatsapp/pricing)
- [Whautomate: WhatsApp Business API pricing in India](https://whautomate.com/whatsapp-business-api-pricing-india)
- [Ecorpit: WhatsApp Business API cost in India](https://ecorpit.com/whatsapp-business-api-cost-india-d2c-2026/)
- [AiSensy: WhatsApp pricing update, October 2026](https://m.aisensy.com/blog/whatsapp-pricing-update-october-2026/)

The RBI, DPDP and pricing sources are secondary or vendor summaries in several cases. Treat the regulatory points as prompts for counsel, not as legal advice.

## Addendum: decisions after this review (12 November 2026)

### Configuration, brand and theme (ADR-0005)

- All brand, theme tokens, languages, plans, the feature catalogue and community type presets live in `config/platform/` as JSON, each with a JSON Schema. A validator runs in CI and checks schemas, colour contrast, feature dependency cycles and that every API operation names a feature in the catalogue.
- Code never hard-codes the product name or raw colours; a brand lint blocks it. Repository, package and environment variable names stay neutral (`community-platform`, `@platform/*`, `APP_`) so the product can be renamed or white-labelled without code changes.

### Feature control and API enforcement (ADR-0007)

- One function, `entitlements()`, decides whether a feature is on for a community in a fixed order: core features, platform state (on, off, early-access rollout), plan and add-ons, community type preset, owner override, committee choice, then dependencies.
- Every OpenAPI operation declares `x-feature` and `x-feature-mode` (`block_all` or `reads_allowed`). A middleware refuses switched-off features with HTTP 403 and error `plt.feature_not_enabled` (with `feature_key` and `reason`). The same check guards public pay links, file downloads, search, exports, background jobs and notifications. Payment provider webhooks are never blocked.
- Switch safety: changes are broadcast with PostgreSQL LISTEN/NOTIFY on `feature_changed`; platform-wide state is cached for at most 2 seconds with a database fallback, so a kill switch is effective everywhere within 2 seconds. Every switch first produces an impact preview with a `preview_token`; applying with a stale token is refused (`plt.feature_preview_stale`).
- New tables: platform feature state, per-community feature overrides with scope, subscription add-ons, feature requests and community types. A CI suite tests every operation with its feature off.

### Direct UPI collection (ADR-0006, proposed)

UPI intent links and QR codes to the society's own merchant UPI ID, with the exact amount and a unique reference stored per payment. The resident reports the UTR; the payment is confirmed only by a matching bank statement line (auto-match on reference, amount and date). The payment gateway stays as an optional path. Bank credit notification APIs come later.

### Villa and plotted layouts

Units gain plot area and built status; billing can use a plot-area basis with different rates for vacant plots. Community types drive unit labels and default features.

### Roles

A user's capabilities are the union of their roles; a beneficiary can never approve their own request. Platform staff have separate support, finance and admin roles, and only the platform admin holds `plt.features.manage`.

### Cost posture

The first unit economics model shows fixed infrastructure, not messaging, is the cost risk at small scale: the planned production setup (about Rs 34,700 a month) breaks even at about 2,600 billed flats at Rs 15, and a lean single-zone setup (about Rs 11,300 a month) at about 850. Whether to start lean is open decision D-9. Until launch the build runs on free tiers (decision D-10).
