# Admin: finance setup

## A-14 Chart of accounts and bank accounts

- **Who:** view `fin.account.read`; manage `fin.account.manage`. **Route:** `/a/:societyId/accounts/chart`.
- **API:** `get_accounts`, `post_accounts`, `patch_accounts_account_id`, `get_bank_accounts`, `post_bank_accounts`.
- **Layout:** tree grouped by type (Assets, Liabilities, Funds, Income, Expenses) showing code, name, balance, system lock icon. Second tab: bank accounts (bank, last 4 digits, IFSC, UPI ID, default). For direct UPI (FIN-38): UPI ID, payee name exactly as the bank shows it, merchant or personal (with a warning that personal UPI IDs have low daily receiving limits and a recommendation to ask the bank for a merchant UPI ID), confirmation method (statement in wave 1, bank API from wave 2), and a "Test your UPI link" helper that shows the link and QR for Re 1. Gateway settings stay on their own panel and are optional.
- **Rules:** system accounts (template **S** in `../../accounting/chart-of-accounts.md`) cannot be deactivated or change type; codes are unique; new accounts must use the first digit of their type.
- **Acceptance:** sum of balances by type satisfies Assets = Liabilities + Funds + (Income minus Expenses) for the current year; clicking an account opens its ledger (A-34).

## A-15 Opening balances

- **Who:** `fin.opening.manage`; confirm `fin.opening.confirm`. **Route:** `/a/:societyId/accounts/opening`.
- **API:** `get_opening_batches`, `post_opening_batches`, `patch_opening_batches_batch_id`, `post_opening_batches_batch_id_validate`, `post_opening_batches_batch_id_confirm`, imports (kind `opening_balances`).

**Layout:** "As of" date (day before go-live); sections with editable grids: Unit dues (unit, amount), Unit advances (unit, amount), Bank and cash (account, amount), Funds (fund account, amount), Vendor payables (vendor, amount), Other (account, debit or credit). Totals per section. "Validate" shows: total debits, total credits, **balancing figure to General fund** with an explanation, warnings (for example "Balancing figure is larger than 12 months of billing").

**Confirmation:** two different officers confirm. First confirm shows "Waiting for a second officer". Second confirm posts P-20 and locks the batch.

**Acceptance:** posting-rules opening example produces 3901 at zero after confirmation; the same officer cannot confirm twice (`fin.opening.needs_second_officer`); confirmed batch is read-only.

## A-16 Charge heads

- **Who:** read `fin.invoice.read`; manage `fin.charge_head.manage`. **Route:** `/a/:societyId/billing/charge-heads`.
- **API:** `get_charge_heads`, `post_charge_heads`, `patch_charge_heads_head_id`.
- **Columns:** Code, Name, Account (code and name), Kind (income or fund), Settlement rank, Tax rate, Active.
- **Seeded defaults:** MAINT (4101), SINK (3201, fund), PARK (4102), WATER (4103), LATE (4106), TRANSFER (4107), BOUNCE (4109).
- **Rules:** a fund head must map to a 3xxx account; an income head to a 4xxx account; tax rate field visible only when the society has a GSTIN.

## A-17 Billing policies and simulator

- **Who:** `fin.policy.manage`. **Route:** `/a/:societyId/billing/policies`.
- **API:** `get_billing_policies`, `post_billing_policies`, `get_billing_policies_policy_id`, `post_billing_policies_policy_id_versions`, `get_policy_versions_version_id`, `post_policy_versions_version_id_simulate`.

**Layout:** list of policies (name, frequency, latest version, effective from). New policies start with the community type's default basis (for example plot area for villa layouts). Plot-area billing needs the `fin.plot_billing` feature; vacant plots can be charged differently with a multiplier on built status. Policy detail: versions list (frozen icon when used), "New version" editor.

**Version editor:** effective-from date; components list, each with: label, charge head, kind (rate per unit or share a fixed amount), rate or pool amount, basis (flat, carpet area, super built-up area, BHK table, manual weights), eligibility (blocks, floors, unit types, occupancy), multipliers (for example vacant 50%), minimum and maximum, rounding. Add, reorder, remove components.

**Simulator panel (right side):** total for the period, count of units charged, table of all units with amount per component and total, search; "Compare with" another version (USP-21) shows current, proposed, difference in rupees and percent.

**Rules:** frozen versions open read-only with "Create new version from this"; saving a version runs validation (each component has a head; pools have an amount; eligibility leaves at least one unit).

**Acceptance:** entering the demo policy (Rs 3 per sq ft plus Rs 500 sinking fund) shows A-101 Rs 3,500, A-102 Rs 4,250, A-103 Rs 5,000 (posting-rules example 1); pool example 4.1 shows Rs 2,666.67, Rs 3,333.33, Rs 4,000.00.
