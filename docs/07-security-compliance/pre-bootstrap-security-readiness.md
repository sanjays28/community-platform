# Pre-bootstrap security readiness report

Date: 12 November 2026 (final, after the targeted review). Scope: is the documentation blueprint secure and internally consistent enough to start Phase 0 (`docs/05-delivery/phase-0-bootstrap.md`)? Inputs:

- `docs/09-discussions/2026-11-12-pre-bootstrap-security-audit.md` (sections 16 and 17);
- ADR-0008 (section 7);
- ADR-0009 (sections 1, 4 and 5);
- the updated specifications.

> **Nothing in this report is an implemented control.** No product code, migration or infrastructure exists. "Specified" means written and checked for consistency. "Schema-tested" means the reference DDL behaved as specified on a throwaway PostgreSQL 16 database. Only a passing test in CI will mean "implemented".

## 1. Verdict

**Ready for Phase 0, subject to the founder approvals in section 5.** The targeted review found and corrected five design defects (section 2). No open security question blocks Phase 0. Phase 0 builds the skeleton, CI, the gstack setup and mocks. It handles no real data and implements none of the sensitive components; those are gated to their own tickets with independent human review.

## 2. Defects found in the targeted review, and corrections

| # | Area | Defect | Correction | Evidence |
| --- | --- | --- | --- | --- |
| 1 | ADR-0008 migration model | The schema could not be applied as `migrator` after the documented infrastructure step (no database `CREATE`, no `public` ownership). The earlier harness hid this | Infrastructure block completed; `PUBLIC` loses `TEMP` and `CONNECT` | Applied with the documented step only: 0 errors |
| 2 | ADR-0008 privileges | Grants were broader than the ADR in nine places: webhook payloads readable by the API; tenant writes to platform invoices, subscriptions, owner overrides and society status; platform self-activation of support access; worker inserts without context; policies applying to every role; future `xt` functions executable by `PUBLIC` | Privileges narrowed only (ADR-0008 sections 3.2 and 7) | Checks G1 to G13 |
| 3 | Webhooks | Verification was assigned to the API, which cannot read gateway secrets or run the merchant lookup | Verification by the payment worker; the API stores events and cannot read them back (D-61, AT-FIN-36, T23) | Check G1 |
| 4 | ADR-0009 refresh tokens | The 10-second grace returned the newer token pair on reuse, so a thief replaying a stolen token in that window would get it | A rotated token never yields tokens; one benign race gets 409; any other reuse revokes the family; clients refresh one at a time (ADR-0009 section 5, AT-PLT-18, T27) | Specified |
| 5 | ADR-0009 recovery | Documents plus a single platform admin, or one officer plus a platform check against records that officer controls, could move privileges to a new account | Risk levels; member attestations; documents and email never sufficient; identity matched to records as of 30 days earlier; the platform cannot complete a case; small-society fallback (ADR-0009 section 4, AT-PLT-27, R-17, T25, T28) | Checks G8, G8b, G13, G13b |

The MFA scope decision is recorded as D-16. It matches ADR-0009 section 1 exactly, so no document changed meaning.

## 3. Consistency status

| Area | Status |
| --- | --- |
| Schema against ADR-0008 (roles, grants, membership, lookup permissions, migration model) | Consistent; 97 of 97 checks (after block administration, ADR-0010) |
| API contract against ADR-0009 and the capability matrix | Consistent; 274 operations regenerated (255 plus 19 for ADR-0010) from the generator; no capability or feature changed on any operation that existed before this work |
| Acceptance tests and threat model | AT-PLT-17 to AT-PLT-27 and AT-FIN-34 to AT-FIN-38; threats T21 to T28 |
| Backlog | Every control assigned to its existing milestone (W1-S0-09, W1-S5-01 to W1-S5-06, W1-S6-04, W1-S6-06, W1-S6-09, W1-S6-13, W1-S7-01, W1-S10-02, W1-S11-07, W1-S15-01, W1-S15-02, W1-S15-05) |
| Gstack workflow and CLAUDE.md | Security steps and review requirements in place |

## 4. Validation run (final)

| Check | Result |
| --- | --- |
| `generate_api_spec.py` reproduces the committed `openapi.yaml` and `endpoint-catalogue.md` byte for byte | Pass |
| `validate_config.py config --openapi openapi.yaml` | Pass |
| Cross-references (capabilities, AT IDs, threat IDs, operation IDs, ADR links) | Pass |
| Schema applied as `migrator` after only the documented infrastructure step (PostgreSQL 16.15) | Pass, 0 errors |
| `schema-checks.sql` | 57 of 57 pass |
| All 55 Mermaid diagrams parse; D-61 re-rendered | Pass |
| `python3 tools/docs-site/check_docs.py` | Pass |
| `mkdocs build --strict` | Pass |
| Redocly lint | Not run here (it needs a package download); runs in CI from W1-S0-02 |

## 5. Remaining founder approvals

1. **D-15:** final acceptance of ADR-0008. After that, change its status line to Accepted.
2. **D-17:** accept the corrections from the targeted review: narrowed privileges and worker-side webhook verification (ADR-0008 section 7); refresh tokens never issued on reuse (ADR-0009 section 5); the hardened recovery design (ADR-0009 section 4).
3. **Approve the Draft specifications** at Phase 0 step 8: capability matrix, threat model, schema, contract.
4. **Phase 0 authorisation** itself (separate, as you said).

These are not approvals, but they have later gates:

| Item | Gate |
| --- | --- |
| D-14 thresholds with the chartered accountant | Before W1-S11 |
| OQ-21 Razorpay webhook secrets | Before W1-S10-02 |
| OQ-22 gstack security skill name | Phase 0 step 3 |
| Legal checklist items 6, 7, 17 to 20 | Before the pilot |
| External penetration test | Before any real resident data |

## 6. Accepted residual risks (unchanged unless noted)

- Collusion of officers, or a committee acting against its residents, is made visible, not prevented.
- A single refresh-token replay inside the 10-second window is recorded but not revoked; it yields no access (new).
- Add-on prices recorded at trial start are checked nightly rather than enforced by grants (new; ADR-0008 section 3.2).
- A holder of a pay or invitation token learns which society it belongs to.
- Recovery for very small or new societies is deliberately slow: 7-day cooling-off and outside documents (new).
