# ADR-0010: Block administration and collection coordination

Status: **Accepted for documentation** (founder approval of Proposal v2, 12 November 2026; decisions B1 to B7 and C1 to C7 as recommended). Decision D-18 and D-19 in `docs/02-business/35-open-questions-decisions.md`. Legal validation of C6 and C7 is open (legal checklist item 21). Implementation is not authorised; it starts only with the founder's Phase 0 authorisation and the tickets named below.

> This ADR is a design. Nothing here is implemented until the tickets listed under "Where it is built" and their acceptance tests pass.

## Context

Large communities have blocks, towers, wings or lanes, and the committee cannot handle every local request or follow up every late payment. Societies want volunteer **block representatives** who help locally without becoming administrators. The existing design had `res_block` and optional `res_unit.block_id`, but no way to give a person access to some blocks only, no limit on what such a role could hold, and no safe way to let a volunteer know who has not paid. The founder asked for this to be native from wave 1, optional per society, enforced on the server, and without weakening the security and accounting invariants.

## Decision

### 1. Third record scope: block

A capability is held with scope `all`, `block` or `own` (matrix marks Y, K, O). Reach is the **union** over active role assignments; block scope never widens to the society or to another block; a unit belongs to a block by its current `block_id`, and units without a block are outside every block scope. Enforcement is a **service-layer filter** in `core/permissions`, backed by a generated test suite (`x-scope` `block_own_or_all` and `block_or_all`, AT-RES-03), the role ceiling and fixed projections. Society row-level security stays the primary and only database boundary.

Not chosen: row-level security by block. It needs a per-request block list per capability, conflicts with members who also hold society-wide roles, and is easy to get wrong. The service filter with a generated negative suite matches the approved own-record approach.

### 2. Block roles and the ceiling

`plt_role.kind = 'block'` roles may hold only capabilities flagged `plt_capability.block_scopable` (a fixed allowlist, written into a check constraint), always with scope `block`. Enforced by the service and by the trigger `plt_role_ceiling`. The allowlist: `res.unit.read`, `res.resident.read`, `hlp.ticket.read`, `hlp.ticket.create`, `hlp.ticket.coordinate`, `hlp.ticket.escalate`, `com.notice.create`, `anl.block_summary.read`, and of the finance capabilities **only** `fin.block_collection.read`, `.follow_up` and `.remind`. Everything else, including every other `fin.*`, `plt.role.manage`, settings, exports and `platform.*`, can never be block-scoped. Assignments of blocks are rows in `plt_role_assignment_block` (ended, never deleted); a block role requires an authenticator (database check and service).

### 3. Collection coordination is a projection, not finance access

Representatives never receive `fin.invoice.read` or any ledger, payment, claim, receipt, report or bank operation. Dedicated operations return a fixed projection per unit (unit number, billing contact first name, derived status, days overdue, earlier-dues flag, last reminder and follow-up dates, can-remind). Statuses are derived from existing records (`state-machines.md` section 2a); a claim, screenshot or pending gateway payment never counts as paid; a representative cannot change any status. Writes go only to `fin_collection_followup` and `fin_reminder_log` (source `block_rep`). The ledger, maker-checker and verification rules are untouched.

### 4. Switches and approval

`res.block_admin` and `fin.block_collection` are separate features, off by default in every plan and every community type. Collection coordination is switched on only by an **activation**: requested and approved by two different holders of the new capability `fin.block_collection.manage`, with step-up, the pair including the holder of `fin.account.manage`. The ordinary committee feature switch refuses it. Switching off or tightening is immediate and cancels queued representative reminders.

### 5. Founder decisions (all approved as recommended)

