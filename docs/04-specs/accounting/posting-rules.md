# Posting rules

Status: Draft, needs review by a chartered accountant before the first pilot.
Requirements: FIN-04 to FIN-21, FIN-26, FIN-29, FIN-33, USP-01. Accounts: `chart-of-accounts.md`. Calculations: `calculation-rules.md`. States: `../state-machines.md`.

This file is the **only** place that says which accounts a business event debits and credits. Code must implement exactly these rules in `backend/app/modules/fin/posting.py`, one function per event, each covered by the worked examples below as tests. If an event is not listed here, code must not post it: raise an error and ask for a spec change.

## Rules that apply to every posting

1. Every business event creates exactly **one** journal entry in the same database transaction as the event record (invoice, payment, expense and so on).
2. Total debits equal total credits (deferred database trigger). Each line has exactly one of `debit_paise` or `credit_paise` positive.
3. Posted entries are never updated or deleted. A correction is a new entry with `reverses_entry_id` pointing at the original (P-90).
4. `entry_date` is the business date of the event in the society's time zone. Posting into a closed period is rejected; corrections for a closed period post into the current open period with a reference to the original date.
5. Lines on 1201 and 2101 must carry `unit_id`; lines on 2301 must carry `vendor_id`; lines on fund accounts carry `fund_id`.
6. Every entry records `source_type`, `source_id`, `posted_by` and a human-readable `memo`.

## Event table

