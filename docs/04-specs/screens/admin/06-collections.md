# Admin: collections and reconciliation

## A-22 Collections overview

- **Who:** `fin.report.read`. **Route:** `/a/:societyId/collections`.
- **API:** `get_finance_summary`, `get_payment_claims` (count), `get_statement_lines` (status `suspense`, count).
- **Content:** period selector; tiles (billed, collected, outstanding, advances held, suspense); aging table (current, 1 to 30, 31 to 60, 61 to 90, over 90 days: units and amount; each links to A-28 filtered); collections by mode (gateway UPI, card, NEFT, cash, cheque); work queues with counts and links: claims to verify, statement lines to review, cheques to deposit, unidentified credits.
- **Acceptance:** aging total equals outstanding total; each count equals the list it opens.

## A-23 Payment claims queue

- **Who:** view `fin.invoice.read`; verify `fin.payment.verify`. **Route:** `/a/:societyId/collections/claims`.
- **API:** `get_payment_claims`, `get_payment_claims_claim_id`, `post_payment_claims_claim_id_verify`, `post_payment_claims_claim_id_reject`, `get_statement_lines` (search), `get_files_file_id`.

**Layout:** list (left) and detail (right). List columns: reported on, unit, amount, paid on, method, reference, status, matched line indicator.

**Detail:** claim details, proof image (zoom), unit's open invoices, suggested statement lines (amount within Rs 1, date within 7 days, same reference) with score and reasons.

**Actions:**

- **Verify with statement line** (preferred): select a line, confirm "Verify Rs 3,500 from A-101 against bank credit of 05 Nov (UTR 431209876543)? This creates a receipt and applies it to the oldest dues." Step-up code.
- **Verify without statement** (cash or bank not yet imported): requires bank account and received date; if amount exceeds the cash maker-checker limit, it goes to a second officer.
- **Reject** with reason (the resident sees the reason).

**Acceptance:** a verified claim creates exactly one payment and one receipt; a second claim with the same reference shows `fin.claim.duplicate_reference`; resident sees "Verified" and the receipt within one minute.

## A-24 Record offline payment and cheques

- **Who:** `fin.payment.verify`. **Route:** `/a/:societyId/collections/record`.
- **API:** `post_payments_offline`, `get_cheques`, `post_cheques_cheque_id_deposit`, `..._clear`, `..._bounce`.

**Form:** unit (UnitPicker shows outstanding), amount, received on, method (cash, cheque, NEFT, IMPS, UPI direct, other), reference, bank account (not for cash), cheque fields (number, bank, date) when method is cheque, apply to (oldest first, or choose invoices), attachment, note.

**Rules:**

- Cash above the society's limit goes to a second officer before posting.
- Cheque: recording creates a cheque in `received`; no payment until "Clear". "Bounce" on a cleared cheque reverses the payment (P-90) and offers a bounce charge.
- Every save sends an Idempotency-Key created when the form opened.

**Cheques tab:** list by status with Deposit, Clear, Bounce actions.

**Acceptance:** recording Rs 5,000 for A-102 when Rs 4,250 is due leaves Rs 750 as advance (posting-rules example 3); double-clicking Save creates one payment.

## A-25 Bank reconciliation

- **Who:** `fin.statement.import`; accept `fin.payment.verify`; attest and confirm `fin.statement.attest` (a different officer). **Route:** `/a/:societyId/collections/reconcile`.
- **API:** `post_files`, `post_statement_imports`, `get_statement_imports_import_id`, `get_statement_lines`, `get_statement_lines_line_id_proposals`, `post_statement_lines_line_id_accept`, `..._suspense`, `..._ignore`, `get_match_rules`, `post_match_rules_rule_id_disable`.

**Flow:**

