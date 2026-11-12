# 30. Non-functional requirements (NFR)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 30. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

Targets are proposals to be validated in pilot. Gate targets apply from wave 3; other targets apply from wave 1.

| ID | Area | Requirement | Target |
| --- | --- | --- | --- |
| NFR-01 | Availability: core | Billing, payments, tickets, notices | 99.5 percent monthly |
| NFR-02 | Availability: gate | Visitor approval, QR verification, entry log | 99.9 percent monthly, with offline fallback |
| NFR-03 | Latency: interactive | Typical page or API read | 95th percentile under 500 ms; heavy reports under 5 s |
| NFR-04 | Latency: gate approval | Request to resident notification | 95th percentile under 5 s |
| NFR-05 | Latency: gate decision | Resident tap to guard screen | 95th percentile under 2 s |
| NFR-06 | Scale | Per platform design point | 2,000 societies and 400,000 units without re-architecture; 10 times with sharding or read replicas |
| NFR-07 | Concurrency | Billing day and festival peak | 20 times normal write rate for one hour without errors |
| NFR-08 | Durability | Financial and audit data | No loss of acknowledged writes; point-in-time recovery to any second in the last 7 days |
| NFR-09 | Backup and recovery | Full backup daily, restore tested monthly | Recovery point objective 5 minutes, recovery time objective 4 hours for core, 1 hour for gate |
| NFR-10 | Security: access | Authentication and authorisation | Role checks on every request; multi-factor for committee and platform staff |
| NFR-11 | Security: tenancy | Cross-society isolation | Enforced in the database; isolation tests are a release gate |
| NFR-12 | Security: data | Encryption | In transit and at rest; field-level encryption for identity documents; secrets in a vault |
| NFR-13 | Security: assurance | Testing | Dependency scanning on every build; annual external penetration test; threat model per module |
| NFR-14 | Privacy | DPDP alignment | Consent records, purpose limits, access, correction and erasure workflow, breach process, data residency in India |
| NFR-15 | Auditability | Business actions | Complete, tamper-evident audit trail for money, access and configuration |
| NFR-16 | Observability | Logs, metrics, traces | Trace from user report to request, job and message; alerts on error budgets |
| NFR-17 | Usability | Task time | New resident pays first bill within 3 minutes of opening the link; guard logs a walk-in within 20 seconds |
| NFR-18 | Accessibility | Standards | Meets WCAG 2.1 AA for web; large-text and voice support in mobile apps |
| NFR-19 | Device support | Mobile | Android 8 and above on 2 GB devices; iOS two latest major versions; app size under 50 MB |
| NFR-20 | Network resilience | Weak connectivity | Resident app usable on 3G; guard app fully usable offline for core entry flows |
| NFR-21 | Localisation | Languages | Interface in 8 languages by wave 3; right-to-left not required |
| NFR-22 | Maintainability | Code health | Module boundaries enforced by automated checks; migration tests; documented runbooks |
| NFR-23 | Deployability | Release | Automated pipeline, zero-downtime migrations, rollback in under 15 minutes |
| NFR-24 | Cost | Infrastructure per society | Within the unit economics in section 5; monitored monthly |
| NFR-25 | Data portability | Exit | Full export in open formats within 7 days of request |
| NFR-26 | Compliance evidence | Audits | Ability to produce access, change and incident logs for customers on request |
| NFR-27 | Message reliability | Delivery | Each notification attempted at least once, no duplicates on retry, status tracked |
| NFR-28 | Time accuracy | Clocks | Server time synchronised; guard devices warn when device time is wrong |

> **Clarifications (12 November 2026):** NFR-10 is made precise by ADR-0009 section 1. "Committee" means any member whose roles hold a capability with scope `Y` outside the resident baseline, which covers the president, secretary, treasurer, manager, committee member, auditor and custom roles with equivalent privileges (founder decision D-16). NFR-11 is implemented through ADR-0008. NFR-14 "data residency in India" applies to the production database, files and backups; limited processing by listed sub-processors outside India is an open legal question (`docs/07-security-compliance/legal-and-compliance-checklist.md` item 19).

## 30.1 Gate service continuity

| Failure | Behaviour |
| --- | --- |
| Internet down at the gate | Guard app uses cached residents, passes and rules; entries queue and sync later; the resident is called by phone if telephony works |
| Platform outage | Guards fall back to a printed or exported cached list and a paper register; entries are keyed in after recovery |
| Messaging provider down | Push and phone call replace WhatsApp; failures are shown to the guard |
| Guard device lost | Remote sign-out and wipe of cached data; second device takes over the gate |
| Power cut | Gate tablet and router on a backup supply; the society is told to provide this as a deployment condition |

## 30.2 Capacity planning notes

The 2,000 societies and 400,000 units design point is a planning figure for the first two years, not a forecast. Visitor entries are the largest write source, assumed at 10 to 30 per unit per month until pilots measure it, so entries are partitioned by month from the first gate release.
