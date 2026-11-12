# 11. Product-wide requirements

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 11. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

These requirements apply to every module. Module sections refer to them instead of repeating them. Prefix **GEN**.

| ID | Requirement | Priority | Wave |
| --- | --- | --- | --- |
| GEN-01 | **Multi-tenancy.** Every record belongs to one society; no query returns another society's data. Enforced at the database layer, not only in code. | P0 | W1 |
| GEN-02 | **Hierarchy.** Society, optional phases or towers, blocks, floors, units. A builder or FM company may own many societies. | P0 | W1 |
| GEN-03 | **Languages.** English at launch; the interface is translatable from day one. Hindi, Kannada, Tamil, Telugu, Marathi, Malayalam and Bengali are added by demand. Resident-facing messages use each resident's preferred language. | P1 | W1 to W2 |
| GEN-04 | **Notifications.** One service sends push, WhatsApp, SMS, email and in-app messages with templates, quiet hours, preferences, retries and delivery status. | P0 | W1 |
| GEN-05 | **Search.** Global search across units, residents, tickets, notices, documents and ledger entries, respecting permissions. | P1 | W2 |
| GEN-06 | **Audit trail.** Every create, change, approval and deletion of business data records who, when, from where, and the before and after values. The log cannot be edited. | P0 | W1 |
| GEN-07 | **Import and export.** Bulk import from spreadsheets with a dry-run and error report; export of any list to CSV and any report to PDF. | P0 | W1 |
| GEN-08 | **Attachments.** Photos, documents and voice notes with size limits, virus scanning and per-society storage accounting. | P0 | W1 |
| GEN-09 | **Configurable workflows.** Approval chains, escalation timers and statuses for tickets, expenses and bookings are configurable per society within guard rails. | P1 | W2 |
| GEN-10 | **Time and money.** All times stored in UTC and shown in the society's time zone; all money in integer paise with rupee display and Indian digit grouping. | P0 | W1 |
| GEN-11 | **Soft delete and retention.** Records are archived, not erased, unless a privacy request or retention rule requires erasure, which then follows a documented workflow. | P0 | W1 |
| GEN-12 | **Accessibility.** Large-text mode, sufficient contrast, screen-reader labels, and simple flows for elderly users and guards. | P1 | W2 |
| GEN-13 | **Offline tolerance.** The guard app and staff app queue actions offline and sync with conflict rules. Other apps show cached read-only data. | P0 for GATE | W2 to W3 |
| GEN-14 | **Feature flags and plans.** Modules and limits switch on per society by plan, with a trial and grace period. Switched-off features are closed on the server at every entry point, with instant kill switch, impact preview and a friendly not-available page (PLT-23, ADR-0007). | P0 | W1 |
| GEN-15 | **Idempotency.** Any action that moves money or sends a notification is safe to retry without duplication. | P0 | W1 |
| GEN-16 | **Consent and privacy.** Consent records for personal data collection, a privacy dashboard for each user, and a request workflow for access, correction and erasure. | P0 | W1 |
| GEN-17 | **Public API and webhooks.** Documented REST API with scoped keys and outbound webhooks for events. | P2 | W3 |
| GEN-18 | **Help and onboarding.** In-product tours, a checklist per role, a help centre and a support chat. | P1 | W2 |
| GEN-19 | **Observability for support.** Support staff can trace a user report to the request, job and message log with consent and audit. | P1 | W1 |
| GEN-20 | **Data portability.** A society can export all its data in open formats when it leaves. | P0 | W1 |
| GEN-21 | **Low-literacy, elderly and shared-phone friendly.** Resident flows (see dues, pay, report a payment, raise a request) take three steps or fewer; navigation pairs every label with an icon; text size setting up to 200% without breaking layouts; Kannada-first where the society chooses it; picture-led help and short voice or video explanations; works on a phone shared by a family (quick sign-out, no sensitive data on the lock screen). | P1 | W1 (text size, icons, three-step flows); W2 (voice and video help) |
| GEN-22 | **Help content in Kannada and English.** Short videos (under 90 seconds) and WhatsApp-shareable picture guides for each resident task and each committee task, plus a printable poster for the society notice board. Written and recorded before the first pilot. | P1 | W1 |

## 11.1 Notification principles

- Transactional and safety messages always go through; promotional and community messages respect opt-out and quiet hours.
- Every notification type has an owner module, a template, a channel order and a fallback.
- Reminders are batched into a daily digest unless the type is time critical (visitor at gate, security alert, payment due today).

## 11.2 Language principles

- Strings are stored in message catalogues, never hard-coded.
- Notices written by a committee can carry translations per language; the system offers machine suggestions marked as unverified.
- Numbers, dates and currency follow Indian conventions.
