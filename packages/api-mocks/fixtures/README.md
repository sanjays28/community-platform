# Fixtures: Sunrise Residency

Demo data for the mock API (ADR-0003) and for sales demos. **Everything here is invented and impossible to be real.** There is no production data and no real resident data.

```
make seed-demo         # regenerates this folder; commit the result
```

CI regenerates it and fails if the committed files differ (job `demo-data`). The generator is `packages/api-mocks/seed/` (TypeScript, no new dependency). It is deterministic: the same seed (`20261130`) and the same fixed "as of" date (30 November 2026) give byte-identical files. It never reads the clock or an unseeded random source, and a test plus a CI check fail if it does.

## What is here

`sunrise-residency/` holds one file per resource, each shaped `{ "society_id": "...", "items": [ ... ] }` with one record per line, plus `manifest.json` (seed, as-of date, counts and a SHA-256 of every file). `fiction-allowlist.json` lists the given and family names the generator may use.

| Data | Count |
| --- | --- |
| Society, blocks (4 towers), units (mixed 2 and 3 BHK) | 1, 4, 200 |
| People and unit memberships (owners, tenants) | 247, 247 |
| Monthly billing runs (December 2025 to November 2026) | 12 |
| Invoices: regular, late fee | 2,400, 392 (5 cancelled by credit notes) |
| Payments and receipts | 2,144 each |
| Journal entries | 7,429 |
| Bank statement lines (matched, in suspense, identified) | 480, 2, 1 |
| Vendors and their monthly bills | 5, 60 |
| Tickets (all 8 states, all 8 categories), notices, polls | 60, 10, 2 |
| Accounts (the default chart of accounts), charge heads, policy | 61, 3, 1 |

About 9.6 MB in total. The fixtures are API-shaped records: every record of every file is validated against its schema in `docs/04-specs/api/openapi.yaml` before anything is written, and the books are checked against the invariants of `docs/04-specs/accounting/posting-rules.md` (balanced entries, 1201 and 2101 per unit, 1902, 3901, allocation limits, vendor and suspense balances, a bank balance that never goes negative). If either check fails, nothing is written.

## How the books are made

The accounting follows the specs and nothing else. The engine (`seed/calc.ts`, `allocation.ts`, `lateFee.ts`, `ledger.ts`, `books.ts`) implements the calculation rules (exact fractions, one rounding step), the settlement order and late fees, and posts only these events of the posting table: P-01, P-02, P-04, P-10, P-11, P-12, P-14, P-15, P-16, P-17, P-18, P-19, P-20, P-30, P-31. Before any data is built, the tests replay the specs' worked examples (calculation examples 3.1, 6.1, 6.2 and 7.1, posting examples 1 to 5 including the card variant) through this engine. An event outside the table is refused. Amounts come from the policy, never random per invoice. Money is integer paise.

Not built: pool components (the demo policy has none), P-03, P-05, P-13, P-21 (no financial year close), P-32, P-33 (no TDS), P-90 (no reversals), statement imports, adjustments, reports, run diffs and results, reminders, block collection, audit events and the platform seed (`seed-and-demo-data.md` section 1).

## Why nothing can be real

| Value | Form | Why it cannot be real |
| --- | --- | --- |
| Phone | `+91` followed by a number that starts with `0` | Indian numbers never start with 0 |
| Email | `name@example.invalid` | `.invalid` never resolves (RFC 2606) |
| Bank | IFSC `ZZZZ0000001`, last four digits `0000`, UPI id on `example.invalid` | `ZZZZ` is not a bank code |
| Vendor PAN and GSTIN | PAN with `Z` as its fourth letter, GSTIN starting `00` | no such tax id exists |
| Bank statement reference | `000000` plus six digits | marked, not a real reference |
| Address | "1 Sample Road", pincode `000000`, registration `DEMO-REG-0001` | invented |
| Ids | deterministic UUIDs | derived from a kind and a number |
| Names | a given name and a family name from `fiction-allowlist.json`, never a name on its `denied_names` list of well-known public figures | a full name may still coincide with a private person, which is harmless because nothing else identifies anyone. The deny list is best effort and cannot be complete |

`tools/ci/check_fixtures_fiction.py` enforces all of this on every string, and fails on a real-form mobile number, any other email domain, a run of ten or more digits, a real-form IFSC, PAN or GSTIN, a web address outside the reserved names, a token-like string, a name outside the list or on the deny list, a bank narration whose payer is not a person of the society, or a pincode that is not `000000`. Bank and tax ids are checked in any letter case, and digit runs may be separated by spaces, hyphens or dots between groups of three or more digits. The scans look for patterns and fail loudly: a future legitimate text that trips one (a notice titled "Event Date", a full stop followed by a capital and a short domain ending, Kannada numerals) is fixed by rewording the text or, with a stated reason, refining the rule. It also fails if the generator source uses the `Date` object, `Intl`, `toLocale*`, `performance.*`, `Math.random`, `randomBytes`, `randomUUID`, `getRandomValues`, `hrtime`, `process.env`, `globalThis` or `require` (with spaces, line breaks or bracket access), or imports `crypto` anywhere except `write.ts`, which needs it only for the manifest hash. `gitleaks` finds nothing in these files.

## Demo choices, not business rules

