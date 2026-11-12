# Page inventory (all apps, all waves)

Status: Draft. This is the master list of every page the product will have. Wave 1 pages link to full specs in `../screens/`. Later pages get their specs written (gstack planning review, then `docs/05-delivery/templates/screen-spec-template.md`) at the start of their wave, before any code.

ID prefixes: **A** admin web, **R** resident web, **RA** resident native app, **GA** guard app, **P** public, **S** platform console, **G** guard app, **B** builder and FM console, **X** cross-app.

## Wave 1: admin web

| ID | Page | Requirements | Spec |
| --- | --- | --- | --- |
| A-01 | Sign in and code entry (shared with P-01) | PLT-01 | `../screens/admin/01-access-and-shell.md` |
| A-02 | App shell, society switcher, global search | PLT-04, GEN-05 | `../screens/admin/01-access-and-shell.md` |
| A-03 | Home dashboard | ANL-01, FIN-30 | `../screens/admin/01-access-and-shell.md` |
| A-04 | Society setup wizard | PLT-02, PLT-03, PLT-08 | `../screens/admin/02-society-setup.md` |
| A-05 | Society profile and settings | PLT-10, FIN-13, FIN-14 | `../screens/admin/02-society-setup.md` |
| A-06 | Blocks and units list | PLT-03, RES-01 | `../screens/admin/03-residents.md` |
| A-07 | Unit detail (people, vehicles, statement, tickets) | RES-01, RES-02, RES-08, FIN-26 | `../screens/admin/03-residents.md` |
| A-08 | People list | RES-02, RES-06 | `../screens/admin/03-residents.md` |
| A-09 | Person profile | RES-02, RES-13 | `../screens/admin/03-residents.md` |
| A-10 | Import centre | GEN-07, RES-14 | `../screens/admin/03-residents.md` |
| A-11 | Join requests and invitations | PLT-05 | `../screens/admin/03-residents.md` |
| A-12 | Members and roles (tab: block representatives) | PLT-04, PLT-24 | `../screens/admin/09-settings-and-privacy.md` |
| A-13 | Audit log | GEN-06 | `../screens/admin/09-settings-and-privacy.md` |
| A-14 | Chart of accounts and bank accounts | FIN-01, FIN-34 | `../screens/admin/04-finance-setup.md` |
| A-15 | Opening balances | FIN-06 | `../screens/admin/04-finance-setup.md` |
| A-16 | Charge heads | FIN-02 | `../screens/admin/04-finance-setup.md` |
| A-17 | Billing policies and simulator | FIN-03, USP-21 | `../screens/admin/04-finance-setup.md` |
| A-18 | Billing runs list | FIN-04 | `../screens/admin/05-billing.md` |
| A-19 | Billing run detail (preview, diff, approve, publish) | FIN-04, FIN-05 | `../screens/admin/05-billing.md` |
| A-20 | Invoices list | FIN-05 | `../screens/admin/05-billing.md` |
| A-21 | Invoice detail | FIN-05, FIN-33 | `../screens/admin/05-billing.md` |
| A-29 | Adjustments, credit notes, waivers, one-off invoices | FIN-04, FIN-29 | `../screens/admin/05-billing.md` |
| A-22 | Collections overview | FIN-30 | `../screens/admin/06-collections.md` |
| A-23 | Payment claims queue | FIN-08 | `../screens/admin/06-collections.md` |
| A-24 | Record offline payment and cheques | FIN-08 | `../screens/admin/06-collections.md` |
| A-25 | Bank reconciliation | FIN-09 | `../screens/admin/06-collections.md` |
| A-26 | Unidentified credits (suspense) | FIN-09 | `../screens/admin/06-collections.md` |
| A-27 | Payments and receipts | FIN-05, FIN-11, FIN-12 | `../screens/admin/06-collections.md` |
| A-28 | Defaulters and reminders (tabs: escalated by block representatives, reported reminders) | FIN-14, FIN-27 (partial), FIN-40 | `../screens/admin/06-collections.md` |
| A-30 | Expenses list | FIN-15 | `../screens/admin/07-expenses-ledger-reports.md` |
| A-31 | Expense form, approval and payment | FIN-15, FIN-16 | `../screens/admin/07-expenses-ledger-reports.md` |
| A-32 | Vendors | FIN-15 | `../screens/admin/07-expenses-ledger-reports.md` |
| A-33 | Manual journals | FIN-20 | `../screens/admin/07-expenses-ledger-reports.md` |
| A-34 | Ledger explorer (entries and account ledgers) | FIN-21 | `../screens/admin/07-expenses-ledger-reports.md` |
| A-35 | Reports | FIN-21, ANL-02 | `../screens/admin/07-expenses-ledger-reports.md` |
| A-36 | Periods and close | FIN-22 | `../screens/admin/07-expenses-ledger-reports.md` |
| A-37 | Open Books settings and preview | USP-01 | `../screens/admin/07-expenses-ledger-reports.md` |
| A-38 | Notices list and composer | COM-01, COM-02, COM-04, COM-19 | `../screens/admin/08-community-helpdesk.md` |
| A-39 | Notice delivery report | COM-02, COM-03 | `../screens/admin/08-community-helpdesk.md` |
| A-40 | Polls | COM-09 | `../screens/admin/08-community-helpdesk.md` |
| A-41 | Tickets board | HLP-01 to HLP-04 | `../screens/admin/08-community-helpdesk.md` |
| A-42 | Ticket detail | HLP-03, HLP-05, HLP-06 | `../screens/admin/08-community-helpdesk.md` |
| A-43 | Helpdesk settings | HLP-02, HLP-04 | `../screens/admin/08-community-helpdesk.md` |
| A-44 | Approvals inbox | FIN-04, FIN-15, GEN-09 | `../screens/admin/09-settings-and-privacy.md` |
| A-45 | Messages log and usage | GEN-04, INT-16 | `../screens/admin/09-settings-and-privacy.md` |
| A-46 | Privacy requests and consents | GEN-16 | `../screens/admin/09-settings-and-privacy.md` |
| A-47 | Plan and platform invoices | PLT-06, PLT-07 | `../screens/admin/09-settings-and-privacy.md` |
| A-49 | Features (committee self-service, add-ons, requests) | PLT-20, PLT-21 | `../screens/admin/09-settings-and-privacy.md` |
| A-48 | My profile and security (sessions, second factor) | PLT-01 | `../screens/admin/09-settings-and-privacy.md` |

