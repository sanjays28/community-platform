# Wave 1 acceptance tests

Status: Draft. Each scenario becomes an automated test (backend API test or Playwright journey) named with its ID. A wave 1 ticket is not done until its scenarios pass (definition of done, `docs/05-delivery/definition-of-ready-and-done.md`). Data: Demo Nest (`../data/seed-and-demo-data.md` section 2) unless stated.

## Sign-in and access

**AT-PLT-01 Sign in with code**
Given a registered phone number
When the user requests a code and enters it within 5 minutes
Then a session starts and `/me` lists their societies and capabilities.

**AT-PLT-02 Code limits**
Given 5 wrong codes for the same challenge
When the user tries a sixth
Then the API returns `auth.otp_rate_limited` and no session is created.

**AT-PLT-03 Society isolation**
Given users of societies X and Y
When the user of X requests any record id of Y on any endpoint
Then the response is 404 `common.not_found`, for every endpoint in the OpenAPI file (generated test).

**AT-PLT-04 Capability enforcement**
Given every endpoint and every default role
When the role lacks the endpoint's capability
Then the response is 403 `perm.forbidden` (generated test from `x-capability`).

**AT-PLT-05 Step-up for money**
Given a treasurer whose last step-up was 20 minutes ago
When they approve a billing run
Then the API returns `auth.step_up_required`; after a fresh authenticator code (no SMS is sent to members who require a second factor, ADR-0009) the approval succeeds.
And for every operation marked `x-step-up` in the contract (generated test), the operation is refused without a valid step-up: `window` operations accept a step-up from the last 15 minutes on the same session, `per_action` operations need a code for that action.


**AT-PLT-06 Beneficiary cannot approve**
Given a treasurer who is also the owner of unit A-101 and a payment claim for A-101,
When the treasurer tries to verify it,
Then the API returns 403 `perm.beneficiary_conflict`, the attempt is audited, the claim stays awaiting verification, and another officer with `fin.payment.verify` can verify it.
And given a person who is a resident owner in one role and treasurer in another, their effective capabilities are the union of both roles in that society and none in any other society.


**AT-PLT-07 Kill switch**
Given WhatsApp sending is on for all societies,
When the owner sets `com.whatsapp` to off platform-wide with a reason and a step-up code,
Then no society sends WhatsApp messages from that moment (messages fall back by channel rules), committees see "Paused by the platform", the change is audited, and switching it back on resumes sending without data loss.

**AT-PLT-08 Early access**
Given `gate.module` is in rollout with societies A and B on the early-access list,
Then A and B (if their plan or an override allows it) see the gate module and society C does not, even with the same plan.

**AT-PLT-09 Owner override and committee choice**
Given a society on Essential (no gate module),
When the owner grants `gate.module` until 31 March with reason "pilot goodwill",
Then the society has the gate module with source owner_override until that date and loses it after; and when the committee switches a self-service feature off (for example `res.directory`), the directory disappears for residents, its data stays, and the committee cannot switch on anything not allowed by the owner or plan.

**AT-PLT-10 Dependencies and money features**
Given `fin.late_fees` requires `fin.module`,
When the committee switches off `fin.gateway` mid-period,
Then the change is scheduled for the first day of the next billing period and shown as such; and if `fin.module` is off, `fin.late_fees` reports `blocked_by fin.module` and its endpoints return `plt.feature_not_enabled`.

**AT-PLT-11 Add-on trial**
Given `gate.module` is an add-on with a 30-day trial,
When the committee starts the trial,
Then the module is on with source trial, admins are reminded 7 days and 1 day before the end, and at the end it switches off unless confirmed; once confirmed, the platform invoice shows the add-on at its price per billable unit, prorated for the first month.

**AT-PLT-12 Community type**
Given a new society chooses "Villa or gated layout",
Then units offer villa and plot types with plot area and built status, the first billing policy defaults to plot-area basis, `fin.plot_billing` and `hlp.location_tagging` defaults follow the preset, and an apartment society's screens and bills are unchanged.


**AT-PLT-13 Switched-off features are closed (generated suite)**
Given a test society and a user holding every capability in it,
When each feature in the catalogue is switched off in turn,
Then every API operation whose `x-feature` is that feature (or depends on it) returns 403 `plt.feature_not_enabled` without writing rows or outbox events, except reads marked `reads_allowed` (finance history), which still succeed; files, search and exports of that feature are refused or left out; background jobs skip that society and record why; webhooks are still recorded. The same calls succeed when the feature is switched back on.


