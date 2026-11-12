# Notification templates (wave 1)

Status: Draft. English text is final for review; Kannada and Hindi must be written by a native speaker, then submitted for WhatsApp template approval and DLT SMS registration (ADR-0002). Template keys are used in code (`com_template.key`). The product name is never typed into a template: `{{brand_name}}` is filled from `config/platform/brand.json` (or the society's partner brand) by the notification service (ADR-0005). Renaming the product means resubmitting the affected WhatsApp and DLT templates (runbook RB-11).

Rules:

- Variables in double braces. Amounts are formatted Rs with Indian grouping before insertion.
- WhatsApp templates of category "utility" for bills, receipts and reminders; "authentication" for codes. Notices that are not about an existing transaction may need "marketing" category under Meta rules; check during approval.
- SMS text must be registered on DLT exactly; keep SMS under 160 characters where possible.
- Never include full account numbers, full phone numbers of others or amounts of other units.
- Links are short links to our domain only.

| Key | Class | Channels (default order) | When | English text |
| --- | --- | --- | --- | --- |
| `otp` | T | SMS, WhatsApp | Sign-in and step-up | `{{code}} is your {{brand_name}} code. It expires in 5 minutes. Do not share it with anyone.` |
| `invite` | T | WhatsApp, SMS | Invitation | `{{inviter}} has invited you to {{society}} on {{brand_name}} as {{role}}. Join here: {{link}}` |
| `join_approved` | S | WhatsApp, app | Join approved | `Welcome to {{society}}. You can now see your dues, notices and raise requests: {{link}}` |
| `join_rejected` | S | WhatsApp | Join rejected | `Your request to join {{society}} for flat {{unit}} was not approved. Reason: {{reason}}. Contact your committee for help.` |
| `bill_issued` | T | WhatsApp, SMS, email | Billing run published | `{{society}}: Bill {{invoice_no}} for flat {{unit}}, {{period}}: Rs {{amount}}. Due by {{due_date}}. Pay here: {{pay_link}}` |
| `reminder_before_due` | S | WhatsApp, SMS | 3 days before due | `Reminder from {{society}}: Rs {{outstanding}} for flat {{unit}} is due on {{due_date}}. Pay here: {{pay_link}}` |
| `reminder_due` | S | WhatsApp, SMS | On due date | `{{society}}: Rs {{outstanding}} for flat {{unit}} is due today. Pay here: {{pay_link}}. Already paid? Tell us here: {{claim_link}}` |
| `reminder_overdue` | S | WhatsApp, SMS | 7, 15, 30 days after | `{{society}}: Rs {{outstanding}} for flat {{unit}} is overdue since {{due_date}}. {{late_fee_note}} Pay here: {{pay_link}}` |
| `late_fee_charged` | T | WhatsApp | Late fee invoice | `{{society}}: A late fee of Rs {{fee}} was added to flat {{unit}} as per society rules. Total due: Rs {{outstanding}}. Details: {{link}}` |
| `claim_received` | T | app, WhatsApp | Payment reported | `We received your payment report of Rs {{amount}} for flat {{unit}}. Your committee will confirm it soon.` |
| `payment_receipt` | T | WhatsApp, email | Payment verified | `{{society}}: Payment of Rs {{amount}} received for flat {{unit}}. Receipt {{receipt_no}}: {{receipt_link}}. Balance due: Rs {{outstanding}}.` |
| `claim_rejected` | T | WhatsApp, app | Claim rejected | `{{society}}: We could not confirm your payment report of Rs {{amount}} for flat {{unit}}. Reason: {{reason}}. Reply to your committee if this is wrong.` |
| `payment_reversed` | T | WhatsApp | Payment reversed | `{{society}}: Your payment of Rs {{amount}} (receipt {{receipt_no}}) was reversed: {{reason}}. Balance due: Rs {{outstanding}}.` |
| `refund_paid` | T | WhatsApp | Refund paid | `{{society}}: Refund of Rs {{amount}} for flat {{unit}} has been paid on {{date}}.` |
| `approval_needed` | S | app, WhatsApp, email | Item awaits approval | `{{society}}: {{requester}} has sent {{item}} of Rs {{amount}} for your approval: {{link}}` |
| `approval_decided` | S | app, WhatsApp | Approved or rejected | `{{society}}: {{item}} was {{decision}} by {{approver}}. {{reason}}` |
| `notice_generic` | S | per preference | Notice sent | `{{society}} notice: {{title}}. Read: {{link}}` |
| `notice_emergency` | T | WhatsApp, SMS, app | Emergency notice | `URGENT from {{society}}: {{title}}. {{short_body}}` |
| `notice_ack_reminder` | S | WhatsApp | Acknowledgement pending | `{{society}}: Please read and acknowledge "{{title}}": {{link}}` |
| `poll_open` | S | app, WhatsApp | Poll opened | `{{society}}: Please vote on "{{question}}" by {{closes_at}}: {{link}}` |
| `ticket_raised` | S | app | Ticket created | `Your request {{ticket_no}} ({{category}}) has been registered.` |
| `ticket_assigned` | S | app, WhatsApp | To assignee | `New request {{ticket_no}}: {{title}} at {{location}}. Due by {{due}}: {{link}}` |
| `ticket_update` | S | app | Comment or status | `Update on {{ticket_no}}: {{status}}. {{comment}}` |
| `ticket_resolved` | S | app, WhatsApp | Resolved | `{{ticket_no}} is marked resolved. Is it fixed? Confirm or reopen: {{link}}` |
| `ticket_sla_breach` | S | app, email | SLA breached | `{{ticket_no}} ({{category}}) has passed its target time. Assigned to {{assignee}}.` |
| `urgent_issue` | T | app, WhatsApp, call (wave 3) | Safety category ticket | `URGENT {{ticket_no}}: {{category}} at {{location}}. {{title}}` |
| `import_done` | S | app, email | Import finished | `Import of {{kind}} finished: {{rows}} rows, {{errors}} errors.` |
| `run_published` | S | app, email | Billing run published | `Billing for {{period}} published: {{count}} invoices, Rs {{total}}.` |
| `invariant_alert` | T | email, app | Ledger check failed | `{{brand_name}} alert for {{society}}: a ledger check failed ({{check}}). Period close is blocked until resolved. Support has been notified.` |
| `platform_invoice` | T | email, WhatsApp | Platform bill | `{{brand_name}} invoice {{number}} for {{society}}: Rs {{amount}}, due {{due_date}}: {{link}}` |
| `trial_ending` | T | email, WhatsApp | 7 and 1 day before | `Your {{brand_name}} trial for {{society}} ends on {{date}}. Choose a plan to continue: {{link}}` |

Class: **T** transactional or safety (always sent), **S** service (respects quiet hours and digest), **C** community (opt-in). See BRD section 27.

## Channel fallback

Default: WhatsApp, then SMS if WhatsApp fails or the person has no WhatsApp opt-in, then email. Push replaces WhatsApp as the first channel for users of the native app (wave 2). The order is per person (`res_person.channel_preferences`).
