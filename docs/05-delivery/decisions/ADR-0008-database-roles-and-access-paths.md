# ADR-0008: Database roles, grants and cross-tenant access paths

Status: **Accepted in principle** (founder decision FD-2, 12 November 2026; principle reconfirmed on 12 November 2026 after the targeted review in section 7). It becomes Accepted when the founder confirms D-15. Until then, no migration may implement section 4. Related: ADR-0001 (conventions), ADR-0007 (feature control), `docs/03-engineering/39-backend-conventions.md` 39.4, `docs/03-engineering/40-database-design.md` 40.3, `docs/04-specs/schema/wave-1-schema.sql`. Background: `docs/09-discussions/2026-11-12-pre-bootstrap-security-audit.md` (SR-03, SR-04, SR-19, SR-20).

> This ADR is a design. Writing it down does not mean any control exists. Every item counts as **specified, not implemented** until its migration, code and tests pass in CI.

## Context

Every society-owned table has forced row-level security (RLS) keyed on `app.society_id`, and the policy fails closed when the context is missing. That keeps one society's request inside its own data. However, some legitimate work does not start inside one society:

- workers claiming queued jobs;
- the outbox dispatcher;
- webhook processing;
- public pay links;
- invitation tokens;
- the platform owner console;
- nightly checks.

The schema defined no database roles beyond comments and no grants. Its append-only `revoke` was commented out. Without a written answer, the usual shortcut is a role with `BYPASSRLS` or a connection as the table owner, and one bug in such code exposes every society.

## Decision

1. **No application role ever has `BYPASSRLS` or superuser rights, owns a table, or can create objects.** A CI test fails the build if any role other than the cloud provider's administrative roles has `rolbypassrls` or `rolsuper`.
2. **Separate database roles, each used by one part of the code** (section 3). The API process holds three connection pools (`app_user`, `app_auth`, `app_platform`). Workers hold one (`app_worker`).
3. **Cross-tenant reads happen in only two narrow, written-down ways:**
   - **Role-targeted RLS policies** on named system tables (job queue, outbox, the society list for schedulers and the platform console). The list is closed.
   - **Lookup functions** (`SECURITY DEFINER`) in a dedicated schema `xt`. Each one returns the minimum needed, usually only a `society_id`, from an exact match on a secret or provider identifier. After the lookup, the code sets `app.society_id` with `SET LOCAL` and continues under normal RLS.
4. **Grants are written in the schema file**, not left to defaults. Append-only tables give the application `SELECT` and `INSERT` only, and database triggers enforce immutability, including a `TRUNCATE` guard.
5. **Tenant context is set only with `SET LOCAL` or `set_config(..., true)`**, inside the transaction. Session-level `SET` is banned by lint and by a test (AT-PLT-25).
6. **Partitions are never granted to application roles.** Access goes through the partitioned parent, which carries the policy.

## 3. Roles

