# 45. Observability and operations

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 45. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

## 45.1 What is collected

| Signal | Tool | Content |
| --- | --- | --- |
| Errors | Sentry (backend, web, mobile) | Stack trace, request id, release version, society id; personal data scrubbed |
| Logs | Structured JSON to CloudWatch or Grafana Loki | One line per request and per job (section 39.8); kept at least 180 days in India (CERT-In Directions, section 43.2) |
| Metrics | OpenTelemetry to Prometheus-compatible storage (Grafana) or CloudWatch | Request rate, latency (p50, p95, p99), error rate per route; queue depth and job age; database connections, CPU, slow queries; message delivery and cost |
| Traces | OpenTelemetry | A request followed through API, database, jobs and provider calls |
| Business health | Dashboards from ANL-13 | Payments verified per hour, notices delivered, gate approvals per minute, ledger invariant status |
| Uptime | External checks every minute on sign-in, pay page, gate approval and API health | Public status page |

## 45.2 Alerts

| Alert | Condition (starting point, tune after pilot) | Severity |
| --- | --- | --- |
| Gate path errors | Error rate above 1% for 5 minutes or approval latency p95 above 5 seconds | 1 |
| Ledger invariant | Any failure of the nightly or on-write check | 1 |
| Isolation | Any 403 or 404 pattern suggesting cross-society probing, or any RLS error | 1 |
| API errors | 5xx rate above 2% for 10 minutes | 2 |
| Job backlog | Oldest unprocessed job older than 10 minutes (payments, gate) or 60 minutes (others) | 2 |
| Database | CPU above 80% for 15 minutes, storage above 80%, replica lag above 60 seconds | 2 |
| Messaging | Delivery success below 95% for a provider for 15 minutes | 2 |
| Payment webhooks | No webhook received for 30 minutes during business hours | 2 |
| Cost | Daily message or infrastructure spend 50% above the 7-day average | 3 |
| Refresh-token reuse | A refresh-token family revoked for reuse (possible token theft) | 1 |
| Second-factor failures | 5 or more failed second-factor attempts for one person in 15 minutes, or any lock | 2 |
| Privileged changes | A role that requires a second factor assigned, activated or ended; a recovery opened or completed; a platform role changed; a platform-wide switch | 2 (also shown to the society's role managers) |
| Exports | Any full society export | 2 |
| Webhook signatures | Any webhook with an invalid signature, or more than 3 in an hour | 2 |
| Statement attestation | A mismatch, or an attestation overdue | 1 for mismatch, 3 for overdue |

Severity 1 pages the on-call person at any hour (from wave 3, a rota); severity 2 during the day; severity 3 is a daily review item.

## 45.3 Runbooks

Each runbook in `docs/runbooks/` states: symptoms, first checks, fix steps, how to confirm recovery, who to tell. Wave 1 needs at least:

- Payment received but not showing (webhook delay, reconciliation, manual verification).
- Messages not delivering (provider status, template rejection, fallback switch).
- Billing run stuck or wrong (pause, inspect, reverse with entries, never edit).
- Database failover and restore from backup to a point in time.
- Rolling back a release and a migration.
- Suspected data exposure (section 45.4).
- Society onboarding import failures.

## 45.4 Incident management

1. Declare: whoever notices opens an incident channel and names an incident lead.
2. Stabilise: stop the harm first (feature flag off, rollback, block access) before diagnosing.
3. Communicate: affected committees told within the time promised in their contract; status page updated.
4. Data incidents: preserve logs, assess what data and whose; follow the DPDP breach plan and legal advice on notification.
5. Review: within 5 working days, a blameless write-up with causes and follow-up tasks tracked to completion.

## 45.5 Support tooling

- Support console (PLT-09) shows a society's recent requests, jobs, messages and errors by request id, with consented access.
- Every error message shown to users includes a short reference that support can search.
