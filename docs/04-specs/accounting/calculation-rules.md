# Calculation rules

Status: Draft, needs founder and chartered accountant review.
Requirements: FIN-02, FIN-03, FIN-04, FIN-11, FIN-12, FIN-13, USP-21. Deeper design: `docs/03-engineering/architecture-spec-v1.md` section 11.

All money is integer paise. All rates are stored as integers: paise per square foot, or basis points (1 basis point = 0.01%). No floating point is used anywhere in a money calculation. Implementation lives in `backend/app/modules/fin/calc/` as **pure functions** (no database access), each covered by property-based tests and by the worked examples here.

## 1. Billing policy model

A **billing policy** has numbered **versions**. A version is frozen (immutable) as soon as any billing run uses it. A version contains an ordered list of **components**:

| Field | Values | Meaning |
| --- | --- | --- |
| `charge_head_id` | Reference | Which head the result is invoiced under (and so which account, `chart-of-accounts.md`) |
| `kind` | `per_unit_rate` or `pool` | A rate applied to each unit, or a fixed total shared among units |
| `rate` | Integer | For `per_unit_rate`: paise per unit of basis (for example 300 paise per sq ft) |
| `pool_paise` | Integer | For `pool`: the total to recover this period |
| `basis` | `flat`, `carpet_area`, `super_built_up_area`, `plot_area`, `bhk_table`, `manual_weight` | What a unit's share is proportional to. `plot_area` uses `plot_area_sqft` (villas and plots, needs `fin.plot_billing`); a unit without the chosen area is an error in the run preview, never treated as zero |
| `bhk_table` | Map, for example `{1: 1, 2: 1.5, 3: 2}` stored as integer weights `{1: 100, 2: 150, 3: 200}` | Weights by bedroom count |
| `eligibility` | Filter on unit attributes: block, floor range, unit type, occupancy status, built status (vacant plot, under construction, built), has parking | Which units take part in this component |
| `multipliers` | List of `{condition, factor_bp}` | For example vacant units pay 5,000 bp (50%) |
| `min_paise`, `max_paise` | Optional integers | Floor and cap per unit for this component |
| `rounding` | `paisa` or `rupee` | Precision of each unit's result |

The common modes become templates that generate components: flat rate, rate per square foot, rate by BHK, share a fixed bill equally, share a fixed bill by area, and mixed (several components).

## 2. Unit snapshot

When a billing run starts, the system copies, for every unit, the attributes the policy reads: area values, BHK, block, floor, unit type, occupancy status, parking count, billing party. The run uses only the snapshot. Later edits to a unit never change an issued run.

## 3. Per-unit rate components

For each eligible unit:

```text
base_paise  = rate x basis_value                       (basis_value = 1 for "flat", area in sq ft for area bases,
                                                        table weight / 100 for bhk_table)
adjusted    = base_paise x product(factor_bp / 10000)  for each multiplier whose condition matches
rounded     = round_half_up(adjusted, rounding)        (to the paisa, or to the nearest 100 paise)
amount      = clamp(rounded, min_paise, max_paise)
```

Use exact rational arithmetic (Python `fractions.Fraction`) until the single rounding step. `round_half_up` rounds 0.5 away from zero.

**Example 3.1.** Rate 300 paise per sq ft, carpet area 1,125 sq ft, unit vacant with a 50% multiplier, rounding to the rupee: base 337,500 paise; adjusted 168,750 paise; rounded to the rupee 168,800 paise (Rs 1,688). Without the vacancy multiplier: Rs 3,375.

**Example 3.2.** BHK table {2 BHK: 100, 3 BHK: 150}, rate Rs 2,000 per weight unit (200,000 paise). A 3 BHK pays 200,000 x 150 / 100 = 300,000 paise (Rs 3,000).

## 4. Pool components (largest remainder method)

A pool must be recovered exactly, to the paisa, so shares cannot simply be rounded one by one.

```text
weights_i  = basis value of each eligible unit, after multipliers (as exact fractions)
exact_i    = pool_paise x weight_i / sum(weights)
floor_i    = floor(exact_i)                       (in the chosen precision: 1 paisa, or 100 paise for rupee rounding)
leftover   = pool_paise - sum(floor_i)            (in units of the precision)
give one extra precision unit to the units with the largest fractional parts (exact_i - floor_i),
ties broken by unit id ascending, until leftover is used
```

