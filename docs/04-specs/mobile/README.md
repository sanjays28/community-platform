# Mobile apps

Status: Draft, founder to approve. Decision: ADR-0004. Build waves: resident app in wave 2, full guard app in wave 3 (guard lite on the web in wave 2).

## Why not in wave 1

Wave 1 money, notices and complaints work through the resident web app (PWA) and WhatsApp pay links, which suit residents on budget Android phones who already live in WhatsApp. Native apps become necessary when the gate arrives: a resident must get a visitor request within seconds and answer it from the notification, and a guard's phone must keep working when the internet drops. Building native apps before the gate would double frontend work without changing what pilots can do.

**Honest note:** if pilot committees insist on an app in the Play Store for credibility, the resident app's first version (wave 2 sprint 1 in `../../05-delivery/backlog/mobile-waves-2-3.md`) can ship earlier, because it reuses the wave 1 API.

## Files

| File | Content |
| --- | --- |
| `mobile-architecture.md` | Stack, project layout, auth, storage, push, deep links, payments, offline, performance budgets, testing, release and store rules |
| `resident-app-screens.md` | Every resident app screen (RA-01 to RA-26) with behaviour and acceptance |
| `guard-app-screens.md` | Guard lite (wave 2, web) and the full guard app (GA-01 to GA-17, wave 3) |
| `guard-offline-sync.md` | Offline sync protocol for the guard app |
| `mobile-api-and-data-additions.md` | Draft endpoints and tables mobile needs (devices, push, gate), to be moved into the API generator and schema at wave start |

## Apps at a glance

| App | Package id (proposed) | Users | Wave | Key native needs |
| --- | --- | --- | --- | --- |
| Resident app (name from `brand.json` `mobile.resident.app_name`) | `mobile.resident.android_package` in `brand.json`, chosen once at the first store build from the company domain, never changed | Owners, tenants, family | W2 | Push with actions, camera, biometric lock, UPI payment intent, deep links |
| Guard app (name from `brand.json` `mobile.guard.app_name`) | `mobile.guard.android_package` in `brand.json`, same rule | Guards, supervisors on society-owned phones | W3 (lite web in W2) | Offline database, fast QR scan, camera, device binding, NFC for patrol, kiosk-like mode |
