# 43. Security and privacy engineering

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 43. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

A checklist every release must pass. Items marked **Gate** block a release if they fail.

## 43.1 Application security

| Item | Requirement | Gate |
| --- | --- | --- |
| Tenant isolation | Isolation test suite passes; every society table has its forced RLS policy (section 40.3); no application role has `BYPASSRLS`; `xt` functions pinned and granted as listed; partitions not granted (ADR-0008) | Gate |
| Record scope | Own-record suite generated from `x-scope` passes (AT-PLT-20); files follow their owning record (AT-PLT-22) | Gate |
| Block scope | Block-scope suite generated from `x-scope` (`block_or_all`, `block_own_or_all`) passes for every such operation; the role ceiling holds in the service and the database (AT-RES-03, AT-RES-04); collection projections match their allowlist (AT-FIN-39) | Gate |
| Authorisation | Every endpoint declares a capability, a scope and its step-up; automated tests list endpoints without them and fail; invitations cannot grant above the inviter (AT-PLT-21) | Gate |
| Second factor | Members who require it pass TOTP at sign-in and step-up (AT-PLT-17, AT-PLT-05); privileged roles activate only after enrolment and confirmation (ADR-0009) | Gate |
| Input validation | All input through Pydantic or Zod schemas with unknown fields refused; file uploads checked for type, size and malware; XLSX and CSV imports with row, cell and decompressed-size limits and a safe XML parser | Gate |
| Injection | No string-built SQL; ORM or bound parameters only; lint rule flags raw SQL outside approved files | Gate |
| Web protections | CSRF tokens on cookie sessions, strict Content Security Policy, secure headers, CORS limited to own domains | Gate |
| Secrets | No secrets in code or images; secret scanning in CI (gitleaks); rotation documented; only the payment worker's role may read `society/<id>/gateway` secrets | Gate |
| Supply chain | Dependency audit (pip-audit, pnpm audit) and Semgrep with project rules on every pull request; GitHub Actions pinned to commit SHAs with `permissions: contents: read` by default; lockfiles enforced | Gate |
| Dependencies | Automated dependency updates (Dependabot or Renovate); vulnerability scan on every build; critical issues fixed within 7 days | Gate for critical |
| Payment pages | Gateway-hosted checkout only; webhooks verified by signature; amounts always taken from the server, never from the client | Gate |
| Rate limits | On sign-in, OTP, search, exports, message sending | Gate |
| Admin and support access | Multi-factor sign-in; separate console session; consented, time-boxed society access with audit, checked against `ends_at` on every request (PLT-09, AT-PLT-23) | Gate |
| Exports | Full export needs step-up for the action, notifies all role managers, link lives 15 minutes (AT-PLT-24) | Gate |
| Ledger integrity | Append-only including `TRUNCATE`, one reversal per entry, database maker-checker (AT-FIN-34, AT-FIN-35, AT-FIN-37); statement attestation and bank tie-out (AT-FIN-38) | Gate |

## 43.2 Data protection (DPDP)

- **Roles:** the association is the data fiduciary; CommunityOS is the processor under a data processing agreement signed at onboarding.
- **Minimisation:** collect only fields a feature needs; visitor phone numbers and photos optional where the society allows (section 14.4).
- **Encryption:** TLS in transit; database and storage encrypted at rest; identity document numbers and documents encrypted at field level with keys in AWS KMS.
- **Consent ledger:** each consent (purpose, version, time, channel) recorded and withdrawable; features check consent before use.
- **Rights requests:** access, correction and erasure workflow with deadlines tracked (GEN-16); erasure respects legal retention for financial records (section 29.4).
- **Retention jobs:** automatic deletion per section 40.6, with a monthly report.
- **Breach response:** documented plan (section 45.4) including notification duties, with a contact person named.
- **Data residency:** the production database, files and backups stay in India (Mumbai and Hyderabad). Some listed sub-processors (for example error monitoring and messaging) may process limited data outside India; they are named in the public sub-processor list and Sentry data is scrubbed. The legal position is open for the lawyer (`docs/07-security-compliance/legal-and-compliance-checklist.md`).
- **Cyber incident reporting:** the CERT-In Directions of 28 April 2022 require specified incidents to be reported to CERT-In within 6 hours and ICT logs to be kept for 180 days. Treat them as applying until the lawyer confirms otherwise (runbook RB-07).

## 43.3 Infrastructure security

- Database, Redis and workers in private subnets; only the load balancer is public.
- Least-privilege IAM roles per service; no shared administrator keys; access to production through single sign-on with multi-factor and an audit trail.
- S3 buckets private by default with public access blocked at the account level.
- Web application firewall in front of the load balancer with managed rule sets and rate rules.
- Infrastructure changes only through Terraform pull requests, reviewed.

## 43.4 Assurance

- Threat model per module before its build starts (what can go wrong, who could attack, how it is prevented).
- External penetration test before any real resident data (the pilot, W1-S15-05) and once a year after.
- Review model (founder decision FD-3): automated checks and gstack reviews on every change, and independent human review for the critical components listed in `docs/05-delivery/gstack-operating-model.md` section 5, with when each review is required.
