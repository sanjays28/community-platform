# 31. Architecture overview, version 2

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 31. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

The first architecture specification (finance-first) remains the baseline: a modular monolith in Python (FastAPI), PostgreSQL 16 with row-level-security multi-tenancy, a Postgres outbox and job queue, a double-entry ledger, a Next.js web client and a WhatsApp provider behind an interface. Covering the full scope changes eleven things. Each change needs an ADR before its wave starts, and the first specification should be revised into a version 2 before wave 3.

## 31.1 Changes from the first specification

| # | Area | First specification | Version 2 | Reason | Needed by |
| --- | --- | --- | --- | --- | --- |
| 1 | Clients | PWA first (ADR 9) | Add React Native apps (Expo) for residents and guards; PWA stays for payment and light use | Gate needs reliable push, background behaviour, camera and offline storage | W2 resident, W3 guard |
| 2 | Real-time | Polling and Postgres notifications | Add Redis for pub/sub, presence and short-lived state; Postgres stays the system of record and the job queue | Visitor approvals and alerts need sub-second fan-out (revises ADR 4) | W2 |
| 3 | Offline | Not required | Offline store and sync protocol for guard and staff apps, with conflict rules and idempotency keys | Gate cannot stop when the internet drops | W3 |
| 4 | Availability | Single region, business hours support | Multi-zone hosting, health checks, on-call rota, status page; separate priority path for gate endpoints | Gate target of 99.9 percent | W3 |
| 5 | Hardware | None | Adapter layer with device simulators; ingestion by MQTT or HTTP; per-device-class interface | Barriers, RFID, ANPR, meters, sensors | W3 |
| 6 | Telephony | None | Provider interface for calls and IVR with fallbacks | Visitor approval when the app is not opened | W3 |
| 7 | Data volume | Moderate | Time partitioning for entries, readings, messages and audit events; retention jobs; downsampling; read replica for reports | Gate and IoT data are one to two orders of magnitude larger | W3 |
| 8 | Privacy | Standard personal data | Enhanced controls for visitor photos, plates and staff identity: field encryption, purpose tags, short retention, access logs, no facial recognition | DPDP exposure and trust | W2 |
| 9 | Media | Document attachments | Image pipeline: resize, strip location data, virus scan, lifecycle rules, object storage with signed URLs | Photos at gate, tickets, listings | W2 |
| 10 | Extensibility | Internal modules only | Public API, webhooks, partner sandbox, integration marketplace, white-label configuration | Ecosystem and enterprise customers | W3 to W4 |
| 11 | Search and analytics | Database queries | Full-text search (PostgreSQL first), materialised summaries, a warehouse only when needed | Global search and portfolio analytics | W2 to W4 |

## 31.2 Principles carried forward

- **Modular monolith first.** Modules have owned tables and public interfaces. Gate and IoT ingestion may be split into separate deployable services once load or reliability needs justify it, without changing module contracts.
- **Ledger discipline.** All money is integer paise in a double-entry ledger. Marketplace and payroll postings use the same ledger.
- **Provider interfaces.** No module calls an external provider directly.
- **Multi-tenancy in the database.** Row-level security remains the defence in depth for tenant isolation.
- **Idempotent, observable jobs.** Every outbound effect is queued, retried safely and traceable.

## 31.3 Logical view

| Layer | Contents |
| --- | --- |
| Clients | Admin web, resident PWA, resident app, guard app, staff view, gate tablet, WhatsApp |
| Edge | CDN, API gateway with rate limits and authentication, WebSocket gateway for real-time |
| Application | Modular monolith with the thirteen modules; shared kernel for tenancy, audit, permissions, notifications |
| Workers | Job runners for notifications, billing runs, imports, reports, retention, device ingestion |
| Data | PostgreSQL primary and replica, Redis, object storage, search index (later) |
| Integrations | Messaging, payments, banking, telephony, hardware adapters, partners |
| Operations | Logging, metrics, tracing, alerting, secrets, deployment pipeline |

## 31.4 Decisions needed (ADR queue)

| ADR | Decision | Before |
| --- | --- | --- |
| 12 | One React Native codebase or separate resident and guard apps | Wave 2 build |
| 13 | Redis introduction and the real-time protocol (WebSocket, push-only or both) | Wave 2 build |
| 14 | Offline sync design for the guard app | Wave 3 build |
| 15 | Partitioning and retention scheme | First gate release |
| 16 | Hardware adapter contract and simulator | Wave 3 build |
| 17 | Hosting and region topology for the gate path | Wave 3 build |
| 18 | Marketplace payments model (split settlement, licensed partner) | Wave 4 build |
| 19 | Public API versioning and webhook signing | Wave 3 build |

The first specification's eleven ADRs keep their numbers; ADR 4 and ADR 9 are marked revised by items 2 and 1 above.
