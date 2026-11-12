# Admin: notices, polls and helpdesk

## A-38 Notices list and composer

- **Who:** read `com.notice.read`; create `com.notice.create`; approve `com.notice.approve`; emergency `com.notice.emergency`. **Route:** `/a/:societyId/community/notices`.
- **API:** `get_notices`, `post_notices`, `get_notices_notice_id`, `patch_notices_notice_id`, `post_notices_notice_id_submit`, `..._approve`, `..._send`, `..._archive`, `get_notice_templates`, `post_files`.

**List:** title, category, status, audience summary, sent on, read percent, acknowledgement percent (if required), pinned.

**Composer:**

| Field | Rules |
| --- | --- |
| Template | Optional: water cut, lift maintenance, fumigation, festival timings, meeting notice, payment reminder (COM-19) |
| Title | 3 to 120 characters |
| Body | Rich text (bold, lists, links), 5,000 characters max; preview as WhatsApp text and as app view |
| Category | general, maintenance, finance, event, emergency, meeting |
| Audience | All residents; or blocks; or owners or tenants; or selected units. Shows recipient count before sending |
| Translations | Add Kannada, Hindi and others; machine suggestion allowed but marked "unverified" until edited |
| Attachments | Up to 5 files |
| Options | Requires acknowledgement; pin; schedule time; expiry date |
| Emergency | Only with `com.notice.emergency`; ignores quiet hours; extra confirmation "This will message 1,240 residents immediately on all channels" |

**Rules:** emergency notices skip the approval step (even when the society requires notice approval), ignore quiet hours and are audited. Sent notices cannot be edited; "Send correction" creates a new notice linked to the original. If the society requires approval, Submit goes to approvers.

## A-39 Notice delivery report

- **API:** `get_notices_notice_id_delivery_report` for the counts; `get_notices_notice_id_failed_recipients` (cursor paged, filter by channel) for the failed list.
- **Content:** recipients, per channel sent, delivered, read, failed; acknowledged count; failed recipients list (paged, 50 per page) with reason and "Resend by SMS" action; export.
- **Why paged:** during a channel outage a large society can have more than 1,000 failures; the report must stay fast.

## A-40 Polls

- **Who:** create `com.poll.create`; read `com.poll.read`. **Route:** `/a/:societyId/community/polls`.
- **API:** `get_polls`, `post_polls`, `get_polls_poll_id`, `post_polls_poll_id_close`, `get_polls_poll_id_results`.
- **Form:** question, options (2 to 10), multiple choice, anonymous, eligibility (owners; owners and tenants; all members), results visibility, opens at, closes at. Creating also offers a notice to announce it.
- **Results:** eligible units, votes cast, turnout percent, per option counts and bars; export.
- **Rules:** one vote per unit; anonymous polls never expose who voted for what, even to admins.

## A-41 Tickets board

- **Who:** `hlp.ticket.read`; manage `hlp.ticket.manage`. **Route:** `/a/:societyId/helpdesk`.
- **API:** `get_tickets`, `get_helpdesk_summary`, `post_tickets`.
- **Views:** List (default) and Board (columns by status). Filters: status, category, assignee, unit or common area, overdue, priority, search.
- **Columns:** number, title, category, unit or location, priority, status, assignee, SLA due (red when breached), age, rating.
- **Summary bar:** open, overdue, resolved this month, average resolution time.

## A-42 Ticket detail

> Block representatives (PLT-24): a ticket escalated by a representative shows an "Escalated by <name>, <reason>" entry on its timeline and a badge on the board (A-41); notices drafted by representatives wait in the approval inbox (A-44) with the block audience and a flag when a draft names units together with dues words. Block filters (by block) are available on A-41 and A-38.


- **API:** `get_tickets_ticket_id`, `post_tickets_ticket_id_comments`, `..._assign`, `..._start`, `..._wait`, `..._resume`, `..._resolve`, `..._cancel`.
- **Content:** header (number, status, priority, category, SLA timers), description and photos, timeline (comments, internal notes in a different style, status changes), raised by, unit.
- **Actions:** assign (people with `hlp.ticket.manage` or the category's staff), start, wait (reason; pauses SLA), resume, resolve (resolution note required), add comment or internal note with attachments, change priority (safety categories cannot go below high without a reason).
- **Acceptance:** resident sees comments but never internal notes; resolving notifies the resident with confirm and reopen options.

## A-43 Helpdesk settings

- **Who:** `hlp.settings.manage`. **API:** `get_ticket_categories`, `post_ticket_categories`, `patch_ticket_categories_category_id`, `get_settings`, `put_settings`.
- **Content:** categories (name, safety flag, default assignee, first response target, resolution target, active). Seeded: Plumbing, Electrical, Lift, Security, Housekeeping, Parking, Noise, Water supply, Common area, Other; Lift entrapment, Fire and Gas leak as safety categories.
