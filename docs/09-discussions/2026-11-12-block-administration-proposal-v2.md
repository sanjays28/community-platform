# Block-level administration: design proposal (revision 2)

Date: 12 November 2026. Status: **Proposal for founder approval. No specification has been changed.** Phase 0 and all implementation remain unauthorised.

Revision 2 adds **maintenance-dues collection coordination** (founder refinement of 12 November 2026). It replaces revision 1. Sections that did not change are kept in short form, and changes are marked **(new)** or **(changed)**.

## 1. What already supports this

**Block administration (unchanged from revision 1):**

- `res_block`, with optional `res_unit.block_id`, so societies without blocks are untouched;
- the blocks API;
- notice audiences by block;
- role assignments with dates, activation and audit;
- the own-record scope pattern and its generated suite;
- feature control that hides and never deletes;
- PLT-22 and `plt.sub_communities` for phases later.

**Collection coordination, from the finance specs (new):**

| Need | Already specified | Where |
| --- | --- | --- |
| Authoritative payment status | Invoice status is **derived** from verified allocations and credit notes only; there is no manual status change | `state-machines.md` section 2 |
| A claim or screenshot never counts as paid | Claims never change balances; nothing is shown as paid before verification | AT-FIN-12, AT-FIN-33, `direct-upi.md` |
| Overdue | `fin_invoice.due_date` and `outstanding_paise` | Schema |
| Units that must not be chased | Reminders skip units with a pending claim, a disputed invoice, outstanding below Rs 100, or quiet hours | `calculation-rules.md` section 8 |
| Approved reminder messages | Template `reminder_due` with the outstanding total and a pay link, in the resident's language | Templates, FIN-14 |
| Escalation to the committee | FIN-14 already lists "escalation to committee list" | `15-fin-finance-accounting.md` |
| Reminder history and de-duplication | `fin_reminder_log`, unique per unit, bucket and day | Schema |
| Treasurer's view | A-28 Defaulters and reminders | Screens |

**Conclusion:** nothing in the finance specs has to change meaning. Collection coordination needs:

- a narrow **read projection** over existing records;
- a **follow-up log**;
- a **rate-limited path** into the existing reminder pipeline;
- an **escalation queue** for the treasurer.

The ledger, maker-checker and verification rules are untouched.

## 2. Architecture

### 2.1 Hierarchy and block scope (unchanged)

- Society, then optional Block (labelled Block, Tower, Wing, Lane or Sector), then Unit, then Residents. Phases stay with PLT-22 in wave 2.
- Capability scope becomes `all`, `block` or `own`. Access is the union across roles. Block scope never widens to the society or to another block.
- Society-wide row-level security (RLS) stays the primary boundary. Block scope is an additional check, enforced in `core/permissions` by a central scope filter.

### 2.2 Block role ceiling (changed)

Block roles may hold only capabilities flagged `block_scopable`. The ceiling is enforced in the service and by a database trigger.

**Revision 1 banned every `fin.*` capability. Revision 2 allows exactly three, and only these three:**

| Capability | Lets a representative | Moves or approves money? |
| --- | --- | --- |
| `fin.block_collection.read` | See paid, pending and other counts for their blocks, and the limited status of each unit (2.4) | No |
| `fin.block_collection.follow_up` | Record follow-up activity and escalate to the association | No |
| `fin.block_collection.remind` | Send an approved reminder template to a unit's billing contact, within rate limits | No |

Every other `fin.*` capability stays **never block-scopable**, as do the other administrative capabilities listed in revision 1. That includes the ledger, accounts, bank accounts, invoices, payments, claims, verification, reconciliation, adjustments, refunds, waivers, expenses, journals, reports, periods and approvals. The three new capabilities are not marked `(M)`, carry no step-up, and are separate from `fin.invoice.read`. A representative never gains `fin.invoice.read`, so the invoice, payment, claim and receipt endpoints stay closed to them.

### 2.3 How collection data is scoped to assigned blocks (new)

1. **Dedicated endpoints only.** A representative's collection data comes only from dedicated endpoints guarded by `fin.block_collection.*` with `x-scope: block_or_all`. Society officers holding the capability with scope `all` see every block.
2. **Server-side block filter.** The service keeps only units whose **current** `block_id` is one of the person's active blocks for that capability. Units without a block are never visible to a representative.
3. **Projection, not raw finance.** The endpoints return a fixed projection (2.4) computed inside the service from invoices, allocations, claims and orders. Responses contain no amounts, transaction ids, dates of payment, evidence, file ids or bank data.
   - A contract test fails if a projection schema gains any field outside its allowlist.
   - The database cannot tell a representative from a treasurer: both use `app_user`, under the same society RLS. The minimisation is therefore in the API projection, guarded by that contract test and by the generated block-scope suite.