## Wave 1: resident web, public and platform

| ID | Page | Requirements | Spec |
| --- | --- | --- | --- |
| R-01 | Sign in (shared P-01) | PLT-01 | `../screens/resident/resident-web.md` |
| R-02 | Join a society | PLT-05 | `../screens/resident/resident-web.md` |
| R-03 | Home | APP-02 | `../screens/resident/resident-web.md` |
| R-04 | Dues and pay | FIN-07, FIN-26 | `../screens/resident/resident-web.md` |
| R-05 | Invoice detail with explanation | FIN-05 | `../screens/resident/resident-web.md` |
| R-06 | Report a payment | FIN-08 | `../screens/resident/resident-web.md` |
| R-07 | Payments and receipts history | FIN-26 | `../screens/resident/resident-web.md` |
| R-08 | Notices list and detail | COM-01, COM-03 | `../screens/resident/resident-web.md` |
| R-09 | My tickets | HLP-01 | `../screens/resident/resident-web.md` |
| R-10 | Raise a ticket | HLP-01 | `../screens/resident/resident-web.md` |
| R-11 | Ticket detail, confirm, reopen, rate | HLP-05, HLP-06 | `../screens/resident/resident-web.md` |
| R-12 | Polls and voting | COM-09 | `../screens/resident/resident-web.md` |
| R-13 | More: profile, language, units, family, vehicles | RES-07, RES-08, RES-13 | `../screens/resident/resident-web.md` |
| R-14 | Directory | RES-06 | `../screens/resident/resident-web.md` |
| R-15 | Open Books | USP-01 | `../screens/resident/resident-web.md` |
| R-16 | Privacy and consents | GEN-16 | `../screens/resident/resident-web.md` |
| R-17 | Confirm a recovery request (opened from a notice) | PLT-04, NFR-10 | `../screens/resident/resident-web.md` |
| R-18 | My blocks (block representatives: summary, residents, requests, notices) | PLT-24 | `../screens/resident/resident-web.md` |
| R-19 | Block dues (payment status, reminders, follow-ups, escalation) | FIN-40 | `../screens/resident/resident-web.md` |
| P-01 | Sign in | PLT-01 | `../screens/public/public-pages.md` |
| P-02 | Join with invite | PLT-05 | `../screens/public/public-pages.md` |
| P-03 | Pay page from WhatsApp link | FIN-07, USP-18 | `../screens/public/public-pages.md` |
| P-04 | Payment result | FIN-07 | `../screens/public/public-pages.md` |
| P-05 | Receipt verification | FIN-05 | `../screens/public/public-pages.md` |
| S-01 | Society search | PLT-09 | `../screens/platform/platform-console.md` |
| S-02 | Support session (consented, time-boxed view) | PLT-09 | `../screens/platform/platform-console.md` |
| S-03 | Request trace | GEN-19 | `../screens/platform/platform-console.md` |
| S-04 | Platform features (owner, kill switch, early access) | PLT-16, PLT-18 | `../screens/platform/platform-console.md` |
| S-05 | Community features (owner overrides, add-ons, community type, bulk) | PLT-18, PLT-19, PLT-20 | `../screens/platform/platform-console.md` |
| S-06 | Community types | PLT-19 | `../screens/platform/platform-console.md` |
| S-07 | Requests and trials | PLT-20, PLT-21 | `../screens/platform/platform-console.md` |