**AT-PLT-14 Kill switch reaches every server**
Given two API servers and a worker running, with each having served `com.whatsapp` for a society (so it is cached),
When the owner applies the kill switch for `com.whatsapp` on server one,
Then within 2 seconds requests for it on server two are refused, the worker sends no further WhatsApp messages (it re-checks before each send), and if the broadcast listener on server two is disconnected, that server reads from the database instead of its cache until it reconnects.

**AT-PLT-15 Impact preview**
Given a community where billing, late fees, direct UPI and Open Books depend on `fin.module`,
When the owner previews switching off `res.module` for it,
Then the preview lists every dependent feature that will switch off with its reason, the number of people who used them in the last 30 days, and the effective date for money features; nothing changes until confirmation; and if another admin changes a switch before confirmation, the apply call returns `plt.feature_preview_stale` and a new preview is shown.

**AT-PLT-16 Friendly not-available page**
Given the polls feature is off for a community,
When a resident opens an old link to a poll, and a committee member opens the same link,
Then the resident sees "This isn't available in your community. Ask your committee if you need it." with a way back to Home, the committee member sees who switched it off and a link to Features, neither sees a raw error, and the API response carried `feature_key` and `reason`.

**AT-PLT-17 Second factor at sign-in (ADR-0009)**
Given a treasurer who has enrolled an authenticator,
When they sign in with a correct phone code,
Then the session is `mfa_pending`: every API operation except `/auth/mfa/verify`, enrolment and logout returns 403 `auth.mfa_pending`; after a correct authenticator code (or one unused recovery code) the session is active.
And a reused time-step code is refused, 5 wrong codes in 15 minutes end the attempt, 10 in a day lock the second factor (`auth.mfa_locked`) and notify the society's officers.
And a person newly invited as treasurer who enrols stays `pending_activation` and cannot use treasurer capabilities until a different holder of `plt.role.manage` confirms the activation; every holder of `plt.role.manage` is notified.
And a resident owner signs in with the phone code only.

**AT-PLT-18 Refresh rotation and session checks**
Given a session whose refresh token has been rotated,
When the old refresh token is used again after 10 seconds,
Then the whole token family is revoked, a severity 1 alert is raised and the person is notified.
And a first reuse within 10 seconds of the rotation gets 409 `auth.refresh_superseded` with **no tokens** and no revocation; a second reuse in that window revokes the family.
And when an attacker rotates a stolen token first, the legitimate device's next refresh gets 409 and its retry revokes the family, ending the attacker's session.
And two browser tabs whose access tokens expire together make exactly one refresh request (Web Locks), and both continue without signing in again.
And a session revoked from `/me/sessions` is refused on its very next request, even though its access token has not expired.

**AT-PLT-19 Role changes take effect at once**
Given a treasurer with an active session,
When another officer ends the treasurer's role,
Then the next request by the treasurer that needs a treasurer capability returns 403, and the change is audited and notified to every holder of `plt.role.manage`.

