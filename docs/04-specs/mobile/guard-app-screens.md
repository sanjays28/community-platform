# Guard screens: guard lite (wave 2) and guard app (wave 3)

Status: Draft. Users: security guards (often low literacy, local languages, shared phones), security supervisors. Principles: one-hand use, buttons at least 56 points high, icons with words, voice prompts in the chosen language, high contrast, every action in 3 taps or fewer, works offline (wave 3).

## Wave 2: guard lite (G-01)

A responsive web page at `/gate/:societyId/:gateId`, opened on a society-owned phone registered through the admin web. Online only. Screens: GA-04 Scan pass, GA-05 Walk-in, GA-06 Pending, GA-07 Delivery, plus the entry log. It proves demand before the full app. Device registration and guard PINs work the same as in the app (`mobile-architecture.md` section 3).

## Wave 3: guard app screens

| ID | Screen | Requirements | Behaviour | Acceptance |
| --- | --- | --- | --- | --- |
| GA-01 | Register device | GATE-18, security | Scan the QR shown on admin web "Gate devices"; shows society and gate name to confirm; downloads the first snapshot | Device appears in admin list; revoking it wipes local data at next contact |
| GA-02 | Shift start | GATE-15 | Pick guard name (photo list), enter PIN, confirm shift; shows handover notes from the previous shift | Wrong PIN 5 times locks that guard 15 minutes |
| GA-03 | Gate home | | Six large tiles: Scan pass, Walk-in visitor, Delivery, Staff and help, Pending (count badge), Inside now (count); status bar: online or offline with unsent count; SOS alerts banner | Every tile reachable with one thumb |
| GA-04 | Scan pass | GATE-01, GATE-04 | Camera scanner with torch; "Type code" option; result screen: **green** Allow (guest name, unit, people count, vehicle) with "Mark entered", **red** Deny (expired, used, cancelled, wrong gate) with reason, **amber** Check (pass for a different time window) with "Call resident" | Scan to result under 1 second offline using local data |
| GA-05 | Walk-in visitor | GATE-02, GATE-03 | Fields: unit (search by number or resident first name), visitor name, phone (optional by society rule), purpose (chips: guest, service, cab, courier, other), people count, vehicle number, photo (optional by society rule); "Ask resident" sends the request; waiting screen with countdown, "Call resident" and "Call another family member" buttons; result Allowed or Denied with reason | Request reaches resident in under 5 seconds (NFR-04); if no answer, society rule applies (call, deny, or allow for listed categories) |
| GA-06 | Pending approvals | GATE-03 | List of waiting visitors with elapsed time and status; tap for details | Updates live when online |
| GA-07 | Delivery | GATE-06 | Company name buttons (text only, no brand logos), unit, pre-authorised indicator, "Leave at gate" option, parcel count | 3 taps for a pre-authorised delivery |
| GA-08 | Staff and help | GATE-07, STF-11 | Scan staff card QR or search name; Entry or Exit; blocked staff shown red | Attendance appears in admin and resident views |
| GA-09 | Inside now and exit | GATE-12 | People and vehicles currently inside with time in; tap Exit; overstays highlighted | Overstay alerts as configured |
| GA-10 | Vehicle entry | GATE-09, GATE-10 | Plate entry with Indian plate format help; resident vehicle recognised from local list; visitor parking slot suggestion | |
| GA-11 | Watchlist alert | GATE-11 | Full-screen red alert when a person or plate matches; options: Deny, or Allow with supervisor PIN and reason | Override is audited |
| GA-12 | Patrol | GATE-14 | Route checklist; scan NFC or QR checkpoints; missed checkpoint warnings; notes and photo per checkpoint | Patrol report on admin web |
| GA-13 | Incident | GATE-16 | Type, description, photos, people involved, unit; escalate to supervisor and committee | |
| GA-14 | Handover | GATE-15 | Notes, open items (visitors still inside, pending issues), equipment and keys checklist; next guard must read before shift start | |
| GA-15 | SOS alerts | GATE-13 | Full-screen alert with sound for resident SOS: unit, type, time; Acknowledge and "On my way"; supervisor and committee see acknowledgements | Alert within 3 seconds of trigger when online; if offline, the server escalates to supervisor phone call |
| GA-16 | Sync status | GATE-19 | Last sync time, unsent actions list, errors, "Sync now"; device storage usage | Never deletes unsent actions |
| GA-17 | Settings | | Language, voice prompts on or off, text size, printer pairing (optional visitor slip), sign out | |

## Rules for all guard screens

- Guards see only what the gate needs: unit number, resident first name, pass details, vehicle number. No phone numbers of residents (calls go through masked calling from wave 3, or the app dials through the server-provided bridge number).
- Every entry records guard, gate, device, time (device and server) and method (pass, approval, standing permission, override).
- Deleting or editing an entry requires the supervisor PIN and a reason; the original stays in the audit trail.
