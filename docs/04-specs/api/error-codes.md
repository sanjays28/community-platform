# Error format and codes

Status: Draft. Format decided in ADR-0001.

## Format (RFC 9457 problem details)

```http
HTTP/1.1 409 Conflict
Content-Type: application/problem+json

{
  "type": "/errors/fin.billing_run.self_approval",
  "title": "You cannot approve a billing run you created.",
  "status": 409,
  "detail": "Ask another committee member with approval rights to approve it.",
  "code": "fin.billing_run.self_approval",
  "request_id": "req_01JD3V...",
  "errors": []
}
```

- `type` is always the relative URI `/errors/{code}`, never an absolute URI with a domain, so renaming the product or moving domains is not an API change (ADR-0005).
- `code` is stable and machine-readable: `module.object.reason`. Clients translate the message from `code` (i18n key `errors.<code>`); `title` is an English fallback.
- `errors[]` carries field problems for 422: `{ "field": "lines[2].amount_paise", "code": "must_be_positive", "message": "..." }`.
- `request_id` is also in the `X-Request-Id` header. Web and mobile show it under "Details" so support can trace it.
- Never include stack traces, SQL, internal ids of other societies or personal data in an error.

## Generic codes

| Code | Status | Meaning |
| --- | --- | --- |
| `auth.not_signed_in` | 401 | No valid session |
| `auth.session_expired` | 401 | Refresh needed |
| `auth.refresh_superseded` | 409 | This refresh token was already rotated a moment ago; no tokens are returned. Retry the original request once (ADR-0009 section 5) |
| `auth.otp_invalid` | 422 | Wrong code |
| `auth.otp_expired` | 422 | Code expired |
| `auth.otp_rate_limited` | 429 | Too many codes requested |
| `auth.step_up_required` | 403 | Money command needs a fresh code (client then calls `/auth/step-up/request`) |
| `auth.mfa_required` | 403 | Role requires second factor enrolment |
| `auth.mfa_pending` | 403 | Session is waiting for the second factor; only `/auth/mfa/verify`, enrolment and logout are allowed (ADR-0009) |
| `auth.mfa_invalid` | 422 | Wrong or already-used authenticator or recovery code |
| `auth.mfa_locked` | 403 | Second factor locked after repeated failures; recovery needed (ADR-0009 section 4) |
| `perm.forbidden` | 403 | Missing capability |
| `perm.not_own_record` | 403 | Own-records capability, other record |
| `perm.beneficiary_conflict` | 403 | The person or their unit benefits from the item; another officer must act (capability matrix, rules across roles 3) |
| `perm.role_above_inviter` | 403 | An invitation may carry only roles the inviter could assign (capability matrix rule 7) |
| `perm.role_pending_activation` | 403 | The privileged role is not active until enrolment and an officer's confirmation (ADR-0009 section 2) |
| `perm.same_officer` | 409 | The same officer cannot both make and check: accept and confirm a match, import and attest a statement, open and approve a recovery for themselves, or confirm their own role |
| `common.not_found` | 404 | Not found (also used for other societies' records) |
| `common.validation_failed` | 422 | See `errors[]` |
| `common.stale_version` | 409 | `version` does not match; reload and retry |
| `common.invalid_transition` | 409 | Command not allowed in current state |
| `common.idempotency_key_reuse` | 422 | Same key, different request |
| `common.idempotency_in_progress` | 409 | Same key still running; retry after header |
| `common.rate_limited` | 429 | Slow down |
| `common.society_suspended` | 403 | Society is read-only (unpaid platform invoice) |
| `common.internal` | 500 | Unexpected; logged |

## Module codes (wave 1)

| Code | Status | When |
| --- | --- | --- |
| `plt.block.feature_needs_blocks` | 409 | Block administration cannot be switched on until the society has at least one block |
| `plt.block.max_representatives` | 409 | The block already has the maximum number of representatives (default 3) |
| `plt.block.role_ceiling` | 422 | A block role may hold only block-scopable capabilities with scope block (capability matrix, block administration) |
| `plt.block.not_a_block_role` | 422 | Blocks were given for a society role, or a block role was assigned without blocks |
| `fin.block_collection.not_enabled` | 403 | Collection coordination is off for the society, or the capability is not among those the society allowed |
| `fin.block_collection.reminder_limit` | 429 | A representative reminder limit was reached (per unit, per period, next to an automatic reminder, or the representative's daily limit); the detail says which |
| `fin.block_collection.unit_not_eligible` | 409 | The unit is on hold, under verification, below Rs 100, has no billing contact, or has a pending claim |
| `fin.block_collection.use_activation` | 409 | Collection coordination is turned on only through an activation approved by a second officer including the treasurer |
| `fin.block_collection.limit_too_loose` | 422 | A limit is looser than the central ceiling (7 days per unit, 2 per period, 30 a day, 3 days from an automatic reminder) |
| `plt.import.has_errors` | 409 | Commit requested on an import with row errors |
| `plt.member.last_admin` | 409 | Removing the last person who can manage roles |
| `plt.recovery.cooling_off` | 409 | The recovery is in its cooling-off period |
| `plt.recovery.not_eligible` | 403 | The member may not attest this recovery (ADR-0009 section 4.3) |
| `plt.recovery.requester_limited` | 429 | Too many rejected or expired recovery requests by this requester in 30 days |
| `plt.recovery.money_freeze` | 409 | Bank or UPI changes, refunds, expense payments and exports are blocked for 72 hours after a platform-assisted recovery |
| `plt.join.unit_not_found` | 422 | Unit number not in the society |
| `plt.feature_not_enabled` | 403 | The feature is switched off for this society (platform kill switch, plan, community type, owner or committee choice, or a dependency). Returned before any business code runs; also for public pay links. Finance reads stay allowed (`x-feature-mode: reads_allowed`). Carries `feature_key` and `reason` so clients show the friendly "not available" page (feature-control section 10.3) |
| `plt.feature_preview_stale` | 409 | A switch was applied with a preview that no longer matches (someone changed a switch since); show the new preview |
| `plt.plan.unknown` | 422 | Plan code is not in `config/platform/plans.json` |
| `res.unit.duplicate_number` | 409 | Unit number already exists |
| `res.membership.overlap` | 409 | Primary owner or billing contact periods overlap |
| `res.unit.has_open_dues` | 409 | Archive or move-out blocked by dues (override needs reason and approval) |
| `fin.period.closed` | 409 | Posting date is in a closed period |
| `fin.period.unattested_statements` | 409 | Period close blocked: a statement in the period is not attested, or its attestation did not match (reconciliation-rules.md section 8) |
| `fin.journal.unbalanced` | 422 | Manual journal debits and credits differ |
| `fin.account.system_locked` | 409 | Change not allowed on a system account |
| `fin.policy.version_frozen` | 409 | Policy version already used by a run |
| `fin.billing_run.self_approval` | 409 | Maker-checker violation |
| `fin.billing_run.period_published` | 409 | Period already has a published run |
| `fin.billing_run.stale_preview` | 409 | Policy changed after preview; recompute |
| `fin.opening.not_balanced` | 422 | Batch cannot be confirmed |
| `fin.opening.needs_second_officer` | 409 | Same officer cannot confirm twice |
| `fin.payment.amount_exceeds_open` | 422 | Manual allocation larger than unallocated amount |
| `fin.payment.already_reversed` | 409 | |
| `fin.claim.duplicate_reference` | 409 | Same reference already claimed or verified |
| `fin.statement.duplicate_file` | 409 | Same statement already imported |
| `fin.statement.unknown_format` | 422 | Column mapping needed |
| `fin.expense.missing_bill` | 422 | Submit without bill attachment |
| `fin.expense.fund_needs_resolution` | 422 | Fund utilisation without resolution reference |
| `fin.expense.self_approval` | 409 | Maker-checker violation |
| `fin.adjustment.exceeds_line` | 422 | Credit larger than the invoice line's outstanding |
| `fin.gateway.not_configured` | 409 | Society has no active gateway account |
| `fin.pay_link.expired` | 404 | Public pay link expired |
| `com.notice.not_editable` | 409 | Sent notices cannot be edited |
| `com.poll.not_eligible` | 403 | Unit or person not eligible |
| `com.poll.already_voted` | 409 | One vote per unit |
| `com.poll.closed` | 409 | |
| `hlp.ticket.resolution_note_required` | 422 | Resolve without a note |
| `hlp.ticket.reopen_window_passed` | 409 | Reopen after the allowed days |
