# 46. Building with AI coding assistants

> **Updated:** the project runs on gstack skills; see `docs/05-delivery/gstack-operating-model.md`. The rules file below is superseded by the root `CLAUDE.md`. Prompt templates and the review checklist here remain valid.

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 46. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

This section is how the founder, and anyone else, should use AI assistants (Claude Code or similar) to build CommunityOS safely. The assistant is fast but does not remember earlier sessions and can produce plausible code that breaks a rule. The defence is fixed rules, small tasks, tests first and human review.

## 46.1 The repository rules file (`CLAUDE.md`)

Keep this file at the root of the repository. AI assistants read it at the start of every session.

```text
# CommunityOS rules for AI assistants

No regression and no breaking change is allowed.

Product reference: the BRD/PRD (sections 1 to 36) and engineering blueprint (sections 37 to 47).
Always name the requirement ID you are implementing (for example FIN-04).

Backend
- Python, FastAPI, SQLAlchemy 2 async, Alembic, PostgreSQL. Follow the module layout in section 38.2.
- Routers are thin. Business rules live in service.py. Repositories touch only their own module's tables.
- A module never imports another module's models or repository. Use its service functions or events.
- Money is integer paise (bigint). Never float. Ledger postings are append-only; corrections are reversals.
- Every society table has society_id and a row-level security policy. Never disable or bypass RLS.
- Every endpoint declares a capability with require(...). Maker-checker rules stay in services.
- Money and messaging endpoints accept an Idempotency-Key.
- External calls only from jobs, through integration interfaces.
- Errors use the shared error format and codes module.object.reason.
- Never log personal data, tokens or secrets.

Database
- New tables follow section 40.1. Migrations are expand-then-contract. No destructive change in one step.

Frontend
- Use the generated api-client only. Regenerate after backend changes. Never hand-write API types.
- TanStack Query for server data, React Hook Form with Zod for forms, components from packages/ui.
- All text via i18n keys. Format money with formatPaise and dates with the society time zone.

Tests
- Write or update tests first. Name tests after the requirement and rule.
- Run lint, type checks and the full test suite before saying a task is done. Report the results.

Never
- Change existing public API fields, migrations already merged, or tests to make them pass, without saying so explicitly.
- Add a new library without stating why and asking first.
- Touch auth, tenancy, permissions, FIN or infra without flagging the change for specialist review.
```

## 46.2 How to break work into tasks

- One task = one requirement or one part of it (for example "FIN-04 preview endpoint only"). Small tasks are easier to review and roll back.
- Order inside a feature: database migration, then service with tests, then endpoint with tests, then regenerate the client, then web screen, then mobile screen.
- Start each session by asking the assistant to read the relevant module section, sections 38 to 41 and `CLAUDE.md`, and to restate the plan before writing code.
- End each session with a commit that names the requirement ID and a short summary.

## 46.3 Prompt templates

**New feature or endpoint**

```text
Task: implement <REQUIREMENT ID> <short name>, part: <which part>.
No regression and no breaking change is allowed.

Context to read first: CLAUDE.md, BRD/PRD section <module section number> (requirement table, user stories,
business rules), engineering sections 38, 39, 40 (and 41 if UI).

Do, in this order:
1. Restate the business rules and acceptance criteria you will implement. Ask me if anything is unclear.
2. Write the tests first, named after the requirement ID.
3. Add the migration (expand only) and models, following section 40.1.
4. Implement repository, service (rules, transaction, audit, outbox event), schemas and router.
5. Run lint, type checks and all tests. Show me the results.
6. List every file you changed and anything you were unsure about.

Do not change existing endpoints, fields or merged migrations.
```

**Screen (web or mobile)**

```text
Task: build the <screen name> screen for <REQUIREMENT ID> in <web admin | web resident | resident app | guard app>.
No regression and no breaking change is allowed.

Read first: CLAUDE.md, BRD/PRD section <n> key screens and user stories, engineering section 41.
Use only the generated api-client and components from packages/ui.
Include loading, empty, error and permission-denied states. All text through i18n keys (English values now).
Add component tests and, if it is part of a section 26 journey, update the Playwright test.
Show me the test results and a list of changed files.
```

**Bug fix**

```text
Bug: <what happens>, expected: <what should happen>, steps: <how to reproduce>, request id: <if known>.
No regression and no breaking change is allowed.

1. Write a failing test that reproduces the bug.
2. Find the root cause and explain it to me in plain language before changing code.
3. Fix with the smallest change. Do not refactor unrelated code.
4. Run the full test suite and show results.
```

**Database change**

```text
Task: <describe change> for <REQUIREMENT ID>.
No regression and no breaking change is allowed.
Follow section 40.5 expand-then-contract. Write the migration for the expand step only, with a batched
backfill if needed, and the downgrade. Explain locking impact on large tables. Add the RLS policy for any
new society table and confirm the RLS coverage test passes.
```

**Review request (ask a second AI session to review)**

```text
Review this change against CLAUDE.md and sections 38 to 44 of the blueprint.
No regression and no breaking change is allowed.
Check especially: tenant isolation, permissions, money handling in paise, idempotency, audit events,
breaking API changes, missing tests for acceptance criteria, personal data in logs.
List problems by severity with file and line. Do not rewrite the code.
```

## 46.4 Review checklist for the founder

Use this even without backend expertise; each item can be checked by reading the diff and test output.

| Check | How to verify |
| --- | --- |
| Tests were written and pass | Test output shown; new test names include the requirement ID |
| The task did not grow | Changed files match the task; no unrelated refactors |
| No breaking API change | Contract check in CI is green; no field renamed or removed |
| No float money | Search the diff for `float`, `Decimal` on money fields, `parseFloat` |
| Every new table has `society_id` and RLS | RLS coverage test green |
| Every new endpoint has `require(` | Endpoint permission test green |
| No secrets or personal data in logs | Search the diff for `print(`, `logger.` with names or phones |
| No new library without reason | `pyproject.toml` and `package.json` changes explained |
| Sensitive area flagged | Changes in auth, tenancy, permissions, FIN or infra sent to the specialist reviewer |

## 46.5 What not to delegate fully

- Final approval of ledger, payment, tenancy, authentication and infrastructure changes (specialist review, section 37.4).
- Legal wording, consent text and tax logic (lawyer or chartered accountant).
- Production data access and incident decisions.
