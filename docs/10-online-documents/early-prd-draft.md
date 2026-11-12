# CommunityOS: Product Requirements Document (PRD)

!!! warning "Archived copy of an online document (exported 12 November 2026)"
    This page is a read-only copy of the online document. It is the early PRD draft, superseded by the combined BRD and PRD. The master copy of every requirement, decision and spec is the rest of this `docs/` folder (see `10-online-documents/README.md`). Do not edit this page; change the master files instead.
    
    Online original: <https://claude.ai/artifact/7x4Zf6Z14fq8uvtxecWYVQ>

Nov 11, 2026 · @Sanjay

**Superseded (12 November 2026):** this early PRD draft was folded into the combined BRD and PRD document and then into the project repository's `docs/` folder, which is the master copy (ADR-0001). Use [the combined BRD and PRD](https://claude.ai/artifact/52ejLbxoumMMzKJqwK8npe) for current requirements; its section 49 lists everything decided since, including feature control per community (ADR-0007), villa and plotted layouts, direct UPI collection (ADR-0006), config-driven branding (ADR-0005), the pre-launch spend plan and unit economics. The sections below are kept for history only and are not updated.

## 1. Product overview

CommunityOS lets an Indian residential association bill its members, record its spending, collect payments and reconcile its bank account in one place, while residents pay and get receipts through a WhatsApp link or a web app with nothing to install.

This PRD defines **what** the product does and for whom. The companion document, *CommunityOS: Complete System Architecture & Technical Design Specification*, defines **how** it is built (backend: Python with FastAPI; web: Next.js; database: PostgreSQL). Where the two overlap, requirement IDs here (for example `BIL-3`) are the source and the architecture spec is the design.

### 1.1 The problem

These are working hypotheses from the competitor research, to be confirmed in the Stage 0 treasurer interviews, not settled facts.

- Treasurers run billing and collection on spreadsheets and chase residents on WhatsApp by hand.
- Payments arrive in the bank account with unclear narrations, so matching a credit to a flat takes hours each month.
- Residents say they paid, the committee cannot tell, and disputes follow about how a payment was applied.
- Existing suites (MyGate, ADDA, NoBrokerHood, ApnaComplex) bundle accounting with gate and visitor features, quote-based pricing and app installs.
- Committee terms rotate, and the books, access and history are lost or messy at each handover.

### 1.2 Vision and positioning (hypothesis)

A billing and payments layer for associations in which residents never install anything, every rupee on every bill can be explained, and every payment is either verified or honestly labelled as not yet verified.

### 1.3 Product goals

Targets are proposals for the pilot and are recalibrated with real data.

| # | Goal | Measure | Target |
| --- | --- | --- | --- |
| G1 | Cut the treasurer's monthly effort | Time to issue a billing run and collect for one cycle, against the pilot's previous effort | Less than half |
| G2 | Make reconciliation fast and trustworthy | Share of bank credits matched with high or medium confidence; incorrect auto-verifications | 80 percent matched; zero incorrect |
| G3 | Remove install friction for residents | Share of pilot residents who open their invoice from a message without logging in or installing | 60 percent or more |
| G4 | Make payment status honest | Payments shown as "paid" before verification | Zero |
| G5 | Make bills explainable | Residents who can see why their amount is what it is, from the invoice itself | Every invoice line |
| G6 | Make officer handover safe | Handover completed without losing history or leaving old officers with access | Every term change |

### 1.4 Non-goals

The following are deliberately out of scope. Each has been rejected on cost or risk grounds in the architecture spec.

- Visitor management, gate security hardware or guard apps.
- A marketplace, vendor services, classifieds or advertising.
- Holding, pooling or routing resident money (CommunityOS is not a payment aggregator).
- Payroll, statutory tax filing, or replacing the association's chartered accountant.
- Multi-country or multi-currency support.

### 1.5 Terms used in this document