| # | Decision |
| --- | --- |
| B1 | Block administration is in every plan, off by default |
| B2 | Active representatives require an authenticator; not waivable when collection coordination is on |
| B3 | Block notices need committee approval by default; optional direct publishing of non-emergency notices |
| B4 | Residents' phone numbers: by directory setting or opt-in (`directory_visibility = block_rep`) |
| B5 | Summaries are operational for every representative; collection tiles only with `fin.block_collection.read`; never other blocks; counts under 5 suppressed |
| B6 | Phases and clusters stay with PLT-22 in wave 2; the scope model accommodates them as an expand-only change (a nullable `phase_id` and a new scope type) |
| B7 | Representatives use the resident experience ("My blocks", R-18 and R-19) |
| C1 | Representatives see status, days overdue and an earlier-dues flag, never amounts |
| C2 | Collection coordination is activated by two officers including the treasurer |
| C3 | Reminders name the representative ("Your Block A coordinator <first name> asked us to remind you") and come from the society |
| C4 | Phone numbers for follow-up only by directory visibility or opt-in; in-app first |
| C5 | Defaults and ceilings: 1 reminder per unit per 7 days, 2 per period, none within 3 days of an automatic reminder, 30 a day per representative; a society may only be stricter |
| C6 | Follow-up notes are kept 24 months, then deleted (subject to legal validation) |
| C7 | Residents see reminders sent to them and who sent them, can report misuse, and the privacy notice explains representative visibility (lawyer to confirm) |

## Conflicts and changes surfaced while applying the decisions

None of these weakens an approved invariant. Each is stated so the founder can object.

1. **Ticket ID collision.** Proposal v2 named the new collection ticket W1-S12-07, which is already the Kannada and English help content task. The collection ticket is **W1-S12-08**.
2. **Presets.** Proposal revision 1 said presets would switch block administration on for townships, mixed developments and government housing. That contradicts B1 (off by default). B1 wins: no preset turns it on.
3. **A narrow database privilege.** Decision C6 deletes follow-up rows after 24 months, but ADR-0008 allows no `DELETE` and the table is append-only for everyone. The schema gives `app_worker` `DELETE` on `fin_collection_followup` only, and the trigger refuses every delete except by `app_worker` on rows older than 24 months. `app_user` still has no `DELETE` anywhere. This is an addition to ADR-0008 section 3.2 and needs the founder's acknowledgement (D-20). Alternatives: keep the log indefinitely (contradicts C6) or purge through a migrator-run maintenance job (an operational burden).
4. **A new capability, `fin.block_collection.manage`.** The proposal said "two officers including the treasurer" but not which capability. It is held by the president and treasurer, and the pair must include a holder of `fin.account.manage`. It is not block-scopable.
5. **Operations beyond the proposal's table.** C2 and C7 need activation, settings, reported-reminder and "reminders received" operations: 19 new operations in total (255 to 274), and no existing operation was removed.
6. **Changes to existing operations (all supersets).** The `x-scope` of 22 existing operations becomes `block_own_or_all` or `block_or_all` (their meaning for existing holders is unchanged); `start`, `wait` and `resume` of a ticket move from `hlp.ticket.manage` to `hlp.ticket.coordinate`, which every manage holder also holds; `Person.directory_visibility` gains the value `block_rep`; `SocietySettings` gains an optional `block_admin`; `/me` memberships gain `block_scopes`.
7. **D-16 clarified, not weakened.** The second-factor rule now reads scope `Y` or `K`, so every block representative is covered (decision B2).
8. **A pre-existing defect fixed.** The infrastructure step in the schema granted privileges to `readonly_report` before creating it; the role is now created first.

## Consequences

- About 11 to 16 development days across wave 1 (Proposal v2 section 7); no new sprint.
- Residual risk: a representative can talk about a neighbour's status or photograph the screen. The product limits what is shown, audits it and lets residents report, but cannot prevent it (threat model, residual risks).
- Societies without blocks, or with the features off, see no change.

## Where it is built

W1-S4-03, W1-S4-07 (screens on mocks); W1-S5-02 (schema, ceiling trigger, follow-up table, reminder attribution); W1-S5-04 (block scope, union rule, generated suites); W1-S6-02 and W1-S6-04 (blocks, assignments, feature, AT-RES-04, 07 to 09); W1-S6-14 (My blocks); helpdesk and community sprints (ticket block scope, escalate, block notices: AT-RES-03, 05, 06); W1-S12-02 (representative reminder path, AT-FIN-40); W1-S12-08 (collection projection, follow-ups, escalations, activation, R-19 on the real API: AT-FIN-39, 41 to 44, with independent human review of the finance read path).
