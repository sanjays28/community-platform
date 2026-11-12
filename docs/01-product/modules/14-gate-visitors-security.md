# 14. Module 3: Gate, visitors and security (GATE)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 14. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

**Purpose.** Control and record every entry and exit of people, vehicles and goods, tell residents who is at the door, and give security staff fast, reliable tools. This is the module residents see daily, and the one with the strictest reliability bar.

**Users.** Guards, security supervisor, residents, committee, manager.

## 14.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| GATE-01 | Visitor pre-approval | Resident creates a guest pass: name, phone, date and time window, number of people, vehicle; shares a QR or code | P0 | W2 |
| GATE-02 | Walk-in visitor entry | Guard logs name, phone, purpose, unit and photo; resident gets an approve or deny request within seconds | P0 | W2 |
| GATE-03 | Approval channels | Push, WhatsApp, phone call or IVR fallback when the app is not opened; deny with reason; auto-rule when no answer (configurable) | P0 | W2 |
| GATE-04 | QR or code verification | Guard scans QR or types the code; pass validity, single or multiple entry, expiry | P0 | W2 |
| GATE-05 | Frequent visitors | Saved guests (family, friends) with standing permission and schedule | P1 | W2 |
| GATE-06 | Delivery and cab handling | Quick log by company; resident pre-authorises delivery for a time; leave-at-gate option; cab plate recorded | P0 | W2 |
| GATE-07 | Domestic help and staff entry | Registered workers with ID card or QR, attendance by gate scan, per-unit assignment, blocked list | P0 | W3 |
| GATE-08 | Vendor and contractor entry | Work permit with unit, scope, period and material list; entry time limits | P1 | W3 |
| GATE-09 | Resident vehicle recognition | Sticker, RFID tag or plate recognition for resident entry and exit; boom barrier integration | P1 | W3 |
| GATE-10 | Visitor vehicle and parking | Plate capture, visitor parking slot assignment, overstay alerts | P1 | W3 |
| GATE-11 | Blacklist and watchlist | Block persons or plates; alert guard on entry; reason and audit | P1 | W3 |
| GATE-12 | Overstay and exit tracking | Exit scan or log; alert when visitor exceeds expected time | P1 | W3 |
| GATE-13 | SOS and panic | Resident SOS button alerts guards, committee and chosen contacts with location (unit); guard SOS to supervisor | P0 | W3 |
| GATE-14 | Guard patrol | Checkpoint tags (NFC or QR), routes, schedules, missed-checkpoint alerts, patrol reports | P1 | W3 |
| GATE-15 | Shift handover | Digital log book: shift notes, open issues, key and equipment handover | P1 | W3 |
| GATE-16 | Incident reporting | Record incident with photos and people involved; escalate to committee; export for police | P1 | W3 |
| GATE-17 | Gate dashboard | Live count of people and vehicles inside, pending approvals, alerts | P1 | W3 |
| GATE-18 | Multi-gate support | Separate gates for residents, visitors, service and goods, each with its own rules | P1 | W3 |
| GATE-19 | Guard app offline mode | Entry log, QR check of cached passes, resident list and delivery logging continue offline and sync later | P0 | W3 |
| GATE-20 | Notice board at gate | Show pending deliveries, notices and alerts on a gate tablet | P2 | W4 |
| GATE-21 | Intercom replacement | In-app voice or video call from gate tablet to resident | P2 | W4 |
| GATE-22 | Camera events | Receive motion or line-crossing events from partner CCTV and link to incidents | P2 | W4 |
| GATE-23 | Security agency view | Agency supervisor sees guard attendance, performance and incidents across their sites | P2 | W4 |
| GATE-24 | Entry statistics | Peak hours, average wait, no-answer rate, guard performance | P2 | W3 |

## 14.2 Lite visitor flow (wave 2)

The full gate system is wave 3. Wave 2 delivers only what a society can run without hardware or a dedicated guard device:

- Resident pre-approval with QR or code (GATE-01, GATE-04)
- Walk-in approval request from a shared guard phone or browser (GATE-02, GATE-03 without IVR)
- Delivery logging (GATE-06 basic)
- Entry log export

This is enough to prove demand and gather feedback before the native guard app, offline mode and hardware adapters.

## 14.3 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a resident I can approve a visitor in a few seconds so that the guard is not stuck waiting | Notification reaches the resident within 5 seconds in 95 percent of cases; one tap approves or denies; guard sees the answer in under 2 seconds |
| As a resident I can send a guest a pass so that they enter without a call | The guest gets a QR link by WhatsApp or SMS; guard scan shows photo, name and unit; pass expires on time |
| As a guard I can keep logging entries when the internet drops so that the gate does not stop | The app allows entry using cached passes and resident list, flags unsynced records, and syncs within a minute of reconnection with no duplicates |
| As a resident I can press SOS so that help arrives quickly | Guards and chosen contacts are notified within 3 seconds with unit number; the event stays open until a guard marks it handled |
| As a committee member I can see who entered last night so that I can investigate a complaint | Search by date, unit, person, vehicle and gate returns results in under 3 seconds with photos where captured |

## 14.4 Business rules

- No entry without one of: pre-approved pass, resident approval, standing permission or a committee-defined exception.
- If a resident does not respond, the society's rule decides: wait, call, deny, or allow for known categories (such as food delivery). The default is call, then deny.
- Visitor photos and plate images are kept for the retention period set by the society (default 90 days) and then deleted. Facial recognition is not used.
- A blocked person cannot be admitted by the guard without supervisor override with a reason.
- Every override, manual entry and deleted record is audited.
- Guards see only the data needed at the gate: unit, resident first name, pass details and vehicle. They do not see ledgers, complaints or documents.

## 14.5 Key screens

Resident: pass creator, approval prompt, frequent visitors, my staff, SOS, entry history. Guard: scan, walk-in form, pending list, delivery quick log, patrol, handover, incident. Admin: gate dashboard, entry search, watchlist, staff registry, gate settings, reports.

## 14.6 Notifications, reports, entities and integrations

- **Notifications:** visitor at gate, approval result, pass used, delivery arrived, staff entered or exited, overstay, SOS, blocked person attempt, incident filed.
- **Reports:** entry log, visitor frequency, vehicle log, delivery log, staff attendance, patrol, incident register, guard performance.
- **Entities:** Gate, VisitorPass, VisitorEntry, DeliveryEntry, StandingPermission, StaffProfile, StaffAttendance, VehicleRecord, WatchlistEntry, PatrolRoute, Checkpoint, PatrolScan, ShiftLog, Incident, SosEvent.
- **Integrations:** push gateway, WhatsApp provider, telephony or IVR provider, barrier and RFID hardware through partner adapters, ANPR cameras through partner adapters, NFC tags, partner CCTV systems.

## 14.7 Reliability targets

Gate approval and entry flows target 99.9 percent monthly availability in wave 3, with a degraded offline mode. Detailed targets are in section 30.
