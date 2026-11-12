# Admin: expenses, ledger, reports and Open Books

## A-30 Expenses list

- **Who:** view `fin.report.read`; create `fin.expense.create`. **Route:** `/a/:societyId/expenses`.
- **API:** `get_expenses`.
- **Tabs:** All, Needs my approval, Approved unpaid, Paid, Drafts.
- **Columns:** Number, Bill date, Vendor, Description, Gross, TDS, Net payable, Paid, Status, Created by, Approvals (for example 1 of 2).
- **Footer:** totals for the filter.

## A-31 Expense form, approval and payment

- **Route:** `/a/:societyId/expenses/:expenseId` (or `/new`).
- **API:** `post_expenses`, `get_expenses_expense_id`, `patch_expenses_expense_id`, `post_expenses_expense_id_submit`, `..._approve`, `..._reject`, `..._cancel`, `..._void`, `post_expenses_expense_id_payments`, `get_vendors`, `get_accounts` (type expense and fund), `post_files`.

**Form fields:** vendor (search or "Add vendor"), bill number, bill date, description, lines (account, description, amount; at least one), TDS amount (prefilled from vendor rate and threshold, editable with reason), "Pay from fund" (fund account and resolution reference, both required together), bill attachments (required to submit; PDF or image, up to 10 MB each).

**Computed:** gross = sum of lines; net payable = gross minus TDS. Shown live.

**Approval section:** approval band that applies (for example "Above Rs 25,000: 2 approvals from President, Secretary, Treasurer"), decisions so far, Approve or Reject for eligible approvers who did not create it (step-up code).

**Payment section (after approval):** record payment (amount up to remaining, date, method, reference, paying account). Partial payments allowed.

**Acceptance:** posting-rules example 6 (Rs 20,000 with 2% TDS) produces the shown entries; submitting without a bill shows `fin.expense.missing_bill`; the creator cannot approve; a fund line without resolution shows `fin.expense.fund_needs_resolution`.

## A-32 Vendors

- **Who:** view `fin.report.read`; manage `fin.vendor.manage`. **Route:** `/a/:societyId/expenses/vendors`.
- **API:** `get_vendors`, `post_vendors`, `patch_vendors_vendor_id`.
- **Columns:** Name, Category, Phone, GSTIN, TDS rate, Payable balance, Active.
- **Form:** name, category, phone, email, GSTIN, PAN, TDS rate and threshold, bank account and IFSC (stored encrypted, shown masked).
- **Vendor detail:** expenses and payments for the vendor, payable balance (vendor ledger report).

## A-33 Manual journals

- **Who:** create `fin.journal.create`; approve `fin.journal.approve`. **Route:** `/a/:societyId/accounts/journals`.
- **API:** `get_manual_journals`, `post_manual_journals`, `post_manual_journals_journal_id_submit`, `..._approve`, `..._reject`.
- **Form:** date, memo, lines (account, debit, credit, unit when the account needs it, vendor when needed), attachment, live totals with "Difference Rs 0.00" required to submit.
- **Rules:** lines on 1201, 2101 or 2301 require the dimension; entry date in a closed period is rejected; maker-checker.

## A-34 Ledger explorer

- **Route:** `/a/:societyId/accounts/ledger`. **API:** `get_journal_entries`, `get_journal_entries_entry_id`, `get_accounts_account_id_ledger`.
- **Views:** (1) Journal: entries by date with posting rule, source link, memo, lines; (2) Account ledger: choose account (and unit or vendor), date range, rows with running balance, opening and closing balance.
- **Rules:** every entry links to its source (invoice, payment, expense, adjustment) and back; reversals show both entries linked.

## A-35 Reports

- **Who:** `fin.report.read`. **Route:** `/a/:societyId/accounts/reports`.
- **API:** `get_reports_report_key` (json, csv, pdf).
- **Catalogue (wave 1):** trial balance, income and expenditure, balance sheet, receipts and payments, collection register, demand register, aging and defaulters, unit statement, fund statement, vendor ledger, bank reconciliation statement, expense register, audit log extract. Definitions and columns: `../../reports/wave-1-report-specs.md`.
- **Layout:** report picker (cards grouped by Finance, Collections, Expenses, Compliance), parameters form, result table with totals, buttons Download PDF and CSV, Schedule (wave 2).
- **Acceptance:** balance sheet balances; trial balance debits equal credits; every figure in income and expenditure links to the account ledger (A-34) for drill-down.

## A-36 Periods and close

- **Who:** close `fin.period.close`; reopen `fin.period.reopen`. **Route:** `/a/:societyId/accounts/periods`.
- **API:** `get_periods`, `post_periods_period_id_close`, `post_periods_period_id_reopen`.
- **Content:** months of the financial year with status and blockers (failed invariants, unreviewed suspense older than the period, unconfirmed opening batch, drafts dated in the period).
- **Actions:** Soft close (only `fin.period.close` holders may still post, with a reason), then Close (confirmation lists consequences), Reopen (reason, step-up). Year-end close posts P-21 when the last month closes (confirmation shows surplus or deficit amount).

## A-37 Open Books settings and preview (USP-01)

- **Who:** `fin.open_books.manage`. **Route:** `/a/:societyId/accounts/open-books`.
- **API:** `get_open_books_settings`, `put_open_books_settings`, `get_open_books`.
- **Settings:** enabled, detail level (summary; by head; full with bills), show vendor names, show approver names, general body resolution reference (required to enable).
- **Preview:** exactly what residents see (R-15) for a chosen month.
- **Rules:** enabling or changing detail level is audited and a notice draft is offered to inform residents.