| Term | Meaning |
| --- | --- |
| Association | The tenant: a housing society, apartment owners association, or resident welfare association |
| Unit | A flat, villa or plot that is billed |
| Party | The association's record of a person or entity (owner, tenant, occupant, vendor) |
| Billing party | The party an invoice is addressed to for a period |
| Billing run | A reviewed, approved batch that issues invoices to many units |
| Claim | A resident's report of a payment (not money) |
| Evidence | A gateway event, bank statement line or cash entry that proves something happened |
| Verification | A person or rule confirming evidence is money in the association's account |
| Maker and checker | Two different officers: one prepares, the other approves |
| Advance | Money received for a unit beyond what is currently due |

## 2. Personas, jobs to be done and permissions

The treasurer is the primary customer and the person who decides whether the product survives; residents are the volume users who decide whether collection improves.

### 2.1 Personas

| Persona | Who they are | Main jobs to be done | Biggest frustration (hypothesis) | Main channel |
| --- | --- | --- | --- | --- |
| **Treasurer** (primary buyer and user) | Volunteer owner-resident, often with a day job; may be a retired professional | Issue monthly bills correctly; know who has paid; reconcile the bank; show the committee and auditor clean books | Hours lost matching bank credits and answering "did you get my payment" | Admin web app on laptop, sometimes phone |
| **Secretary** | Runs day to day operations and communication | Send notices, handle requests, approve expenses with the treasurer | Repeating the same dues update to many residents | Admin web, WhatsApp |
| **President** | Chairs the committee, final approver | Approve budgets, big expenses and billing runs; see a monthly summary | Not trusting numbers they cannot check | Phone, short summaries |
| **Auditor or CA** | External professional who audits the books | Read ledger, trial balance, bank reconciliation, supporting documents | Incomplete trails and unexplained entries | Read-only web, exports |
| **Resident owner** | Lives in the flat | See what is due, pay, get a receipt, dispute an amount | Not understanding the bill; no proof of payment | WhatsApp link, PWA |
| **Tenant** | Rents the flat; may pay on the owner's behalf | See dues, pay, get receipts the owner can use | Unclear who is responsible; no receipt for the owner | WhatsApp link |
| **Absentee owner** | Owns a flat but lives elsewhere; often NRI | Get a clear statement; pay remotely; see what the tenant paid | No visibility into the flat's account or arrears | WhatsApp, email, web |
| **Facility or property manager** | Company or person running operations for the association | Record expenses and vendor bills under delegated authority | Approval delays; unclear limits | Admin web |
| **Platform support** (CommunityOS staff) | Our own team | Diagnose issues, fix data on request, never see more than needed | Blind spots; risk of over-broad access | Support console with audited, time-limited access |

### 2.2 Jobs to be done in one line each

- Treasurer: "When the month starts, I want to issue correct bills in minutes and know by the 10th who has not paid."
- Resident: "When I get a bill, I want to understand it, pay in under a minute, and have proof."
- Absentee owner: "When I am abroad, I want one statement of what I owe and what was paid for my flat."
- President: "Before I approve, I want to see what changed since last month and why."
- Auditor: "At year end, I want every figure traced to a record without asking the treasurer."

### 2.3 Permissions summary

Authorisation checks both a role and the person's relationship to the unit (architecture spec section 9). This table is the product-level view; the exact permission list lives in the architecture spec.

| Capability | Treasurer | Secretary | President | Auditor | Resident owner | Tenant | Absentee owner | Facility manager |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Prepare a billing run | Yes | No | No | No | No | No | No | No |
| Approve a billing run | Yes, if not the preparer | No | Yes | No | No | No | No | No |
| Record cash or cheque | Yes | No | No | No | No | No | No | No |
| Verify a payment | Yes | No | Yes, as second approver | No | No | No | No | No |
| Create expense | Yes | Yes | No | No | No | No | No | Yes, within limit |
| Approve expense | Yes | Yes | Yes, above limit | No | No | No | No | No |
| View all unit balances | Yes | Yes | Yes | Yes | No | No | No | Limited |
| View own unit's dues and receipts | Yes | Yes | Yes | n/a | Yes | Yes | Yes | n/a |
| Report a payment (claim) | On behalf | On behalf | On behalf | No | Yes | Yes | Yes | No |
| View audit trail | Yes | Yes | Yes | Yes | No | No | No | No |
| Change bank account details | Request only | No | Approve | No | No | No | No | No |
| Export data | Yes | Yes | Yes | Yes | Own data | Own data | Own data | No |