## Wave 2 (specs written at wave start)

| ID | Page | Requirements |
| --- | --- | --- |
| A-50 | Visitor lite: gate log and settings | GATE-01 to GATE-04, GATE-06 |
| R-20 | Visitor passes: create, share, frequent guests | GATE-01, GATE-05 |
| G-01 | Guard lite (web on a shared gate phone): scan pass, walk-in, pending, deliveries; spec `../mobile/guard-app-screens.md` | GATE-02, GATE-04, GATE-06 |
| A-51 | Amenities setup, calendar, approvals, blackouts | FAC-01 to FAC-06, FAC-15 |
| R-21 | Book an amenity, my bookings | FAC-02 to FAC-05 |
| A-52 | Committee, meetings, agenda, minutes, action items | GOV-01 to GOV-04, GOV-13 |
| A-53 | Document library and bye-laws | GOV-07, GOV-09, GOV-20 |
| A-54 | Ownership transfer wizard, tenant onboarding and exit, move-in and move-out | RES-03 to RES-05 |
| A-55 | Parking slots and allocation | RES-10 |
| A-56 | Virtual accounts, fixed deposits, budgets, petty cash, period close extras, auditor portal | FIN-10, FIN-17, FIN-18, FIN-23, FIN-32 |
| A-57 | Tax registers and accounting exports | FIN-24, FIN-25 |
| A-58 | Handover vault and Defect Shield | USP-04, USP-05 |
| B-01 | Construction Tracker: builder or buyer-group project timeline, updates, stage evidence | USP-06 to USP-11 |
| R-22 | Buyer view: construction progress, snag list, possession booking | USP-09, USP-10 |
| A-59 | Reserve Fund Planner and Structural Audit Scheduler | USP-12, USP-13 |
| A-60 | Fraud Shield review queue | USP-02, USP-03 |
| A-61 | Audit in a Box workspace | USP-19 |
| RA-01 to RA-18, RA-21 to RA-26 | Resident native app; spec `../mobile/resident-app-screens.md` | APP-04, GATE-01 to GATE-06, FAC |

## Wave 3

| ID | Page | Requirements |
| --- | --- | --- |
| GA-01 to GA-17 | Guard app (offline-first); specs `../mobile/guard-app-screens.md` and `../mobile/guard-offline-sync.md` | GATE-01 to GATE-19 |
| A-70 | Gate dashboard, entry search, watchlist, multi-gate settings, gate reports | GATE-11, GATE-17, GATE-18, GATE-24 |
| RA-19, RA-20 | Resident app: my staff, SOS | GATE-07, GATE-13, STF-11 |
| A-71 | Staff master, agency contracts, roster, attendance, payroll lite, domestic help registry | STF-01 to STF-06, STF-08, STF-11, STF-12 |
| A-72 | Work orders, quotes, assets, preventive maintenance, AMC tracker, complaints and fines | HLP-08 to HLP-16 |
| A-73 | Elections, registers, compliance calendar, legal notices, sub-committees | GOV-05, GOV-06, GOV-10, GOV-11, GOV-15, GOV-18 |
| A-74 | Device registry, meters, alerts, rule builder, on-call | IOT-01 to IOT-05, IOT-12, IOT-14, IOT-15, IOT-17 |
| A-75 | Community feed, groups, events, moderation, translations | COM-06 to COM-08, COM-15 to COM-18 |
| A-76 | Marketplace: providers, bookings, disputes, payouts (service pilot) | MKT-01 to MKT-04, MKT-13, MKT-14 |
| A-77 | Society Report Card, Spend Benchmark, Vendor Trust Score | USP-14, USP-15, USP-17 |
| A-78 | Apartment Law Copilot | USP-20 |
| R-32 | Senior Safe Circle | USP-23 |
| B-10 | Builder and FM portfolio console, white-label settings | PLT-11, ANL-07 |
| X-01 | Developer portal: API keys, webhooks, sandbox | PLT-17, INT-10, INT-11, INT-17 |

## Wave 4

| ID | Page | Requirements |
| --- | --- | --- |
| A-80 | Remaining IoT: lifts, generators, lighting, fire, environment, energy dashboard | IOT-06 to IOT-11, IOT-16, IOT-18 to IOT-20 |
| A-81 | Marketplace extensions: grocery, group buying, offers, rentals, Buying Club, sponsored placements (if decision O-3 allows) | MKT-05 to MKT-12, USP-16 |
| A-82 | Predictive insights, natural-language questions, warehouse export | ANL-08 to ANL-11 |
| A-83 | Mediation desk, dispute register | USP-22, GOV-14 |
| R-40 | Absentee Owner Desk | USP-24 |
| G-20 | Gate tablet and intercom | GATE-20, GATE-21 |
| X-02 | Integration marketplace, SSO, statutory filing aids | INT-12 to INT-14 |
