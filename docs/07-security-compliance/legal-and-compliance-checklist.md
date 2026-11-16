# Legal and compliance checklist

Status: Draft. These are items to take to a lawyer or chartered accountant, not legal advice. Each must be resolved before the stage shown.

| # | Item | Why | Before | Owner | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | Company incorporation (private limited recommended for contracts and later funding), GST registration, bank account, PAN and TAN | Invoicing societies, signing vendor contracts | First paid pilot | Founder, CA | Open |
| 2 | Trademark search and filing for the product name | Brand protection | Free name check now (START-HERE step 2); file at business registration | Founder | Open |
| 3 | TRAI DLT registration (entity, sender header, SMS templates) | Live SMS cannot be sent without it (dev uses a fake provider) | Sprint 12, after business registration (W1-S12-06) | Founder | Open |
| 4 | WhatsApp Business account, display name and template approval | Live bill and receipt messages (build uses the Cloud API test number) | Sprint 12, after business registration (W1-S12-06) | Founder | Open |
| 5 | Payment gateway partner agreement; per-society merchant onboarding process; confirm no pooling of funds (RBI payment aggregator directions) | Money must settle to societies directly (build uses sandbox keys) | Sprint 12, after business registration (W1-S12-06) | Founder, lawyer | Open |
| 6 | Data processing agreement, privacy notice, terms (see `privacy-dpdp.md`) | DPDP | First paid pilot | Lawyer | Open |
| 7 | Retention periods for financial and personal data | Erasure versus legal retention | Sprint 12 | CA, lawyer | Open (OQ-9) |
| 8 | GST treatment of society maintenance (thresholds, registration) as configuration guidance | Correct invoices for GST-registered societies | Before any GST-registered society goes live | CA | Open (OQ-13) |
| 9 | TDS rules for society vendor payments | Expense postings | Sprint 10 | CA | Open |
| 10 | Audit acceptance of exports and reports | Treasurer trust | Wave 1 exit | Two chartered accountants | Open (OQ-8) |
| 11 | Karnataka apartment law status (Bill 2026 assent and notification), society bye-law templates | Governance and handover features | Wave 2 GOV and USP-04 | Lawyer | Open (OQ-12, OQ-17) |
| 12 | Selling to RGHCL projects: whether associations are formed, who runs maintenance, government procurement rules if selling to RGHCL directly | Go-to-market | First RGHCL pilot | Founder, lawyer | Open |
| 13 | Conflict of interest disclosure when piloting in the founder's own society | Trust | First pilot | Founder | Open |
| 14 | Information security basics: access policy, incident plan, penetration test | Enterprise and government buyers will ask | Wave 1 exit | Founder, security tester | Open |
| 15 | Cyber insurance (professional and cyber liability) | Financial exposure from errors or breaches | First paid pilot | Founder | Open |
| 16 | App store developer accounts (Google Play, Apple) | Native app in wave 2 | Wave 2 | Founder | Open |
| 17 | CERT-In Directions (28 April 2022): whether and how they apply, the 6-hour reporting format and contact, 180-day log retention in India | Incident reporting duties, separate from DPDP | Pilot with real resident data | Founder, lawyer | Open |
| 18 | CommunityOS's own role under DPDP for platform accounts, security logs and analytics (possibly a data fiduciary for these, not only a processor); minors recorded as occupants (verifiable parental consent) | Roles drive notices, consent and duties | Pilot with real resident data | Lawyer | Open |
| 19 | Data residency: whether limited processing by listed sub-processors outside India (error monitoring, messaging, web hosting) is acceptable as described in NFR-14 and the sub-processor list | NFR-14 and customer promises | Pilot with real resident data | Lawyer | Open |
| 20 | Erasure versus records that must be kept: pseudonymisation of person records, retention of names in issued invoices and receipts, audit events holding ids only | Erasure requests must be honoured without editing accounting records | Sprint 15 (W1-S15-01) | Lawyer, CA | Open |
| 21 | Block representatives seeing residents' payment status: lawful basis and wording of the privacy notice, that the association may share paid or unpaid status (not amounts) with its volunteer representatives for collection coordination, the 24-month retention of follow-up notes, resident-visible reminder logs, and whether bye-laws or a general-body resolution should authorise it | Status of dues is personal data of the resident; volunteers are not employees | Collection coordination switched on for any real society (before the pilot, if the pilot society will use it) | Lawyer | Open |
| 22 | Open-source licence terms: the native image library `@img/sharp-libvips` (LGPL-3.0-or-later, used unmodified by Next.js image handling in the web app) and MPL-2.0 packages (certifi, pathspec, axe-core, lightningcss, used unmodified). Confirm the obligations (notices, source offer, how the web app is deployed and served) | The CI licence check allows these by named exception (`tools/ci/licences-allow.txt`, founder approval 16 November 2026) | First pilot | Lawyer | Open |