1. Choose bank account, upload statement. If the format is unknown, a column-mapping step appears (date, narration, debit, credit, balance, reference), saved for next time.
2. Import summary: lines read, auto-matched, proposed, unmatched, errors (rows that failed validation).
3. Review queue tabs: **Proposed** (best match with score and reasons), **Unmatched credits**, **Debits**, **Auto-matched today** (review list).
4. Each row: date, narration (with parsed UTR, VPA, unit token highlighted), amount, best proposal (unit, claim), actions: Accept, Choose other unit, Move to suspense, Ignore (reason).
5. "Remember this payer for this unit" checkbox on accept.
6. Rules tab: remembered payers with disable.
7. **Pending confirmation** tab: matches above the single-officer limit waiting for a second officer, who sees the line, the proposal and who accepted it, then confirms or declines with a reason. The officer who accepted cannot confirm (`perm.same_officer`).
8. **Attestation** banner on each import: "Attestation due by <date>". A different officer opens "Attest this statement", chooses the source (net banking, passbook, bank-issued statement, branch letter), and enters the closing balance and date shown by the bank. **Our closing balance is not shown on this screen.** Result: Attested, or Mismatch (all officers alerted, the import and its payments flagged, period close blocked).
9. The import summary shows the continuity check result ("Balances run correctly" or the first broken row). A failed continuity check is not an error that stops work, but it is shown to the attesting officer.

**Acceptance:** importing the same file twice shows `fin.statement.duplicate_file`; accepting a proposal within the single-officer limit posts P-11 and P-14 and the line moves to Matched, above it the line waits in Pending confirmation and nothing is posted until a second officer confirms (AT-FIN-38); a blind attestation that differs from our closing balance shows Mismatch and blocks period close; reconciliation rate is shown per import (target in `../../accounting/reconciliation-rules.md` section 7).

## A-26 Unidentified credits (suspense)

- **Route:** `/a/:societyId/collections/suspense`. **API:** `get_statement_lines` (status `suspense`), `post_statement_lines_line_id_identify`.
- **Columns:** date, narration, amount, age in days (red after 30). Action: Identify (choose unit, optional remember payer).
- **Acceptance:** identifying posts P-19 and allocation; dashboard suspense count drops by one.

## A-27 Payments and receipts

- **Route:** `/a/:societyId/collections/payments`. **API:** `get_payments`, `get_payments_payment_id`, `post_payments_payment_id_allocate`, `post_payments_payment_id_reverse`, `get_receipts`, `post_units_unit_id_refunds`.
- **Payments columns:** received on, unit, amount, method, verification method, verified by, allocated, unallocated, status, receipt number.
- **Payment detail:** evidence (source and reference), allocations by invoice line, receipt PDF, journal entries link, actions: Allocate manually (if unallocated), Reverse (reason code; maker-checker), Refund advance (unit level).
- **Receipts tab:** number, date, unit, amount, voided flag, PDF.

## A-28 Defaulters and reminders

- **Who:** `fin.reminder.manage`, view `fin.report.read`. **Route:** `/a/:societyId/collections/defaulters`.
- **API:** `get_units` (`has_outstanding`), `get_reports_report_key` (`aging`), `post_reminders_send_now`, `get_reminder_logs`.
- **Columns:** unit, billing party, phone (masked by permission), outstanding, oldest due date, days overdue, last reminder (date and status), pending claim flag, disputed flag.
- **Actions:** select units and "Send reminder now" (confirmation states count and channel), download list (CSV, PDF), open unit.
- **Rules:** units with a pending claim or dispute are excluded from bulk reminders and marked. The reminder log shows who sent each reminder (automatic, officer or block representative).
- **Tab "Escalated by block representatives"** (FIN-40; holders of `fin.reminder.manage`; shown when `fin.block_collection` is on): list from `get_collection_escalations` with unit, block, representative, reason, note, date and status; actions: record a resolution (`post_collection_escalations_followup_id_resolve`: resolved, with the committee, on hold) with a note the representative never sees, open the unit (A-07) or the dispute action (`post_invoices_invoice_id_dispute`). A "disputes the charge" outcome from a representative creates an entry here at once.
- **Tab "Reported reminders"** (holders of `fin.block_collection.manage`): `get_reminder_reports` and `post_reminder_reports_report_id_review`; shows the reminder, who sent it, and the resident's reason. Repeated reports about one representative are flagged.
- **Spike alert:** the admin dashboard raises an alert when a representative's views or reminders exceed three times the usual daily level.
- **Acceptance:** reminders respect quiet hours (queued until allowed time) and appear in the log with delivery status.
