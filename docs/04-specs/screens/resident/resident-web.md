# Resident web app (installable PWA)

Audience: owners, tenants and family on low-cost Android phones and slow networks. Design rules: single column, large touch targets, Kannada first-class, amounts large and clear, every page usable in under 3 taps from Home. Bottom tabs: Home, Pay, Helpdesk, Notices, More.

## R-01 Sign in

Same as A-01. After sign-in a resident lands on R-03 for their society.

## R-02 Join a society

- **Route:** `/join` or `/join/:token`. **API:** `post_join`, `post_files`.
- **Fields:** society code (if no invite token), unit number (searchable list after the code is entered), relation (owner, co-owner, tenant, occupant), full name, proof (optional photo of allotment letter, agreement or bill).
- **After submit:** "Request sent to your committee. You will get a message when it is approved."

## R-03 Home

- **API:** `get_me_home`.
- **Content:** greeting with first name; per unit card: outstanding (large), next due date, "Pay now" button, "I already paid" link (R-06); advance balance if any; latest 3 notices (pinned first, unacknowledged marked); open tickets count; open polls; banner when a payment claim is awaiting verification ("We are confirming your payment of Rs 3,500").
- **Acceptance:** first meaningful paint under 2.5 seconds on a mid-range Android over 3G (NFR-17 spirit); all text Kannada when Kannada is selected.

## R-04 Dues and pay

