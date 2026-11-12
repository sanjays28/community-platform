# Capability matrix (wave 1)

Status: Draft, needs founder approval.
Source: BRD section 10 (personas and default permissions). Mechanism: `docs/03-engineering/39-backend-conventions.md` section 39.3.

Capabilities are named `module.object.action`. Roles are bundles of capabilities stored as data (`plt_role`, `plt_role_capability`). A society may create custom roles from the society capabilities below; a custom role can never hold a `platform.*` capability or a pseudo-capability. Whether a role requires a second factor is derived from its capabilities, never chosen (ADR-0009 section 1, and "Multi-factor and step-up" below). The defaults below are seeded for every new society.

In the API contract every operation also carries `x-scope`. Capabilities marked **O** for a role become `own_or_all` there: holders with **O** see only their own records (generated test AT-PLT-20). Block scope adds `block_or_all` (collection operations) and `block_own_or_all` (units, residents, tickets and notices): holders with **K** see only records of their assigned blocks, holders with **Y** see all (generated test AT-RES-03).

Pseudo-capabilities used by the contract: `public` (no sign-in), `signed_in` (any active session), `mfa_pending` (only `/auth/mfa/verify`; a session waiting for the second factor may also call the two `signed_in` enrolment operations and logout, nothing else), `webhook` (provider signature), `platform.support` and `platform.admin` (platform staff roles below).

Legend: **Y** granted for the whole society, **K** granted for the person's assigned blocks only (block scope; block representatives), **O** own records only (own unit, own tickets, own claims), blank not granted. **(M)** after a capability marks one that moves or approves money (`plt_capability.is_money`). **(B)** marks the resident baseline (`plt_capability.resident_baseline`).

