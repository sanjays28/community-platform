# User journey maps

Status: Draft. One journey per key persona (personas: `docs/01-product/10-personas-roles-permissions.md`). Each has a Mermaid journey diagram and a table.

How to read the diagrams: every step has a **target experience score** from 1 (frustrating) to 5 (delightful) for that persona when CommunityOS works as specified. Steps that score 3 or lower are where design and support effort must go. Scores are design targets, not measurements; replace them with real scores from pilot interviews.

## D-10 Journey J-1: new society admin, from first demo to first bill

```mermaid
journey
  title J-1 Secretary sets up the society and sends the first bill
  section Discover
    Sees demo at an association meeting: 4: Secretary
    Asks committee to try it: 3: Secretary, President
  section Start
    Signs in with phone code: 5: Secretary
    Creates the society: 4: Secretary
  section Setup
    Imports units from a spreadsheet: 3: Secretary
    Fixes import errors shown by row: 3: Secretary
    Imports residents and invites treasurer: 4: Secretary
    Enters bank details and billing rates: 3: Secretary, Treasurer
    Enters opening balances: 2: Treasurer
  section First bill
    Previews the first billing run: 4: Treasurer
    President approves on phone: 4: President
    Bills reach residents on WhatsApp: 5: Residents
```

| Stage | Doing | Thinking or feeling | Touchpoint | Pain today | CommunityOS answer | Screens |
| --- | --- | --- | --- | --- | --- | --- |
| Discover | Watches a demo | "Will this be another app nobody uses?" | Demo on mocks or staging | Past tools abandoned | WhatsApp-first for residents; no app install needed | Demo data (Sunrise Residency) |
| Start | Signs up | "Is this safe and simple?" | Sign in, create society | Long forms | Phone code, short form | A-01, A-04 step 1 |
| Setup | Imports data | "I hope I don't have to type 500 flats" | Import centre | Spreadsheets with errors | Template, dry run, error report by row | A-04 steps 2 to 5, A-10 |
| Opening balances | Enters arrears | "Our old numbers are messy" | Opening balances | No clean record of dues | Guided categories, balancing figure explained, two officers confirm | A-15 |
| First bill | Previews, approves, publishes | "Are the amounts right?" | Billing run | Manual calculation errors | Preview, explain each amount, difference report, maker-checker | A-17, A-19 |

Lowest points: imports and opening balances. Support plan: founder-led onboarding for pilots (`docs/02-business/33-go-to-market.md` section 33.5).

## D-11 Journey J-2: treasurer's monthly cycle

```mermaid
journey
  title J-2 Treasurer runs one month of collections
  section Bill
    Creates and previews the billing run: 4: Treasurer
    Gets approval from president: 4: Treasurer, President
    Publishes, bills go out: 5: Treasurer
  section Collect
    Sees gateway payments verified automatically: 5: Treasurer
    Verifies payment claims with screenshots: 3: Treasurer
    Records cash and cheques: 3: Treasurer
  section Reconcile
    Uploads bank statement: 4: Treasurer
    Accepts proposed matches: 4: Treasurer
    Identifies unknown credits: 2: Treasurer
  section Follow up
    Checks defaulters and sends reminders: 4: Treasurer
    Late fees applied by rule: 4: Treasurer
  section Close
    Books expenses with bills and approvals: 3: Treasurer, Secretary
    Reviews reports and closes the month: 4: Treasurer
```

| Stage | Doing | Feeling | Screens | Pain today | Answer |
| --- | --- | --- | --- | --- | --- |
| Bill | Run, approve, publish | Wants it right first time | A-18, A-19 | Spreadsheet formulas, disputes | Explained amounts, maker-checker |
| Collect | Watches money arrive | Anxious about "I paid" messages | A-22, A-23, A-24 | Screenshots on WhatsApp groups | Claims queue with proof and suggested bank lines |
| Reconcile | Matches bank credits | Tedious | A-25, A-26 | Hours of manual matching | Scored proposals, remembered payers, suspense ageing |
| Follow up | Chases defaulters | Uncomfortable | A-28 | Personal awkwardness | Automatic reminders and rule-based late fees |
| Close | Expenses, reports, close | Wants audit peace | A-31, A-35, A-36 | Missing bills, audit queries | Bill required to submit, drill-down reports, period lock |

Lowest point: unidentified credits. Mitigation: unit token in payment narration (bill message asks residents to mention flat number), remembered payers, wave 2 virtual accounts.

## D-12 Journey J-3: resident pays a bill

```mermaid
journey
  title J-3 Resident pays maintenance
  section Receive
    Gets bill on WhatsApp: 5: Resident
    Opens the pay link: 5: Resident
  section Pay
    Sees amount and invoice: 4: Resident
    Pays by UPI app: 5: Resident
    Sees payment received, awaiting confirmation: 3: Resident
  section Confirm
    Gets receipt on WhatsApp: 5: Resident
  section Alternative
    Paid by bank transfer instead: 3: Resident
    Reports payment with screenshot: 3: Resident
    Gets receipt after treasurer verifies: 4: Resident
```

