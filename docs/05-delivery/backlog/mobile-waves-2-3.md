# Mobile backlog (waves 2 and 3)

Status: Draft outline. Becomes Ready ticket by ticket at the start of wave 2, after the mobile specs and the gate specs are approved and the API additions (`docs/04-specs/mobile/mobile-api-and-data-additions.md`) are in the contract. Same rules as `wave-1.md` (sizes S and M, definition of ready and done). Decision: ADR-0004.

Milestones: **MB1** resident app in Play Store closed testing (end of MS2). **MB2** visitor approvals live at a pilot society (end of MS4). **MB3** guard app offline at two societies (end of MS8, part of the wave 3 gate exit).

## Wave 2

### MS0: mobile foundations

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| MB-S0-01 | Expo resident app skeleton with Expo Router, development build, EAS profiles | mobile-architecture.md 1, 2, 12 | Development build runs on a 2 GB Android phone | M | Todo |
| MB-S0-02 | `packages/mobile-core`: secure storage, auth session, app-config check, telemetry, network status | mobile-architecture.md 2, 3 | Unit tests; force-update screen RA-25 works | M | Todo |
| MB-S0-03 | Theme from `packages/ui` tokens; base components for React Native (Button, Money, StatusBadge, ListItem, EmptyState, ErrorState) | design-system.md | Storybook for React Native or screenshots reviewed with `/design-review` | M | Todo |
| MB-S0-04 | CI for mobile: type check, Jest, Maestro smoke on Android emulator, EAS preview build on merge | mobile-architecture.md 11 | Green on a pull request | M | Todo |
| MB-S0-05 | Push infrastructure: `/me/devices`, FCM project, notification channels and categories | mobile-architecture.md 4 | Test push reaches the device with an action button | M | Todo |
| MB-S0-06 | Deep links: App Links and Universal Links for the app domain in `brand.json` | mobile-architecture.md 5 | Pay link opens the app when installed | S | Todo |

### MS1 and MS2: resident app on the wave 1 API

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| MB-S1-01 | RA-01 to RA-04 onboarding, sign in, app lock, chooser | resident-app-screens.md | Acceptance in table | M | Todo |
| MB-S1-02 | RA-05 Home with offline cache | resident-app-screens.md, mobile-architecture.md 7 | Cached render under 1 second | M | Todo |
| MB-S1-03 | RA-06 pay with gateway SDK and UPI intent, RA-07, RA-09 | mobile-architecture.md 6 | Sandbox payment verified end to end; never "paid" early | M | Todo |
| MB-S1-04 | RA-08 report payment with camera and offline queue | resident-app-screens.md | Queued claim sends once | M | Todo |
| MB-S2-01 | RA-16 helpdesk with photos and voice notes | resident-app-screens.md | Push on updates | M | Todo |
| MB-S2-02 | RA-17 notices and polls, RA-21 to RA-24 more, directory, Open Books, privacy and deletion | resident-app-screens.md | Account deletion path works | M | Todo |
| MB-S2-03 | Store preparation: listing in English and Kannada, Data safety form, privacy policy link, closed testing track with pilot societies | mobile-architecture.md 12 | **MB1** | M | Todo |

### MS3 and MS4: visitors (with gate wave 2 backend)

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| MB-S3-01 | RA-10, RA-11 passes with share sheet and guest page | resident-app-screens.md, API additions | Guest link shows QR and code | M | Todo |
| MB-S3-02 | RA-12 frequent visitors, RA-15 delivery pre-authorisation | resident-app-screens.md | Guard lite shows them | M | Todo |
| MB-S3-03 | Guard lite web (G-01): device registration, shift PIN, scan, walk-in, pending, delivery | guard-app-screens.md wave 2 | Works on a shared gate phone online | M | Todo |
| MB-S4-01 | RA-13 visitor approval from notification actions and full screen | mobile-architecture.md 4 | Decision to guard under 2 seconds on 4G; WhatsApp fallback after wait time | M | Todo |
| MB-S4-02 | RA-14 entry history | resident-app-screens.md | Own unit only | S | Todo |
| MB-S4-03 | RA-18 amenity booking (with FAC wave 2 specs) | FAC module | Booking and payment work | M | Todo |
| MB-S4-04 | Production staged rollout on Google Play; iOS TestFlight | mobile-architecture.md 12 | **MB2**; crash-free sessions at least 99.5% | M | Todo |

## Wave 3

### MS5 to MS8: guard app and remaining resident features

| ID | Title | References | Done when | Size | Status |
| --- | --- | --- | --- | --- | --- |
| MB-S5-01 | Guard app skeleton, device registration GA-01, shift GA-02, home GA-03 | guard-app-screens.md, mobile-architecture.md 3 | Revoked device wipes data | M | Todo |
| MB-S5-02 | Encrypted local database and repository layer | guard-offline-sync.md 2, 7 | Encryption verified; schema migrations on device tested | M | Todo |
| MB-S5-03 | Snapshot and delta sync | guard-offline-sync.md 3 | Cursor expiry triggers a new snapshot | M | Todo |
| MB-S6-01 | Action queue and batch upload with idempotency | guard-offline-sync.md 4 | Tests 1 and 2 of section 8 | M | Todo |
| MB-S6-02 | GA-04 scan with signed QR verification offline | guard-offline-sync.md 3.4 | Scan to result under 1 second; forged QR rejected | M | Todo |
| MB-S6-03 | GA-05, GA-06 walk-in and pending, with offline rule | guard-app-screens.md | Offline flow logs `phone_confirmed_offline` | M | Todo |
| MB-S7-01 | GA-07 to GA-10 delivery, staff, inside and exit, vehicles | guard-app-screens.md | 3-tap delivery | M | Todo |
| MB-S7-02 | Conflict rules and flagged review in admin web | guard-offline-sync.md 6 | Each rule tested | M | Todo |
| MB-S7-03 | GA-11 watchlist, GA-13 incident, GA-14 handover, GA-16 sync status, GA-17 settings | guard-app-screens.md | Supervisor override audited | M | Todo |
| MB-S8-01 | SOS: RA-20 resident and GA-15 guard with escalation | resident-app-screens.md, guard-app-screens.md | Alert within 3 seconds online | M | Todo |
| MB-S8-02 | GA-12 patrol with NFC and QR checkpoints; RA-19 my staff | guard-app-screens.md | Patrol report on admin web | M | Todo |
| MB-S8-03 | Field trial at two societies for three months; device lab performance pass | Wave 3 gate | **MB3** with no severity 1 incident | M | Todo |