Roles: RES resident owner, TEN tenant, PRE president, SEC secretary, TRE treasurer, MGR facility or society manager, COM committee member (other), AUD auditor (read-only), SUP platform support (only inside a consented, time-boxed support session), BRP block representative (a member assigned to blocks; see "Block administration" below; the role carries only the **K** capabilities, and the person's resident capabilities come from their resident role).

## Platform and residents

| Capability | RES | TEN | PRE | SEC | TRE | MGR | COM | AUD | SUP | BRP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `plt.society.read` (B) | Y | Y | Y | Y | Y | Y | Y | Y | Y | |
| `plt.society.update` | | | Y | Y | | | | | | |
| `plt.settings.manage` | | | Y | Y | | | | | | |
| `plt.member.read` | | | Y | Y | Y | Y | Y | Y | Y | |
| `plt.member.invite` | | | Y | Y | | Y | | | | |
| `plt.member.approve` | | | Y | Y | | Y | | | | |
| `plt.role.manage` | | | Y | | | | | | | |
| `plt.recovery.approve` (open and approve account recovery, ADR-0009 section 4) | | | Y | Y | Y | | | | | |
| `plt.audit.read` | | | Y | Y | Y | | | Y | Y | |
| `plt.import.run` (units, residents, vendors, vehicles; opening balances also need `fin.opening.manage`) | | | Y | Y | Y | Y | | | Y | |
| `plt.subscription.manage` | | | Y | | Y | | | | | |
| `plt.features.manage` (A-49 self-service switches and feature requests) | | | Y | Y | | | | | | |
| `plt.privacy.request` | O | O | O | O | O | O | O | O | | |
| `plt.privacy.manage` | | | Y | Y | | | | | | |
| `plt.message_log.read` | | | Y | Y | Y | Y | | | Y | |
| `res.unit.read` | O | O | Y | Y | Y | Y | Y | Y | Y | K |
| `res.unit.manage` | | | Y | Y | | Y | | | | |
| `res.resident.read` | O | O | Y | Y | Y | Y | Y | Y | Y | K |
| `res.resident.manage` | O | O | Y | Y | | Y | | | | |
| `res.directory.read` (B) | Y | Y | Y | Y | Y | Y | Y | | | |
| `res.vehicle.manage` | O | O | Y | Y | | Y | | | | |

## Finance

| Capability | RES | TEN | PRE | SEC | TRE | MGR | COM | AUD | SUP | BRP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `fin.account.read` | | | Y | Y | Y | | | Y | | |
| `fin.account.manage` (M) | | | | | Y | | | | | |
| `fin.opening.manage` | | | | | Y | | | | | |
| `fin.opening.confirm` (M) | | | Y | | Y | | | | | |
| `fin.charge_head.manage` | | | | | Y | | | | | |
| `fin.policy.manage` | | | | | Y | | | | | |
| `fin.billing_run.create` | | | | | Y | | | | | |
| `fin.billing_run.approve` (M) | | | Y | Y | Y | | | | | |
| `fin.billing_run.publish` (M) | | | Y | | Y | | | | | |
| `fin.invoice.read` | O | O | Y | Y | Y | Y | | Y | | |
| `fin.payment_claim.create` | O | O | Y | | Y | Y | | | | |
| `fin.payment.verify` (M) | | | | | Y | | | | | |
| `fin.payment.allocate` (M) | | | | | Y | | | | | |
| `fin.payment.reverse` (M) | | | Y | | Y | | | | | |
| `fin.statement.import` (M) | | | | | Y | | | | | |
| `fin.statement.attest` (M) (attest statements; confirm matches above the single-officer limit; never on own import or own acceptance) | | | Y | Y | Y | | | | | |
| `fin.adjustment.create` | | | | | Y | | | | | |
| `fin.adjustment.approve` (M) | | | Y | Y | Y | | | | | |
| `fin.refund.approve` (M) | | | Y | | Y | | | | | |
| `fin.expense.create` | | | | Y | Y | Y | | | | |
| `fin.expense.approve` (M) | | | Y | Y | Y | | | | | |
| `fin.expense.pay` (M) | | | | | Y | | | | | |
| `fin.vendor.manage` | | | | Y | Y | Y | | | | |
| `fin.journal.create` | | | | | Y | | | | | |
| `fin.journal.approve` (M) | | | Y | | Y | | | | | |
| `fin.report.read` | | | Y | Y | Y | Y | Y | Y | | |
| `fin.period.close` (M) | | | | | Y | | | | | |
| `fin.period.reopen` (M) | | | Y | | | | | | | |
| `fin.reminder.manage` | | | | | Y | Y | | | | |
| `fin.block_collection.manage` (turn collection coordination on or off, choose its capabilities and limits, review reported reminders; turning it on needs a second holder and the holder of `fin.account.manage`, decision C2) |  |  | Y |  | Y |  |  |  |  |  |
| `fin.block_collection.read` |  |  | Y | Y | Y | Y |  |  |  | K |
| `fin.block_collection.follow_up` |  |  |  |  | Y | Y |  |  |  | K |
| `fin.block_collection.remind` |  |  |  |  | Y | Y |  |  |  | K |
| `fin.open_books.read` (B) | Y | Y | Y | Y | Y | Y | Y | Y | | |
| `fin.open_books.manage` | | | Y | | Y | | | | | |

Notes:

- Approvers can approve only items they did not create (maker-checker). It is enforced in services and, for recorded approvals, by database checks (`core_approval.maker_user_id`, `fin_billing_run`; ADR-0008).
- `fin.open_books.read` for residents returns only what the society's Open Books setting publishes (USP-01).
- Platform support never receives finance capabilities, even in a support session.

## Community, helpdesk, dashboards

| Capability | RES | TEN | PRE | SEC | TRE | MGR | COM | AUD | SUP | BRP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `com.notice.read` (B) | Y | Y | Y | Y | Y | Y | Y | Y | | |
| `com.notice.create` | | | Y | Y | Y | Y | | | | K |
| `com.notice.approve` | | | Y | Y | | | | | | |
| `com.notice.emergency` | | | Y | Y | | Y | | | | |
| `com.poll.create` | | | Y | Y | | | | | | |
| `com.poll.vote` | O | O | O | O | O | O | O | | | |
| `com.poll.read` (B) | Y | Y | Y | Y | Y | Y | Y | Y | | |
| `hlp.ticket.create` | O | O | Y | Y | Y | Y | Y | | | K |
| `hlp.ticket.read` | O | O | Y | Y | Y | Y | Y | | Y | K |
| `hlp.ticket.manage` | | | Y | Y | | Y | | | | |
| `hlp.settings.manage` | | | Y | Y | | Y | | | | |
| `hlp.ticket.coordinate` |  |  | Y | Y |  | Y |  |  |  | K |
| `hlp.ticket.escalate` |  |  |  |  |  |  |  |  |  | K |
| `anl.dashboard.read` | O | O | Y | Y | Y | Y | Y | Y | | |
| `anl.block_summary.read` |  |  | Y | Y |  | Y | Y |  |  | K |

`O` on `com.poll.vote` means one vote per eligible unit (owner by default; the poll can allow tenants).

## Block administration

Decision record: Proposal v2 (approved 12 November 2026; decisions B1 to B7 and C1 to C7 in `docs/05-delivery/decisions/ADR-0010-block-administration.md`). Requirements PLT-24 and FIN-40. Feature switches: `res.block_admin` (block administration) and `fin.block_collection` (collection coordination), both off by default and available in every plan.

**The role.** One system role, `block_rep` (`plt_role.kind = 'block'`), holds the **K** capabilities in the BRP column. A society may create custom block roles; they share the same ceiling. A person may hold the role for several blocks (`plt_role_assignment_block`), and several people may represent one block (default maximum 3 per block, a society setting).

**The ceiling (fixed allowlist).** A role of kind `block` may hold only capabilities flagged `plt_capability.block_scopable`, always with scope `block`:

| Capability | Lets a representative | Moves or approves money? |
| --- | --- | --- |
| `res.unit.read`, `res.resident.read` | See units and residents of their blocks: names and unit numbers; phone only by directory visibility or opt-in (B4) | No |
| `hlp.ticket.read` | See tickets of their blocks (public timeline; never internal notes) | No |
| `hlp.ticket.create` | Raise a ticket on a resident's behalf | No |
| `hlp.ticket.coordinate` | Comment publicly; mark a ticket in progress or waiting | No |
| `hlp.ticket.escalate` | Escalate a ticket to the society's administrators | No |
| `com.notice.create` | Draft notices whose audience is a subset of their blocks (approval by the committee by default, B3) | No |
| `anl.block_summary.read` | See the operational summary of their blocks | No |
| `fin.block_collection.read` | See payment status per unit and counts for their blocks (a fixed projection) | No |
| `fin.block_collection.follow_up` | Log follow-ups and escalate to the treasurer | No |
| `fin.block_collection.remind` | Send an approved reminder template to a unit's billing contact, within limits | No |

**Never block-scopable** (the service refuses and the database trigger `plt_role_ceiling` refuses again):

- every other `fin.*` capability, including the ledger, accounts, bank accounts, invoices (`fin.invoice.read`), payments, claims, verification, reconciliation, adjustments, refunds, waivers, expenses, journals, reports, periods, approvals, reminder management and Open Books management;
- `plt.role.manage`, `plt.member.invite`, `plt.member.approve`, `plt.settings.manage`, `plt.society.update`, `plt.audit.read`, `plt.import.run`, `plt.privacy.manage`, `plt.subscription.manage`, `plt.features.manage`, `plt.recovery.approve`, `plt.message_log.read`;
- `res.resident.manage`, `res.unit.manage`, `res.vehicle.manage`, `com.notice.approve`, `com.notice.emergency`, `hlp.ticket.manage`, `hlp.settings.manage`;
- every `platform.*` capability.

The three `fin.block_collection.*` capabilities are not marked **(M)**, need no step-up and are separate from `fin.invoice.read`: a representative never reaches the invoice, payment, claim, receipt, ledger, report or bank endpoints. Their data comes only from dedicated operations that return a fixed projection (below).

**Collection projection (FIN-40, decision C1).** Per unit: unit number, billing contact first name, derived status (Paid, Partially paid, Pending, Overdue with days, Payment under verification, On hold), earlier-dues flag, last reminder date, last follow-up date, and whether a reminder can be sent. No amounts, transaction ids, payment dates, evidence, file ids or bank data. A status is derived from invoices, verified allocations, credit notes, claims and gateway orders (`../state-machines.md` section 2a); a claim, screenshot or pending gateway payment never counts as paid; a representative cannot change any status.

**Switches.** A block capability grants nothing unless the feature behind it is on for the society: `res.block_admin` for all of them, and `fin.block_collection` (plus the society's per-capability choice among read, follow-up and remind; remind requires read) for the three collection ones. Turning collection coordination on (or widening it) is requested and approved with `fin.block_collection.manage`, each with step-up, by two different holders, one of whom also holds `fin.account.manage` (the treasurer); all officers are notified. Switching it off or tightening limits needs one holder. The committee's ordinary feature switch (`plt.features.manage`) cannot turn `fin.block_collection` on (`fin.block_collection.use_activation`). Switching off takes effect on the next request and cancels queued representative reminders.

**Second factor.** Every block representative needs an authenticator (decision B2). It cannot be waived when collection coordination is on, because a representative then sees other residents' payment status.

## Rules across roles

These rules apply on top of the matrix. They are enforced in `core/permissions.py` and the module services, never only in the user interface.

1. **Capabilities add up.** A person's effective capabilities in a society are the union of all their active role assignments there (`valid_from` on or before today and `valid_to` empty or on or after today). If one role grants a capability as **O** and another as **Y**, the person has **Y**. Capabilities never carry across societies.
2. **Second factor follows the strongest role.** If any active role, in any society, requires a second factor, the person signs in with it. Sign-in is account-wide, so it then applies to every society they open (ADR-0009).
3. **Beneficiary cannot approve (conflict of interest).** Nobody may verify, approve, waive, refund or adjust an item that benefits themselves or a unit they are linked to (as owner, co-owner, tenant or occupant). This covers: verifying a payment claim or payment for a linked unit; approving a late fee waiver, adjustment or credit note for a linked unit; approving their own expense reimbursement or a payment to a vendor in which they declared an interest; approving a refund to themselves; changing their own roles. Another holder of the capability must act. If no one else holds it, the action waits for a second officer, and the dashboard shows "Needs another officer". Creating or submitting such an item (for example a resident officer reporting their own payment) stays allowed. Error code `perm.beneficiary_conflict` (403). Every blocked attempt is audited. Test: AT-PLT-06.
4. **Maker-checker still applies.** The creator of an item never approves it (existing rule); rule 3 adds the beneficiary, who may be a different person.
5. **Several flats.** A person linked to more than one unit sees one card per unit on resident home (R-03); every unit-scoped resident page has a unit filter defaulting to all units; actions that need one unit (pay, report a payment, vote) ask which unit.
6. **Organisation roles (wave 2, with partner white label).** A role held at organisation level (`plt_organization`: builder, facility management company, government housing body) applies to every member society that has accepted that organisation. Each request still runs in one society's context with row-level security; society admins can see and revoke organisation access. Not in the wave 1 schema.
7. **Invitations cannot grant more than the inviter could.** An invitation may carry a resident role (owner, tenant, occupant) from anyone holding `plt.member.invite`. Any other role needs the inviter to hold `plt.role.manage`. Otherwise `perm.role_above_inviter` (403). Test: AT-PLT-21.
8. **Privileged roles activate in two steps.** A role that requires a second factor stays `pending_mfa` until the person enrols, then `pending_activation` until a different holder of `plt.role.manage` confirms it (`S/role-assignments/{id}/activate`). The society creator's first president role is the only exception (ADR-0009 section 2).
9. **Every role change is visible.** Assigning, activating or ending a role that requires a second factor notifies every holder of `plt.role.manage`, and the change is audited. Ending a role takes effect on the next request (AT-PLT-19).
10. **Statements and high-value matches need a second officer.** The officer who imported a statement cannot attest it. The officer who accepted a match above the single-officer limit cannot confirm it (`perm.same_officer`; reconciliation-rules.md section 8).
11. **Recovery approvals exclude the subject.** Nobody approves their own recovery. Thresholds by the number of approving officers are in ADR-0009 section 4.
12. **Block scope is a union and never widens.** For a capability, a person's reach is everything if any active role holds it as **Y**; otherwise the blocks of every active block assignment that holds it as **K**, plus their own records where they hold it as **O**. Block A never implies Block B or the society. Example: a resident owner in Block B who represents Block A sees their own unit in B and every unit in A, and nothing else in B. A unit belongs to a block by its current `block_id`; units without a block are outside every block scope. Test: AT-RES-03, AT-RES-08.
13. **A block role cannot hold more than the allowlist.** Not by a custom role, an invitation or an import. Assigning blocks needs `plt.role.manage` with step-up, and the assigner must be a different person from the representative. Test: AT-RES-04, AT-FIN-42.
14. **Revocation is immediate and covers queued work.** Ending an assignment, ending one block of it, switching a feature off or reducing the society's allowed collection capabilities refuses the next request; a queued reminder or draft started by the representative checks the assignment, capability and unit status again when it runs and is cancelled otherwise. Test: AT-RES-07, AT-FIN-41.

## Platform staff roles

Platform staff are not society members. Their access is a separate list on the user (`plt_user.platform_roles`). They always sign in with a second factor (enforced at sign-in, ADR-0009), use a separate console session (own cookie, 30-minute idle timeout), and every action is audited. Platform actions that affect a society are also written to that society's audit log. Changes to `platform_roles` are made only by the founder, through the access runbook, and are audited.

| Platform role | Can | Cannot |
| --- | --- | --- |
| `support` | Search societies (S-01), request consented support sessions (S-02), trace requests (S-03, job and request metadata only), read-only S-04 to S-06. Inside an approved session: the SUP column above, as a support view (never acting as the user) | See society data without an approved session; any finance capability, ever; opening-balance imports |
| `finance` | Platform subscriptions and platform invoices (not societies' own accounts) | Support sessions; feature overrides |
| `admin` | Owner console S-04 to S-07: platform-wide switches and kill switch, early-access rollout, per-community overrides and bulk changes, community type, add-ons and trials, plan changes, managing staff roles (ADR-0007); platform-assisted recovery (ADR-0009 section 4) | Society data without an approved support session; switching core features |

In wave 1 the founder holds all three. When the first person is hired, give them only `support`; nobody except the founder holds `admin`.

## Multi-factor and step-up

Decision record: ADR-0009.

- **Who needs a second factor:** a member whose active roles hold any capability with scope **Y** or **K** that is not marked **(B)**. With the defaults this is the president, secretary, treasurer, manager, committee member, auditor and every block representative (decision B2; D-16 covers custom roles holding equivalent capabilities). Resident owners and tenants (only **(B)** and **O**) keep phone codes. Platform staff always need it. `plt_role.requires_mfa` is derived from the capabilities and never set by a client.
- **How:** an authenticator app (TOTP) checked at sign-in after the phone code (`/auth/mfa/verify`), and used for step-up. Phone codes are never used for these members' step-up.
- **Step-up window:** 15 minutes on the session for:
  - approving, publishing or superseding a billing run;
  - recording an offline payment;
  - verifying a claim;
  - accepting, identifying or confirming a statement match;
  - attesting a statement;
  - reversing a payment or refunding;
  - approving an adjustment, an expense or a manual journal;
  - paying an expense;
  - confirming opening balances;
  - closing or reopening a period;
  - creating or changing roles; assigning, activating or ending a role; assigning or changing a representative's blocks;
  - replacing society settings;
  - approving a support session;
  - platform overrides for one community and community-type changes.
- **Step-up for each action** (no window) for:
  - adding a bank account or UPI ID;
  - a full data export;
  - opening or approving a recovery;
  - regenerating recovery codes;
  - platform-wide and bulk switches;
  - platform recovery cases.
- **The contract carries the list:** `x-step-up` (`window` or `per_action`) on each operation, generated from `generate_api_spec.py`. AT-PLT-05 is generated from it.
