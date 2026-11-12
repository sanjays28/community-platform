# State machines (wave 1)

Status: Draft, needs founder approval.

Every entity below has a `status` column with a `CHECK` constraint listing exactly these states. A transition happens only through its command endpoint (`POST .../{id}/<command>`), which checks the capability and guards, writes an audit event, and publishes the listed outbox event. Any other transition raises `409 invalid_transition`. Capabilities are defined in `permissions/capability-matrix.md`.

## 1. Billing run (`fin_billing_run`)

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> computing: compute
  computing --> preview: job done
  computing --> failed: job error
  failed --> draft: reset
  preview --> draft: edit
  preview --> pending_approval: submit
  pending_approval --> preview: reject
  pending_approval --> approved: approve
  approved --> publishing: publish
  publishing --> published: job done
  published --> superseded: supersede
  draft --> cancelled: cancel
  preview --> cancelled: cancel
```

| Command | From | To | Capability | Guards | Effects |
| --- | --- | --- | --- | --- | --- |
| create | none | draft | `fin.billing_run.create` | Period not already published (unless superseding); policy version exists | Audit |
| compute | draft | computing | `fin.billing_run.create` | | Job computes snapshot and results; then `preview` |
| submit | preview | pending_approval | `fin.billing_run.create` | Preview computed after the latest policy change | Notify approvers |
| reject | pending_approval | preview | `fin.billing_run.approve` | Reason required | Notify creator |
| approve | pending_approval | approved | `fin.billing_run.approve` | Approver is not the creator; step-up OTP within 15 minutes | Audit |
| publish | approved | publishing | `fin.billing_run.publish` | Period open | Job issues invoices, numbers, P-01, P-15, messages; then `published` |
| supersede | published | superseded | `fin.billing_run.approve` | Replacement run approved | Credit notes for all invoices of this run |
| cancel | draft, preview | cancelled | `fin.billing_run.create` | | Audit |

## 2. Invoice (`fin_invoice`)

| State | Meaning |
| --- | --- |
| `issued` | Posted, outstanding equals total |
| `partly_paid` | Some allocation, outstanding above zero |
| `paid` | Outstanding is zero |
| `cancelled` | Fully credited by a credit note |

Status is **derived** from allocations and credit notes inside the same transaction that changes them; there is no manual status change. Invoices are never edited after issue.

## 2a. Collection status shown to block representatives (derived view, not a state)

FIN-40. This is a **read-only projection** computed per unit for one billing period (default: the latest published run; the current and two previous periods can be chosen). It adds no invoice state and nothing writes to it. It uses the **regular maintenance invoices** of the period; the first matching row wins:

| Order | Status shown | Rule (all from existing records) | Counted as |
| --- | --- | --- | --- |
| 1 | **Paid** | The unit's outstanding on those invoices is below Rs 100 (paid, or covered by an advance or a credit note). Below Rs 100 counts as paid here, the same threshold that stops reminders | Paid |
| 2 | **On hold** | An invoice of the period is marked disputed (`fin_invoice.disputed`, FIN-33). The reason is never shown | Not paid |
| 3 | **Payment under verification** | A payment claim in `awaiting_verification` or `matched` for the unit, or a gateway order in `created` or `attempted` for less than 48 hours. **Never counted as paid** | Not paid |
| 4 | **Overdue** | Outstanding at or above Rs 100 and the oldest such invoice is past its due date. Shown with `days_overdue` (today minus that due date) | Not paid |
| 5 | **Partially paid** | At least one verified allocation to these invoices, outstanding at or above Rs 100, nothing past due | Not paid |
| 6 | **Pending** | No allocation, outstanding at or above Rs 100, nothing past due | Not paid |

Also derived: `earlier_dues` (yes or no): outstanding of Rs 100 or more on invoices or late fees of earlier periods. No amount is returned for anything. A representative cannot change any status; statuses change only when a payment is verified or a gateway payment is confirmed and allocated, a credit note is approved, or the committee marks or clears the dispute, exactly as for the treasurer. A claim, a screenshot and a pending gateway payment never count as paid (AT-FIN-12, AT-FIN-33, AT-FIN-39). Example: Block A with 40 units, 32 paid and 8 not paid (3 overdue, 2 pending, 1 partially paid, 1 under verification, 1 on hold).

## 3. Payment claim (`fin_payment_claim`)

| Command | From | To | Capability | Effects |
| --- | --- | --- | --- | --- |
| submit | none | awaiting_verification | `fin.payment_claim.create` (resident for own unit, or officer) | Claim stored with attachment; reminders paused for that unit; candidate matching runs |
| match | awaiting_verification | matched | system or `fin.payment.verify` | Linked to evidence |
| verify | matched or awaiting_verification | verified | `fin.payment.verify` | Payment created (P-10 to P-13), then allocation (P-14); receipt sent |
| reject | awaiting_verification, matched | rejected | `fin.payment.verify` | Reason required; resident notified |
| withdraw | awaiting_verification | withdrawn | Claim creator | |

Resident-facing labels: Reported, Awaiting verification, Verified, Applied to INV-..., Held as advance, Rejected (reason). Never "Paid" before `verified`.

## 4. Payment (`fin_payment`)

| Command | From | To | Capability | Effects |
| --- | --- | --- | --- | --- |
| create (on verification) | none | verified | `fin.payment.verify` or system (gateway webhook) | Journal P-10 to P-13 |
| allocate | verified, partly_allocated | allocated or partly_allocated | system or `fin.payment.allocate` | P-14; receipt `RCP/...` issued on first allocation or on verification if unallocated |
| reverse | any except reversed | reversed | `fin.payment.reverse` | Maker-checker; P-90 for allocations then payment; receipt voided; resident notified |

## 5. Cheque (`fin_cheque`, part of offline payment)

received, then deposited, then cleared (creates the payment, P-13) or bounced (no posting if never verified; if verified, payment reversal P-90 and optional bounce charge).

## 6. Bank statement line (`fin_statement_line`)

unmatched, then proposed (has candidates), then one of: matched (verification done), suspense (P-18), ignored (debit lines or non-member credits with a reason). From suspense: identified (P-19) when assigned to a unit. An accept or identify above the society's single-officer limit goes to pending_confirmation first. It becomes matched or identified only when a different holder of `fin.statement.attest` confirms it; a decline returns it to proposed with the reason (reconciliation-rules.md section 8).

The statement import itself has an attestation state: pending, then matched or mismatch, set when a different officer attests the closing balance (`fin.statement.attest`).

## 7. Expense (`fin_expense`)

| Command | From | To | Capability | Guards | Effects |
| --- | --- | --- | --- | --- | --- |
| create | none | draft | `fin.expense.create` | | |
| submit | draft | pending_approval | `fin.expense.create` | Bill attachment present; amount > 0 | Notify approvers per approval chain |
| approve | pending_approval | approved | `fin.expense.approve` | Approver not creator; all required levels of the chain approved (chain by amount band, set per society) | On final approval P-30 |
| reject | pending_approval | rejected | `fin.expense.approve` | Reason | Notify |
| pay | approved, partly_paid | paid or partly_paid | `fin.expense.pay` | Payment reference | P-31 |
| cancel | draft, pending_approval | cancelled | creator or `fin.expense.approve` | | |
| void | approved (unpaid) | voided | `fin.expense.approve` | Reason; maker-checker | P-90 |

## 8. Adjustment and credit note (`fin_adjustment`)

draft, then pending_approval, then approved (posts P-04 or P-05 and issues `CN/...`) or rejected. Creator cannot approve.

## 9. Manual journal (`fin_manual_journal`)

draft, then pending_approval, then posted (P-51) or rejected. Creator cannot approve.

## 10. Financial period (`fin_period`)

open, then soft_closed (only `fin.period.close` holders may post, with reason), then closed (no posting). Reopen from closed to soft_closed needs `fin.period.reopen`, a reason, and is audited. Closing is blocked while any invariant fails, 2601 suspense has unreviewed items older than the period, 3901 is not zero, or any bank statement covering the period is not attested or has a mismatch (`fin.period.unattested_statements`).

## 11. Opening balance batch (`fin_opening_batch`)

draft (lines entered or imported), then validated (totals shown, balancing figure computed), then confirmed (two officers; posts P-20), then locked. Cannot be edited after `confirmed`; corrections are manual journals.

## 12. Import job (`plt_import_job`)

uploaded, then validating, then validated (with error report) or failed, then committing, then completed. A dry run stops at `validated`. Commit is all-or-nothing.

## 13. Join request (`res_join_request`)

pending, then approved (creates membership and role) or rejected (reason) or expired (after 30 days).

## 14. Society subscription (`plt_subscription`)

trial (default 30 days), then active, then grace (invoice unpaid 15 days past due; full access), then suspended (read-only, export allowed, no messages), then active again on payment, or closed (after notice; data export, then retention timer).

## 15. Notice (`com_notice`)

draft, then scheduled or sending, then sent; or pending_approval when the society requires approval for notices. A sent notice can be archived but not edited; a correction is a new notice linked to the old one.

## 16. Ticket (`hlp_ticket`)

```mermaid
stateDiagram-v2
  [*] --> new
  new --> assigned: assign
  assigned --> in_progress: start
  in_progress --> waiting: wait
  waiting --> in_progress: resume
  in_progress --> resolved: resolve
  resolved --> closed: confirm or auto after 3 days
  resolved --> reopened: reopen
  closed --> reopened: reopen within 7 days of resolution
  reopened --> assigned: assign
  new --> cancelled: cancel by raiser