4. **Follow-up records** carry the unit's block at the time they are written. A representative sees a record only if both its block and the unit's current block are among their blocks. Officers see all.
5. **Removal or switch-off.** Removing a representative, removing a block from them, switching off the feature, or switching off collection coordination takes effect on the next request. Queued reminders check again when they send.

### 2.4 Payment status shown to a representative (new)

The status is computed per unit for one billing period (default: the latest published run), from **regular maintenance invoices** of that period:

| Status shown | Rule (all from existing records) | Counted as |
| --- | --- | --- |
| **Paid** | Every regular invoice of the period has outstanding 0 (paid, or covered by an advance or a credit note) | Paid |
| **Partially paid** | At least one verified allocation, outstanding above 0, not past the due date | Not paid |
| **Pending** | No allocation, outstanding above 0, not past the due date | Not paid |
| **Overdue** | Outstanding above 0 and past the due date. Shown with the number of days overdue | Not paid |
| **Payment under verification** | Outstanding above 0, **and** a payment claim awaiting verification or matched, or a gateway order in progress for less than 48 hours. Never counted as paid | Not paid |
| **On hold** | An invoice of the period is marked disputed (committee handling). The reason is not shown | Not paid |

Rules:

- **Earlier dues flag:** a yes or no flag means the unit has outstanding invoices from earlier periods, including late fees. It shows no amounts.
- **No manual status:** representatives cannot change any status. Statuses change only through verified payments, credit notes and the committee's dispute flag, exactly as today.
- **Small balances:** outstanding below Rs 100 is treated as Paid in this view (the same threshold that stops reminders), so a rounding paisa does not make a unit look unpaid.
- **No amounts by default** (decision C1). The resident sees their exact amount in the reminder and on their own dues page.

### 2.5 Data model additions (new, expand-only)

| Change | Purpose |
| --- | --- |
| `plt_capability` rows for the three capabilities, with `block_scopable = true` and `is_money = false` | Ceiling allowlist |
| New `fin_collection_followup` (`society_id`, `unit_id`, `block_id`, `author_user_id`, `kind`, `outcome`, `promised_on`, `note`, `resolves_id`, `created_at`) | Follow-up log; append-only (trigger); the note is limited to 280 characters |
| `kind` values: `call`, `visit`, `message`, `note`, `escalation`, `resolution` | One table for follow-ups, escalations and the treasurer's resolutions |
| `outcome` values: `promised_to_pay`, `says_paid`, `disputes_charge`, `not_reachable`, `other` | Structured outcomes, so free text stays short |
| `fin_reminder_log.source` (`auto`, `officer`, `block_rep`) and `sent_by` | Every reminder attributed; rate limits computed from it |
| Society settings: `block_collection` (on or off; which of read, follow-up and remind are allowed; per-unit and per-representative limits) | Association control within central limits |
| Feature `fin.block_collection` (requires `fin.module` and `res.block_admin`; self-service; off by default) | The switch |

There are no new roles, grants or cross-tenant paths; ADR-0008 is unchanged.

### 2.6 Representative's dues dashboard (new)

Screen R-19, "Block dues", inside "My blocks" in the resident app (decision B7).

- **Header:** block selector (only assigned blocks); period selector (current and the two previous periods).
- **Tiles, for example Block A:** 40 units, 32 paid, 8 not paid. The 8 split into: 3 overdue, 2 pending, 1 partially paid, 1 under verification, 1 on hold.
- **List of not-paid units,** sorted by days overdue. Each row shows:
  - the unit number and the billing contact's first name;
  - the status chip and days overdue;
  - the earlier-dues flag;
  - the last reminder date and the last follow-up.

  Filters by status. Paid units are listed in a collapsed section with unit numbers only.
- **Actions per unit:**
  - **Send reminder:** shown only when allowed (2.8); the preview shows the template with `[your dues]` and `[pay link]` placeholders, not the amount.
  - **Log follow-up.**
  - **Escalate.**
- **Not available anywhere:** export, print layout, copy-list or share. A light watermark ("Confidential to <representative name>") deters screenshots. Phone numbers appear only under decision C4.
- **Empty and edge states:**
  - collection coordination off: "Your committee has not turned this on";
  - no published bill yet;
  - all paid.