| Role | Login | Used by | May do | May never |
| --- | --- | --- | --- | --- |
| `migrator` | Yes (CI deploy step only) | Alembic | Own schemas, tables and functions; create policies; run retention jobs that drop partitions | Be used by the API or workers. It is subject to forced RLS like everyone else |
| `app_user` | Yes | API, society routes and public routes | DML on tenant tables under `app.society_id`; `SELECT` and `INSERT` only on append-only tables; `EXECUTE` on the listed `xt` functions; `INSERT` only on `core_inbound_event` | Read identity tables beyond the policy in section 4.3; read or write platform tables except through its policies; `DELETE` anywhere (archive and pseudonymise instead) |
| `app_auth` | Yes | API `core/auth` only (OTP, sessions, MFA, recovery codes) | All DML on `plt_user`, `plt_session`, `plt_otp_challenge`, `plt_mfa_recovery_code` | Touch tenant tables |
| `app_platform` | Yes | API platform routes (`/v1/platform/*`, owner console S-04 to S-07, support search S-01 to S-03) | Platform tables. Role-targeted policies on: `plt_society` (read and update, never insert), `plt_society_feature`, `plt_subscription`, `plt_subscription_addon`, `plt_feature_request`, `plt_platform_invoice`, `plt_support_grant` (request and end only, never activate), `plt_recovery_request` (verify and approve, never complete). Insert-only on `core_audit_event` and `core_outbox`. Job metadata columns for the request trace (S-03). Read of `plt_user` for support search | Read society data. Support reads society data only through society routes as `app_user`, inside an approved support grant, under that society's context |
| `app_worker` | Yes | Job runner, outbox dispatcher, schedulers, the payment worker | The same tenant DML as `app_user` under context. Role-targeted read and claim (update) on `core_job` and `core_outbox` for all societies; new jobs and events only under a society's context. Read of the society list. Read and update of `core_inbound_event` (verifying gateway webhooks) | Read tenant data without first setting `app.society_id` from the job row |
| `xt_lookup` | No | Owns the `xt` functions | `SELECT` on the exact columns each function needs, through role-targeted `SELECT` policies | Log in; own tables; write anything |
| `readonly_report` | Yes (wave 2) | Read replica reports | `SELECT` under context | Write |

### 3.1 Production migration model

1. **Infrastructure step,** run once per database by the administrator (Terraform with the RDS master user, through break-glass). It is the role block at the start of the schema's SECURITY section:
   - create the roles;
   - give `migrator` membership in `xt_lookup` (with `SET`, without `INHERIT`);
   - revoke everything on the database from `PUBLIC`, so no role gets `TEMP` or `CREATE` by default;
   - grant `CONNECT` and `CREATE` on the database to `migrator`, and `CONNECT` only to the application roles;
   - hand ownership of schema `public` to `migrator`.

   Passwords come from Secrets Manager and are never written in a file.
2. **Migrations** run only as `migrator`, only from the deploy pipeline. Every migration that adds a table runs `apply_tenant_policies()` and `apply_grants()`. Every new append-only table calls `core_apply_append_only()`. Every new `xt` function is created after `SET ROLE xt_lookup`, so the default privileges of `xt_lookup` keep `PUBLIC` from executing it.
3. **Verified on 12 November 2026:** the schema applies as `migrator` after only the documented infrastructure step, with no extra grants. Before this review it did not: the step lacked the database `CREATE` grant and the `public` schema ownership.

### 3.2 Tables with narrower grants than their class

| Table | `app_user` | `app_worker` | Why |
| --- | --- | --- | --- |
| `core_inbound_event` (no `society_id`, no RLS) | `INSERT` only | `SELECT`, `UPDATE` | Webhook payloads of every society must not be readable by the API |
| `plt_platform_invoice` | `SELECT` | `SELECT`, `INSERT`, `UPDATE` | A society reads its platform invoices and never writes them |
| `plt_subscription` | `SELECT`; `INSERT` of a trial only | `SELECT`, `INSERT`, `UPDATE` | A society cannot change its plan, price or status |
| `plt_support_grant` | `SELECT`, `UPDATE` (approve, decline, revoke) | `SELECT`, `UPDATE` (expiry) | The society never creates grants. The platform requests and ends them but cannot activate them. The window equals the approved minutes (check constraint) |
| `plt_society_feature` | Committee scope only (restrictive policy) | Default | Owner overrides are platform-only (ADR-0007) |
| `plt_society` | Profile columns only | Default | A society cannot change its status, type or organisation |
| `fin_collection_followup` (ADR-0010) | `SELECT`, `INSERT` (append-only) | `SELECT`, `DELETE` | The only table where the worker may delete: rows older than 24 months (decision C6). A trigger refuses every other delete and every update, for every role |

**Accepted residual:** `plt_subscription_addon` keeps the default class, so a society starting a trial records the add-on price through the service. A nightly platform check compares recorded add-on prices with the catalogue and alerts on any difference.

## 4. Access paths

### 4.1 System paths (closed list)

