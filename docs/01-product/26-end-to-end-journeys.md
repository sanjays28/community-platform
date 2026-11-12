# 26. End-to-end journeys

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 26. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

The drawing shows the stages a society passes through and the modules each stage uses. The tables below follow the seven journeys that cross the most modules; each is a test script for acceptance in its wave.

[Diagram in the online BRD: society lifecycle · 6 stages, modules per stage]

## 26.1 Society onboarding to first bill (PLT, RES, FIN)

| Step | Actor | System behaviour | Module |
| --- | --- | --- | --- |
| 1 | Sales or admin | Creates the society, picks a plan, starts the trial | PLT |
| 2 | Admin | Builds the hierarchy or imports units from a spreadsheet; errors listed by row | PLT, RES |
| 3 | Admin | Imports owners, tenants and contacts; invites committee with roles | RES, PLT |
| 4 | Treasurer | Loads the chart of accounts, opening balances and arrears | FIN |
| 5 | Treasurer | Defines charge heads and rate rules; previews the first demand | FIN |
| 6 | President | Approves the first billing run | FIN |
| 7 | System | Publishes invoices and sends messages in each resident's language | FIN, COM |
| 8 | Resident | Opens the link, pays or records a payment claim | FIN |

## 26.2 Monthly billing and collection (FIN, COM)

| Step | Actor | System behaviour |
| --- | --- | --- |
| 1 | System | Opens the cycle, applies late fees from the previous cycle after grace |
| 2 | Treasurer | Reviews the preview, adjusts, requests approval |
| 3 | President | Approves; the system locks the demand set |
| 4 | System | Sends invoices; schedules reminders by aging bucket |
| 5 | Resident | Pays online or offline; evidence attached for offline payments |
| 6 | System or treasurer | Matches bank credits, verifies claims, allocates payments, issues receipts |
| 7 | Treasurer | Resolves exceptions, closes the month, publishes the collection report |
| 8 | Auditor | Reviews on the portal with drill-down |

## 26.3 Visitor at the gate (GATE, RES, COM)

| Step | Actor | System behaviour |
| --- | --- | --- |
| 1 | Visitor | Arrives with a pass or without one |
| 2 | Guard | Scans the pass or logs a walk-in with photo and unit |
| 3 | System | Checks the watchlist, pass validity and standing permissions |
| 4 | System | Asks the resident by push, then WhatsApp, then call, per the society rule |
| 5 | Resident | Approves or denies |
| 6 | Guard | Admits or turns away; logs vehicle and parking if needed |
| 7 | System | Writes the entry, notifies the resident, starts overstay timer |
| 8 | Guard | Logs exit; the entry closes |

## 26.4 Complaint to closure (HLP, FIN, COM)

| Step | Actor | System behaviour |
| --- | --- | --- |
| 1 | Resident | Raises a ticket with a photo |
| 2 | System | Categorises, assigns, starts the SLA clock, notifies the assignee |
| 3 | Manager | Creates a work order and requests quotes where needed |
| 4 | Committee | Approves cost above the limit |
| 5 | Technician or vendor | Completes the work with proof |
| 6 | Resident | Confirms or reopens; rates |
| 7 | Treasurer | Books the expense against the work order; vendor paid through FIN |
| 8 | System | Feeds vendor scorecard and helpdesk analytics |

## 26.5 Annual governance cycle (FIN, GOV, COM)

| Step | Actor | System behaviour |
| --- | --- | --- |
| 1 | Treasurer | Drafts next year's budget from actuals |
| 2 | Committee | Reviews and approves for presentation |
| 3 | Secretary | Schedules the annual general meeting; notice goes to all eligible members |
| 4 | Members | Vote online or attend; quorum is checked |
| 5 | Secretary | Publishes minutes and resolutions; action items assigned |
| 6 | Treasurer | Closes the year; period lock applied |
| 7 | Auditor | Audits through the portal; exports the bundle |
| 8 | Secretary | Files returns using prepared data; compliance calendar updated |

## 26.6 Resident lifecycle (RES, FIN, GATE)

| Stage | Key events |
| --- | --- |
| Joining | Invite, unit claim, approval, welcome message, preferences |
| Living | Dues, notices, tickets, bookings, visitors, domestic help, vehicle |
| Change | Add family, change phone, switch from owner to landlord |
| Transfer or exit | Dues clearance, deposit settlement, move-out booking, access removed, history retained |

## 26.7 Society as a customer (platform view)

| Stage | Key events | Signal to watch |
| --- | --- | --- |
| Discover | Demo, pilot, price quote | Demo to trial rate |
| Trial | Onboarding checklist, first bill | Days to first bill |
| Activate | First collection through the platform | Share of dues collected on platform |
| Expand | More modules, gate, marketplace | Modules per society |
| Renew | Annual plan renewal | Renewal rate, support load |
| Advocate | Referral, case study | Referrals per society |
| Churn risk | Falling logins, missed bills, unpaid platform invoice | Health score (ANL-04) |
