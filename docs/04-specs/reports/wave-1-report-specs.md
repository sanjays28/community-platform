# Report specifications (wave 1)

Status: Draft, needs chartered accountant review of formats (OQ-8). All reports run on posted journal lines and document tables, never on cached numbers. Endpoint: `get_reports_report_key` with `format=json|csv|pdf`. Every PDF shows: society name, report title, period or date, basis (accrual), generated at and by, page numbers.

| Key | Report | Parameters | Columns | Rules and checks |
| --- | --- | --- | --- | --- |
| `trial_balance` | Trial balance | as_of | Code, account, debit balance, credit balance | Total debits equal total credits (fails loudly if not) |
| `income_expenditure` | Income and expenditure account | from, to, compare_previous (bool) | Head, this period, previous period | Income 4xxx and expenses 5xxx; surplus or deficit line; fund contributions excluded (they are in the balance sheet) |
| `balance_sheet` | Balance sheet | as_of | Section (funds and liabilities, assets), account, amount | Funds include current-year surplus; total assets equal total funds plus liabilities |
| `receipts_payments` | Receipts and payments account | from, to | Opening cash and bank, receipts by head, payments by head, closing cash and bank | Cash basis view derived from bank and cash account movements |
| `collection_register` | Collection register | from, to, method | Date, receipt no, unit, payer, method, reference, amount | Total equals sum of verified payments in range |
| `demand_register` | Demand register | period | Unit, invoice no, one column per head, total | Total equals published run totals plus one-off and late fee invoices of the period |
| `aging` | Aging and defaulters | as_of, min_amount | Unit, billing party, current, 1 to 30, 31 to 60, 61 to 90, over 90, total, last payment date | Buckets by invoice due date; total equals the 1201 balance; advances (2101) shown in a separate column, not netted |
| `unit_statement` | Unit statement | unit_id, from, to | Date, kind, reference, debit, credit, balance | Closing balance equals 1201 minus 2101 for the unit |
| `fund_statement` | Fund statement | from, to | Fund, opening, contributions, interest, utilisation, closing | Matches 3xxx account movements |
| `vendor_ledger` | Vendor ledger | vendor_id (optional), from, to | Date, document, debit, credit, balance; TDS column | Closing equals 2301 for the vendor |
| `bank_reconciliation` | Bank reconciliation statement | bank_account_id, as_of | Balance per ledger, add cheques issued not presented, less deposits not credited, balance per bank statement, unexplained difference | Unexplained difference must be zero to mark reconciled |
| `expense_register` | Expense register | from, to, status | Number, date, vendor, description, gross, TDS, net, approved by, paid | |
| `audit_extract` | Audit log extract | from, to, action | As A-13 | For auditors |

## Formatting

- Amounts in rupees with two decimals and Indian grouping; negative values in brackets in financial statements.
- Account names as in the society's chart; codes shown.
- CSV uses plain numbers in rupees with two decimals (not paise) and ISO dates, with a header row.

## Performance

Each report for a 3,000-unit society and a full financial year must return in under 5 seconds (NFR-03); larger requests run as a job and notify when ready.
