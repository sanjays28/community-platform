# 15. Module 4: Finance and accounting (FIN)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 15. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

**Purpose.** Run the society's money end to end: billing, collection, reconciliation, expenses, vendor payments, budgets, audit-ready books and statutory reports. The platform records and verifies; it does not hold resident funds. The technical design (double-entry ledger in integer paise, claim, evidence, verification and allocation model) is in the architecture specification, section 8, and is carried forward in section 31.

**Users.** Treasurer, president, secretary, manager, residents, auditor.

## 15.1 Requirements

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
| FIN-40 | Block collection coordination | Optional (feature `fin.block_collection`, off by default, turned on by two officers including the treasurer). Block representatives see, for their blocks only, each unit's payment status (Paid, Partially paid, Pending, Overdue with days, Payment under verification, On hold) and an earlier-dues flag, with counts such as 40 units, 32 paid, 8 not paid; never amounts, transactions, evidence or bank data. They can send an approved reminder template to the billing contact within limits, log follow-ups and escalate to the treasurer. They cannot change any status, invoice or payment; a claim, screenshot or pending gateway payment never counts as paid. Extends FIN-14 (escalation to the committee) and FIN-30 (collection dashboard). Design: capability-matrix.md, state-machines.md section 2a, calculation-rules.md section 8, screens R-19 and A-28 | P0 | W1 |

## 15.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a treasurer I can generate this month's maintenance bills for all units so that I do not build them in a spreadsheet | Preview shows each unit's amount and the total; publishing produces numbered invoices and sends messages; totals match the preview exactly |
| As a resident I can pay by UPI from a WhatsApp link so that I do not need to install an app | One tap opens the payment page showing the amount and unit; success shows a receipt within 10 seconds |
| As a treasurer I can upload the bank statement and see matched and unmatched credits so that reconciliation takes minutes | At least 90 percent of credits with a reference are matched automatically in pilot data; every unmatched line can be matched by search in two clicks |
| As a president I can approve an expense before payment so that nothing is paid without my knowledge | Expenses above the society's limit cannot be marked paid without approval; the approver is recorded |
| As a block representative I can see which flats in Block A have not paid so that I can nudge neighbours politely | Block A shows 40 units, 32 paid and 8 not paid by status; I see no amounts or payment details; I can send an approved reminder once a week per flat, log what was said and escalate to the treasurer; I cannot mark anything paid |
| As an auditor I can trace any figure in the balance sheet to the underlying documents so that I can sign off | Every number is a link to the account ledger, then to the entry, then to the voucher and attachment |

## 15.3 Business rules

- Collection coordination by block representatives (FIN-40) is read-only over the ledger: it shows a derived status per unit, never an amount, and writes only to the follow-up log and the reminder log. Only a verified allocation, a credit note or the committee's dispute flag changes a status.

- All balances derive from posted ledger entries. Nothing edits a balance directly.
- A posted entry is never changed; corrections are reversing entries with a reason.
- A payment is a claim until verified. Verification can be automatic (bank match) or manual (treasurer), and the method is recorded.
- A closed period rejects new entries dated within it unless reopened by an approver with a logged reason.
- Late fee runs after the grace period and never applies to amounts under dispute.
- The same person cannot create and approve the same demand, expense or adjustment.
- The platform never receives funds on behalf of a society. Gateway and virtual account flows settle directly to the society's account.

## 15.4 Key screens

Billing run, demand preview, invoice detail, collections dashboard, payment claims queue, bank reconciliation, expense entry and approval, vendor ledger, budgets, fund summary, financial statements, period close, auditor portal, resident statement and pay screen.

## 15.5 Notifications and reports

- **Notifications:** bill generated, payment due, payment received, payment failed, claim approved or rejected, overdue reminder (by bucket), receipt, expense awaiting approval, budget overrun, FD maturity, period closed.
- **Reports:** demand register, collection register, aging, defaulters, receipts and payments, income and expenditure, balance sheet, trial balance, ledger, day book, bank reconciliation, fund statement, vendor ledger, budget versus actual, TDS, GST, cash flow.

## 15.6 Data entities and integrations

Account, JournalEntry, Posting, ChargeHead, RateRule, BillingCycle, Demand, DemandLine, Invoice, PaymentClaim, Evidence, Verification, Allocation, Receipt, BankAccount, BankStatementLine, VirtualAccount, Expense, Vendor, VendorBill, Budget, Fund, FixedDeposit, PeriodLock, Mandate. Integrations: payment gateway, banking partner for virtual accounts and statements, account aggregator or statement parsing, Tally and Zoho Books exports, GST and TDS filing partners (later).
