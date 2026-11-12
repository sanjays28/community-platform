# Privacy and DPDP implementation plan

Status: Draft. Not legal advice; confirm with a lawyer before the first paying society (OQ-9). The DPDP Rules 2025 were notified on 13 November 2025 (G.S.R. 846(E); published the next day) with phased compliance: the substantive obligations (notice, security safeguards, breach reporting, retention, rights) apply from 13 May 2027. A breach must be intimated to the Data Protection Board without delay, with a detailed report within 72 hours. Build for full compliance from wave 1.

## Roles

| Party | Role under DPDP | Implication |
| --- | --- | --- |
| The society (association) | Data fiduciary for its residents, staff and visitors | Decides purposes; answers residents' requests |
| CommunityOS | Data processor | Acts only on the society's instructions under a data processing agreement (DPA) signed at onboarding |
| Sub-processors (AWS, messaging, gateway, Sentry) | Sub-processors | Listed publicly; contracts in place |

## Personal data inventory (wave 1)

| Data | Purpose | Lawful basis (to confirm) | Retention | Who sees it |
| --- | --- | --- | --- | --- |
| Name, phone, email, unit, relation | Membership, billing, communication | Society's legitimate function and the member's agreement | While a member, then minimised after retention period | Committee, manager; residents per directory setting |
| Tenancy and ownership dates, proof documents | Billing party, membership verification | As above | Proof documents 12 months after verification unless the society keeps longer by policy | Committee only |
| Payment records, invoices, receipts | Accounting and audit | Legal obligation | At least 8 years (to confirm) | Committee, auditor, the unit |
| Payment claim screenshots | Verification | As above | 24 months | Treasurer |
| Tickets and photos | Service | Contract with members | 5 years | Committee, manager, assignee |
| Message logs | Delivery and support | Legitimate function | 13 months | Committee, support |
| Device and session data, IP | Security | Legitimate use for security | 13 months | Support |
| Consent records | Proof of consent | Legal obligation | Life of relationship plus 3 years | Society, support |
| Payment status shown to block representatives (derived: paid, pending, overdue, under verification, on hold; earlier-dues flag; no amounts) | Collection coordination by the association (FIN-40) | Society's legitimate function; the privacy notice tells residents (legal checklist item 21) | Not stored; computed on request | The representatives of the unit's block, the committee, the treasurer |
| Follow-up log (kind, outcome, promised date, 280-character note, author) and representative reminders | Coordinating dues without harassment; proof if a complaint arises | As above | Follow-ups 24 months, then deleted by the retention job (to confirm); reminders per message log (13 months) | The treasurer and committee; the author; the representative sees the rows of their blocks, with the treasurer's note hidden |
| Resident's phone number shared with the block representative (opt-in) | Contact for follow-up | Consent (`directory_visibility = block_rep`) | Until withdrawn | The representatives of the unit's block |

## Product features that implement privacy

1. **Consent ledger** (`plt_consent`): WhatsApp messaging, directory listing, optional marketing. Shown in R-16 with toggles; withdrawals take effect immediately.
2. **Notice at collection:** sign-up, join and import flows show a short privacy notice in the user's language with a link to the full notice.
3. **Rights requests** (`plt_data_request`, A-46, R-16): access (export of the person's data), correction, erasure (respecting legal retention), grievance, with due dates tracked.
4. **Minimisation:** pay pages show first name only; guards (wave 2 onward) see only unit and name; phone numbers masked by permission.
5. **Retention jobs:** scheduled deletion and minimisation per the table above; monthly report to the society.
6. **Breach response:** see `docs/06-operations/runbooks.md` runbook RB-07; the processor informs the society without delay so it can meet its notification duties.
7. **Data residency:** the production database, files and backups are in AWS Mumbai and Hyderabad. Listed sub-processors (error monitoring, messaging, web hosting) may process limited data outside India. This is stated in the sub-processor list, and the legal position is open (legal checklist item 19).
8. **No sale or advertising use of resident data** without explicit, separate consent (decision O-3 remains open for advertising generally).
9. **Erasure versus records that must be kept:** audit events store ids and changed field names, not personal values. Erasure pseudonymises the person record (`res_person`) and removes contact details. Ledger rows, invoices and receipts that must be kept for accounting law stay unchanged, including the names printed in issued PDFs, as a documented legal exception (legal checklist item 20). Erasure never edits append-only tables.
10. **Block representatives and collection coordination (PLT-24, FIN-40):** representatives see unit numbers and names of their blocks; phone numbers only by the resident's choice (decision B4); payment **status** only when two officers including the treasurer switch collection coordination on (decision C2), never amounts, transactions, evidence or bank data (decision C1). There is no export, print or share, a watermark names the viewer, every view and action is audited, reminders use approved templates within limits, and every resident sees the reminders sent to their unit and who sent them and can report misuse (decision C7). The privacy notice and R-16 explain this in plain language. Follow-up notes are limited to 280 characters, carry guidance not to record sensitive personal information, and are deleted after 24 months (decision C6, subject to legal validation, item 21).
11. **Cyber incidents:** the CERT-In Directions (6-hour reporting, 180-day log retention in India) are treated as applying until the lawyer confirms otherwise (runbook RB-07).

## Documents to produce before the first paying society

| Document | Owner |
| --- | --- |
| Privacy notice for residents (English, Kannada, Hindi) | Founder with lawyer |
| Data processing agreement template (society and CommunityOS) | Lawyer |
| Sub-processor list (public page) | Founder |
| Terms of service for societies; terms of use for residents | Lawyer |
| Grievance officer contact | Founder |
| Internal access policy (who at CommunityOS may access what) | Founder |
| Position on CommunityOS's own role for platform accounts, security logs and analytics, where it may be a data fiduciary rather than a processor, and on minors recorded as occupants | Lawyer |