### 2.7 Follow-up workflow (new)

1. **Remind.** The representative taps Send reminder on an eligible unit, then confirms. The system sends the approved template (`reminder_due` or `reminder_overdue`, in the resident's language, through the society's normal channels and quiet hours) to the unit's **billing contact only**. It is logged with `source = block_rep`. The message comes from the society; whether it names the representative is decision C3.
2. **Log follow-up.** Kind, outcome, optional promised date and a short note. Two outcomes trigger the system automatically:
   - `says_paid`: the resident is sent their own "report your payment" link, so a claim enters normal verification; the status stays unpaid.
   - `disputes_charge`: an escalation to the treasurer is created at once.
3. **Escalate.** A reason (`not_reachable_repeatedly`, `refuses`, `disputes_charge`, `hardship`, `other`) and a note.
   - The escalation appears in a new "Escalated by block representatives" tab on A-28 for holders of `fin.reminder.manage`.
   - The treasurer records a resolution (`resolved`, `committee_review`, `on_hold`).
   - The representative sees the resolution label only.
4. **Status changes** only when the treasurer verifies a payment, or a gateway payment is confirmed. The representative's list updates on the next load.

### 2.8 Privacy and anti-abuse safeguards (new)

| Risk | Safeguard |
| --- | --- |
| Harassment by reminder | Approved templates only, with no free-text messages about dues. Limits per unit:<br>• at most one representative reminder per 7 days;<br>• at most two per billing period;<br>• none within 3 days of an automatic reminder.<br>At most 30 a day per representative (the society can set it lower). Quiet hours always apply. The limits are enforced on the server and again when the job sends |
| Chasing the wrong people | No reminders to units on hold, under verification, below Rs 100, or with a pending claim (the existing rules) |
| Public defaulter lists | No export, print or share. Residents never see another unit's status. Block notices drafted by representatives need committee approval (decision B3), and drafts naming unit numbers together with dues words are flagged to the approver. Open Books stays society-level |
| Over-exposure of personal data | Unit number and first name only; no amounts (C1); no transactions, evidence or bank data; phone only under C4; notes limited to 280 characters, with guidance not to record sensitive personal information |
| Misuse that goes unseen | Every view of the dues list, reminder, follow-up and escalation is audited. An alert fires on spikes (more than 3 times the usual daily views or reminders). A resident can see "Reminders sent to me" with their source on their dues page and can report misuse, which goes to the president |
| Stale access | Computed on every request; queued reminders re-check the assignment, the capability and the unit's status before sending |
| Retention and transparency (DPDP) | Follow-up notes kept for 24 months, then deleted. The privacy notice tells residents that their block representative can see whether their dues are paid (not amounts or transactions), for collection coordination by the association. Confirm with the lawyer (legal checklist item 21) |
| A representative chasing their own neighbours with a grudge | Every action is attributed and visible to the treasurer; the resident can report; the committee can remove the representative immediately |

### 2.9 Association control (changed)

- **Block administration** (`res.block_admin`) and **collection coordination** (`fin.block_collection`) are separate switches.
- **Turning collection coordination on** shows representatives payment status. It is therefore a settings change that needs step-up and the approval of a second officer, one of whom is the treasurer. All officers are notified (decision C2).
- **Permissions:** the association chooses which of read, follow-up and remind are allowed. Remind requires read.
- **Turning it off** removes the capabilities on the next request and cancels queued representative reminders. Follow-up history is kept.

### 2.10 Block notices, tickets and the other responsibilities (unchanged)

These stay as in revision 1:

- residents of my blocks;
- ticket tracking, coordination and escalation (no internal notes);
- block notice drafts with committee approval;
- the operational block summary.

The summary now also shows the collection tiles when `fin.block_collection.read` is held. It never shows other blocks.

## 3. Security implications

| Threat (new rows) | Control | Tests |
| --- | --- | --- |
| T29 Cross-block access | Central block filter; generated block-scope suite over every `block_or_all` and `block_own_or_all` operation | AT-RES-03, AT-FIN-41 |
| T30 Representative-to-admin or representative-to-treasurer escalation | Ceiling allowlist (only three `fin.block_collection.*` capabilities); database trigger; no `fin.invoice.read`; assignment needs `plt.role.manage` and step-up | AT-RES-04, AT-FIN-42 |
| T31 Leakage through summaries, projections or reminders | Fixed projection with a contract allowlist; no amounts or transactions; no export; templates only; billing contact only | AT-FIN-39, AT-FIN-43 |
| T32 Harassment and public shaming through collection tools | Rate limits, exclusions, audit, resident visibility of reminders, misuse reporting, approval of block notices | AT-FIN-40, AT-FIN-44 |

