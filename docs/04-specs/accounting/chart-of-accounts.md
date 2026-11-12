# Default chart of accounts

Status: Draft, needs review by a chartered accountant before the first pilot (OQ-8, OQ-13).
Requirement: FIN-01, FIN-19. Used by: posting rules (`posting-rules.md`), reports (`../reports/wave-1-report-specs.md`), seed data.

## Principles

- **Accrual basis.** Income is recognised when an invoice is issued; expenses when a vendor bill is approved.
- **Fund accounting.** Sinking fund, repair fund and corpus contributions are credited directly to their fund accounts (balance sheet), not to income. Spending from a fund is debited to that fund, with the approving resolution referenced. Interest on a fund's fixed deposit is credited to that fund.
- **Dimensions, not thousands of accounts.** Units, vendors, people and funds are dimensions on journal lines (`unit_id`, `party_id`, `vendor_id`, `fund_id`). There is one "Member dues receivable" account, not one account per flat.
- **Seeded per society from this template.** A society may rename accounts and add sub-accounts. It may not delete a system account (marked **S**) or change its type.
- **Codes are four digits.** The first digit is the type: 1 asset, 2 liability, 3 fund (equity), 4 income, 5 expense.

## Template

| Code | Name | Type | System | Normal balance | Used for |
| --- | --- | --- | --- | --- | --- |
| 1101 | Bank account: main | Asset | S | Debit | Default bank; societies may add 1102, 1103 for more accounts |
| 1150 | Cash in hand | Asset | S | Debit | Cash collections before deposit |
| 1160 | Petty cash | Asset | | Debit | Small payments by the manager (FIN-32, wave 2) |
| 1201 | Member dues receivable | Asset | S | Debit | All amounts invoiced to units and not yet paid; dimension `unit_id` required |
| 1202 | Other receivables | Asset | | Debit | Insurance claims, vendor refunds due |
| 1301 | Fixed deposits: general | Asset | | Debit | FIN-18 (wave 2) |
| 1302 | Fixed deposits: sinking fund | Asset | | Debit | FIN-18 (wave 2) |
| 1401 | Advances to vendors | Asset | | Debit | Vendor advances (FIN-16) |
| 1402 | Security deposits paid | Asset | | Debit | Deposits with BESCOM, BWSSB and similar |
| 1403 | TDS receivable | Asset | | Debit | Tax deducted by banks on interest |
| 1501 | Equipment | Asset | | Debit | Only if the society capitalises assets |
| 1902 | Payment gateway clearing | Asset | S | Debit | Money captured by the gateway, not yet settled to the bank |
| 2101 | Member credits and advances | Liability | S | Credit | Verified payments not yet applied to invoices, and advances; dimension `unit_id` required |
| 2201 | Renovation and interior deposits | Liability | | Credit | Refundable deposits held |
| 2202 | Amenity booking deposits | Liability | | Credit | FAC (wave 2) |
| 2301 | Vendor payables | Liability | S | Credit | Approved vendor bills not yet paid; dimension `vendor_id` required |
| 2311 | TDS payable | Liability | S | Credit | Tax deducted from vendor payments, to be deposited |
| 2312 | GST output payable | Liability | S | Credit | Only for GST-registered societies |
| 2401 | Expenses payable | Liability | | Credit | Month-end accruals |
| 2601 | Suspense: unidentified receipts | Liability | S | Credit | Bank credits not yet identified to a unit; must be cleared |
| 3101 | General fund (accumulated surplus) | Fund | S | Credit | Year-end surplus or deficit; balancing figure on migration |
| 3201 | Sinking fund | Fund | S | Credit | Sinking fund contributions and its interest |
| 3301 | Repair and maintenance fund | Fund | | Credit | Earmarked repair contributions |
| 3401 | Corpus fund | Fund | | Credit | Corpus received from the builder or members |
| 3501 | Other earmarked funds | Fund | | Credit | Event fund and similar, named by the society |
| 3901 | Opening balance equity | Fund | S | Credit | Migration only; must be zero after opening balances are confirmed |
| 4101 | Maintenance charges | Income | S | Credit | Regular maintenance |
| 4102 | Parking charges | Income | | Credit | |
| 4103 | Water charges recovered | Income | | Credit | |
| 4104 | Common electricity recovered | Income | | Credit | |
| 4105 | Amenity and clubhouse charges | Income | | Credit | |
| 4106 | Late payment charges | Income | S | Credit | Late fees and interest on overdue dues |
| 4107 | Transfer, NOC and membership fees | Income | | Credit | |
| 4108 | Non-occupancy charges | Income | | Credit | Where bye-laws allow |
| 4109 | Other charges to members | Income | S | Credit | Bounce charges, one-off recoveries |
| 4201 | Interest on savings account | Income | S | Credit | |
| 4202 | Interest on fixed deposits | Income | | Credit | General fund deposits only |
| 4301 | Other income | Income | | Credit | Scrap sale, rentals, forfeited deposits |
| 4401 | Event contributions | Income | | Credit | |
| 5101 | Security services | Expense | | Debit | |
| 5102 | Housekeeping | Expense | | Debit | |
| 5103 | Gardening | Expense | | Debit | |
| 5104 | Lift maintenance and repairs | Expense | | Debit | |
| 5105 | Generator and electrical maintenance | Expense | | Debit | |
| 5106 | Plumbing, STP and water treatment | Expense | | Debit | |
| 5107 | Water tankers and supply | Expense | | Debit | |
| 5108 | Common area electricity | Expense | | Debit | |
| 5109 | Water board charges | Expense | | Debit | |
| 5110 | Pest control | Expense | | Debit | |
| 5111 | General repairs and maintenance | Expense | | Debit | |
| 5201 | Salaries and wages | Expense | | Debit | Direct staff (STF, wave 3) |
| 5301 | Bank and payment gateway charges | Expense | S | Debit | Gateway fees borne by the society |
| 5302 | Software and subscriptions | Expense | | Debit | Including this platform's subscription |
| 5303 | Printing and stationery | Expense | | Debit | |
| 5304 | Audit fees | Expense | | Debit | |
| 5305 | Legal and professional fees | Expense | | Debit | |
| 5306 | Insurance | Expense | | Debit | |
| 5307 | Property tax and statutory fees | Expense | | Debit | |
| 5401 | Events and festivals | Expense | | Debit | |
| 5501 | Bad debts written off | Expense | | Debit | Requires general body approval |
| 5901 | Rounding difference | Expense | S | Debit | Only for rounding to the rupee; see calculation rules |

## Validation rules

1. Every journal line on 1201 or 2101 must carry `unit_id`. Every line on 2301 must carry `vendor_id`.
2. Account 3901 must have a zero balance before the first period can be closed (FIN-22).
3. Account 2601 balance is shown on the treasurer dashboard with the age of the oldest item until it is cleared.
4. Income (4xxx) and expense (5xxx) accounts are closed to 3101 at financial year end (`posting-rules.md`, event P-21).