If rounding is to the rupee and the pool is not a whole number of rupees, the final paise difference posts to 5901 Rounding difference.

**Example 4.1 (paisa precision).** Lift AMC Rs 10,000 (1,000,000 paise) shared by carpet area among A-101 (1,000), A-102 (1,250) and A-103 (1,500), total 3,750:

| Unit | Exact share (paise) | Floor | Fraction | Extra | Final (paise) |
| --- | --- | --- | --- | --- | --- |
| A-101 | 266,666.67 | 266,666 | 0.67 | +1 | 266,667 |
| A-102 | 333,333.33 | 333,333 | 0.33 | 0 | 333,333 |
| A-103 | 400,000.00 | 400,000 | 0.00 | 0 | 400,000 |
| **Total** | | 999,999 | | 1 | **1,000,000** |

**Example 4.2 (eligibility).** Tower B lift repair Rs 9,000 shared equally among Tower B units only: if Tower B has 4 units, each pays Rs 2,250; units in other towers pay nothing for this component.

**Required properties (property-based tests):**

1. The shares of a pool always sum exactly to the pool.
2. Same inputs always give identical outputs (determinism).
3. With an area basis and no multipliers, a larger unit never pays less than a smaller unit in the same component.
4. No unit outside eligibility receives a share.
5. Every result stores an explanation: inputs, formula, rounding adjustment. The invoice shows it in plain language ("Lift AMC Rs 10,000 shared by area: your 1,000 of 3,750 sq ft = Rs 2,666.67").

## 5. Billing run and invoices

1. A run is created for one period (default monthly) and one policy version. It snapshots units, computes all components and stores per-unit results. Status `draft` (state machine in `../state-machines.md`).
2. The preview shows: total, unit count, per-unit amounts by head, and a **difference report** against the previous period's run (units whose amount changed and why).
3. Submit, approve (a different officer: maker-checker), publish. Publishing issues one invoice per unit and billing party, allocates gap-free numbers and posts P-01, all in one transaction.
4. Invoice number format: `INV/<FY>/<6 digits>`, for example `INV/2026-27/000123`; per society, per financial year (April to March), gap-free. Receipts: `RCP/<FY>/<6 digits>`. Credit notes: `CN/<FY>/<6 digits>`.
5. Due date = issue date + the society's `due_days` (default 15).
6. **Billing party:** the unit's billing contact on the first day of the period (owner by default, tenant if set). No proration for mid-period changes in wave 1.
7. A unit with a zero total for the period gets no invoice.
8. Re-running a period after an error creates a new run that supersedes the old one: invoices of the old run are cancelled by credit notes (P-04), never edited.

## 6. Payment allocation (settlement order)

When a verified payment is applied (P-14), the default order is:

1. Invoices with the **oldest due date** first.
2. Within one invoice, lines in this order: late fee and interest, arrears carried forward, maintenance and other income heads, fund heads (sinking, repair, corpus), other charges.
3. A line is paid in full before moving to the next. A partial amount stops on the line it reaches.
4. Anything left after all open invoices stays in 2101 as an advance.
5. If the payer named specific invoices (claim or payment link for an invoice), those are paid first, then the default order applies to the rest.

The society may change the order in settings; the order used is stored on every allocation so it can be shown to a resident who disputes it.

**Example 6.1.** A-103 owes the November invoice (due 20 Nov: maintenance Rs 4,500, sinking fund Rs 500) and a late fee invoice (due 30 Nov: Rs 100). A payment of Rs 4,800 arrives: November invoice first; maintenance Rs 4,500 paid in full, sinking fund Rs 300 of Rs 500. Remaining: sinking fund Rs 200 and late fee Rs 100. No advance.

**Example 6.2.** A-102 owes nothing and pays Rs 2,000: the whole amount becomes an advance. When the next invoice of Rs 4,250 is published, P-15 applies Rs 2,000 and the invoice shows Rs 2,250 outstanding.

## 7. Late fees and interest (FIN-13)

Settings per society: `mode` (`none`, `flat_once`, `flat_monthly`, `percent_monthly`), `grace_days`, `flat_paise`, `rate_bp`, `max_per_invoice_paise` (optional), `min_outstanding_paise` (do not charge below this, default Rs 100).