| Path | Mechanism | Returns or allows |
| --- | --- | --- |
| Worker claims the next job | `app_worker` policy `worker_queue` on `core_job` | Rows of every society. The handler then sets `app.society_id` from the row and asserts every row it reads or writes has that `society_id` (AT-PLT-26) |
| Outbox dispatch | `app_worker` policy on `core_outbox` | As above |
| Scheduler lists societies (reminders, late fees, invariants, retention) | `app_worker` `SELECT (id, status)` on `plt_society` through policy `worker_society_list` | Ids and status only; one transaction per society afterwards |
| Public pay link (`/pay/{token}`) | `xt.society_for_pay_token(token_hash)` | `society_id` |
| Gateway webhook received | The API (`app_user`) stores the raw event with `signature_valid` empty and answers quickly. It cannot read the event back, and it holds no gateway secret | n/a |
| Gateway webhook verified | The payment worker (`app_worker`) resolves the merchant with `xt.gateway_account_for_merchant` or the order with `xt.society_for_provider_order`, reads that society's secret (its IAM role alone may), verifies the signature, sets `signature_valid`, then processes under that society's context. Platform-level secrets (WhatsApp) may be verified at receipt | `society_id`, `gateway_account_id` |
| Join with an invitation | `xt.society_for_invitation(token_hash)` | `society_id` |
| Sign-up creates a society | No lookup. The API generates the id, sets `app.society_id` to it, then inserts; policy `society_self` allows it | n/a |
| `/me` lists the user's societies | Policy `own_memberships` on `plt_membership`: `user_id = app.user_id` | Own membership rows in every society; capabilities are then computed per society under that society's context |
| Platform default templates | Policy `platform_defaults_read` on `com_template` where `society_id is null`, for `app_user` and `app_worker` | Read only |
| Support request trace (S-03, GEN-19) | `app_platform` reads metadata columns of `core_job` (never `payload`) | Job status, kind, attempts, errors |
| Platform recovery cases | `app_platform` inserts and updates `plt_recovery_request` (verification and approval columns). A restrictive policy stops it setting `completed`; completion runs as a job in the society's context (ADR-0009 section 4) | n/a |
| Platform events, audit and files with no society | `app_platform` policies with `society_id is null` | Platform rows only |

Any new cross-tenant need is a change to this ADR, reviewed like a migration.

### 4.2 Lookup function rules (`xt` schema)

1. The functions are owned by `xt_lookup` (`NOLOGIN`, `NOBYPASSRLS`). That role has `CREATE` and `USAGE` on schema `xt` only, plus column-level `SELECT` on the columns the function reads, plus a role-targeted `SELECT` policy on that table.
2. Every function declares `SECURITY DEFINER`, `STABLE` and `SET search_path = pg_catalog, pg_temp`, and schema-qualifies every object (`public.fin_payment_order`). It has no dynamic SQL.
3. `EXECUTE` is revoked from `PUBLIC` by default privileges and on the schema. Each function is granted to exactly the roles listed in 4.1.
4. Inputs are exact matches on a hash or a provider identifier. No `LIKE`, no ranges, no lists. A miss returns `NULL`, never an error that reveals existence.
5. Outputs are ids only. No personal data, no amounts.
6. Callers rate-limit the public paths (pay links and invitations: per IP and per token prefix), as the threat model already requires (T14).

### 4.3 Identity tables

`plt_user` gets RLS for `app_user`. A row is visible when `id = app.user_id`, or when that user holds a membership in `app.society_id` (member lists, names on records). `app_user` may update only `display_name`, `preferred_language` and `email` of its own row. Sessions, OTP challenges and recovery codes are invisible to `app_user`. Only `app_auth` reaches them. Identity tables carry no `society_id`, so the tenant loop does not touch them.

### 4.4 Append-only and immutability (database-enforced)

