# Admin: billing

## A-18 Billing runs list

- **Who:** view `fin.invoice.read`; create `fin.billing_run.create`. **Route:** `/a/:societyId/billing/runs`.
- **API:** `get_billing_runs`, `post_billing_runs`.
- **Columns:** Period, Policy and version, Status (badge), Units, Total, Created by, Approved by, Published on.
- **Primary action:** "New billing run" dialog: policy version (default latest), period (default next unbilled month), issue date (default today), due date (computed, shown). Creating opens A-19 and starts compute.
- **Rules:** a period that already has a published run shows "Already billed; create a superseding run instead" (needs `fin.billing_run.approve`).

## A-19 Billing run detail

- **Route:** `/a/:societyId/billing/runs/:runId`.
- **API:** `get_billing_runs_run_id`, `get_billing_runs_run_id_results`, `get_billing_runs_run_id_diff`, `post_billing_runs_run_id_compute`, `..._submit`, `..._reject`, `..._approve`, `..._publish`, `..._cancel`, `..._supersede`, `post_auth_step_up_request`, `post_auth_step_up_verify`.

**Header:** period, status badge, total, unit count, created by, a stepper showing Draft, Preview, Approval, Published.

**Tabs:**

| Tab | Content |
| --- | --- |
| Preview | Table: unit, billing party, one column per charge head, total, "Explain" per cell (formula and inputs); search; footer totals per head and grand total |
| Changes from last period | Units whose amount changed: previous, current, difference, reasons (area changed, new component, vacancy) |
| Approval | ApprovalPanel: created by, submitted on, approver decisions with reasons |
| Messages | After publish: delivery counts by channel for bill messages |

**Actions by state:**

| State | Buttons | Confirmation text |
| --- | --- | --- |
| draft, failed | Compute, Cancel | none for compute |
| computing, publishing | none (progress bar; page updates by polling every 5 s) | |
| preview | Submit for approval, Recompute, Cancel | "Submit Rs 14,82,500 for 312 units for approval?" |
| pending_approval | Approve, Reject (for approvers who are not the creator); creator sees "Waiting for approval" | Approve: "Approve billing of Rs 14,82,500 for 312 units for November 2026?" then step-up code |
| approved | Publish | "Publish will issue 312 invoices numbered from INV/2026-27/000313 and send messages to 298 residents. This cannot be undone; corrections need credit notes." |
| published | Supersede (approvers only), Download all invoices (ZIP of PDFs) | Supersede: "All 312 invoices will be cancelled by credit notes and replaced by the new run." |

**Acceptance:**

1. The creator never sees an enabled Approve button (`fin.billing_run.self_approval` also enforced by API).
2. After publish, invoice count and total in A-20 for the period equal the run's figures.
3. If the policy changed after preview, Submit shows `fin.billing_run.stale_preview` and offers Recompute.
4. Explain popover for a pool share shows the exact numbers of `../../accounting/calculation-rules.md` example 4.1.

## A-20 Invoices list

- **Route:** `/a/:societyId/billing/invoices`. **API:** `get_invoices`.
- **Filters:** period, status (issued, partly paid, paid, cancelled), kind (regular, late fee, one-off), overdue, unit, disputed, number search.
- **Columns:** Number, Unit, Billing party, Period, Issue date, Due date, Total, Outstanding, Status, Disputed flag.
- **Bulk actions:** download PDFs (ZIP), send reminder now (A-28 logic).
- **Footer:** totals of Total and Outstanding for the filter (from API).

## A-21 Invoice detail

- **API:** `get_invoices_invoice_id`, `post_invoices_invoice_id_dispute`, `post_invoices_invoice_id_undispute`, `post_adjustments`, `get_files_file_id`.
- **Content:** header (number, unit, party, dates, status), lines (head, description, amount, tax, outstanding, Explain), allocations received (payment, date, amount), credit notes, timeline (issued, messages sent, reminders, payments), PDF preview.
- **Actions:** Download PDF, Mark disputed (reason) or Clear dispute, Create credit note or waiver (opens A-29 form prefilled), Raise one-off charge for this unit.
- **Rules:** no edit button. A disputed invoice shows a banner "Late fees and reminders are paused".

## A-29 Adjustments, credit notes, waivers and one-off invoices

- **Who:** create `fin.adjustment.create`; approve `fin.adjustment.approve`. **Route:** `/a/:societyId/billing/adjustments`.
- **API:** `get_adjustments`, `post_adjustments`, `post_adjustments_adjustment_id_submit`, `..._approve`, `..._reject`, `post_invoices`.

**Create adjustment form:** kind (credit note, waiver, debit adjustment), invoice (search by number or unit), lines to adjust with amount per line (cannot exceed line outstanding for credits), reason code, reason text, attachment. Submit for approval.

**One-off invoice form:** unit, charge head, amount, description, issue date, due date.

**List columns:** Number (after approval), Kind, Invoice, Unit, Amount, Reason, Status, Created by, Approved by.

**Acceptance:** an approved credit note reduces invoice outstanding and posts P-04 with the original line's account; the creator cannot approve it; a credit larger than outstanding shows `fin.adjustment.exceeds_line`.
