# Resident app screens (wave 2, some wave 3)

Status: Draft. Behaviour matches the resident web specs (`../screens/resident/resident-web.md`) unless stated; this file adds what is specific to the native app. API operations marked **(W2)** are drafted in `mobile-api-and-data-additions.md`.

Tabs: **Home**, **Pay**, **Visitors**, **Helpdesk**, **More**. Notices and polls are reached from Home and More.

| ID | Screen | Wave | Builds on | Native specifics | Acceptance |
| --- | --- | --- | --- | --- | --- |
| RA-01 | Welcome and language | W2 | | First launch: language choice (English, Kannada, Hindi first), three short value screens, "Sign in" | Language persists and applies before sign-in |
| RA-02 | Sign in | W2 | A-01 | Optional automatic code reading on Android; phone keypad; resend timer | Signed in within 30 seconds of tapping "Send code" on 4G |
| RA-03 | App lock set-up | W2 | | Offer fingerprint or face unlock after first sign-in; skippable; lock after 5 minutes in background | Unlock required after background timeout when enabled |
| RA-04 | Society and unit chooser | W2 | | Shown only for users with several societies or units; remembered | |
| RA-05 | Home | W2 | R-03 | Pull to refresh; offline "As of" banner; cards: dues per unit, pending visitor requests, today's expected guests, latest notices, open tickets | Renders from cache in under 1 second when offline |
| RA-06 | Dues and pay | W2 | R-04 | Gateway SDK with UPI intent; result screen polls until verified | Never shows "Paid" before verification (AT-FIN-12 equivalent) |
| RA-07 | Invoice detail | W2 | R-05 | Share or save PDF through the system share sheet | |
| RA-08 | Report a payment | W2 | R-06 | Camera or gallery for screenshot; queued when offline | Duplicate reference message shown |
| RA-09 | Payments and receipts | W2 | R-07 | Receipt PDF share | |
| RA-10 | Visitor passes list | W2 | | Tabs: Upcoming, Used, Expired; floating "New pass" button | |
| RA-11 | Create and share a pass | W2 | GATE-01 | Guest name, phone (optional), date and time window, single or multiple entry, number of people, vehicle number (optional); share via WhatsApp or SMS through the share sheet with a link to the QR and a 6-digit code | Guest link shows QR and code; pass expires at window end |
| RA-12 | Frequent visitors | W2 | GATE-05 | Saved guests with standing permission and schedule (for example parents every Sunday) | |
| RA-13 | Visitor approval | W2 | GATE-02, GATE-03 | Opened from notification or Home: visitor photo, name, purpose, number of people, vehicle, guard's note, countdown; big Approve and Deny buttons; Deny reasons (not expected, not home, call me); "Call gate" button | Decision reaches the guard in under 2 seconds on 4G; second device of same unit sees "Already answered by <name>" |
| RA-14 | Entry history | W2 | | My unit's visitors, deliveries and staff entries with time in and out | Only own unit's entries |
| RA-15 | Delivery pre-authorisation | W2 | GATE-06 | "Expecting a delivery" for a time window and company (Swiggy, Zomato, Amazon, Flipkart, others); leave-at-gate option | Guard sees it on the pending list |
| RA-16 | Helpdesk | W2 | R-09 to R-11 | Camera for photos; voice note (up to 60 seconds); push on updates | |
| RA-17 | Notices and polls | W2 | R-08, R-12 | Push for new notices by preference; acknowledge button | |
| RA-18 | Amenity booking | W2 | FAC-02 to FAC-05 | Calendar, slots, fee and deposit, rules acceptance, pay | Specs written with FAC at wave 2 start |
| RA-19 | My staff and domestic help | W3 | STF-11, STF-12 | Register help, see attendance from gate scans, mark leave | |
| RA-20 | SOS | W3 | GATE-13 | Hold-to-trigger button (3 seconds) on Home and lock-screen widget where supported; choose type (medical, fire, security); sends to guards, committee and chosen contacts; shows who acknowledged | Guards notified within 3 seconds; accidental taps prevented by hold |
| RA-21 | More and settings | W2 | R-13 | Profile, language, notification preferences per channel, quiet hours, app lock, sessions, sign out | |
| RA-22 | Directory | W2 | R-14 | Call or WhatsApp buttons only when the person made the number visible | |
| RA-23 | Open Books | W2 | R-15 | Screenshots disabled when the society chooses | |
| RA-24 | Privacy and account deletion | W2 | R-16 | In-app account deletion request (store requirement) explaining what the society must keep by law | |
| RA-25 | Force update and maintenance | W2 | | Driven by `GET /v1/app-config` | Below minimum version, only the update screen is shown |
| RA-27 | My blocks and block dues | W2 | R-18, R-19 | Block representatives only; same API; no export, no screenshot of the dues list where the platform allows | The wave 1 PWA (R-18, R-19) is the first delivery |
| RA-26 | Offline and error states | W2 | | Banner when offline; queued actions list in More | Queued items send once when online (idempotency) |

## Notification-to-screen map

| Notification | Opens |
| --- | --- |
| `visitor_request` | RA-13 |
| `visitor_entered`, `delivery_arrived` | RA-14 |
| `bill_issued`, reminders | RA-06 |
| `payment_receipt` | RA-09 |
| `notice_*`, `poll_open` | RA-17 |
| `ticket_*` | RA-16 detail |
| `sos_*` (wave 3) | RA-20 status |