Unchanged:

- **Ledger and finance safeguards:** representatives cannot write any finance table except their follow-up log and reminder log rows created through the service. Every money action keeps its capability, maker-checker, step-up and verification rules.
- **Second factor:** representatives with collection read see other residents' payment status, so they require an authenticator under D-16 ("custom roles holding equivalent privileged capabilities"). This strengthens decision B2: with collection coordination on, the second factor should not be optional.

## 4. Compatibility

- **New requirement IDs:**
  - PLT-24 "Block administration" (P0, W1);
  - FIN-40 "Block collection coordination" (P0, W1). FIN-40 extends FIN-14 (escalation to committee) and FIN-30 (collection view), and keeps their IDs and meaning.
- **Additive changes only:** new capabilities, tables, columns, an `x-scope` value (`block_or_all`) and optional settings fields.
- **Finance specs:** no existing accounting rule changes. The display statuses in 2.4 are added to `state-machines.md` as a derived view, not as new invoice states.

## 5. API contract changes (through the generator; additive)

| Operation | Capability | Scope |
| --- | --- | --- |
| `GET S/blocks/{block_id}/collection?period=` returns `BlockCollectionSummary` (counts and `UnitCollectionStatus` rows: `unit_id`, `unit_no`, `billing_contact_first_name`, `status`, `days_overdue`, `earlier_dues`, `last_reminder_at`, `last_follow_up_at`, `can_remind`) | `fin.block_collection.read` | `block_or_all` |
| `GET S/units/{unit_id}/collection-follow-ups` | `fin.block_collection.read` | `block_or_all` |
| `POST S/units/{unit_id}/collection-follow-ups` (Idempotency-Key) | `fin.block_collection.follow_up` | `block_or_all` |
| `POST S/units/{unit_id}/collection-reminders` (template key only; Idempotency-Key) | `fin.block_collection.remind` | `block_or_all` |
| `GET S/collection-escalations` | `fin.reminder.manage` | `society` |
| `POST S/collection-escalations/{followup_id}/resolve` | `fin.reminder.manage` | `society` |
| Society settings gain the `block_collection` block | `plt.settings.manage` with step-up | `society` |
| `/me` memberships gain `block_scopes` per capability | `signed_in` | `self` |

Plus the revision 1 operations:

- block representatives (`RoleAssign.block_ids`, `POST S/role-assignments/{id}/blocks`, `GET S/blocks/{block_id}/representatives`);
- `GET S/blocks/{block_id}/summary`;
- `POST S/tickets/{ticket_id}/escalate`.

New error codes:

| Code | Status |
| --- | --- |
| `fin.block_collection.not_enabled` | 403 |
| `fin.block_collection.reminder_limit` | 429 |
| `fin.block_collection.unit_not_eligible` | 409 (on hold, under verification, below Rs 100, pending claim) |

## 6. Acceptance tests (positive and negative)

| ID | Test |
| --- | --- |
| AT-RES-03 to AT-RES-09 | As in revision 1 (cross-block, ceiling, files and jobs, summaries, revocation, several roles, feature off) |
| **AT-FIN-39** | Block A, 40 units, 32 paid, 8 not: the representative sees exactly those counts and rows, with statuses matching invoices and verified allocations. A screenshot claim shows "Payment under verification" and is counted as not paid. Responses contain no amounts, payment ids, evidence or bank data (contract allowlist) |
| **AT-FIN-40** | Reminders: allowed for an overdue unit; refused within 7 days of the last representative reminder, within 3 days of an automatic one, for on-hold or under-verification units, above the daily limit, or during quiet hours (queued). Sent to the billing contact only, using the template, logged with `source = block_rep` |
| **AT-FIN-41** | The Block A representative calling Block B's collection, follow-up or reminder operations gets 403; units without a block never appear; after removal, the next request is refused and queued reminders are cancelled |
| **AT-FIN-42** | A representative cannot read invoices, payments, claims, receipts, ledgers, reports or bank accounts, or call any verification, adjustment, refund or approval operation (generated over every `fin.*` operation); a block role cannot be saved with any `fin.*` capability other than the three; the database trigger refuses it too |
| **AT-FIN-43** | Follow-ups: `says_paid` sends the resident the report-payment link and leaves the status unpaid; `disputes_charge` creates an escalation that the treasurer sees and resolves; the representative sees only the resolution label; follow-ups are append-only |
| **AT-FIN-44** | Switch-off and controls: with collection coordination off, all three capabilities are refused while block administration keeps working; switching it on needs a second officer including the treasurer; a resident sees reminders sent to them and can report misuse |

