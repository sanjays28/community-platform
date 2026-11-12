# Guard app offline sync protocol (wave 3)

Status: Draft, needs specialist backend review. Requirement: GATE-19, NFR-02, NFR-20. Summary in `docs/03-engineering/41-frontend-web-mobile.md` section 41.4; this file is the exact protocol.

## 1. Goal

The gate never stops. With no internet, a guard can still verify passes, log walk-ins, deliveries, staff and exits. When the connection returns, everything syncs exactly once, in order, and conflicts are resolved by fixed rules that never lose a guard's record.

## 2. Data held on the device

| Local table | Content | Size guide (3,000 units) |
| --- | --- | --- |
| `units` | id, unit number, block, resident first names, entry rules (for example "deliveries allowed without asking") | under 1 MB |
| `passes` | Active and upcoming passes for the next 48 hours: id, code hash, QR payload hash, guest name, unit, window, uses left, status | under 1 MB |
| `standing_permissions` | Frequent visitors and staff allowed per unit with schedules | under 1 MB |
| `staff` | Registered staff and domestic help: id, name, photo thumbnail, units, blocked flag | 1 to 5 MB |
| `vehicles` | Resident vehicles: plate, unit | under 0.5 MB |
| `watchlist` | Blocked persons (name, phone hash, photo thumbnail) and plates | under 0.5 MB |
| `expected_deliveries` | Pre-authorisations for today | small |
| `inside_now` | Open entries at this gate | small |
| `action_queue` | Guard actions not yet acknowledged by the server | small |
| `meta` | Sync cursors, last snapshot time, device id, schema version | tiny |

Phone numbers of residents are not stored. Visitor photos taken offline stay as files until uploaded, then are deleted from the device.

## 3. Download (server to device)

1. **Snapshot** at device registration and at each shift start: `GET /v1/gate/devices/me/snapshot` returns all tables above for the device's society and gate, plus a `cursor`.
2. **Delta** every 30 seconds while online (2 minutes on battery): `GET /v1/gate/devices/me/changes?cursor=<c>` returns changed and deleted rows per table since the cursor, and a new cursor. Implemented on the server with a per-society change log table (`gate_change_log`: table, row id, operation, sequence).
3. If the server says the cursor is too old (more than 7 days or after a schema change), the device takes a new snapshot.
4. Passes have their QR payload signed by the server; the device verifies the signature with a public key in the snapshot, so a forged QR is rejected even offline.

## 4. Upload (device to server)

Every guard action is first written to `action_queue` with:

| Field | Meaning |
| --- | --- |
| `client_action_id` | UUIDv7 generated on the device; the server's idempotency key |
| `device_seq` | Increasing integer per device; gaps are detected by the server |
| `type` | `entry_by_pass`, `entry_walkin_request`, `entry_walkin_result`, `entry_delivery`, `entry_staff`, `exit`, `incident`, `patrol_scan`, `override` |
| `payload` | Fields for the type |
| `device_time` | Device clock at the action |
| `guard_id`, `shift_id` | Who did it |

Upload: `POST /v1/gate/devices/me/actions` with a batch of up to 100 actions in `device_seq` order. The server answers per action:

| Result | Meaning | Device does |
| --- | --- | --- |
| `accepted` | Stored | Remove from queue |
| `duplicate` | Already stored earlier (same `client_action_id`) | Remove from queue |
| `flagged` | Stored but needs supervisor review (see conflict rules) | Remove from queue; show in GA-16 "Flagged" list |
| `rejected` | Invalid payload (bug) | Keep, show error, report to Sentry; never silently drop |

Walk-in approval requests need the server and the resident, so offline the guard follows the society's offline rule: contact the resident through the society's existing intercom or gate phone arrangement (the app does not store resident phone numbers), then log the entry as `entry_walkin_result` with method `phone_confirmed_offline`.

## 5. Time

- The server stores both `device_time` and `received_at`.
- If `device_time` differs from server time by more than 10 minutes at the next sync, the device shows a "Phone time is wrong" warning and actions from that period are flagged.
- Entry times shown to residents use `device_time` when not flagged.

## 6. Conflict rules

| Situation | Rule |
| --- | --- |
| Pass was cancelled online, guard admitted with it offline | Entry accepted and **flagged**; resident and supervisor notified |
| Pass single-use and used at two gates offline | Both entries accepted; the second is flagged |
| Staff member blocked online, entered offline | Accepted and flagged; supervisor notified |
| Watchlist match only discovered after sync | Accepted and flagged with high priority |
| Exit for an entry the server does not know yet | Held until the entry arrives (ordering by `device_seq` makes this rare); then matched |
| Same visitor logged by two guards | Both kept; supervisor can merge in admin (audited) |
| Reference data changed (unit renamed, resident moved) | Server wins; next delta updates the device |

Guard records are never discarded by the server.

## 7. Security on the device

- Local database encrypted; the key lives in secure storage and is bound to the device credential.
- Revoking the device on the admin web: the next contact returns `device_revoked`, the app wipes the database, photos and credentials, and returns to GA-01.
- If a device is offline for more than 72 hours, the app requires going online before new shifts start (prevents a stolen phone being used indefinitely).

## 8. Tests that must exist

1. Two hundred actions created offline sync exactly once after reconnect, including when the upload is interrupted mid-batch.
2. Replaying the same batch returns `duplicate` for every action.
3. Each conflict rule in section 6 has a test.
4. A forged QR is rejected offline.
5. Revocation wipes local data.
6. A full day of gate traffic for a 3,000-unit society (assumed 10 to 30 entries per unit per month) fits in the device storage budget.