A daily job runs at 02:00 society time:

```text
for each issued invoice of kind "regular" with outstanding principal > min_outstanding:
    first_charge_date = due_date + grace_days
    charge dates      = first_charge_date, then the same day each following month
    for each charge date on or before today not yet charged for this invoice:
        principal = outstanding principal of this invoice on that date (excluding late fees)
        fee       = flat_paise                                  for flat modes
                  = round_half_up(principal x rate_bp / 10000)  for percent_monthly
        fee       = min(fee, max_per_invoice - fees already charged on this invoice)
        if fee > 0: raise a late-fee invoice dated that charge date (P-02)
```

Rules:

- Simple interest only: late fees are never charged on late fees.
- No late fee on any amount marked **disputed** (FIN-33) or covered by an approved payment plan.
- A payment verified with a payment date on or before the charge date prevents the charge, even if verification happens later; if a fee was already raised, it is reversed automatically by credit note.
- Waivers are credit notes (P-04) with reason and approval.

**Example 7.1.** A-103: due 20 Nov, grace 10 days, 2% monthly. First charge date 30 Nov: principal Rs 5,000, fee Rs 100. If still unpaid on 30 Dec with principal Rs 5,000, another Rs 100. If A-103 paid Rs 1,000 on 10 Dec (applied to the November invoice), the 30 Dec fee is 2% of Rs 4,000 = Rs 80.

## 8. Reminders schedule (FIN-14)

Default buckets (editable): 3 days before due date, on the due date, 7 days after, 15 days after, 30 days after (then monthly). Each reminder shows the outstanding total and a payment link. No reminder is sent to a unit whose outstanding is below Rs 100, or that has a pending payment claim, or whose invoice is marked disputed, or during the unit's quiet hours (BRD section 11.1).

**Reminders sent by block representatives (FIN-40).** A representative sends only the approved templates `reminder_due` or `reminder_overdue`, in the resident's language, through the society's normal channels, to the unit's **billing contact only**; the amount and pay link are filled in by the system and are not shown to the representative (decision C1). The message comes from the society and names the representative ("Your Block A coordinator <first name> asked us to remind you", decision C3). Besides the exclusions above, the following apply, and the server enforces them again when the queued reminder is sent:

| Rule | Default and ceiling (a society may only be stricter) |
| --- | --- |
| Per unit | One representative reminder per 7 days (`per_unit_gap_days`, at least 7) and at most 2 per billing period (`per_period_max`, at most 2) |
| Next to automatic reminders | None within 3 days of an automatic reminder (`auto_reminder_gap_days`, at least 3), and the automatic job skips a unit reminded by a representative in the last 3 days |
| Per representative | At most 30 reminders a day (`per_representative_daily_max`, at most 30) |
| Not allowed | Units shown as Paid, On hold or Payment under verification; units without a billing contact; outside the representative's blocks; when the feature, the `remind` capability or the assignment is off |
| Quiet hours | Always apply; a reminder is queued until allowed |

Every send is written to `fin_reminder_log` with `source = block_rep` and the sender. The database refuses a second representative reminder within 7 days and one within 3 days of an automatic reminder (schema checks B6 to B6c). A resident sees every reminder sent to their unit and who sent it, and can report misuse (A-28 escalation tab for officers; R-04 for the resident).

## 9. Taxes

- **GST** applies to some society maintenance depending on the society's GST registration and per-member charge thresholds. Wave 1 supports tax lines configured per charge head (rate in basis points, on or off) for GST-registered societies, entered by the treasurer on a chartered accountant's advice. **Automatic threshold logic is not built until a chartered accountant's written spec exists (OQ-13).**
- **TDS** on vendor payments is configured per vendor (rate in basis points, threshold) on the same advice.

## 10. Super built-up area billing simulator (USP-21)

Input: current policy version and a proposed version that uses `super_built_up_area` instead of `carpet_area` for the same total. Output per unit: current amount, proposed amount, difference in rupees and percent; plus totals. The simulator never changes a policy; the general body decides.

## 11. Test data set

The demo society (A-101 1,000 sq ft, A-102 1,250 sq ft, A-103 1,500 sq ft) and every example in this file and in `posting-rules.md` must exist as automated tests named after the example, for example `test_calc_example_4_1_largest_remainder`.