| ID | Event (trigger) | Debit | Credit | Notes |
| --- | --- | --- | --- | --- |
| P-01 | Invoice issued (billing run published, FIN-04) | 1201 Member dues receivable, per unit, invoice total | Per invoice line: the charge head's account (4xxx income, or 3xxx fund for fund heads such as sinking fund); 2312 GST output for tax lines | One entry per billing run, with lines per unit and head, or one per invoice; either is acceptable if totals match. Default: one entry per invoice |
| P-02 | Late fee or interest charged (scheduled job, FIN-13) | 1201, unit | 4106 Late payment charges | Raised as a separate invoice of kind `late_fee` |
| P-03 | One-off charge invoiced (transfer fee, bounce charge, FIN-29) | 1201, unit | Charge head account (for example 4107, 4109) | Separate invoice of kind `one_off` |
| P-04 | Credit note or waiver approved (FIN-04 adjustments) | The same account the original line credited | 1201, unit | Must reference the original invoice line; requires maker-checker |
| P-05 | Debit adjustment approved | 1201, unit | Charge head account | Must reference the original invoice |
| P-10 | Payment verified from gateway webhook (FIN-07) | 1902 Payment gateway clearing, gross amount | 2101 Member credits, unit | Creates the `payment`; allocation is a separate event P-14 |
| P-11 | Payment verified from bank statement line (FIN-09) | 1101 Bank (the statement's account) | 2101 Member credits, unit | |
| P-12 | Cash receipt verified (FIN-08) | 1150 Cash in hand | 2101 Member credits, unit | Maker-checker above the society's cash limit |
| P-13 | Cheque cleared (FIN-08) | 1101 Bank | 2101 Member credits, unit | No posting while the cheque is only received or deposited |
| P-14 | Payment allocated to invoice lines (FIN-11) | 2101 Member credits, unit, allocated amount | 1201 Member dues receivable, unit, same amount | Remainder stays in 2101 as advance (FIN-12) |
| P-15 | Advance auto-applied to a new invoice (FIN-12) | 2101, unit | 1201, unit | Same as P-14, triggered on invoice issue |
| P-16 | Gateway settlement received (from settlement report or bank line) | 1101 Bank, net amount; 5301 Bank and gateway charges, fee including tax | 1902 Payment gateway clearing, gross amount | Clears 1902 |
| P-17 | Cash deposited into bank | 1101 Bank | 1150 Cash in hand | |
| P-18 | Bank credit not identified (statement import) | 1101 Bank | 2601 Suspense: unidentified receipts | Visible on dashboard until cleared |
| P-19 | Suspense item identified to a unit | 2601 Suspense | 2101 Member credits, unit | Then allocate with P-14 |
| P-20 | Opening balances confirmed (FIN-06) | See section "Opening balances" | | |
| P-21 | Financial year closed (FIN-22) | Each 4xxx income account, its balance | Each 5xxx expense account, its balance; difference to 3101 General fund | Surplus credits 3101; deficit debits 3101 |
| P-30 | Vendor bill approved (FIN-15) | Expense account (5xxx) per line, or a fund account (3xxx) when the expense is approved as fund utilisation | 2301 Vendor payables, vendor, net of TDS; 2311 TDS payable, TDS amount | Fund utilisation needs the resolution reference recorded |
| P-31 | Vendor paid (FIN-16) | 2301 Vendor payables, vendor | 1101 Bank or 1150 Cash | |
| P-32 | Expense paid immediately without a bill on credit (small purchase) | Expense account | 1101 Bank or 1150 Cash or 1160 Petty cash | Still requires the bill attachment and approval rules |
| P-33 | TDS deposited to government | 2311 TDS payable | 1101 Bank | |
| P-40 | Refund of member advance approved | 2101 Member credits, unit | 1101 Bank | Maker-checker required |
| P-41 | Refundable deposit received (renovation) | 1101 Bank | 2201 Renovation deposits | Unit dimension recorded |
| P-42 | Refundable deposit returned | 2201 | 1101 Bank | |
| P-43 | Deposit forfeited (by approved decision) | 2201 | 4301 Other income | |
| P-50 | Bank interest credited | 1101 Bank | 4201 Interest on savings account | |
| P-51 | Manual journal (FIN-20) | As entered | As entered | Maker-checker; reason and attachment required; cannot touch 1201, 2101 or 2301 without unit or vendor dimension |
| P-90 | Reversal of any entry (bounce, chargeback, error) | Mirror of the original credits | Mirror of the original debits | `reverses_entry_id` set. For a bounced payment: first reverse its allocations (P-14 mirrored), then the payment (P-10 to P-13 mirrored), then optionally raise a bounce charge (P-03) |

Wave 2 events (fixed deposits, FD interest to funds, petty cash float, amenity fees, payroll) are added to this table before their features are built.

## Rounding

Invoice line amounts are already rounded by the calculation rules. If a society chooses whole-rupee invoices and a pool must still be recovered exactly, the rounding difference posts to 5901 Rounding difference (debit or credit). Payments are never rounded.

## Worked examples (each is a required test)

The examples use a demo society with three flats. Amounts are in rupees for readability; code uses paise.

| Unit | Area (sq ft) |
| --- | --- |
| A-101 | 1,000 |
| A-102 | 1,250 |
| A-103 | 1,500 |

Policy for November 2026: maintenance Rs 3.00 per sq ft (head 4101) plus sinking fund Rs 500 per flat (head 3201). Due date 20 November 2026. Late fee 2% per month after 10 grace days.

### Example 1: Billing run published (P-01)

Invoices: A-101 Rs 3,500 (3,000 + 500), A-102 Rs 4,250 (3,750 + 500), A-103 Rs 5,000 (4,500 + 500). Total Rs 12,750.

| Account | Unit | Debit | Credit |
| --- | --- | --- | --- |
| 1201 Member dues receivable | A-101 | 3,500 | |
| 1201 Member dues receivable | A-102 | 4,250 | |
| 1201 Member dues receivable | A-103 | 5,000 | |
| 4101 Maintenance charges | | | 11,250 |
| 3201 Sinking fund | | | 1,500 |
| **Total** | | **12,750** | **12,750** |

### Example 2: A-101 pays Rs 3,500 by UPI through the gateway (P-10, P-14, P-16)

Webhook verified on 5 November:

| Account | Unit | Debit | Credit |
| --- | --- | --- | --- |
| 1902 Payment gateway clearing | | 3,500 | |
| 2101 Member credits | A-101 | | 3,500 |

Allocation (oldest invoice first):

| Account | Unit | Debit | Credit |
| --- | --- | --- | --- |
| 2101 Member credits | A-101 | 3,500 | |
| 1201 Member dues receivable | A-101 | | 3,500 |

Settlement on 6 November with zero fee:

| Account | Debit | Credit |
| --- | --- | --- |
| 1101 Bank | 3,500 | |
| 1902 Payment gateway clearing | | 3,500 |

If the payment had been by card with a 2% fee plus 18% GST on the fee (Rs 70 + Rs 12.60 = Rs 82.60, illustrative rates):

| Account | Debit | Credit |
| --- | --- | --- |
| 1101 Bank | 3,417.40 | |
| 5301 Bank and gateway charges | 82.60 | |
| 1902 Payment gateway clearing | | 3,500.00 |

Result: A-101 balance in 1201 is zero; 1902 is zero after settlement.

### Example 3: A-102 transfers Rs 5,000 by NEFT, Rs 750 more than due (P-11, P-14)

| Account | Unit | Debit | Credit |
| --- | --- | --- | --- |
| 1101 Bank | | 5,000 | |
| 2101 Member credits | A-102 | | 5,000 |
| 2101 Member credits | A-102 | 4,250 | |
| 1201 Member dues receivable | A-102 | | 4,250 |

Result: A-102 owes nothing and holds an advance of Rs 750 in 2101. When December's invoice is issued, P-15 applies the Rs 750 automatically.

### Example 4: A-103 does not pay; late fee on 30 November (P-02)

Outstanding principal Rs 5,000; 2% gives Rs 100. A late-fee invoice is raised:

| Account | Unit | Debit | Credit |
| --- | --- | --- | --- |
| 1201 Member dues receivable | A-103 | 100 | |
| 4106 Late payment charges | | | 100 |

A-103 now owes Rs 5,100 across two invoices.

### Example 5: Unidentified credit of Rs 1,000, later identified as A-103 (P-18, P-19, P-14)

Import on 2 December:

| Account | Debit | Credit |
| --- | --- | --- |
| 1101 Bank | 1,000 | |
| 2601 Suspense: unidentified receipts | | 1,000 |

Treasurer identifies it as A-103 on 3 December, then allocation applies it by settlement order (oldest due date first: the November invoice, maintenance line first):

| Account | Unit | Debit | Credit |
| --- | --- | --- | --- |
| 2601 Suspense | | 1,000 | |
| 2101 Member credits | A-103 | | 1,000 |
| 2101 Member credits | A-103 | 1,000 | |
| 1201 Member dues receivable | A-103 | | 1,000 |

A-103 now owes Rs 4,100 (Rs 4,000 on the November invoice, Rs 100 late fee).

### Example 6: Security vendor bill Rs 20,000 with TDS 2% (P-30, P-31, P-33)

TDS rate and threshold are configured per vendor by the treasurer on advice from the society's chartered accountant; 2% is illustrative.

| Account | Vendor | Debit | Credit |
| --- | --- | --- | --- |
| 5101 Security services | | 20,000 | |
| 2311 TDS payable | | | 400 |
| 2301 Vendor payables | SecureCo | | 19,600 |

Payment to the vendor and deposit of TDS:

| Account | Debit | Credit |
| --- | --- | --- |
| 2301 Vendor payables (SecureCo) | 19,600 | |
| 1101 Bank | | 19,600 |
| 2311 TDS payable | 400 | |
| 1101 Bank | | 400 |

### Example 7: Bounced cheque from A-102 of Rs 4,250 after it was verified and allocated (P-90, P-03)

1. Reverse the allocation: Dr 1201 (A-102) 4,250, Cr 2101 (A-102) 4,250.
2. Reverse the payment: Dr 2101 (A-102) 4,250, Cr 1101 Bank 4,250.
3. If the society charges Rs 500 for a bounce: P-03 invoice, Dr 1201 (A-102) 500, Cr 4109 500.

The original entries stay unchanged; the receipt is marked void with a pointer to the reversal.

## Opening balances (P-20)

Migration from a spreadsheet or another system posts one entry per category, dated the day before the go-live date:

| Item | Debit | Credit |
| --- | --- | --- |
| Unit dues outstanding | 1201, per unit | 3901 Opening balance equity |
| Unit advances | 3901 | 2101, per unit |
| Bank and cash balances | 1101, 1150 | 3901 |
| Fund balances | 3901 | 3201, 3301, 3401 |
| Vendor payables | 3901 | 2301, per vendor |
| Other assets and liabilities | As applicable | 3901 |

After all items are entered, the remaining balance of 3901 equals the accumulated surplus or deficit. On confirmation by two officers, it is moved to 3101 General fund so that 3901 becomes zero:

- If 3901 has a credit balance X: Dr 3901 X, Cr 3101 X.
- If it has a debit balance X: Dr 3101 X, Cr 3901 X.

The opening balance screen shows this figure before confirmation, and a warning if it is unusually large compared with one year's billing.

## Invariants checked nightly and after every billing run

1. Sum of 1201 lines per unit equals the sum of outstanding amounts of that unit's issued invoices.
2. Sum of 2101 lines per unit equals that unit's unapplied payments and advances.
3. 1902 balance equals the gross amount of verified gateway payments not yet settled.
4. No journal entry is unbalanced (also enforced by the trigger).
5. No evidence record is linked to more than one payment.
6. 3901 is zero once opening balances are confirmed.
7. For every bank account with an attested statement, the ledger balance on the attested date equals the attested closing balance (reconciliation-rules.md section 8).
8. No journal entry is reversed more than once, and no allocation is reversed more than once (also enforced by unique indexes).
9. For every payment, active allocations never exceed the payment amount; for every invoice line, allocations and credits never exceed the line amount.

A failed invariant raises a severity 1 alert and blocks period close (BRD sections 34.3 and 45.2).