| Table | Rule |
| --- | --- |
| `fin_journal_entry`, `fin_journal_line`, `fin_evidence`, `fin_payment_allocation`, `core_approval`, `core_audit_event` (and each partition) | No `UPDATE`, `DELETE` or `TRUNCATE`, by trigger, for every role including the owner. The application has `SELECT` and `INSERT` only |
| `fin_receipt` | Only `voided_by_entry_id` may change, and only from empty to a value |
| Reversals | One reversal per journal entry and per allocation (unique indexes) |

## 5. Consequences

- **Positive:** one bug in a worker, console or public route can no longer read every society. The cross-tenant surface is a short list that tests can enumerate. Audit and approval trails are protected in the database, not only by code.
- **Negative:** three pools in the API and one in workers; more grants to maintain; every new table needs its grant class. Mitigation: grants are generated by a helper in the first migration (`apply_grants()`, run after every migration like `apply_tenant_policies()`), and the grant test lists every table and its class.
- **Not chosen:** a single `app_system` role with `BYPASSRLS` for workers and the console (simpler, but it removes RLS from exactly the code that runs unattended).
- **Not chosen:** moving all cross-tenant logic into SQL functions (business rules would leave Python, where the tests and reviews are).

## 6. SECURITY DEFINER review (FD-2 condition)

Done on 12 November 2026 against PostgreSQL 16.15 in a throwaway local cluster (not a project database). Each claim below was observed, not assumed.

| # | Question | Finding | Consequence for the design |
| --- | --- | --- | --- |
| 1 | Does a SECURITY DEFINER function owned by the table owner bypass RLS? | **No.** With `FORCE ROW LEVEL SECURITY`, the owner (`migrator`) saw 0 rows without context, and a definer function it owned returned `NULL`. PostgreSQL documents that superusers and `BYPASSRLS` roles always bypass RLS, while owners bypass it unless `FORCE` is set | Lookups need a separate owner (`xt_lookup`) with a role-targeted policy. Our `FORCE` setting protects us from owner-owned shortcuts too |
| 2 | Ownership | `ALTER FUNCTION ... OWNER TO xt_lookup` failed until the caller could `SET ROLE xt_lookup` **and** `xt_lookup` had `CREATE` on the function's schema | Functions live in a dedicated schema `xt` where `xt_lookup` alone has `CREATE`; nothing else lives there. `migrator` gets membership in `xt_lookup` with `SET` and without `INHERIT` |
| 3 | Can a definer function read more than intended? | A function owned by `xt_lookup` that selected an ungranted column (`phone`) failed with "permission denied". The granted-column function returned only `society_id` | Column-level grants are a second boundary inside the function owner |
| 4 | `search_path` hijack | With the caller's path set to `pg_temp, public` and a readable temporary table named like the real one, an **unpinned, unqualified** definer function returned the attacker's row. The pinned, qualified function returned the real one | Rule 4.2.2 is mandatory. A CI query checks `pg_proc.proconfig` for every `prosecdef` function |
| 5 | `EXECUTE` defaults | After `ALTER DEFAULT PRIVILEGES ... REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC`, callers got "permission denied" until granted | Default privileges plus explicit grants; the CI test lists every `xt` function and its grantees |
| 6 | Leakage through the lookup | An exact token hash returned that token's society, an unknown hash returned `NULL`, and direct table reads by `app_user` still returned 0 rows | The token is the entitlement. Hashes are 128-bit random secrets (T14), so guessing is not practical. Rate limits stay on the public route |
| 7 | Role-targeted queue policy | `app_worker` saw jobs of both societies; `app_user` inserting a job for another society was rejected by RLS; `app_worker` had no grant on tenant tables it did not need | Matches 4.1 |
| 8 | Partitions | Direct `SELECT` on a partition without a grant was denied. **With** a grant and no partition policy, it returned another society's row | Section 2, decision 6 is mandatory; the RLS coverage test includes partitions |
| 9 | Session `SET` | `set_config('app.society_id', x, false)` was still set in the next transaction on the same connection; `SET LOCAL` was cleared at commit | Decision 5; AT-PLT-25 |
| 10 | `TRUNCATE` | Row triggers and RLS do not cover `TRUNCATE` (PostgreSQL documents that whole-table operations are not subject to row security). A statement-level `BEFORE TRUNCATE` trigger stopped even the owner, and `app_user` without the privilege was denied | Guard triggers plus no `TRUNCATE` grant |

