# 7. Product map: modules, channels and platform

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 7. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

[Diagram in the online BRD: product map · 13 modules, 5 channels, 1 platform foundation]

Every module is reached through the same five channels and rests on one platform foundation, so a feature built once (a notification, a role, an audit entry) works across all thirteen modules.

## 7.1 Module index

| Prefix | Module | One-line purpose | Main users | PRD section |
| --- | --- | --- | --- | --- |
| PLT | Platform, tenancy and onboarding | Create and configure societies, users, roles, subscriptions | Platform staff, admins | 12 |
| RES | Resident and unit lifecycle | Know who lives where, and manage move-in, move-out and tenancy | Admins, residents | 13 |
| GATE | Gate and security | Control who and what enters, with logs, approvals and emergencies | Guards, residents, security heads | 14 |
| FIN | Finance and accounting | Bill, collect, reconcile, spend and report | Treasurer, auditor, residents | 15 |
| COM | Community and communication | Inform, consult and connect residents | Committee, residents | 16 |
| HLP | Helpdesk and maintenance | Resolve complaints and keep assets maintained | Residents, facility staff | 17 |
| FAC | Facilities and utilities | Amenities, parking, water and power metering, inventory | Residents, facility managers | 18 |
| STF | Staff, vendors and domestic help | Manage the people and companies who serve the society | Facility managers, guards, vendors | 19 |
| GOV | Governance and compliance | Meetings, resolutions, elections, NOCs, rules and fines | Committee, members | 20 |
| IOT | IoT and smart infrastructure | Connect barriers, locks, meters and sensors | Facility managers | 21 |
| MKT | Marketplace and services | Home services, classifieds, vendors, commerce | Residents, vendors | 22 |
| ANL | Analytics, admin console and organisation layer | Dashboards, benchmarks, multi-society control | Committee, builders, operators | 23 |
| INT | Integrations and public API | Connect gateways, messaging, accounting tools and partners | Developers, partners | 24 |
