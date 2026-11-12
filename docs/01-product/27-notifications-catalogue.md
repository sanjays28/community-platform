# 27. Notifications catalogue

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 27. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

Every notification type has an owner module, an audience, a channel order and a priority. Channel order is the default and each society or resident can change it within the limits of the priority class. Class **T** means transactional or safety, always sent. Class **S** means service updates, which respect quiet hours and digest. Class **C** means community or promotional, which are opt-in and never sent in quiet hours.

| Notification | Module | Audience | Default channels | Class |
| --- | --- | --- | --- | --- |
| Invitation to join | PLT | Invitee | WhatsApp, SMS | T |
| One-time code | PLT | User | SMS, WhatsApp | T |
| Join request pending | PLT | Admin | App, email | S |
| Bill generated | FIN | Payer | WhatsApp, app, email | T |
| Payment due soon | FIN | Payer | WhatsApp, app | S |
| Payment received and receipt | FIN | Payer | WhatsApp, app | T |
| Payment failed | FIN | Payer | App, WhatsApp | T |
| Overdue reminder (by bucket) | FIN | Payer | WhatsApp, SMS | S |
| Claim approved or rejected | FIN | Claimant | App, WhatsApp | T |
| Expense awaiting approval | FIN | Approver | App, email | S |
| Budget overrun | FIN | Committee | App, email | S |
| Period closed | FIN | Committee, auditor | Email | S |
| Visitor at gate | GATE | Resident | Push, WhatsApp, call | T |
| Pass used or delivery arrived | GATE | Resident | Push | S |
| Staff entered or exited | GATE | Employer unit | Push | S |
| Overstay alert | GATE | Resident, guard | Push | T |
| SOS | GATE | Guards, committee, contacts | Push, call, SMS | T |
| Blocked person attempt | GATE | Supervisor, committee | Push | T |
| Emergency broadcast | COM | All residents | Push, WhatsApp, SMS | T |
| New notice | COM | Audience | By preference | S |
| Acknowledgement reminder | COM | Unread audience | WhatsApp, app | S |
| Poll or vote open or closing | COM, GOV | Eligible members | App, WhatsApp | S |
| Event invitation | COM | Audience | App | C |
| Ticket raised, assigned, updated, resolved | HLP | Resident, assignee | App, WhatsApp | S |
| SLA warning or breach | HLP | Manager, committee | App | S |
| Urgent issue | HLP | On-duty team | Push, call | T |
| Maintenance or contract due | HLP | Manager | App, email | S |
| Fine imposed | HLP | Resident | App, WhatsApp | T |
| Booking confirmed or changed | FAC | Resident | App, WhatsApp | S |
| Blackout notice | FAC | Affected bookers | App, WhatsApp | T |
| Roster published or shift swap | STF | Staff | App, SMS | S |
| Payslip ready | STF | Staff | App, SMS | S |
| Helper registered or verified | STF | Resident | App | S |
| Meeting notice and reminder | GOV | Members | WhatsApp, email, app | T |
| Minutes circulated | GOV | Members | App, email | S |
| Compliance or document expiry | GOV | Committee | App, email | S |
| Device offline or threshold alert | IOT | Manager, on-call | Push, call | T |
| Leak suspected | IOT | Unit, manager | Push, WhatsApp | T |
| Booking confirmed or complete | MKT | Resident, provider | App, WhatsApp | S |
| Relevant offer | MKT | Opted-in residents | App | C |
| Scheduled report ready | ANL | Subscribers | Email, app | S |
| Webhook failure | INT | Platform team | Email, chat | S |
| Trial ending or invoice due | PLT | Society admin | Email, WhatsApp | T |

## 27.1 Cost control

Messaging is the largest variable cost after support (section 5). The platform therefore applies these controls: one message per event with the channel chosen by preference, digest of non-urgent items, deduplication of repeated reminders, a per-society monthly message budget with warnings, and a monthly cost report by notification type (ANL-13).
