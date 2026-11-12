# Mobile and gate: API, data and permission additions (draft for waves 2 and 3)

Status: Draft. These are **not** part of the wave 1 contract. At the start of wave 2 (and wave 3 for items marked W3), move them into `../api/generate_api_spec.py`, `../schema/` and `../permissions/capability-matrix.md` through the normal spec process, after `/plan-eng-review`.

## 1. Endpoints

`S/` means `/v1/societies/{society_id}/`.

| Method | Path | Purpose | Capability | Wave |
| --- | --- | --- | --- | --- |
| GET | `/app-config` | Minimum and latest app versions, maintenance flag, feature flags for the client | public | W2 |
| POST | `/me/devices` | Register a push token (platform, app, version, language) | signed_in | W2 |
| DELETE | `/me/devices/{device_id}` | Remove a push token (sign-out) | signed_in | W2 |
| GET | `S/units/{unit_id}/passes` | List a unit's visitor passes | `gate.pass.manage` (own) | W2 |
| POST | `S/units/{unit_id}/passes` | Create a pass (returns share link and code) | `gate.pass.manage` (own) | W2 |
| POST | `S/passes/{pass_id}/cancel` | Cancel a pass | `gate.pass.manage` (own) | W2 |
| GET | `/guest-pass/{token}` | Guest's view of a pass (QR, code, window, society address) | public | W2 |
| GET, POST | `S/units/{unit_id}/standing-permissions` | Frequent visitors and schedules | `gate.pass.manage` (own) | W2 |
| POST | `S/standing-permissions/{id}/end` | End a standing permission | `gate.pass.manage` (own) | W2 |
| POST | `S/units/{unit_id}/expected-deliveries` | Pre-authorise a delivery | `gate.pass.manage` (own) | W2 |
| POST | `S/gates/{gate_id}/visitor-requests` | Guard asks a unit to approve a walk-in | guard shift session | W2 |
| GET | `S/visitor-requests/{request_id}` | Request details (resident or guard) | `gate.request.decide` (own) or guard | W2 |
| POST | `S/visitor-requests/{request_id}/decide` | Approve or deny with reason (also used by notification actions) | `gate.request.decide` (own) | W2 |
| GET | `S/gate-entries` | Entry log (admin all, resident own unit) | `gate.entry.read` | W2 |
| POST | `S/gate-entries` | Online entry by guard (pass, delivery, staff) | guard shift session | W2 |
| POST | `S/gate-entries/{entry_id}/exit` | Mark exit | guard shift session | W2 |
| GET, POST | `S/gates` | Gates of the society and their rules (no-answer rule, photo required, phone required) | `gate.settings.manage` | W2 |
| POST | `S/gates/{gate_id}/device-registration-codes` | One-time QR to register a gate phone | `gate.device.manage` | W2 |
| POST | `/gate/devices/register` | Device exchanges the code for a device credential | registration code | W2 |
| GET | `S/gate-devices` | Registered devices, last seen, app version | `gate.device.manage` | W2 |
| POST | `S/gate-devices/{device_id}/revoke` | Revoke and wipe | `gate.device.manage` | W2 |
| GET, POST | `S/guards` | Guards and their PINs (PIN set or reset) | `gate.guard.manage` | W2 |
| POST | `/gate/devices/me/shifts` | Start a shift with guard id and PIN | device credential | W2 |
| POST | `/gate/devices/me/shifts/{shift_id}/end` | End shift with handover notes | device credential | W2 |
| GET | `/gate/devices/me/snapshot` | Offline snapshot (`guard-offline-sync.md` section 3) | device credential | W3 |
| GET | `/gate/devices/me/changes` | Delta since cursor | device credential | W3 |
| POST | `/gate/devices/me/actions` | Batch upload of offline actions | device credential | W3 |
| POST | `S/units/{unit_id}/sos` | Trigger SOS | `gate.sos.trigger` (own) | W3 |
| POST | `S/sos/{sos_id}/acknowledge` | Guard or committee acknowledges | guard shift session or `gate.sos.manage` | W3 |
| GET, POST | `S/watchlist` | Blocked persons and plates | `gate.settings.manage` | W3 |

## 2. Tables (to add to the schema at wave start)

| Table | Key columns | Notes |
| --- | --- | --- |
| `plt_push_device` | id, user_id, platform, token, app, app_version, language, last_seen_at, revoked_at | Platform level (users span societies) |
| `gate_gate` | id, society_id, name, kind (main, service, goods), rules jsonb | |
| `gate_device` | id, society_id, gate_id, credential_hash, model, os_version, app_version, last_seen_at, revoked_at | |
| `gate_guard` | id, society_id, name, photo_file_id, pin_hash, agency, active | PIN hashed with a slow hash |
| `gate_shift` | id, society_id, device_id, guard_id, started_at, ended_at, handover_notes | |
| `gate_pass` | id, society_id, unit_id, created_by, guest_name, guest_phone_hash, window_start, window_end, max_uses, uses, code_hash, qr_signature, status | Codes stored hashed |
| `gate_standing_permission` | id, society_id, unit_id, person_name, kind, schedule jsonb, valid_from, valid_to | |
| `gate_expected_delivery` | id, society_id, unit_id, company, window_start, window_end, leave_at_gate | |
| `gate_visitor_request` | id, society_id, gate_id, unit_id, visitor fields, photo_file_id, status (waiting, approved, denied, timed_out, cancelled), decided_by, decided_at, reason | |
| `gate_entry` | id, society_id, gate_id, unit_id, kind, method, person fields, vehicle_no, device_time, received_at, exit_at, guard_id, client_action_id unique, flagged, flag_reason | Partitioned monthly; retention per BRD section 29.4 (photos 90 days default) |
| `gate_change_log` | society_id, seq, table_name, row_id, op | Feeds device deltas |
| `gate_watchlist` | id, society_id, kind (person, plate), value_hash, name, photo_file_id, reason | W3 |
| `gate_sos_event` | id, society_id, unit_id, kind, triggered_by, triggered_at, acknowledged jsonb, closed_at | W3 |

All tenant tables get `society_id` and row-level security like wave 1.

## 3. New capabilities

| Capability | Default roles |
| --- | --- |
| `gate.pass.manage` | Residents (own unit), committee |
| `gate.request.decide` | Residents (own unit) |
| `gate.entry.read` | Residents (own unit), committee, manager, security supervisor |
| `gate.settings.manage` | President, secretary, manager |
| `gate.device.manage` | Manager, security supervisor |
| `gate.guard.manage` | Manager, security supervisor |
| `gate.sos.trigger` | Residents (own unit) |
| `gate.sos.manage` | Committee, manager, security supervisor |

New role: **security supervisor** (agency or society), with gate capabilities only.

## 4. New notification templates

`visitor_request` (push first, then WhatsApp after the society's wait time), `visitor_entered`, `delivery_arrived`, `pass_shared` (to guest by share sheet, not sent by the server), `entry_flagged` (supervisor), `sos_triggered`, `sos_acknowledged`, `device_revoked`.