Two rules apply everywhere: one person cannot both prepare and approve the same money action, and a resident never sees another resident's balance, phone number or payment history.

## 3. Release scope

The product ships in three releases that follow the seven-stage roadmap in the architecture spec: the Pilot release proves the money loop with one association, the Launch release makes it safe and repeatable for ten, and later releases add automation only where data shows a need.

### 3.1 Releases

| Release | Roadmap stages | Who uses it | Exit gate |
| --- | --- | --- | --- |
| **R0 Validate** | Stage 0 | Founder, pilot association interviews | Pilot committed in writing; open decisions closed |
| **R1 Pilot (MVP)** | Stages 1 and 2 | One pilot association, its officers and residents | Pilot runs one real billing cycle end to end through the product |
| **R2 Launch** | Stages 3 and 4 | First 10 paying associations | Ten associations onboarded without database edits; penetration test passed |
| **R3 Scale** | Stage 5 | Up to 100 associations | Support load per association falling; restore drill passes |
| **R4 Platform** | Stage 6 | Larger associations, builders, native app users | Each item has a measured need before it is built |

### 3.2 Capability by release

M = must have in this release, S = should have, blank = not in this release.

| Capability | R1 Pilot | R2 Launch | R3 Scale | R4 Platform |
| --- | --- | --- | --- | --- |
| Association, blocks, units, parties, unit relationships; CSV import with validation | M | M | M | M |
| Phone OTP login, roles, officer second factor | M | M | M | M |
| Chart of accounts, double-entry ledger, fiscal periods | M | M | M | M |
| Allocation policies: equal, area, BHK, mixed; dry run preview | M | M | M | M |
| Additional allocation templates: floor, occupancy, custom weights | S | M | M | M |
| Billing run with maker and checker approval | M | M | M | M |
| Invoice PDF, gap-free numbering, credit notes | M | M | M | M |
| Late fee and interest rules | S | M | M | M |
| Manual payment entry: cash, cheque, bank transfer | M | M | M | M |
| Online payment link through a gateway | M | M | M | M |
| Payment claims and verification (claim, evidence, verify, allocate) | M | M | M | M |
| Receipts, reversals, advances | M | M | M | M |
| Resident PWA: dues, pay, claim, receipts | M | M | M | M |
| WhatsApp outbound: invoice, reminder, receipt, OTP | M | M | M | M |
| One regional language plus English | S | M | M | M |
| Bank statement import and matching engine |  | M | M | M |
| Suspense account and unidentified credits queue |  | M | M | M |
| Expenses, vendors, approvals, attachments |  | M | M | M |
| Standard reports (section 9) | S | M | M | M |
| Absentee-owner statement |  | M | M | M |
| Officer term handover |  | M | M | M |
| Self-serve onboarding wizard and templates |  | M | M | M |
| Support console with audited access |  | M | M | M |
| DPDP workflows: consent records, access, correction, erasure | S | M | M | M |
| Subscription billing for CommunityOS itself |  | M | M | M |
| Auto-verification of high-confidence matches |  |  | M | M |
| Conversational WhatsApp (menu, claim flow, receipt) |  |  | M | M |
| Bank connectivity (account aggregator or APIs) |  |  | S | M |
| Per-flat virtual accounts |  |  | S | M |
| Public API and outbound webhooks |  |  | M | M |
| Budget versus actual, forecasts |  |  | S | M |
| Native Android and iOS apps |  |  |  | S |
| Organisation dashboard for builders and facility companies |  |  |  | S |

### 3.3 What "done" means for R1 Pilot

The pilot is complete only when all of these hold:

1. The pilot association's last three months are reproduced in shadow mode to the paisa.
2. Residents pay at least one real cycle through the product.
3. No payment is ever displayed as paid before verification.
4. The treasurer confirms the effort saved against the earlier process.
5. The pilot association agrees, in writing, to continue or to pay.