- **API:** `get_invoices` (own units, open), `post_payment_orders`, `get_units_unit_id_statement`.
- **Content:** open invoices with outstanding per invoice and total; choose pay all or selected invoices; "Pay with UPI" first (same block as P-03, from `get_units_unit_id_upi_pay`), then "I have paid" for the UTR; "Pay by card or net banking" through the gateway only when the society has switched it on (ADR-0006).
- **Rules:** amount is set by the server from invoices; partial payment allowed only if the society allows it (setting, default allowed with minimum Rs 100); after checkout return to P-04 style result.
- **Reminders sent to me (FIN-40, decision C7):** a collapsible list from `get_units_unit_id_reminders_received` showing date, channel and who sent each reminder (the society's automatic reminder, an officer, or "Block A coordinator <first name>"). Each reminder has "Report this reminder" (`post_reminder_logs_reminder_id_reports`: harassment, wrong person, already paid, other, optional note), which goes to the president and treasurer.

## R-05 Invoice detail

- **API:** `get_invoices_invoice_id`, `get_files_file_id`.
- **Content:** number, period, due date, lines with "How is this calculated?" (plain-language explanation), payments applied, outstanding, PDF download.

## R-06 Report a payment

- **API:** `post_payment_claims`, `post_files`.
- **Fields:** unit, amount, paid on, method (UPI, bank transfer, cheque, cash), reference (UPI reference number or UTR, cheque number), screenshot or photo (optional but encouraged), which bill (default all open).
- **After submit:** status "Awaiting verification" with explanation; reminders for that unit pause.
- **Rules:** never shows "Paid" until verified; duplicate reference shows a friendly message.

## R-07 Payments and receipts

- **API:** `get_units_unit_id_statement`, `get_payment_claims` (own), `get_receipts` (own unit).
- **Content:** timeline of bills, payments, credit notes; claim statuses with labels (Reported, Awaiting verification, Verified, Applied to INV-..., Held as advance, Rejected with reason); receipt PDFs.

## R-08 Notices

- **API:** `get_notices`, `get_notices_notice_id`, `post_notices_notice_id_read`, `post_notices_notice_id_acknowledge`.
- **Content:** list (pinned first, category icon, unread dot); detail in the resident's language with attachments; "I acknowledge" button when required.

## R-09 My tickets, R-10 Raise a ticket, R-11 Ticket detail

- **API:** `get_tickets` (`mine`), `get_ticket_categories`, `post_tickets`, `get_tickets_ticket_id`, `post_tickets_ticket_id_comments`, `post_tickets_ticket_id_close`, `post_tickets_ticket_id_reopen`, `post_tickets_ticket_id_rate`, `post_files`.
- **Raise:** category (big icons), my flat or common area (location text), title, description (voice note in wave 2), up to 3 photos, urgency only for safety categories.
- **Detail:** status timeline, comments (no internal notes), add comment and photos; when resolved: "Is it fixed?" Yes (close and rate 1 to 5) or No (reopen within the window).

## R-12 Polls

- **API:** `get_polls`, `get_polls_poll_id`, `post_polls_poll_id_vote`, `get_polls_poll_id_results`.
- **Content:** open polls with closing time; vote per eligible unit (if the person holds two units, choose the unit); results when visible.

## R-13 More

- **API:** `get_me`, `patch_me`, `get_units_unit_id_memberships`, `get_units_unit_id_vehicles`, `post_units_unit_id_vehicles`, `get_me_sessions`.
- **Content:** profile and language; **My blocks** (R-18) for block representatives; my units with family members (view; add family in wave 2); vehicles (add or remove own); notification preferences and quiet hours; sessions; help and contact committee; sign out.

## R-14 Directory

- **API:** `get_directory`. Shows unit and names; phone only where that person chose "visible to all". Search by unit or name. A person who chose "committee and my block representative" (decision B4) is not shown here to other residents.

## R-15 Open Books

- **API:** `get_open_books`. Shown only when enabled. Month selector; income and expenses by head; fund balances; at "full" detail, each expense with vendor, approvers and bill image. Footer: "Published by your committee under resolution ...".

## R-17 Confirm a recovery request

- **Who:** members eligible to attest (ADR-0009 section 4.3); everyone else sees a notice without the action. **Route:** `/r/:societyId/recovery/:requestId` (linked from the notice). **API:** `get_recovery_requests_request_id`, `post_recovery_requests_request_id_attest`, `post_recovery_requests_request_id_cancel`.
- **Content:** who is being restored, to which office, by which path, and when the cooling-off ends. The page asks: "Do you know this person holds this office in our society?" The member can confirm, or object, which sends the case to platform review.
- **Rules:** one attestation per unit; the member signs in with their own phone code; the attestation is final and audited.
- **Acceptance:** an ineligible member (joined less than 30 days ago, phone changed, tenant only, or the subject) sees no confirm button; a second confirmation from the same unit is refused; an objection escalates the request (AT-PLT-27).

## R-18 My blocks

- **Who:** a signed-in member whose `/v1/me` membership lists `block_scopes` and whose society has `res.block_admin` on (shown as "My blocks" in R-13 More and on R-03 Home; no other navigation changes). **Route:** `/r/:societyId/blocks`. Block representatives use the resident experience, not an admin shell (decision B7).
- **API:** `get_blocks`, `get_blocks_block_id_summary`, `get_units`, `get_people`, `get_tickets`, `get_tickets_ticket_id`, `post_tickets`, `post_tickets_ticket_id_comments`, `post_tickets_ticket_id_start`, `post_tickets_ticket_id_wait`, `post_tickets_ticket_id_resume`, `post_tickets_ticket_id_escalate`, `get_notices`, `post_notices`, `patch_notices_notice_id`, `post_notices_notice_id_submit`.
- **Layout:** block selector (only assigned blocks); tabs **Summary**, **Residents**, **Requests**, **Notices**, and **Dues** when collection coordination is on (R-19).
  - *Summary:* units, occupied units, open requests, overdue requests, notices in the last 30 days; counts under 5 show "fewer than 5". Collection tiles appear only with `fin.block_collection.read` (R-19).
  - *Residents:* unit number and name; phone shown only where the resident chose "committee and my block representative" or "everyone" (decision B4); no email, documents or financial data.
  - *Requests:* tickets of my blocks with public timeline; comment, raise a request for a resident, mark in progress or waiting, **Escalate** (reason and note). No assignment, resolve, close, rate or internal notes.
  - *Notices:* drafts limited to my blocks; "Send for approval" by default; "Publish" only when the society allows direct publishing of non-emergency block notices (decision B3). A draft that names unit numbers together with dues words is flagged "Needs committee review" and cannot be published directly.
- **Rules:** every list is filtered on the server by the current assignment (`x-scope` `block_own_or_all` or `block_or_all`); an id of another block returns 403 or is left out. Representatives cannot reach admin routes (`/a/...`); the API refuses them regardless.
- **Empty and edge states:** "Your committee has not turned on block administration" (feature off); "You have no blocks assigned" (assignment ended); no tickets; permission denied.
- **Acceptance:** AT-RES-03 to AT-RES-09 (screens covered by `R-18 other block hidden`, `R-18 no resolve button`, `R-18 draft needs approval`).

## R-19 Block dues

- **Who:** `fin.block_collection.read`; shown only when `fin.block_collection` is on and the society allowed the capability. **Route:** `/r/:societyId/blocks/:blockId/dues`. Actions need `fin.block_collection.follow_up` and `fin.block_collection.remind`.
- **API:** `get_blocks_block_id_collection`, `get_units_unit_id_collection_follow_ups`, `post_units_unit_id_collection_follow_ups`, `post_units_unit_id_collection_reminders`.
- **Header:** block selector (assigned blocks only); period selector (current and the two previous billing periods); a light watermark "Confidential to <your name>" on the page.
- **Tiles (example Block A):** 40 units, 32 paid, 8 not paid; the 8 split into 3 overdue, 2 pending, 1 partially paid, 1 under verification, 1 on hold. A unit under verification or on hold is counted as not paid.
- **List of not-paid units:** sorted by days overdue. Each row: unit number, billing contact first name, status chip (Paid, Partially paid, Pending, Overdue with "N days", Payment under verification, On hold), earlier-dues flag ("Earlier dues"), last reminder date, last follow-up date. Filters by status. Paid units are in a collapsed list of unit numbers only. **No amounts anywhere** (decision C1), no transactions, receipts, evidence or bank data.
- **Row actions:**
  - **Send reminder** (only when `can_remind`): preview of the approved template with `[your dues]` and `[pay link]` placeholders, naming "Your Block A coordinator <first name>"; confirm. Disabled with a reason when the unit is on hold, under verification, paid, in the weekly limit or past your daily limit; quiet hours queue the message and the row says "Will send at <time>".
  - **Log follow-up:** kind (call, visit, message, note), outcome (promised to pay with a date, says paid, disputes the charge, not reachable, other), short note (280 characters, with the hint "Do not write health, family or financial details"). "Says paid" tells the person the resident will get a link to report their payment; "disputes the charge" tells them the treasurer is alerted.
  - **Escalate:** reason (not reachable repeatedly, refuses, disputes the charge, hardship, other) and note. Afterwards the row shows the treasurer's resolution label only (Resolved, With the committee, On hold), never the treasurer's note.
- **Not available:** export, print layout, copy list, share, bulk send, free-text reminders. `Cache-Control: no-store`.
- **Phone numbers:** the follow-up dialog suggests "Message in the app first"; a phone number is shown only under decision C4.
- **Empty and edge states:** "Your committee has not turned this on"; no published bill yet; all paid ("Nothing to follow up"); permission denied.
- **Acceptance:** AT-FIN-39 to AT-FIN-44 (component tests `R-19 no amount fields`, `R-19 claim shows under verification`, `R-19 reminder limit disables button`, `R-19 no export`).

## R-16 Privacy and consents

- **API:** `get_me_consents`, `post_me_consents`, `post_data_requests`.
- **Content:** what data the society holds and why (plain language), consents with toggles (WhatsApp messages, directory listing, and "Let my block representative see my phone number" when block administration is on), a plain-language line when collection coordination is on: "Your block coordinator can see whether your maintenance is paid, pending or overdue, never the amount or how you paid. They may send you a reminder from the society.", request access, correction or erasure, grievance contact of the society and of the platform (from `brand.json` support details).
