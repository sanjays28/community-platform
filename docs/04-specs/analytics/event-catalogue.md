# Product analytics event catalogue (wave 1)

Status: Draft. Source: metrics plan (`docs/02-business/34-metrics-plan.md` sections 34.2 and 34.4). Ticket: W1-S6-08.

## 1. Rules

1. **First-party only in wave 1.** Events are stored in our own database; no third-party analytics script runs in the web or resident app. A tool may be added later only with a data processing agreement and a privacy notice update.
2. **No personal data in events.** No names, phone numbers, emails, unit numbers, amounts tied to a person, free text or IP addresses. Allowed: ids (society, user, role key), counts, durations, money totals per society, categories, channels, screen ids.
3. **Server events come from domain events.** Most events are produced by the analytics consumer reading `core_outbox` (the same events modules already publish, named `module.object.past_tense`). No module writes analytics directly.
4. **Client events are few.** Only what the server cannot see (screen views, help opened, text size changed). Sent in batches to one endpoint; dropped if the user has declined analytics consent.
5. **Names:** `module.object.past_tense` for server events, `ui.thing.verb` for client events. Properties in `snake_case`. Adding an event means adding it here first.
6. **Retention:** raw events 13 months, then aggregated to monthly counts per society.

## 2. Wave 1 events

### Activation and onboarding (days to first bill, resident activation)

| Event | When | Properties |
| --- | --- | --- |
| `plt.society.created` | Society signs up | `society_id`, `plan`, `units_declared` |
| `plt.setup_step.completed` | A setup checklist step is done | `society_id`, `step_key` |
| `plt.import.committed` | Units or residents imported | `society_id`, `kind`, `rows` |
| `plt.member.joined` | A person's membership becomes active | `society_id`, `user_id`, `role_key`, `via` (invite, join_request, import) |
| `plt.user.first_sign_in` | First successful sign-in ever | `user_id`, `channel` (sms, whatsapp) |

### Billing and collections (collection rate, share collected on platform, reconciliation time, auto-match rate)

| Event | When | Properties |
| --- | --- | --- |
| `fin.billing_run.published` | Bills issued | `society_id`, `invoice_count`, `total_paise` |
| `fin.payment_order.created` | Resident starts an online payment | `society_id`, `user_id`, `method` |
| `fin.payment.verified` | A payment is verified | `society_id`, `source` (gateway, claim, statement, cash, cheque), `minutes_to_verify` |
| `fin.payment_claim.submitted` | "I already paid" submitted | `society_id`, `user_id`, `method`, `has_attachment` |
| `fin.payment_claim.rejected` | Claim rejected | `society_id`, `reason_code` |
| `fin.statement_line.matched` | Bank line matched | `society_id`, `match` (auto, accepted_proposal, manual) |
| `fin.reminder.sent` | Reminder sent | `society_id`, `stage` (before_due, due, overdue_7, overdue_15, overdue_30), `channel` |
| `fin.period.closed` | Month closed | `society_id`, `period` |

### Communication and helpdesk (notice read rate, ticket service level, satisfaction)

| Event | When | Properties |
| --- | --- | --- |
| `com.notice.published` | Notice sent | `society_id`, `audience_size`, `requires_ack` |
| `com.notice.read` | First read by a person | `society_id`, `notice_id`, `channel` |
| `com.message.delivered` / `com.message.failed` | Provider callback | `society_id`, `channel`, `template_key`, `cost_paise` (failed: `error_code`) |
| `hlp.ticket.created` | Request raised | `society_id`, `category`, `raised_by` (resident, officer, on_behalf) |
| `hlp.ticket.resolved` | Request resolved | `society_id`, `category`, `minutes_to_resolve`, `within_sla` |
| `hlp.ticket.rated` | Resident rating | `society_id`, `rating` (1 to 5) |

### Client events (resident web and admin web)

| Event | When | Properties |
| --- | --- | --- |
| `ui.screen.viewed` | A screen opens | `screen_id` (A-03, R-04), `society_id`, `role_key` |
| `ui.help.opened` | Help or a video opened | `screen_id`, `topic`, `language` |
| `ui.text_size.changed` | Text size setting changed | `size` (100, 125, 150, 200) |
| `ui.language.changed` | Language switched | `from`, `to` |

## 3. Storage and access

- Table `anl_event` (added in W1-S6-08): `id`, `society_id`, `user_id` (nullable), `name`, `properties jsonb`, `occurred_at`; row-level security like every society table; platform staff read aggregates only.
- Client endpoint `POST /v1/events` (added in W1-S6-08): batches of up to 50 events; rejected when analytics consent is off.
- Monthly society report and the founder dashboard read aggregates, never raw rows with user ids.
