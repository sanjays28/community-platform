# Definition of ready and definition of done

## Ready (a ticket may start only when all are true)

1. It names its requirement IDs, spec files, screen IDs and acceptance test IDs.
2. Every referenced spec is Approved in `docs/04-specs/README.md` (finance specs reviewed by a chartered accountant).
3. The API operations it needs exist in `openapi.yaml`, or the ticket itself is the contract change.
4. Tickets it depends on are Done.
5. It is sized S or M; larger work is split.
6. Open questions that block it (`docs/02-business/35-open-questions-decisions.md`) are answered or explicitly deferred with a recorded assumption.
7. Its security contract is known: the trust boundaries it crosses, the capabilities, `x-scope` and `x-step-up` of its operations, the threat-model rows that apply, and the security acceptance tests (AT IDs). A missing security rule is a spec question, never an invention.

## Done (a ticket is complete only when all are true)

1. All acceptance criteria and acceptance tests referenced by the ticket pass in CI, with test names containing the IDs.
2. Lint, type checks and the full test suite pass; no skipped tests added. Config check and brand lint pass: no product name, domain or raw colour in code (ADR-0005). New features are in `features.json` and their endpoints call `require_feature` with an "off" test (ADR-0007).
3. Code follows `CLAUDE.md` and engineering sections 38 to 41; module boundaries check passes.
4. Permissions, audit events, notifications and translations required by the spec are present.
5. OpenAPI regenerated and unchanged except for intended, approved changes; no breaking change inside v1.
6. Migrations are expand-only, tested on a copy of the previous schema, and match `wave-1-schema.sql`.
7. Screens have loading, empty, error and permission states; `/design-review` done; axe passes.
8. `/review` done. For sensitive paths, `/cso --diff` done and its findings resolved or recorded. For the critical components in `gstack-operating-model.md` section 5, the independent human reviewer approved before merge.
8a. Security suites green: isolation, own-record, capability, step-up and feature-off suites; database security checks when migrations changed; Semgrep, dependency audit and gitleaks clean. Writing a control in a spec or the schema does not count as done: only its passing test does. For block scope and collection coordination, the generated block suite, the role-ceiling checks and the projection allowlist contract test (AT-RES-03, AT-FIN-39) are green.
9. `/qa` done on dev for user-facing changes.
10. Docs updated where behaviour changed (`/document-release`); changelog entry written in plain language.
11. Feature flag in place if the feature is not ready for all societies.
12. The founder has read the summary and approved the pull request.

No regression and no breaking change is allowed: existing tests must keep passing without being weakened.