## 7. Affected documents and milestones

**Documents** (in addition to revision 1's list):

- `15-fin-finance-accounting.md`: FIN-40;
- `state-machines.md`: derived collection statuses;
- `calculation-rules.md` section 8: representative reminder limits;
- schema and `schema-checks.sql`: follow-up table, reminder log source, ceiling allowlist;
- capability matrix: three capabilities, the `block_rep` column, the revised ceiling;
- generator: section 5, then regenerate;
- `feature-control.md` and `features.json`: `fin.block_collection`;
- screens: R-19, the A-28 escalation tab, the settings block;
- flows: representative reminder and escalation;
- acceptance tests: AT-FIN-39 to AT-FIN-44;
- threat model: T29 to T32;
- `privacy-dpdp.md` and legal checklist item 21;
- backlog.

**Milestones** (no new sprint):

| Ticket | Addition |
| --- | --- |
| W1-S4-03 (mocks) | A-28 escalations tab; R-19 on mocks |
| W1-S5-02 | Capability flags, ceiling trigger, follow-up table |
| W1-S5-04 | `block_or_all` scope and generated suites |
| W1-S12-02 (reminders job) | Representative reminder path with limits, AT-FIN-40 |
| New **W1-S12-07** (M) | Block collection projection, follow-ups, escalations, R-19 on the real API: AT-FIN-39, 41 to 44. Independent human review (finance read path) |

Revision 1's additions are unchanged:

- W1-S5-02 and W1-S5-04;
- W1-S6-02 and W1-S6-04;
- the new W1-S6-14;
- helpdesk and community.

Extra effort over revision 1 is about 5 to 7 development days. The total for block administration with collection coordination is about 11 to 16 days in wave 1.

## 8. Founder decisions

Revision 1 decisions, with changes marked:

| # | Decision | Recommended |
| --- | --- | --- |
| B1 | Plans | In every plan, off by default |
| B2 (changed) | Second factor for representatives | Required. It cannot be waived when collection coordination is on |
| B3 | Block notices | Committee approval by default; optional direct publishing of non-emergency notices |
| B4 | Residents' phone numbers | Only by directory setting or opt-in |
| B5 (changed) | Summaries | Operational data for every representative; collection tiles only with `fin.block_collection.read`; never other blocks |
| B6 | Phases | Wave 2 (PLT-22) |
| B7 | Where representatives work | "My blocks" in the resident app |

New decisions on collection coordination:

| # | Decision | Recommended | Alternatives | Why |
| --- | --- | --- | --- | --- |
| C1 | Show amounts to representatives? | **No**: status, days overdue and the earlier-dues flag only; the resident sees the amount in the reminder | Show the outstanding amount per unit; or a band (for example "under Rs 5,000") | Minimum needed to coordinate; amounts per flat are the most sensitive part and the most likely to be gossiped |
| C2 | Who can turn collection coordination on | Two officers, one of them the treasurer, with step-up; all officers notified | Any holder of `plt.settings.manage` | It changes who sees payment status, so it should not be one person's choice |
| C3 | Does the reminder name the representative? | Yes, as "Your Block A coordinator <first name> asked us to remind you", sent from the society | From the society only | Local accountability helps collection, and naming makes misuse traceable to the resident |
| C4 | Contact for follow-up | In-app first; a phone number only if the resident's directory visibility allows it or they opt in for their block representative | Always show the number | DPDP minimisation; matches B4 |
| C5 | Default limits | 1 representative reminder per unit per 7 days, 2 per period, none within 3 days of an automatic reminder, 30 a day per representative | Society-defined without a ceiling | Prevents harassment while allowing real follow-up |
| C6 | Follow-up note retention | 24 months | 13 months (message logs); or as long as the dues remain open | Long enough for a dispute cycle; short enough for minimisation |
| C7 | Resident transparency | Residents see reminders sent to them and their source, and can report misuse; the privacy notice explains representative visibility (lawyer to confirm) | No resident-side view | Trust, and evidence if a complaint arises |

On approval of the design and these decisions, I will update the documents in dependency order and rerun the documentation and schema checks. Phase 0 still needs your separate authorisation.