**AT-PLT-20 Own records only (generated suite)**
Given two units in one society and a resident of each,
When the resident of unit A calls every operation whose `x-scope` is `own_or_all` or `block_own_or_all` (own-record part; block scope is AT-RES-03) with ids belonging to unit B (invoices, claims, receipts, statements, tickets, people, vehicles, consents),
Then each returns 403 `perm.not_own_record` (or leaves B's records out of lists), and an officer with `Y` sees both.

**AT-PLT-21 Invitations cannot exceed the inviter**
Given a manager who holds `plt.member.invite` but not `plt.role.manage`,
When they invite a phone number with role `treasurer`,
Then the API returns 403 `perm.role_above_inviter`; inviting a resident owner succeeds.

**AT-PLT-22 Files follow their owning record**
Given a payment-claim screenshot uploaded by the resident of unit A,
When the resident of unit B, or a member without `fin.invoice.read` scope `Y`, requests `S/files/{file_id}`,
Then the API returns 403; the resident of unit A and the treasurer receive a short-lived download link served as an attachment; a file of a switched-off feature is refused (except finance documents); SVG uploads, oversized files and files failing the malware scan are rejected.

**AT-PLT-23 Support access is consented, time-boxed and never finance**
Given a support request for society X,
When support staff call society X's routes before approval, after `ends_at`, or after revocation,
Then each call returns 404; during the approved window they see only the SUP capabilities as a support view, never a finance capability or an opening-balance import, a banner is shown to them, and every action is in society X's audit log with the grant id.

**AT-PLT-24 Full export needs step-up and is visible**
Given a secretary with `plt.society.update`,
When they request a full society export,
Then a per-action step-up is required, every holder of `plt.role.manage` is notified, the export is audited, and its download link expires after 15 minutes.

**AT-PLT-25 Tenant context never leaks between transactions**
Given a pooled database connection that just served society X,
When the next transaction starts on that connection,
Then `app.society_id` and `app.user_id` are empty; a CI lint fails on any session-level `SET` or `set_config(..., false)` of these settings.

**AT-PLT-26 System paths stay inside one society (ADR-0008)**
Given jobs queued for societies X and Y,
When a worker processes the job for X,
Then it sets X's context in a fresh transaction, every row it reads or writes has `society_id = X`, and a handler that touches a Y row fails the test.
And the database checks pass: no role except the provider's administrative roles has `BYPASSRLS`; every `SECURITY DEFINER` function is in schema `xt`, owned by `xt_lookup`, with `search_path = pg_catalog, pg_temp` and exactly the documented `EXECUTE` grants; each lookup returns only an id for an exact input and `NULL` for an unknown one; no application role has privileges on a partition (`docs/04-specs/schema/schema-checks.sql`).

**AT-PLT-27 Recovery cannot be taken over (ADR-0009 section 4)**
Given a society with one other officer and a request to move the treasurer's roles to a new account (high risk),
When the officer approves and the platform verifies identity,
Then the request does not complete until the required member attestations (3 owners of different units, members for 30 days or more, phones unchanged for 30 days) and 72 hours of cooling-off have passed; a second attestation from the same unit, or one from the subject, the requester or a tenant, is refused.
And the platform role cannot set the request to completed (database policy); completion runs in the society's context.
And a request opened from the society's registered email alone never counts as an approval; documents alone never complete a case.
And the subject's cancellation ends the request; an objection by an officer or an eligible attester escalates it to platform review.
And only one open request per subject is allowed; a requester with 2 rejected or expired requests in 30 days cannot open another.
And after completion, bank or UPI changes, refunds, expense payments and exports are refused for 72 hours (`plt.recovery.money_freeze`); for a society with no other officer, 7 days, or 14 under the small-society fallback.
And an authenticator reset (low risk) with two officers completes after 24 hours and leaves the person's phone account in place.

## Setup and residents

**AT-RES-01 Import units dry run**
Given a units file with 200 valid rows and 3 rows with negative area
When it is imported as a dry run
Then the result shows 3 errors with row numbers and nothing is created; after fixing, commit creates 203 units.

**AT-RES-02 Billing contact uniqueness**
Given A-101 has an owner as billing contact from 1 April
When a tenant is made billing contact from 1 November without ending the owner's flag
Then the API returns `res.membership.overlap`.

**AT-RES-03 Block scope: no access to other blocks (generated suite)**
Given Demo Nest with Blocks A and B, a representative of Block A with the block capabilities, and `res.block_admin` on
When the suite calls every operation whose `x-scope` is `block_or_all` or `block_own_or_all` with Block B's ids (units, residents, tickets, notices, summaries, collection, follow-ups, reminders) and with ids of units that belong to no block
Then each returns 403 or leaves them out of lists, never a Block B record; files of a Block B ticket are refused; internal ticket notes, join-request proofs and unit documents are never returned to the representative; a comment with `internal: true` is refused; resident actions on a ticket (reopen, close, cancel, rate) work only on tickets the representative raised.

**AT-RES-04 Block role ceiling (service and database)**
Given a block role
When it is saved, or a custom block role is created, with any capability outside the allowlist, with scope `all` or `own`, or with `plt.role.manage`, `plt.settings.manage`, any `platform.*` or any `fin.*` other than the three collection ones
Then the service returns `plt.block.role_ceiling`, and a direct database write is refused by the `plt_role_ceiling` trigger; assigning blocks needs `plt.role.manage` with step-up and cannot be done by or for oneself, and a society role cannot be given blocks (`plt.block.not_a_block_role`).

**AT-RES-05 Files, exports and background jobs**
Given a representative drafts a block notice scheduled for tomorrow and queues reminders
When the assignment is ended before the jobs run
Then the notice draft is cancelled, queued reminders are cancelled, nothing is sent, and the representative holds no export capability so no export, print or bulk download exists for them.

**AT-RES-06 Summaries leak nothing**
Given Block A has 3 open tickets and 40 units
When the representative opens the block summary
Then the counts under 5 show as suppressed ("fewer than 5"), no resident names, amounts or other blocks appear, and collection tiles are present only when `fin.block_collection.read` is held.

**AT-RES-07 Revocation is immediate**
Given an active representative
When the role manager ends the assignment, ends one of its blocks, or switches `res.block_admin` off
Then the representative's very next request for that block is refused (and `/v1/me` stops listing the scope) without waiting for the token to expire.

**AT-RES-08 Several roles and several blocks**
Given a resident owner in Block B who also represents Blocks A and C
When they list units and tickets
Then they see their own unit in B and every record of A and C, nothing else of B; if they also hold a society-wide role with `Y` for the capability, they see all; no combination widens beyond the union.

**AT-RES-09 Feature off and societies without blocks**
Given `res.block_admin` is off, or the society has no blocks
When the representative or anyone calls a block operation
Then it returns `plt.feature_not_enabled`; assignments are kept dormant and return when the feature is switched on again; the feature cannot be switched on without a block (`plt.block.feature_needs_blocks`); a society without blocks sees no change in any screen or response.

## Billing

**AT-FIN-01 Demo billing run**
Given the Demo Nest policy
When a run for November 2026 is computed
Then the preview shows A-101 Rs 3,500, A-102 Rs 4,250, A-103 Rs 5,000, total Rs 12,750.

**AT-FIN-02 Maker-checker**
Given a run created and submitted by the treasurer
When the same treasurer approves it
Then the API returns `fin.billing_run.self_approval`; the president can approve it.

**AT-FIN-03 Publish posts the ledger**
When the approved run is published
Then 3 invoices are numbered INV/2026-27/000001 to 000003, journal entries match posting-rules example 1, and bill messages are queued for 3 billing parties.

**AT-FIN-04 Pool rounding**
Given a pool component of Rs 10,000 by carpet area
When computed
Then shares are 266,667, 333,333 and 400,000 paise (calculation-rules example 4.1) and sum to 1,000,000.

**AT-FIN-05 Frozen policy**
Given a policy version used by a published run
When someone edits it
Then the API returns `fin.policy.version_frozen`.

## Collections

**AT-FIN-10 Gateway payment**
Given A-101 opens the pay link and pays Rs 3,500
When the signed webhook arrives (twice, as gateways retry)
Then exactly one payment, one receipt and the journal entries of example 2 exist, and the resident gets the receipt message.

**AT-FIN-11 Overpayment becomes advance**
When a bank statement credit of Rs 5,000 for A-102 is accepted
Then Rs 4,250 is applied and Rs 750 is held in 2101 (example 3); the next run applies it automatically.

**AT-FIN-12 Claim never shows paid early**
Given A-103 reports a payment of Rs 1,000
Then the resident sees "Awaiting verification" and the invoice outstanding is unchanged until verification.

**AT-FIN-13 Late fee**
Given A-103 unpaid with due date 20 Nov, grace 10 days, 2% monthly
When the daily job runs on 30 Nov
Then a late fee invoice of Rs 100 is raised; running the job again the same day raises nothing.

**AT-FIN-14 No fee on disputed**
Given A-103's invoice is marked disputed
When the job runs on 30 Nov
Then no late fee is raised and no reminder is sent.

**AT-FIN-15 Suspense to unit**
Given an unidentified bank credit of Rs 1,000
When it is identified as A-103
Then the entries of example 5 post and A-103 owes Rs 4,100.

**AT-FIN-16 Duplicate statement**
When the same statement file is uploaded twice
Then the second upload returns `fin.statement.duplicate_file`.

**AT-FIN-17 Bounced cheque**
Given a cleared cheque of Rs 4,250 from A-102 allocated to its invoice
When it is bounced with a Rs 500 bounce charge
Then the entries of example 7 post, the receipt is void and A-102 owes Rs 4,750.

**AT-FIN-30 Direct UPI instruction**
Given the society has a merchant UPI ID on its default bank account and A-101 owes Rs 3,500,
When the resident opens the pay link,
Then the page shows "Pay with UPI" with the society's payee name and Rs 3,500, a unique reference in the UPI note and transaction ref, app buttons and a QR, and the gateway button only if the gateway is switched on.

**AT-FIN-31 Report after paying**
Given A-101 paid by UPI,
When the resident enters a 12-digit UTR on the pay page,
Then a payment claim is created with source public_pay_link linked to the reference, reminders for A-101 pause, the page says the payment is awaiting confirmation, and no receipt is issued yet. Submitting the same UTR again does not create a second claim.

**AT-FIN-32 Match and verify**
Given a bank statement line for Rs 3,500 whose narration contains the UTR or the reference,
When the treasurer imports the statement,
Then the line is proposed against the claim marked "Matched by UTR" (or "by reference"); accepting it verifies the claim, posts the payment, allocates it to the invoice and sends the receipt.

**AT-FIN-33 No bank record, no payment**
Given a reported UTR that never appears in any statement or bank notification,
When 7 days pass,
Then the claim stays unverified, the committee sees it in the "reported, not found" list, and it can be rejected with a reason, which restarts reminders.

## Expenses and ledger

**AT-FIN-20 Expense with TDS**
Given vendor SecureCo with 2% TDS
When a Rs 20,000 bill is approved by a second officer and paid
Then entries match example 6 and the vendor ledger closes at zero.

**AT-FIN-21 Unbalanced manual journal**
When a manual journal with debits Rs 1,000 and credits Rs 900 is submitted
Then the API returns `fin.journal.unbalanced`.

**AT-FIN-22 Immutability**
When any code path attempts to update or delete a journal line
Then the database rejects it (trigger test).

**AT-FIN-23 Reports balance**
Given all scenarios above have run
Then the trial balance debits equal credits, the balance sheet balances, and all nightly invariants pass.

**AT-FIN-24 Open Books**
Given Open Books enabled at "full with bills"
When a resident opens Open Books for November
Then they see the security expense with vendor name, approvers and the bill image, and no other unit's dues.

**AT-FIN-34 One reversal only**
Given a posted payment journal entry that has been reversed once,
When any code path tries to reverse it again (retry, race or a second user),
Then the database refuses the second reversal (unique index) and the API returns `fin.payment.already_reversed`.

**AT-FIN-35 Trails cannot be edited**
When any role, including the migration owner, tries to update, delete or truncate a journal entry, journal line, evidence, allocation, approval record or audit event,
Then the database refuses it; a receipt accepts only its void entry and PDF reference, once.

**AT-FIN-36 Forged and replayed webhooks**
Given an order for society X,
When a webhook arrives with a bad signature, then the genuine event with the same event id, then the genuine event again, and separately an event naming a payment that belongs to another merchant account,
Then the API stores each event without verifying it and cannot read it back; the payment worker verifies signatures with the society's secret; the forged event changes nothing and does not block the genuine one; the genuine event creates exactly one payment; the replay changes nothing; the cross-merchant payment is refused because the payment fetched from the provider does not match the order's merchant, society and amount.

**AT-FIN-37 Makers never approve, also in the database**
When a billing run, expense, adjustment, manual journal, statement match or recovery is approved by the person who created it, through any code path,
Then the service returns the self-approval error and the database check refuses the approval record.

**AT-FIN-38 Imported statements are checked by someone else**
Given auto-verify off (the default), a single-officer limit of Rs 25,000 and a statement imported by the treasurer,
When the treasurer accepts a Rs 30,000 match,
Then the line waits in `pending_confirmation` and no payment, receipt or journal entry exists until a different officer confirms it; the treasurer cannot confirm it (`perm.same_officer`).
And when a different officer attests the statement by entering a closing balance that differs from the file's, the import shows Mismatch, a severity 1 alert reaches every officer, and closing the period returns `fin.period.unattested_statements`; the treasurer cannot attest their own import.
And a statement whose running balances do not add up is flagged on import.

**AT-FIN-39 Block collection projection is exact and minimal**
Given Block A has 40 units, 32 paid and 8 not paid (3 overdue, 2 pending, 1 partially paid, 1 with a screenshot claim awaiting verification, 1 disputed)
When the Block A representative opens the block collection
Then the counts are 40, 32 paid and 8 not paid; each row's status matches the invoices and verified allocations; the unit with the screenshot claim shows "Payment under verification" and is counted as not paid; a balance under Rs 100 shows Paid; the response contains only allowlisted fields (generated contract test over `x-projection`) and no amount, payment id, evidence, file id, bank data or reason for the dispute; and the representative's attempt to set any status is refused.

**AT-FIN-40 Representative reminders: allowed and refused cases**
Given collection coordination on with the default limits
When a representative reminds an overdue unit
Then the template is sent to the unit's billing contact only, in the resident's language, naming the representative, and logged with `source = block_rep`; and it is refused with `fin.block_collection.reminder_limit` within 7 days of the last representative reminder, a third time in one period, within 3 days of an automatic reminder, or above 30 in a day, with `fin.block_collection.unit_not_eligible` for units that are paid, on hold, under verification, below Rs 100 or without a billing contact; during quiet hours it is queued and sent when allowed; and the database refuses a second reminder inside the 7 or 3 day gaps even if the service is bypassed.

**AT-FIN-41 Cross-block collection access and revocation**
Given the Block A representative
When they call collection, follow-up or reminder operations for Block B or for a unit without a block
Then each returns 403 or leaves the unit out; after the assignment is ended, the next request is refused and queued representative reminders are cancelled when the job runs; the automatic reminder job and the representative path never both send within 3 days.

**AT-FIN-42 No other finance access (generated over every `fin.*` operation)**
Given a block role
When the suite calls every operation whose capability starts with `fin.` other than the three collection ones (invoices, payments, claims, receipts, ledger, reports, bank accounts, verification, reconciliation, adjustments, refunds, waivers, expenses, journals, periods, approvals)
Then every call returns 403; a block role cannot be saved with any other `fin.*` capability (service and `plt_role_ceiling`); a representative cannot create or edit an invoice, payment, allocation or journal entry through any code path; and a follow-up or escalation never creates a ledger entry, allocation or approval.

**AT-FIN-43 Follow-ups and escalations**
Given a representative logs "says paid" for a unit with an unpaid invoice
Then the resident is sent their own report-a-payment link, the unit stays unpaid until the treasurer verifies a payment, and the log row cannot be edited or deleted by any application role
And when the representative logs "disputes the charge" the treasurer sees an escalation at once in A-28, records a resolution, and the representative sees the resolution label but not the treasurer's note; a note over 280 characters is refused; a resolution can answer only an escalation of the same unit.

**AT-FIN-44 Switching on, switching off, and resident transparency**
Given collection coordination is off
When any holder of `plt.features.manage` tries the ordinary feature switch
Then it is refused with `fin.block_collection.use_activation`; an activation requested by one holder of `fin.block_collection.manage` is approved only by a different holder and only if the pair includes the holder of `fin.account.manage`, with step-up each, and all officers are notified; with collection off, the three capabilities return `fin.block_collection.not_enabled` while block administration keeps working; tightening limits or switching off by one holder is immediate and cancels queued representative reminders; limits looser than the ceilings are refused (`fin.block_collection.limit_too_loose`)
And a resident sees every reminder sent to their unit with its source, can report one as misuse, and the president and treasurer see the report; follow-up rows older than 24 months are removed by the retention job and recent ones are not.

## Community and helpdesk

**AT-COM-01 Notice reach**
When a notice is sent to all residents
Then each recipient gets one message on their first preferred channel, fallbacks are used for failures, and the delivery report counts match.

**AT-COM-02 One vote per unit**
Given an owners-only poll
When two co-owners of A-101 vote
Then the second vote returns `com.poll.already_voted`.

**AT-HLP-01 Ticket lifecycle**
Given a resident raises a plumbing ticket with a photo
When the manager assigns, starts and resolves it with a note
Then the resident is notified, can confirm and rate, and the ticket closes; internal notes are never visible to the resident.

**AT-HLP-02 SLA breach**
Given a category with a 4-hour resolution target
When a ticket stays open 4 hours (excluding time in "waiting")
Then it is marked breached and the manager is notified once.

## End-to-end journeys (Playwright)

**E2E-01 Society onboarding to first bill:** BRD journey 26.1 on the 200-unit demo file, timed (target 60 minutes of user work, measured by step count and API timing).
**E2E-02 Monthly cycle:** BRD journey 26.2: run, approve, publish, pay via link (gateway sandbox), statement import, reconcile, reports.
**E2E-03 Complaint to closure:** BRD journey 26.4 within wave 1 scope (no work orders).
**E2E-04 Block representative:** appoint a representative for Block A (authenticator enrolled, second officer confirms), switch on collection coordination with two officers including the treasurer, open R-19 (40 units, 32 paid, 8 not paid), send one reminder, log a "disputes the charge" follow-up, see it in A-28, resolve it, and confirm the representative sees only the label (AT-RES-03, AT-FIN-39 to AT-FIN-44).
