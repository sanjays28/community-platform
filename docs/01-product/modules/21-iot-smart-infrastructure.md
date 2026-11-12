# 21. Module 10: Smart infrastructure and IoT (IOT)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 21. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

**Purpose.** Connect the society's physical systems to the platform so that readings, alarms and controls appear next to tickets, bills and notices. The platform integrates with partner hardware; it does not manufacture devices in the first three waves.

**Users.** Manager, committee, technicians, residents (own-unit data).

## 21.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| IOT-01 | Device registry | Register devices with type, location, vendor, protocol, status and owner | P1 | W3 |
| IOT-02 | Adapter framework | Standard adapter interface so each hardware vendor integrates once; tested with a simulator | P1 | W3 |
| IOT-03 | Smart water meters | Unit-wise readings by hourly or daily pull; consumption trend; leak and anomaly alerts; billing feed to FIN-28 | P1 | W3 |
| IOT-04 | Smart electricity meters | Grid and DG readings, load and cost per unit, tariff slabs, prepaid option through partner | P1 | W3 |
| IOT-05 | Water tank and sump levels | Level sensors with low and overflow alerts, pump auto-control through partner | P2 | W3 |
| IOT-06 | Lift monitoring | Status, fault and entrapment alerts from lift controllers where an interface exists | P2 | W4 |
| IOT-07 | Generator and power | DG run hours, fuel level, auto-start events, changeover logs | P2 | W4 |
| IOT-08 | Street and common lighting | Schedules and dimming, fault alerts | P2 | W4 |
| IOT-09 | Fire systems | Alarm and panel status events from partner systems, test logs, maintenance reminders; no replacement of certified panels | P2 | W4 |
| IOT-10 | Environmental sensors | Air quality, noise, STP parameters | P2 | W4 |
| IOT-11 | Smart locks and access | Smart locks for common rooms and optionally for homes, with temporary codes for guests and service staff | P2 | W4 |
| IOT-12 | Barrier and RFID control | Boom barrier, turnstile and RFID reader integration used by GATE | P1 | W3 |
| IOT-13 | CCTV integration | Event ingest and clip links from partner video systems; no video storage or face recognition by the platform | P2 | W4 |
| IOT-14 | Rules engine | If-then rules: alert when X, create ticket when Y, notify group Z | P1 | W3 |
| IOT-15 | Alert management | Severity, deduplication, acknowledgement, escalation, on-call schedule | P1 | W3 |
| IOT-16 | Energy dashboard | Common-area consumption, solar generation, cost and carbon estimates | P2 | W4 |
| IOT-17 | Device health | Offline detection, battery status, calibration reminders | P1 | W3 |
| IOT-18 | Resident device control | Optional control of unit-level devices (lights, geysers) through a partner platform | P2 | W4 |
| IOT-19 | Hardware marketplace | Catalogue of approved devices with quotes, installation partners and warranty tracking | P2 | W4 |
| IOT-20 | Edge gateway option | Supported gateway design for sites with poor connectivity, with local buffering | P2 | W4 |

## 21.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a manager I can see which flats use unusual water so that I can find leaks early | The consumption view flags units beyond a threshold or with night-time flow, and can open a ticket with the reading |
| As a technician I get an alert when the sump is low so that the pump does not run dry | Alert reaches the on-call person within a minute, repeats until acknowledged and escalates after the configured time |
| As a treasurer I can bill water by actual usage so that heavy users pay more | Readings feed into the bill using the configured tariff, with an audit trail from reading to charge |

## 21.3 Business rules

- Every device type is supported through an adapter with a documented contract and a simulator; no one-off integrations.
- Alerts from safety devices (fire, lift entrapment, gas) are never silently suppressed by deduplication; they always notify.
- Meter-based billing needs at least a configured reading source and a fallback for missing readings (estimate with flag).
- Devices are owned by the society; the data stays with the society and is exported when it leaves.
- Unit-level device data is visible to that unit and to the committee only in aggregate unless the resident opts in.

## 21.4 Key screens

Device list and map, device detail, consumption dashboard, alert centre, rule builder, on-call schedule, energy dashboard, adapter setup.

## 21.5 Notifications, reports, entities and integrations

- **Notifications:** threshold alerts, device offline, leak suspected, low tank, power outage, rule-triggered messages, calibration due.
- **Reports:** consumption by unit and by common area, anomalies, uptime by device, alert response time, energy cost, DG usage.
- **Entities:** Device, DeviceType, Adapter, Reading, Alert, AlertRule, OnCallSchedule, MeterAssignment, Tariff, EdgeGateway.
- **Integrations:** meter and sensor vendors through adapters, MQTT or HTTP ingest, LoRaWAN or NB-IoT networks through partners, CCTV and fire panel partners.

## 21.6 Hardware strategy

The first three waves integrate with at least two vendors per device class through the adapter layer. Reselling hardware is a revenue option (stream R7 in section 5) but a business decision, not a platform dependency. A white-label or own-brand device is considered only after demand is proven across at least 20 societies.
