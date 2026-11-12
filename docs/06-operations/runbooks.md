# Runbooks (wave 1)

Status: Draft. Each runbook follows: symptoms, first checks, fix, confirm recovery, who to tell. Use gstack's careful mode (`/careful`) and restrict edits (`/freeze`) when touching production. Never edit ledger rows; corrections are always reversals or credit notes through the product.

## RB-01 Payment received but not showing

- **Symptoms:** resident says they paid via the link; no receipt; invoice still outstanding.
- **First checks:** find the payment order by unit and time (platform console S-03 with the request id if given); check `core_inbound_event` for the provider event; check the job for webhook processing.
- **Fix:** if the webhook is missing, trigger the order status poll job for that order (it fetches from the provider and processes as if the webhook arrived). If the job failed, read the error, fix the cause, retry the job. Never create the payment by hand.
- **Confirm:** payment, receipt and journal entries exist once; resident got the receipt.
- **Tell:** the resident (through the committee or support channel) and the treasurer.

## RB-02 Messages not delivering

- **Symptoms:** delivery report shows failures; residents not receiving bills or codes.
- **First checks:** provider status page; WhatsApp quality rating and template status; DLT template match for SMS; per-society message budget.
- **Fix:** switch the society's default channel order to SMS or email temporarily (setting); re-send failed messages from A-39 or A-45; fix template text with the provider.
- **Confirm:** new messages deliver; failure rate back below 5%.
- **Tell:** affected societies' admins if bills were delayed.

## RB-03 Billing run stuck or wrong

- **Stuck in computing or publishing:** check the job; if it failed, read the error. Compute can be reset to draft. Publish is transactional per run: a failed publish leaves the run in `approved`; fix and publish again.
- **Wrong amounts after publish:** do not edit anything. Fix the policy (new version), create a superseding run, approve it; the system credits the old invoices and issues new ones. Inform residents with a notice.
- **Confirm:** invariants pass; demand register equals the new run.

## RB-04 Ledger invariant failure

- **Symptoms:** severity 1 alert; period close blocked.
- **First checks:** which invariant and which unit or account; recent deploys; recent manual journals.
- **Fix:** identify the cause in code or data. Corrections are made through reversal entries or credit notes with a clear memo and approvals. Add a regression test for the cause before closing the incident.
- **Confirm:** nightly job re-run passes.
- **Tell:** the society's treasurer and president, in writing, with what happened and what was corrected.

## RB-05 Database failover, restore and point-in-time recovery

- **Failover:** RDS Multi-AZ fails over automatically; confirm the application reconnected (health checks) and the job queue is moving.
- **Restore to a point in time:** restore into a **new** instance, verify, then switch the application connection after a maintenance notice. Never restore over the production instance.
- **Monthly drill:** restore last night's snapshot to staging, run invariants and a smoke test; record the time taken (target recovery time 4 hours core).

## RB-06 Roll back a release

- **Application:** redeploy the previous image tag through the pipeline (target under 15 minutes).
- **Migration:** expand-phase migrations are backward compatible and do not need rollback. If a contract-phase migration caused the issue, restore the dropped object from the previous migration's downgrade, or restore data from point-in-time recovery into a new instance and copy back only the affected objects with specialist review.

## RB-07 Suspected data exposure

1. Contain: revoke sessions or keys involved, disable the affected feature with its flag, block suspicious IPs.
2. Preserve: snapshot logs and audit events; do not delete anything (logs are kept at least 180 days in India).
3. Assess: what data, which societies, how many people, since when.
4. Report to CERT-In within 6 hours of noticing the incident if it is a reportable cyber incident under the CERT-In Directions (treat it as reportable until the lawyer has confirmed the scope; legal checklist item 17).
5. Inform the affected societies (as data fiduciaries) without delay, and within 24 hours at most, with facts and the steps taken, so they can make the Data Protection Board intimation without delay and the detailed report within 72 hours. Follow legal advice on any direct notifications and on CommunityOS's own duties (legal checklist item 18).
6. Fix the cause, add a test, write the incident review within 5 working days.

## RB-08 Import failed or created wrong records

- **Failed:** read the error report; ask the society to fix the file; dry run again.
- **Wrong but committed:** imports of units and residents can be corrected through the UI or a reverse import; opening balances, once confirmed, are corrected only with manual journals approved by two officers.

## RB-09 Society cannot sign in (OTP problems)

Check SMS and WhatsApp provider status, the phone number format, rate limits hit (wait period), DLT template; as a fallback, the user can choose the other channel. Support never reads or sends codes on behalf of users.

## RB-10 Gateway onboarding stuck for a society

Track the merchant onboarding status with the provider; meanwhile the society can run with bank transfer, statement reconciliation and cash or cheque recording; pay links stay disabled (`fin.gateway.not_configured`).

## RB-11 Rename the product (or launch a partner brand)

Decision record: ADR-0005. The code change is one pull request; the outside steps take weeks, so start them first.

1. **Before announcing:** trademark search (IP India, classes 9 and 42), domain bought, app store and social handles checked.
2. **Start the slow approvals in parallel:** new WhatsApp display name (Meta review) and resubmission of every template that contains the name; new SMS sender ID if it changes, and DLT template updates; app store listing name changes (review).
3. **Pull request:** edit `config/platform/brand.json` (`product`, `messaging`, `mobile.*.app_name`, `domains`, `support`), replace files in `config/assets/brand/`, and add the old name to `former_names`. CI runs `validate_config.py` and `brand_lint.py`.
4. **Deploy:** web and backend pick up the new brand on deploy. Native apps need a store build (name and icon cannot change over the air). Keep the old domain redirecting to the new one for at least 12 months; old pay links and receipt verification links must keep working.
5. **Legal and money:** update the privacy notice, terms and data processing agreements; invoice template and GSTIN details if the business entity changes; tell every society in writing before the switch date.
6. **Confirm:** send a test of every template, open a pay link from an old WhatsApp message, verify an old receipt by QR, check emails and PDFs show the new brand.
7. **Planning docs:** find and replace the old name in `docs/01-product`, `docs/02-business` and other planning prose.