The specs are silent on the points below. Each is a choice made to make the demo look real. None is a business rule, an accounting rule or a legal statement, and none should be copied into the product.

- **Window and date.** History runs from 1 December 2025 to 30 November 2026 (the as-of date, a fixed constant). Opening balances (P-20, confirmed by two officers) are dated 30 November 2025: a bank balance of Rs 14,50,000, which is twice the monthly maintenance rounded down to Rs 10,000. The financial year is not closed.
- **Policy.** The policy of the specs' own worked examples: maintenance Rs 3.00 per sq ft of carpet area plus a Rs 500 sinking fund per flat, paisa rounding. Invoices are issued on the 5th and are due 15 days later (the 20th). Late fee: 2% a month after a 10 day grace, raised at 02:00 by "System" as a separate invoice due on the charge date.
- **Units.** 60% are 2 BHK (carpet 1,000 to 1,150 sq ft), 40% are 3 BHK (1,350 to 1,550 sq ft). 70% occupied, 25% rented, 5% vacant; every unit has an owner, a rented one also a tenant, and for 20% of the rented units the tenant is the billing contact. One or two parking slots. The president, secretary and treasurer are three owners.
- **Who pays how.** 10% of units (20) stop paying 2 to 4 months before the as-of date, so their oldest unpaid due date is 41 to 102 days old (the spec says 30 to 120). 12% of unit-months are paid late (11 to 25 days after the due date, so one late fee is raised and paid together with the invoice). Four units pay a rounded-up amount once and the advance is applied to the next invoice (P-15). Paid invoices split about 60:20:10 between gateway UPI, bank transfer and cash. Bank transfers are 60% NEFT and 40% IMPS.
- **Arrears.** No carry-forward lines: arrears are older open invoices.
- **Gateway and cash.** Gateway fee is zero, one settlement per day on the day after (P-16). Cash is deposited into the bank on the 28th of each month (P-17). All cash receipts are under the cash maker-checker limit.
- **Credit notes.** Five full waivers of late fees of units in arrears (P-04, reason "committee waiver"), created by the secretary and approved by the president.
- **Suspense.** Three unidentified bank credits (Rs 2,500, Rs 3,500, Rs 4,000). The Rs 3,500 one is identified two days later as a unit in arrears (P-18 then P-19); the other two stay in suspense.
- **Vendors.** Five invented vendors: security, housekeeping, lift care, electricity, water tankers. A bill on the 25th of each month, approved the next day (P-30), paid 8 days later (P-31), so the November bills are still payable. Amounts are a share of the month's maintenance in whole rupees (33%, 18%, 7%, 13 to 16%, 9 to 12%). TDS is 0% and GST is off for every vendor. A bill up to Rs 1,00,000 needs one approval (treasurer), above that two (treasurer and president).
- **Tickets, notices and polls.** Fictional, short, English only, no legal wording. The 8 categories are those of HLP-02. Electrical and Lift are marked safety categories with a 15 minute first response and a 4 hour resolution; the others 60 minutes and 24 hours. Ticket numbers look like `T-000001`.
- **Settings.** `due_days` 15, late fee settings, ticket re-open 7 days and auto-close 3 days come from the specs. The rest is a demo value: quiet hours 21:00 to 07:00, auto-verify and cash maker-checker limits of Rs 10,000, reminder buckets from calculation section 8, channels, settlement order words, approval bands.
- **Tokens the contract leaves as free text.** Charge head codes `MAINTENANCE`, `SINKING_FUND` and `LATE_FEE`; payment methods `upi`, `neft`, `imps`, `cash`; verification methods and the journal source types as listed in the schema; the settlement rule `default_v1`; the statement `parsed` keys of the schema comment (`utr`, `unit_token`, `payer_name`); the notice audience `{"all":true}`.
- **Derived views.** Account balances are positive in the account's normal direction. The dashboard's collection rate is this month's collections over this month's billing in basis points (it can pass 100% when late payers settle older invoices). Aging buckets are counted by days past the due date. The finance summary's `by_mode` is gateway, bank and cash. Its `billed_paise` is gross of credit notes (the cancelled late fees are still counted as billed), so billed minus collected minus the credit notes equals outstanding; the specs do not define the field, so this is a demo choice.
- **The other two shapes** of the spec (60 units, 504 units) exist only in memory for tests. Their policy amounts are demo values too (a flat Rs 1,500 and a flat Rs 400), and no part of them is committed.

## Notes on the specs

Recorded in issue #138 and the parity follow-up #143; no spec was edited. `seed-and-demo-data.md` says the seed script is `backend/scripts/seed_demo.py`; this ticket builds it in TypeScript here. It calls `+91 90000 0xxxx` a reserved fake range and `@example.in` a safe email domain; neither is reserved, so impossible forms are used instead. Engineering 44.2 says 500 units and the seed spec 504. In the seed spec, the mock API is **section 5**.

## How the mock handlers use it

`createHandlers({}, { dataset: loadFixtures() })` serves these fixtures for list and detail reads (see the package README for what is and is not served). Without a dataset the handlers behave exactly as before (placeholder data from the contract, one hand-written `GET /v1/me`). Writes stay placeholders and mocks stay stateless: in-memory changes for demos and the browser bundle come with the screen tickets.
