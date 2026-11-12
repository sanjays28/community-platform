# Release checklist

Used by `/ship` and by the founder before every staging and production release. Copy into the release pull request and tick each line.

## Before tagging

- [ ] All tickets in the release are Done (definition of done).
- [ ] CI green on `main`: lint, types, unit, API, isolation, permission, contract, invariant property tests.
- [ ] OpenAPI diff reviewed: no breaking change inside v1.
- [ ] Migrations: expand-only in this release; contract steps scheduled for a later release; tested against a copy of staging.
- [ ] Security gates (engineering section 43.1) green; dependency audit has no critical issues.
- [ ] Security acceptance tests in this release are green and named (AT-PLT-17 to AT-PLT-26, AT-FIN-34 to AT-FIN-38 as built so far); database security checks pass on the migrated staging database (ADR-0008).
- [ ] `/cso --diff` run on every sensitive change in the release; independent human reviews recorded for the critical components (gstack operating model section 5).
- [ ] Before each wave gate, before the pilot and before paid launch: `/cso` comprehensive run, findings triaged; external penetration test before any real resident data.
- [ ] Sensitive-area changes approved by the specialist reviewer.
- [ ] Changelog and release notes written (`templates/release-notes-template.md`), plain language for committees.
- [ ] Feature flags set for pilot-only features.

## Staging

- [ ] Deployed from the tag; smoke tests pass.
- [ ] E2E journeys pass (E2E-01 to E2E-03 as applicable).
- [ ] `/qa` session on staging with `/browse`; issues triaged.
- [ ] Load test run if the release touches billing, payments, notifications or reports.

## Production

- [ ] Not on the 1st to 10th of the month (billing and payment peak) unless it is a hotfix.
- [ ] Backup and point-in-time recovery confirmed recent.
- [ ] `/careful` mode on for the session.
- [ ] Migrations applied, then rolling deploy; health checks green.
- [ ] Post-deploy checks: sign-in, pay link, webhook received in sandbox order, a report renders, job queue moving, error rate normal for 30 minutes.
- [ ] Rollback plan ready (runbook RB-06).
- [ ] Release notes sent to pilot committees.