```

Resolve requires a resolution note. Reopen is allowed for the raiser within 7 days of resolution (setting), including after the automatic close at 3 days. SLA clocks pause in `waiting`.

Escalation by a block representative (PLT-24) is an event on the ticket timeline, not a state: the ticket keeps its status, the society's administrators are notified, and only `hlp.ticket.manage` holders assign, resolve or close it. A representative may mark a ticket in progress (from `assigned`) or waiting and resume it with `hlp.ticket.coordinate`; they cannot assign, resolve, close, rate or read internal notes. A ticket takes the block of its unit when raised; a common-area ticket carries the block named by the reporter.

## 17. Poll (`com_poll`)

draft, then open (at start time), then closed (at end time or manually); results visible per the poll's visibility rule. Votes cannot change after close.

## 18. Data subject request (`plt_data_request`)

received, then in_review, then completed or refused (reason, for example legal retention of financial records). Deadline tracked from `received`.

## 19. Block administration objects (PLT-24, FIN-40)

| Object | States and transitions |
| --- | --- |
| Block-role assignment (`plt_role_assignment`) | Same states as other roles (`pending_mfa`, `pending_activation`, `active`, `ended`; ADR-0009). A block role always needs enrolment and activation by another holder of `plt.role.manage`. |
| Assigned block (`plt_role_assignment_block`) | `open` to `ended` once; never reopened or deleted. To cover a block again, add a new row. The union of open rows is the person's blocks, read on every request. |
| Collection activation (`core_approval` object `collection_activation`) | `pending` (requested by a holder of `fin.block_collection.manage`) to `approved` (a different holder; the two must include the holder of `fin.account.manage`), or `declined` or `cancelled`, or `expired` after 7 days. Approval turns the feature on with the chosen capabilities and limits. Tightening or switching off needs one holder and is immediate. |
| Follow-up (`fin_collection_followup`) | Append-only. A `resolution` row answers an `escalation` row; an escalation is shown as `open` until its latest resolution (`resolved`, `committee_review`, `on_hold`; a later row supersedes an earlier one). Rows older than 24 months are deleted by the retention job, resolutions before their escalations. |
| Representative reminder (`fin_reminder_log`, source `block_rep`) | `queued` to `sent` or `cancelled`; the assignment, capability, feature and unit status are checked again when it is sent. |
| Reminder report | `open` to `reviewed` by a holder of `fin.block_collection.manage`. |
