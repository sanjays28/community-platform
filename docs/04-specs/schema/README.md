# Database schema specs

| File | Content | Status |
| --- | --- | --- |
| `wave-1-schema.sql` | Complete wave 1 DDL: platform, core kernel, residents, finance, communication, helpdesk, analytics, row-level security, integrity constraints, and the security section (roles, grants, role-targeted policies, `xt` lookup functions; ADR-0008) | Draft; applied as the `migrator` role to PostgreSQL 16.15 on 2026-11-12 |
| `schema-checks.sql` | Reference behaviour checks (57) for isolation, lookups, workers, sign-up, narrowed privileges, append-only, reversals, maker-checker, webhooks, idempotency, recovery and context hygiene | Reference only; 57 of 57 passed on 2026-11-12, after only the documented infrastructure step. Port into backend tests in W1-S5-02 |

## How it was checked

The file was applied to an empty PostgreSQL 16 database and these behaviours were confirmed:

1. A balanced journal entry commits; an unbalanced one is rejected at commit (`fin_journal_balanced` trigger).
2. With `app.society_id` set to another society, `select` returns no rows of the first society, and `insert` of a row for the first society fails with a row-level security error.
3. `update` on `fin_journal_line` fails (append-only trigger).

After the security update (ADR-0008, ADR-0009, FD-5), the whole file was applied again as the `migrator` role (not a superuser) to an empty database, and the checks in `schema-checks.sql` passed (97 after block administration, ADR-0010) (after the targeted review, applied after only the documented infrastructure step). The role block at the start of the SECURITY section is an infrastructure step, run once by the database administrator.

**This proves the specification is consistent, not that the product is secure.** Nothing is implemented until the migrations and backend tests exist and pass in CI.

Repeat these checks as automated tests in `backend/tests/isolation/` and `backend/app/modules/fin/tests/test_invariants.py`.

## How to use it

1. Do not paste the whole file into one migration. Create Alembic revisions module by module in the wave 1 sprint order (`docs/05-delivery/backlog/wave-1.md`): core and platform first, then residents, then finance, then communication and helpdesk.
2. SQLAlchemy models must match this DDL exactly. The CI step `make schema-diff` compares the migrated database with this file (tool: `migra` or `pg_dump --schema-only` diff) and fails on unexplained differences.
3. Any change to a table here is a pull request that updates this file, the models and a migration together, following expand then contract (`docs/03-engineering/40-database-design.md` section 40.5).
4. The `do $$ ... $$` block that applies row-level security must run after every migration that adds a table with `society_id` (wrap it in a reusable migration helper `apply_tenant_policies()`). The grant-class block runs after every migration too (`apply_grants()`), and every new append-only table calls `core_apply_append_only()`.
5. Roles, grants, role-targeted policies and the `xt` lookup functions follow ADR-0008. A new cross-tenant need is a change to ADR-0008 first.
6. Partitions created later (monthly) get no grants and must receive the `append_only_truncate` trigger when their parent is append-only.

## Conventions (summary of ADR-0001 and BRD section 40)

- Table names `<module>_<entity>`; `id uuid` (UUIDv7) primary keys; `unique (society_id, id)` and composite foreign keys.
- Money in `bigint` paise; rates in integer basis points or paise per unit.
- Status columns are `text` with `check` constraints listing the states in `../state-machines.md`.
- Ledger tables, evidence, allocations, approvals and audit events are append-only, enforced by triggers for every role (including `TRUNCATE`); receipts may only gain `voided_by_entry_id` and `pdf_file_id` once.
- Platform tables without `society_id`: `plt_user`, `plt_otp_challenge`, `plt_session`, `plt_mfa_recovery_code`, `plt_organization`, `plt_capability`, `plt_platform_feature`. Identity tables are reached through the `app_auth` role; `plt_user` is readable by `app_user` only for the user and members of the current society (ADR-0008 section 4.3).