**Tests that must exist before the first migration that uses section 4** (AT-PLT-26 and the grant test):

1. No role except the provider's administrative roles has `BYPASSRLS` or superuser.
2. Every `SECURITY DEFINER` function is in schema `xt`, is owned by `xt_lookup`, and has `search_path=pg_catalog, pg_temp` in `proconfig`.
3. `EXECUTE` grants on `xt` functions match the list in 4.1 exactly.
4. For every `xt` function, a known input from society A returns A's id, an unknown input returns `NULL`, and the function returns no personal columns.
5. `app_user` and `app_worker` have no privileges on any partition.
6. Every append-only table rejects `UPDATE`, `DELETE` and `TRUNCATE`, including from `migrator`.
7. A pooled connection starts every transaction with an empty `app.society_id`.

**Residual risks accepted:**

- Anyone holding a valid pay token or invitation token learns which society it belongs to. That is the purpose of the token.
- `migrator` can disable triggers. It is used only by the deploy pipeline, and production use outside it goes through break-glass with an audit trail.
- On AWS RDS, the provider's administrative role has elevated rights. It is held only through break-glass (`docs/06-operations/environments-and-access.md`).

Sources: PostgreSQL documentation, "Row Security Policies" (owners, `FORCE`, `BYPASSRLS`, `TRUNCATE`) and "CREATE FUNCTION: Writing SECURITY DEFINER Functions Safely" (pin `search_path` with `pg_temp` last; revoke `PUBLIC` execute).

## 7. Targeted review of schema, grants and migration model (12 November 2026)

Method: the schema was applied to an empty PostgreSQL 16.15 database after **only** the documented infrastructure step. Every privilege held by every application role was then listed and compared with this ADR. Changes only ever **narrowed** privileges.

| # | Defect found | Fix |
| --- | --- | --- |
| 1 | The documented infrastructure step was incomplete. The migrator could not create extensions or the `xt` schema, and the earlier test harness had granted the missing rights silently | Database grants and `public` ownership added to the infrastructure block (3.1) |
| 2 | `PUBLIC` kept `TEMP` and `CONNECT` on the database, so application roles could create temporary tables | Revoked from `PUBLIC`; `CONNECT` granted per role |
| 3 | `core_inbound_event` (no RLS) was readable and updatable by `app_user` and readable by `readonly_report` | Narrowed (3.2) |
| 4 | Signature verification was described in the API, but only the payment worker can read gateway secrets and run the merchant lookup | Verification moved to the payment worker (4.1, D-61) |
| 5 | A society could write its platform invoices, change its subscription, write owner overrides, and change its own status or type | Narrowed (3.2) |
| 6 | Platform staff could activate a support grant, so consent was enforced only in code | Restrictive policies: request and end only |
| 7 | Platform recovery approval had no place to be recorded without a grant on `core_approval` | Verification and approval columns on `plt_recovery_request`; completion only in the society's context |
| 8 | Workers could insert jobs and outbox events for any society without context | Read and claim only; writes under context |
| 9 | The `own_memberships`, `member_societies` and `platform_defaults_read` policies applied to every role | Limited to the roles that need them |
| 10 | Default privileges did not cover `xt` functions added by later migrations | Set as `xt_lookup` in schema `xt` |

Unchanged and confirmed:

- **Role membership:** only `migrator` belongs to `xt_lookup`, with `SET` and without `INHERIT`; application roles are `NOINHERIT` members of nothing.
- **Function permissions:** the pay-token and invitation lookups are granted to `app_user`; the provider-order and merchant lookups to `app_worker`; nothing to `PUBLIC`.

Evidence: `docs/04-specs/schema/schema-checks.sql`, 57 of 57 PASS. Checks G1 to G13 are the new ones.