| Stage | Doing | Feeling | Screens | Answer |
| --- | --- | --- | --- | --- |
| Receive | Reads WhatsApp | Wants it quick | Template `bill_issued` | Pay link, no app, no sign-in |
| Pay | UPI | Trusts own UPI app | P-03, gateway | Amount set by server; UPI intent |
| Confirm | Waits | Needs proof | P-04, `payment_receipt` | Receipt only after verification; honest wording |
| Alternative | Reports a transfer | Worried it will be missed | R-06, R-07 | Clear statuses: Reported, Awaiting verification, Verified, Applied |

## D-13 Journey J-4: resident complaint to closure

```mermaid
journey
  title J-4 Resident reports a leak and gets it fixed
  section Report
    Opens helpdesk and picks Plumbing: 4: Resident
    Adds photo and description: 4: Resident
  section Wait
    Gets ticket number: 5: Resident
    Sees it assigned to the plumber: 4: Resident
    Waits for the visit: 2: Resident
  section Resolve
    Manager marks resolved with a note: 4: Manager
    Confirms it is fixed and rates: 4: Resident
  section If not fixed
    Reopens within 7 days: 3: Resident
```

| Stage | Screens | Answer to today's pain ("nobody answers complaints") |
| --- | --- | --- |
| Report | R-10 | Categories, photo, safety categories start urgent |
| Wait | R-11, A-41 | Status updates, SLA targets, breach alerts to the manager |
| Resolve | A-42, R-11 | Resolution note required; resident confirms or reopens |

Lowest point: waiting. Mitigation: SLA timers visible to the committee (A-41) and status messages.

## D-14 Journey J-5: secretary informs residents and takes a decision

```mermaid
journey
  title J-5 Secretary announces a water cut and runs a poll
  section Notice
    Picks the water cut template: 5: Secretary
    Chooses Tower B only and adds Kannada text: 4: Secretary
    Sends: 5: Secretary
    Checks who has not read it: 4: Secretary
  section Poll
    Creates a poll on a new tanker vendor: 4: Secretary
    Residents vote, one per flat: 4: Residents
    Shares the result: 5: Secretary
```

Screens: A-38, A-39, A-40, R-08, R-12. Answer to today's pain (messages lost in WhatsApp groups): targeted audience, read and acknowledgement tracking, fallbacks, one vote per unit.

## D-15 Journey J-6: auditor's year-end audit

```mermaid
journey
  title J-6 Chartered accountant audits the year
  section Access
    Receives read-only auditor access: 4: Auditor
  section Review
    Opens trial balance and balance sheet: 4: Auditor
    Drills from a figure to entries to bills: 5: Auditor
    Checks receipts against bank statements: 4: Auditor
  section Close
    Exports registers and audit log: 4: Auditor
    Signs off: 4: Auditor, Treasurer
```

Screens: A-34, A-35, A-13. Answer to today's pain (missing support documents): every expense needs a bill; every figure drills down; append-only ledger.

## D-16 Journey J-7: resident and visitor at the gate (wave 2)

```mermaid
journey
  title J-7 Resident expects a guest and approves a delivery
  section Pre-approved guest
    Creates a pass in the app: 4: Resident
    Shares it on WhatsApp: 5: Resident
    Guest shows QR at gate: 5: Guest
    Guard scans, guest enters: 5: Guard
  section Walk-in delivery
    Guard logs a delivery for the flat: 4: Guard
    Resident gets a notification with Approve: 5: Resident
    Resident taps Approve from the lock screen: 5: Resident
  section No answer
    Resident does not respond in 20 seconds: 2: Guard
    WhatsApp fallback, then society rule applies: 3: Guard
```

Screens: RA-11, RA-13, GA-04, GA-05 (and G-01 guard lite in wave 2).

## D-17 Journey J-8: guard's shift (wave 3)

```mermaid
journey
  title J-8 Guard works a shift at the main gate
  section Start
    Picks name and enters PIN: 4: Guard
    Reads handover notes: 4: Guard
  section During shift
    Scans passes: 5: Guard
    Logs walk-ins and waits for approval: 3: Guard
    Logs deliveries in 3 taps: 5: Guard
    Internet drops, keeps working offline: 4: Guard
  section End
    Writes handover notes: 4: Guard
    Signs out: 5: Guard
```

Screens: GA-02 to GA-16. Specs: `../mobile/guard-app-screens.md`, `../mobile/guard-offline-sync.md`.

## D-18 Journey J-9: home buyer before possession (wave 2, Construction Tracker)

```mermaid
journey
  title J-9 Buyer follows construction and takes possession
  section Booking to construction
    Joins the buyer community: 4: Buyer
    Sees dated progress photos and stage certificates: 4: Buyer
    Sees demand letter next to the evidence: 4: Buyer
  section Pre-possession
    Books an inspection slot: 4: Buyer
    Logs snags with photos: 3: Buyer
  section Possession
    Gets keys, society created automatically: 5: Buyer
    Defect Shield tracks open defects for 5 years: 4: Buyer, Committee
```

Specs: `docs/01-product/36-differentiators-usp.md` section 36.5 (USP-06 to USP-11). Detailed screens are written at wave 2 start.
