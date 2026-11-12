# Pre-bootstrap security architecture audit

Date: 12 November 2026. Status: **Record.** This is the audit exactly as delivered to the founder, before any document changed. The founder's decisions, the consistency check and the outcome are in section 16 at the end. Current rules live in ADR-0008, ADR-0009 and the documents listed there, not in this record.
Scope: the repository documentation as it stands today (`docs/`, `CLAUDE.md`, `START-HERE.md`). The archived online mirrors in `docs/10-online-documents/` and the docs site were not treated as sources.
Method: every finding below was read in the file it cites. Each one is labelled:

- **V (verified defect):** the documents, schema or contract say something wrong, contradictory or missing. You can check it at the cited path.
- **R (implementation risk):** the documents are acceptable, but this is a likely way for the code to go wrong. It needs a rule or a test, not a correction.

No code was written, nothing was installed, and no database or cloud resource was touched. Where I checked an outside fact (AWS RDS Proxy behaviour, DPDP Rules dates, CERT-In directions, the gstack `/cso` skill), the source is listed in section 15.

---

## 1. Executive security assessment

**Verdict:** the foundation is better than most early SaaS plans, but **it is not ready to bootstrap as written**. Five defects would be expensive to correct after code exists:

1. **The second factor is enrolled but never checked.** Officers enrol an authenticator app. However, sign-in, step-up and the contract only ever ask for a code sent to the phone. The SIM-swap control the threat model relies on (T3) does not exist in the design (SR-01, SR-02).
2. **No safe way is defined for system code to cross tenants.** Workers, the outbox dispatcher, webhook processing, pay-link lookup, sign-up and the platform console all need to work across societies. Row-level security as written blocks all of them, and no database role or pattern is defined for them. An AI assistant will improvise one, most likely a `BYPASSRLS` or owner connection (SR-03).
3. **There is no grant model.** The append-only `revoke` is commented out in the authoritative schema, and audit events, approvals, receipts and allocations have no immutability trigger. `CLAUDE.md` and the threat model both claim they are append-only (SR-04, SR-05).
4. **Three different definitions of "who must use multi-factor".** NFR-10, the capability matrix and the threat model disagree. Read literally, the capability matrix forces every resident to use multi-factor (SR-13).
5. **Authorisation inside one society is not in the contract.** The contract encodes the capability and the feature for every operation, but not "own records only". File downloads are `signed_in` only. Invitations can grant officer roles without `plt.role.manage` (SR-10, SR-11, SR-12).

None of these needs a redesign. They are fixes to documents plus two new ADRs (database roles and access paths; second factor and step-up). The ADR and contract work is roughly 2 to 4 focused days, and the founder decisions in section 13 must be made before that work starts.

### Established strengths (verified, keep them)

| Strength | Where |
| --- | --- |
| RLS is forced (`FORCE ROW LEVEL SECURITY`) and fails closed: `nullif(current_setting('app.society_id', true), '')::uuid` returns no rows when context is missing | `docs/04-specs/schema/wave-1-schema.sql` lines 1294 to 1317 |
| Composite foreign keys with `society_id` on most tenant tables, so rows cannot point across societies | schema, `docs/03-engineering/40-database-design.md` 40.1 |
| Double entry in integer paise; deferred balance trigger; journal and evidence tables blocked from update and delete | schema lines 600 to 652 and 882 |
| Claim, evidence, verification model: a claim or screenshot never changes a balance | `posting-rules.md`, `direct-upi.md`, AT-FIN-12, AT-FIN-33 |
| Amounts computed by the server; gateway webhooks verified, deduplicated and confirmed by fetching the payment from the provider | `06-system-sequences.md` D-61, threat T6 |
| Maker-checker plus the beneficiary-conflict rule, with an error code and a test | `capability-matrix.md` rules 3 and 4, AT-PLT-06 |
| Rotating refresh tokens with family revocation on reuse; hashed pay-link tokens | `39-backend-conventions.md` 39.2, schema `plt_session.family_id`, T14 |
| Every one of the 240 operations declares `x-capability` and `x-feature`; generated isolation, capability and feature-off suites | `openapi.yaml`, AT-PLT-03, AT-PLT-04, AT-PLT-13 |
| Feature control is deny-by-default, enforced on the server, never blocks webhooks, has a 2-second kill-switch bound, and never makes core security switchable | `feature-control.md` sections 9 and 10, ADR-0007 |
| Support access is consented and time-boxed, enforced by a database check constraint, and gives support no finance capability | schema `plt_support_grant`, `capability-matrix.md` |
| Separate AWS accounts, break-glass production access, no production data for AI assistants | `06-operations/environments-and-access.md` |

### Readiness by area

| Area | Rating | One line |
| --- | --- | --- |
| A Authentication | **Not ready** | Second factor never verified; recovery and reset undefined |
| B Tenant isolation | **Not ready** | Policy sound; cross-tenant system paths and grants undefined |
| C Authorisation | Needs fixes | Capabilities solid; own-record scope, invitations and files missing |
| D Financial integrity | Needs fixes | Strong model; four DB-level gaps; statement-import trust |
| E API and backend | Needs fixes | Idempotency scope; two messaging commands lack the key |
| F Web and mobile | Acceptable for now | Clarify cookie domains and middleware; mobile deferred correctly |
| G Feature control | **Good** | Minor clarifications only |
| H Infrastructure and supply chain | Needs fixes | Good plan; CI security tooling and Actions hardening missing |
| I Privacy and compliance | Needs legal input | CERT-In absent; residency wording; fiduciary role; erasure vs retention |

---

## 2. Security risk register

Severity reflects impact times likelihood for this product. Gate: the earliest delivery point by which the action must be done (section 9 defines P0 to P4).

| ID | Type | Component | Attack scenario | Severity | Existing mitigation | Remaining risk | Required action | Gate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SR-01 | V | Auth | Attacker SIM-swaps a treasurer, signs in with the SMS code, passes step-up with another SMS code, approves money | **Critical** | T3 says "authenticator app mandatory for money roles" | Nothing in D-20, the contract (`/auth/otp/verify`, `/auth/step-up/*`) or `OtpVerify` ever asks for the TOTP code; step-up sends `OtpChallenge` to the phone | ADR-0009: TOTP verified at sign-in for MFA roles and used for step-up; contract additions | P0 |
| SR-02 | V | Auth | SIM-swap on an invited officer who has not enrolled yet: attacker signs in and enrols **their own** authenticator (A-01 rule sends unenrolled users to A-48) | High | None | Enrolment is trusted on a phone-only session | Officer role activates only after enrolment; other officers notified; MFA reset needs a second officer | P0 |
| SR-03 | V | Tenancy | Engineer or AI needs workers, webhooks or platform screens to work, adds a `BYPASSRLS` role or connects as the owner, and a bug then leaks across all societies | **High** | "Never bypass RLS" in CLAUDE.md | `core_job` and `core_outbox` have `society_id`, so the dispatcher cannot even read the queue; rows with null `society_id` are invisible and cannot be inserted; platform default `com_template` rows cannot be read. No role or pattern is defined | ADR-0008: database roles and cross-tenant access paths | P0 |
| SR-04 | V | DB grants | A bug or injection updates `plt_user.platform_roles`, `plt_platform_feature` or audit rows through `app_user` | High | 40.2 shows a `revoke` | Authoritative schema has **no GRANT statements** and the revoke is commented out (line 1320) | Grant model in ADR-0008 and the schema | P0 (decision), P2 (DDL before W1-S5-02) |
| SR-05 | V | Audit, ledger | Treasurer, or code with a bug, edits or deletes an audit event, an approval record, a receipt or an allocation to hide a trail | High | Triggers on journal and evidence only | `core_audit_event`, `core_approval`, `fin_receipt`, `fin_payment_allocation` are mutable; `TRUNCATE` is not blocked anywhere | Immutability triggers, a truncate guard and grants | P2 before W1-S5-02 and S7 |
| SR-06 | V | Ledger | The same journal entry is reversed twice (retry, race or malice), double-crediting a unit | Medium-High | Service logic | `reverses_entry_id` and `reverses_allocation_id` have no unique index and no foreign key | Partial unique indexes plus composite FKs | P2 before W1-S7 |
| SR-07 | V | Ledger | Nightly invariant design cannot work as written; an implementer improvises the account-total rows | Medium | Nightly recompute | `fin_account_balance` primary key includes nullable `unit_id`; PostgreSQL makes primary key columns NOT NULL, so "null row = account total" is impossible | Use a surrogate key or a unique index with `NULLS NOT DISTINCT` (PG 15+) | P2 before W1-S7 |
| SR-08 | V | Ledger | Empty journal entry headers are committed and later linked as `journal_entry_id` | Low | Balance trigger | The trigger fires only on line insert, so an entry with no lines passes | Deferred check on `fin_journal_entry` insert | P2 |
| SR-09 | V | Maker-checker | A service bug lets a creator approve their own run, expense or journal | Medium | Service rule, AT-FIN-02 | No database check (`approved_by <> created_by`; `core_approval` does not know the maker) | Defence in depth: check constraint or trigger per approvable table | P2 before W1-S7 |
| SR-10 | V | AuthZ inside a society | Resident A changes an id and reads resident B's invoice, claim, ticket or person record | High | T2 says "own-record checks in services" | The contract has no scope marker; the generated suites cover other societies and missing capabilities, but not other units; T2's test has no AT ID | Add `x-scope` to the generator; generated own-record suite (AT-PLT-20) | P2 before W1-S6 |
| SR-11 | V | Files | Any signed-in member downloads another unit's claim screenshot, ownership proof or invoice PDF by file id | High | RLS (blocks other societies only) | `GET S/files/{file_id}` is `signed_in`; nothing defines that access follows the owning object | File access derives from the owner object's capability and scope | P2 before W1-S5-06 |
| SR-12 | V | Roles | A manager (has `plt.member.invite`, lacks `plt.role.manage`) invites a friend with `role_key: treasurer`; accepting grants the role | High | Role assignment needs `plt.role.manage` | `InvitationCreate.role_key` is free text and no rule limits it | Invitations may carry only resident roles unless the inviter holds `plt.role.manage`; officer roles also need MFA enrolment | P2 before W1-S6-04 |
| SR-13 | V | MFA scope | Implementer either forces residents to use MFA (adoption failure) or quietly narrows the rule (security gap) | Medium | Three statements | NFR-10: committee and platform staff. Capability matrix: any M capability, and the whole finance table is M, including the resident's `fin.invoice.read` O. T3: money roles | One definition in ADR-0009; an `is_money` flag only on capabilities that move or approve money | P0 |
| SR-14 | V | Reconciliation | Malicious treasurer keeps cash, uploads an edited CSV statement, auto-match verifies "payments", and the units look paid | Medium-High | File hash dedupe, Open Books, audit | No running-balance continuity check, no tie-out of the bank account to the statement closing balance, auto-verify by the same person who imported | Continuity check, closing-balance invariant, auto-verify off by default, second officer for bulk accepts | P2 before W1-S11 (decision FD-5) |
| SR-15 | V | Webhooks | Attacker sends a forged event that reuses a real provider event id before the genuine one arrives; the genuine event is then dropped as a duplicate | Medium | Signature check, provider fetch | `core_inbound_event` is unique on `(provider, event_id)` including rows where `signature_valid` is false; per-society secret selection for partner sub-merchants unspecified; no rule that the fetched payment's merchant matches the order's society | Partial unique index on valid rows; document secret resolution; merchant and amount match rule | P2 before W1-S10-02 |
| SR-16 | V | Idempotency | User of society X reuses a key of society Y (or of another user): unique conflict, 500 error or a response from the wrong context | Medium | `request_hash` column | Primary key `(scope, key)` excludes `society_id` and `user_id`; `notices/{id}/send` and `reminders/send-now` lack the header although they send messages (39.5 rule) | Key scope `(society_id, user_id, scope, key)`; add the header to both operations | P2 before W1-S5-01 |
| SR-17 | V | Exports | A compromised secretary or president downloads every resident's personal data and the full ledger in one call | Medium-High | Capability `plt.society.update` | No step-up, no notice to other officers, no approval, no limit on download-link life in the spec | Step-up, notify all `plt.role.manage` holders, audit, short-lived link | P2 before W1-S15-01 |
| SR-18 | R | Tenancy | Code uses session-level `SET` or `set_config(..., false)`; with a pooled connection the next request inherits society X | High (if it happens) | "SET LOCAL" in 39.4 | No lint or test; also SET (not LOCAL) pins RDS Proxy sessions | Lint rule plus a test that context is empty at the start of every pooled transaction | P1 (rule), P2 (test, W1-S5-01) |
| SR-19 | V | Tenancy | Direct query on a partition (`core_audit_event_default`, future monthly partitions) skips the parent's policy | Medium | Parent has RLS | The RLS loop excludes `%_default`; monthly partitions created by a job get no policy | Revoke direct partition access from `app_user`; RLS coverage test includes partitions | P2 before W1-S5-02 |
| SR-20 | V | Platform tables | One injection or lookup bug exposes every user's phone and session data platform-wide | Medium | None | `plt_user`, `plt_session`, `plt_otp_challenge` have no RLS and are readable by `app_user` | Separate schema reachable only through an auth role or SECURITY DEFINER functions (ADR-0008) | P0 (decision) |
| SR-21 | V | Platform staff | Stolen founder session flips kill switches, overrides features or opens support grants | Medium-High | Step-up for S-04 actions | "Always with a second factor" is not enforced in the schema or contract; changes to `platform_roles` are not audited; console shares the same origin and session as tenant users | Mandatory TOTP for any platform role, separate console origin or session, audited role changes | P2 before W1-S6-09 |
| SR-22 | V | Recovery | Lost authenticator locks out the only treasurer; or a social-engineered "committee re-link" hands the account to an attacker | Medium | `plt.member.last_admin`; recovery codes "returned once" | No table stores recovery codes (hashed); TOTP reset and society ownership recovery are undefined; RES-16 (phone change) is wave 2 | Define recovery codes storage, MFA reset (two officers, cooling-off period, notification) and platform-assisted recovery policy | P2 before W1-S5-03 (decision FD-4) |
| SR-23 | V | OTP | Offline brute force of `code_hash` from a leaked table (only 10^6 codes); several open challenges multiply guesses | Low | 5 attempts, 5 minutes, rate limits | Hash type unspecified; attempt cap is per challenge | HMAC with a server key; per-phone failure cap across challenges | P2 before W1-S5-03 |
| SR-24 | V | Process | Sensitive code merges with only AI review because "second person" cannot exist for a solo founder | Medium | 37.4 reviewer, DoD item 7 | DoD item 7 requires a second person for every change; 37.4 limits specialist review to three areas; phase 0 step 1 only says "reviewer agreed" | Decide the review model (FD-3) and write it into DoD | P1 |
| SR-25 | V | Supply chain | A compromised Action, dependency or leaked token reaches main | Medium | gitleaks, licence check, branch protection | No SAST, no dependency audit step in 44.1 or W1-S0-02 (43.1 and NFR-13 require one), Actions not pinned to SHAs, no `permissions:` block (this includes the `docs.yml` I added earlier) | Add free tools (section 9 P1) | P1 |
| SR-26 | V | Compliance | A real incident is reported late because nobody knew the 6-hour CERT-In rule | Medium | RB-07 | CERT-In directions (6-hour reporting, 180-day log retention) appear nowhere in `docs/` | Add to RB-07, 43.2, the legal checklist and log retention; confirm applicability with a lawyer | P3 |
| SR-27 | V | Privacy | A society or regulator relies on "data stays in India" while Sentry, Meta (WhatsApp) and Vercel process data elsewhere | Medium | Sub-processor list planned | 43.2 and `privacy-dpdp.md` state residency as absolute | Reword to "primary storage and backups in India; listed sub-processors may process outside India"; scrub Sentry | P3 |
| SR-28 | V | Privacy vs retention | Erasure request cannot be honoured, or is "honoured" by editing append-only records | Medium | "Erasure respects legal retention" | Audit `before`/`after` JSON copies personal fields; invoice and receipt PDFs carry names and are immutable; no design | Audit stores ids, not personal values; erasure pseudonymises `res_person`; retained finance records documented as a legal exception | P2 before W1-S15-01, P3 legal |
| SR-29 | V | Privacy role | CommunityOS is treated only as a processor, but it decides purposes for its own accounts, security logs and analytics; minors may be stored as occupants | Medium | DPA planned | Not raised with a lawyer in the checklist | Add to legal checklist; lawyer decides | P3 |
| SR-30 | R | Web | Next.js middleware treated as the access check; or cookies fail because web (Vercel) and API (AWS) are on unrelated domains | Medium | "Permission checks happen on the server only" | Middleware bypass bugs exist (CVE-2025-29927); cookie domain rules unstated | State: the API is the only boundary; web and API share one registrable domain; cookie attributes listed | P2 before web auth (W1-S5-03) |
| SR-31 | V | Support | Support staff stage an opening-balance import inside a support session | Low | Confirmation needs `fin.opening.confirm` | SUP holds `plt.import.run`, and import kinds include `opening_balances`, against "support never finance" | Opening-balance imports require `fin.opening.manage` | P2 before W1-S6-03 |
| SR-32 | R | AI code | Assistant writes raw SQL, a route without `require()`, a session `SET`, a float for money, or disables a test | Medium | CLAUDE.md, generated suites, import-linter | No SAST rules targeting these | Semgrep rules (section 9 P1); `/cso --diff` on sensitive tickets | P1 |
| SR-33 | V | Monitoring | Account takeover or mass export goes unnoticed | Low-Medium | Isolation alert | No alerts for refresh-token reuse, MFA failure spikes, role grants to money roles, platform switches, exports, webhook signature failures | Add to 45.2 | P3 |
| SR-34 | V | Sessions | A revoked or role-ended session keeps working for up to 15 minutes on its access token | Low | A-12 "role changes revoke sessions"; personas "next request" | Whether each request checks the session row is unstated | Per-request session check (one indexed lookup) | P2 with W1-S5-03 |

---

## 3. Adversarial review (STRIDE and abuse cases)

Each line names the asset, entry point, trust boundary, attack, preconditions, impact, what exists, the gap, the added control, how to verify it and the priority. "T" numbers are the existing threat model; new threats are proposed as T21 onward.

| # | Attacker | Asset / entry / boundary | Attack and preconditions | Impact | Exists | Gap | Added control | Verify | Pri |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Another society | Society data / any `/v1/societies/{id}` route, workers, files, caches / tenant boundary | Change path id or body id; or rely on a worker or cache keyed without the society | Full data leak | RLS, 404, AT-PLT-03 (T1) | System paths (SR-03), partitions (SR-19), platform tables (SR-20), Redis keys in wave 2 | ADR-0008; cache keys always include `society_id`; jobs carry and re-check society | AT-PLT-25, AT-PLT-26, RLS coverage test including partitions | P0 |
| 2 | Compromised committee member | Resident data, notices / admin API / role boundary | Stolen session of a secretary: export everything, send a fake "pay to this UPI ID" emergency notice | Mass PII leak; residents pay a fraudster | Capabilities, audit | Export not stepped up (SR-17); emergency notices skip approval; UPI ID change is a money-adjacent setting | Step-up and officer notice for exports, bank or UPI changes and emergency notices; T21 | AT-PLT-24, notice tests | P2 |
| 3 | Malicious treasurer | Ledger, cash / statement import, adjustments / maker-checker | Edited CSV statement verifies fake payments; waives own dues through a colluder; reverses an entry twice | Theft hidden in the books | Maker-checker, beneficiary rule, Open Books, audit (T5, T8) | SR-14, SR-06, mutable approvals (SR-05) | Continuity and tie-out checks, second officer for bulk accepts, immutable approvals, unique reversals; T22 | AT-FIN-34, AT-FIN-35, AT-FIN-38 | P2 |
| 4 | Resident | Own dues / pay link, claims / public boundary | Tamper amount in the UPI app; fake screenshot; claim for another unit; reuse a pay token | Wrong "paid" status | Server amounts, claims never change balances (T7, T14) | None material in design | Keep; add own-record suite for claims (SR-10) | AT-FIN-12, AT-FIN-33, AT-PLT-20 | P2 |
| 5 | Forger of gateway webhooks | Payments / `POST /v1/webhooks/{provider}` / provider boundary | Forged body; replayed genuine event; real payment id from a different merchant applied to this society's order | False "paid" | Signature, dedupe, provider fetch (T6) | SR-15 | Partial unique index on valid events; fetched payment must match order's merchant, society and amount; T23 | AT-FIN-36 | P2 |
| 6 | Support staff | Society data / platform console / support grant | Request grant with vague reason; keep reading after expiry; use cached pages; stage imports | Privacy breach | Consent, 15 to 60 minutes, banner, audit (T15) | PLT-09 says "impersonation view" (conflict C-06); SUP import of opening balances (SR-31); expiry enforcement point unspecified | Grants checked per request against `ends_at`; no impersonation, only SUP capabilities; T24 | AT-PLT-23 | P2 |
| 7 | OTP and recovery attacker | Accounts / `/auth/*` / identity boundary | SIM swap, SMS pumping, guessing across several challenges, social-engineered re-link or MFA reset | Takeover of money roles | Rate limits, caps, +91 only, CAPTCHA (T3, T4) | SR-01, SR-02, SR-22, SR-23 | ADR-0009; MFA reset two-person with 24-hour delay and alerts; T25 | AT-PLT-17, AT-PLT-18 | P0/P2 |
| 8 | Malicious upload or import | Workers, users' browsers / files, imports / parser boundary | SVG with script, polyglot PDF, XLSX zip bomb or XML entity, CSV formula | Code execution in worker, XSS, crashed jobs | Pre-signed size limits, type sniffing, ClamAV, no SVG, CSV prefixing (T9, T10) | XLSX parsing limits (row, cell, decompressed size, safe XML parser) unspecified; downloads served `Content-Disposition: attachment` unspecified | Parser limits; attachment disposition; separate download domain or bucket origin | Upload and import tests | P2 |
| 9 | Worker on the wrong tenant | Any society data / job queue / worker boundary | Job payload's society id tampered or missing; handler loops over societies and keeps the context | Writes into the wrong society | "Jobs carry society_id" (39.4 item 6) | How workers claim jobs and set context is undefined (SR-03) | Claim through a SECURITY DEFINER function; context set per job in a fresh transaction; handler asserts row society equals job society; T26 | AT-PLT-26 | P0/P2 |
| 10 | Cloud misconfiguration | Files, backups / S3, snapshots / AWS boundary | Public bucket, unencrypted snapshot copy, broad IAM on Secrets Manager | Bulk leak, gateway credential theft | Block public access, private buckets, separate accounts (T16) | Which roles may read `society/<id>/gateway` secrets; snapshot copy encryption key; IaC scanning | Only the payment worker role reads gateway secrets; KMS key for cross-region copies; Checkov or Trivy on `infra/` | IaC scan in CI; restore drill | P3 |
| 11 | Feature flags exposing functions | Off features / any entry / entitlement boundary | Stale cache, export or file path ignoring switches, dependency chain turning a feature on | Access to paid or disabled data | Deny-by-default, 2-second bound, AT-PLT-13, AT-PLT-14 | Feature state is checked before the capability, so 403 `plt.feature_not_enabled` tells an unauthorised user a feature is off (low) | Accept; document as intended | Existing suites | Accept |
| 12 | Compromised CI or developer credentials | Repository, deploys / GitHub, AWS / supply-chain boundary | Malicious Action update, stolen PAT, poisoned dependency | Backdoor in production | Branch protection, gitleaks, separate accounts (T16) | SR-25; no OIDC rule; Claude Code session permissions | SHA-pinned Actions, `permissions: contents: read`, OIDC to AWS later, Dependabot, lockfiles enforced, no long-lived keys | CI config review, zizmor | P1 |
| 13 | AI-generated mistakes | Everything / repository / review boundary | Plausible code that skips `require()`, uses raw SQL, sets session context, edits a test | Silent vulnerability | CLAUDE.md, generated suites, specialist review (T17) | SR-24, SR-32 | Semgrep rules, `/cso --diff`, sensitive-area review gate | CI, review checklist | P1 |

**Residual risks to accept knowingly** (existing list stays): collusion of two officers, and cash outside the system. Add: **a committee that is itself the attacker** (a fraudulent committee re-linking residents' accounts). The platform can only make this visible through audit and notifications, not prevent it.

---

## 4. Area-by-area audit (Phase 2)

Each area has the same seven points the brief asked for, in compact form.

### A. Authentication and sessions

1. **Documented:** phone OTP (6 digits, 5 minutes, 5 attempts, rate limits), JWT 15 minutes, refresh 30 days rotated and revoked on reuse, httpOnly SameSite cookies with CSRF, Keychain or Keystore on mobile, step-up within 15 minutes, session list (`39.2`, schema `plt_otp_challenge`, `plt_session`, T3, T4, T13, T14).
2. **Sound?** Token design yes. The second factor design is incomplete (SR-01, SR-02, SR-13).
3. **Missing or ambiguous:** TOTP verification at sign-in and for step-up; recovery codes storage; MFA reset; whether each request checks session revocation; OTP hash type; per-phone failure cap; cookie domain and attribute list; concurrency grace for refresh rotation (two browser tabs refreshing together look like reuse).
4. **Production failure modes:** SIM swap on treasurers (common in India); false reuse detection logging users out; lockout of the only treasurer.
5. **Before bootstrap:** ADR-0009 and the auth contract additions, so screens A-01, A-48 and step-up dialogs are built right on mocks from sprint 1.
6. **Defer:** passkeys (wave 2), device-bound refresh for mobile (wave 2), RES-16 phone change (wave 2 as planned).
7. **Files:** `39-backend-conventions.md` 39.2; `capability-matrix.md` "Multi-factor and step-up"; `30-non-functional-requirements.md` NFR-10; `flows/03-user-flows-admin.md` D-20; `screens/admin/01-access-and-shell.md` A-01; `screens/admin/09-settings-and-privacy.md` A-48; `api/generate_api_spec.py` (then regenerate `openapi.yaml` and `endpoint-catalogue.md`); `schema/wave-1-schema.sql`; `threat-model-wave-1.md` T3.

### B. Multi-tenant isolation

1. **Documented:** RLS on every `society_id` table by a loop, forced, fail-closed; `SET LOCAL app.society_id`; composite foreign keys; 404 for foreign ids; isolation suite; FM consoles loop per society (39.4, 40.3, schema RLS block, AT-PLT-03).
2. **Sound?** The policy expression is correct. `SET LOCAL` is the right choice for pooling: AWS documents that RDS Proxy does not pin on `SET LOCAL` but does pin on session `SET`.
3. **Missing:** database roles beyond `app_user`, `migrator`, `readonly_report` (all commented out); how workers, the dispatcher, webhooks, pay links, sign-up, platform console, nightly checks and retention jobs reach data (SR-03); grants (SR-04); partitions (SR-19); platform tables (SR-20); composite foreign keys missing on several columns (for example `fin_payment.evidence_id`, `fin_payment_allocation.invoice_line_id`, `fin_expense.vendor_id`, `fin_journal_line.vendor_id` and `fund_account_id`, `fin_invoice.journal_entry_id`); the idempotency key scope (SR-16).
4. **Production failure modes:** a `BYPASSRLS` shortcut; context leaking across pooled transactions; a cache key without the society; asyncpg prepared statements pinning RDS Proxy sessions (performance, not security, but it pushes people towards risky workarounds).
5. **Before bootstrap:** ADR-0008 (roles, grants, access paths, schemas).
6. **Defer:** organisation roles and cross-society consoles (wave 2, already planned with per-society context).
7. **Files:** new ADR-0008; `40-database-design.md` 40.2 and 40.3; `39-backend-conventions.md` 39.4 and 39.6; `schema/wave-1-schema.sql` roles, grants, RLS loop, missing foreign keys; `schema/README.md`; `42-infrastructure-scaling.md` (RDS Proxy notes).

### C. Authorisation and privileged access

1. **Documented:** capabilities as data, union across roles, beneficiary rule, maker-checker, last-admin protection, delegation with end dates, support grants, platform staff roles (`capability-matrix.md`, A-12).
2. **Sound?** Yes in principle. Frontend visibility, feature availability and authorisation are already separate concepts (feature-control section 9, 39.3).
3. **Missing:** own-record scope in the contract (SR-10); file access rule (SR-11); invitation role limits (SR-12); a ceiling on what custom roles may contain (a society can put any catalogue capability into a custom role; platform capabilities must never be grantable); platform staff MFA and audit (SR-21); PLT-09 "impersonation" wording (C-06); SUP import (SR-31); society ownership recovery (SR-22).
4. **Failure modes:** manager-to-treasurer escalation through invitation; confused deputy where a service acting for a support session inherits the society admin's capabilities.
5. **Before bootstrap:** none blocking the skeleton, but write the rules before sprint 1 screens A-11 and A-12 are built on mocks.
6. **Defer:** organisation roles (wave 2).
7. **Files:** `capability-matrix.md`; `api/generate_api_spec.py` (`x-scope`); `endpoint-catalogue.md`; `01-product/modules/12-plt-platform.md` PLT-09; `acceptance/wave-1-acceptance-tests.md`.

### D. Financial integrity

1. **Documented:** double entry, deferred balance check, append-only journal and evidence, reversals only, invariants nightly, evidence unique per source and reference, one payment per evidence, idempotency, `SELECT ... FOR UPDATE` in the worked example, period states.
2. **Sound?** The model is strong. The database guarantees are weaker than the documents claim (SR-05 to SR-09).
3. **Missing:** unique reversal; immutable approvals, receipts and allocations; truncate guard; DB-level maker-checker; closed-period guard in the database (posting rules say "rejected", but only the service enforces it); an invariant that allocations never exceed the payment or the invoice line (listed as a property test in 44.1, not as a nightly invariant); statement continuity and bank tie-out (SR-14); webhook merchant match (SR-15).
4. **Failure modes:** concurrent allocation of one payment from two screens; retry storms double-reversing; a malicious treasurer's fabricated statement.
5. **Before bootstrap:** nothing blocks the skeleton; all of it must be in the schema before the first finance migration.
6. **Defer:** Fraud Shield (wave 2, planned); bank API confirmation (FIN-39, wave 2).
7. **Files:** `schema/wave-1-schema.sql`; `accounting/posting-rules.md` invariants; `accounting/reconciliation-rules.md` sections 1 and 5; `payments/direct-upi.md`; `state-machines.md` section 10; `threat-model-wave-1.md`.

### E. API and backend

1. **Documented:** Pydantic everywhere, no string SQL, RFC 9457 errors, cursor pagination capped at 200, rate limits on sign-in, OTP, search, exports and messaging, 15-second request timeout, 5-second statement timeout, scrubbed logs, signed webhooks.
2. **Sound?** Yes.
3. **Missing:** idempotency scope (SR-16); Pydantic models must forbid unknown fields on writes (`extra='forbid'`) against mass assignment, which is not stated; SSRF does not apply in wave 1 (no user-supplied URLs are fetched), so state that outbound calls go only to allow-listed provider hosts; request body size limits; bulk operation caps (bulk feature changes, notice audiences); the contract lists 401, 403, 404, 409, 422 and 429 on almost every operation without saying which security error codes apply where (for example which operations can return `auth.step_up_required`).
4. **Failure modes:** a duplicate message blast from a retried "send"; an oversized JSON audience.
5. **Before bootstrap:** none.
6. **Defer:** public API and partner webhook signing (wave 3, planned).
7. **Files:** `39-backend-conventions.md` 39.1, 39.5, 39.8; `api/generate_api_spec.py`; `api/error-codes.md`.

### F. Web and mobile

1. **Documented:** httpOnly cookies, CSRF double-submit, strict CSP, CORS limited to own domains, pay page with hosted checkout, guard app encryption, remote wipe, 72-hour offline limit, no amounts in push.
2. **Sound?** Yes for wave 1.
3. **Missing:** web and API must share one registrable domain (Vercel plus AWS otherwise breaks SameSite cookies); the middleware is UX only; `Cache-Control: no-store` on authenticated API responses and pages showing personal data; safe redirect rule after sign-in (only relative paths); downloads with `Content-Disposition: attachment`.
4. **Failure modes:** shared family phones keeping a session; back-button showing cached dues.
5. **Before bootstrap:** none.
6. **Defer:** guard device registration, offline encryption method and lost-device handling (waves 2 and 3, `guard-offline-sync.md` already covers the main rules).
7. **Files:** `41-frontend-web-mobile.md` 41.2; `43-security-privacy.md` 43.1.

### G. Feature control

1. **Documented:** fully (ADR-0007, `feature-control.md` sections 2, 3, 9, 10; AT-PLT-07 to AT-PLT-16).
2. **Sound?** Yes. Security, ledger, audit and tenancy are core and never switchable; jobs, files, exports and notifications honour switches; webhooks are never blocked; caches are bounded.
3. **Missing (minor):** state that feature checks run before the capability check by design, so the feature state of a society is not a secret; state that a self-service switch can never turn on anything security-relevant (already true, since core is not in the catalogue). Note one test to add: a scheduled `effective_from` change that crosses a deploy still applies.
4. **Failure modes:** the 60-second per-society cache after a listener drop is already handled.
5. **Before bootstrap:** none.
6. **Defer:** Redis pub/sub (wave 2, planned).
7. **Files:** `platform/feature-control.md` section 9 (one sentence).

### H. Infrastructure and supply chain

1. **Documented:** private subnets, least-privilege IAM, SSO with MFA, separate accounts, Secrets Manager, KMS for identity documents, WAF, Terraform through pull requests, backups to Hyderabad, restore tests, break-glass, gitleaks, licence checks, Dependabot or Renovate, critical fixes in 7 days.
2. **Sound?** Yes, and right-sized. D-10 option A (no AWS until sprint 13) is a sensible, safe development alternative.
3. **Missing:** concrete CI security steps (SR-25): dependency audit, SAST rules, Actions pinned to SHAs, `permissions:` blocks, IaC scan for `infra/`; OIDC from GitHub to AWS instead of stored keys; which IAM role may read which secret; KMS key for cross-region snapshot copies; 180-day log retention in India (CERT-In); Claude Code permission settings for the repository (deny reading `.env*`, no production credentials on the laptop, already a rule).
4. **Failure modes:** a tag-pinned third-party Action changing under you; a long-lived AWS key leaking from a laptop.
5. **Before bootstrap:** P1 items go into W1-S0-02.
6. **Defer:** WAF tuning, GuardDuty and Security Hub (P3, low cost); a SOC 2 style programme (not needed).
7. **Files:** `44-testing-release.md` 44.1; `05-delivery/backlog/wave-1.md` W1-S0-02; `phase-0-bootstrap.md` step 5; `42-infrastructure-scaling.md` 42.2; `06-operations/environments-and-access.md`; `.github/workflows/docs.yml`.

### I. Privacy and compliance

1. **Documented:** roles, inventory, consent ledger, rights requests, retention table, breach runbook RB-07, residency, documents for a lawyer, legal checklist.
2. **Checked against sources:** the DPDP Rules 2025 were notified on 13 November 2025 (several sources say 14 November, when they were published), with the substantive obligations (notice, security safeguards, breach reporting, retention) starting 18 months later, around 13 May 2027. Breach reporting is an intimation to the Board without delay plus a detailed report within 72 hours. The repository's "full obligations around May 2027" matches this.
3. **Missing:** CERT-In 6-hour incident reporting and 180-day log retention (SR-26); residency wording (SR-27); erasure versus append-only design (SR-28); fiduciary role for CommunityOS's own processing and children's data (SR-29); RB-07 says "inform societies" but gives no clock: the processor's notice to the fiduciary must be fast enough for the 72-hour report.
4. **Failure modes:** a breach handled correctly technically but reported late.
5. **Before bootstrap:** none (no real data until the pilot).
6. **Defer to P3:** everything here, but book the lawyer early, because it takes calendar time.
7. **Files:** `07-security-compliance/privacy-dpdp.md`; `legal-and-compliance-checklist.md`; `06-operations/runbooks.md` RB-07; `43-security-privacy.md` 43.2; `45-observability-operations.md`.

**This is not legal advice, and no planned control here proves compliance.** Items marked "lawyer" in section 14 need qualified Indian counsel.

---

## 5. Cross-document conflicts (Phase 4)

I have not chosen a side in any of these; each needs your decision or the precedence rule.

| ID | Conflict | Locations | Proposed resolution |
| --- | --- | --- | --- |
| C-01 | Who needs multi-factor | NFR-10 ("committee and platform staff"); `capability-matrix.md` lines 37 and 122 (any M capability, and all finance rows are M); T3 ("money roles"); schema `plt_role.requires_mfa` | One rule in ADR-0009 (FD-1) |
| C-02 | What step-up uses | 39.2 and AT-PLT-05 ("fresh one-time code"); endpoint catalogue rows 17 and 18 (code sent to phone); T3 (authenticator app) | ADR-0009 |
| C-03 | Append-only coverage | CLAUDE.md section 3 and T8 (journal, evidence, receipts, audit events); 40.2 (`revoke` executed); schema (triggers on journal and evidence only; revoke commented out, line 1320) | Schema follows CLAUDE.md (SR-04, SR-05) |
| C-04 | Platform rows with null `society_id` | Schema comment line 1296 says the policy "handles" them; in fact the policy hides them and blocks inserts | ADR-0008 |
| C-05 | Review requirement | DoD item 7 (second person for every change); 37.4 (specialist for three areas); `gstack-operating-model.md` section 5 (specialist for sensitive paths); solo founder | FD-3 |
| C-06 | Support access | PLT-09 "consented impersonation view"; capability matrix SUP column (own capability set, read-mostly, never finance) | Reword PLT-09 to "consented support view with SUP capabilities"; never act as the user |
| C-07 | Data residency | 43.2 and `privacy-dpdp.md` item 7 (all in India); ADR-0002 providers (Sentry, Meta, Vercel) | Reword (SR-27) |
| C-08 | Pen test timing | 43.4 ("before the first paying society"); backlog W1-S15-05 (sprint 15, before the pilot with real residents) | Gate is "before any real resident data", which matches the backlog; fix 43.4 |
| C-09 | Error for another unit's record | 39.1 table (403 when "the record belongs to someone else"); `error-codes.md` (`perm.not_own_record` 403); AT-PLT-03 (404 for other societies) | Keep 403 inside a society and 404 across societies, written explicitly in 39.1 |
| C-10 | Support and finance | Matrix note "support never receives finance capabilities"; SUP has `plt.import.run`; import kinds include `opening_balances` | SR-31 |
| C-11 | Ledger table names | 40.2 still shows `fin_posting` with signed amounts (banner says ADR-0001 replaced it) | Low: replace the 40.2 SQL with a pointer to the schema, so an assistant never copies the old shape |

Questions from the brief, answered:

- **Every protected operation has an explicit permission policy?** Capability yes (240 of 240). Record scope no (SR-10).
- **Every society-owned resource has an enforceable tenant boundary?** Yes by RLS, except partitions (SR-19) and the undefined system paths (SR-03).
- **Financial approval constraints consistent?** In services and tests yes; not in the schema (SR-09).
- **Account and session flows enforce the same MFA rules?** No (C-01, C-02).
- **Deletion compatible with retention?** Not yet designed (SR-28).
- **Support or console can bypass tenant permissions?** Not by design, but PLT-09 wording and SUP imports need fixing.
- **Each security requirement has acceptance criteria?** Partly; section 8 adds the missing IDs.
- **Controls early enough?** Mostly yes: auth and tenancy are sprint 5, isolation suite sprint 6. Platform console and support grants are sprint 15, which is fine. Exports, privacy and pen test are sprint 15, before the pilot.

---

## 6. Architecture decision review

| Decision | Verdict | Note |
| --- | --- | --- |
| ADR-0001 conventions and precedence | Retain | Precedence rules worked well for this audit |
| ADR-0002 vendors | Retain, clarify | Document how webhook secrets resolve for Razorpay partner sub-merchants (SR-15); confirm with Razorpay at W1-S10 |
| ADR-0003 frontend first, contract first | Retain | MSW mocks must include 401, 403 `auth.step_up_required`, `auth.mfa_required` and `perm.not_own_record` states so screens handle them from sprint 1 |
| ADR-0004 mobile | Retain | Device security deferred correctly |
| ADR-0005 configuration | Retain | Already keeps security out of config |
| ADR-0006 direct UPI | Retain, clarify | Add statement-import safeguards (SR-14) |
| ADR-0007 feature control | Retain | One clarifying sentence (section 4 G) |
| RLS with `SET LOCAL`, modular monolith | Retain | Correct for this size |
| **New ADR-0008** database roles, grants and cross-tenant access paths | **Approve (proposed)** | Needed because no existing document can hold it without contradiction |
| **New ADR-0009** second factor and step-up | **Approve (proposed)** | Resolves C-01 and C-02 |
| Specs to formally approve after fixes | Approve | Capability matrix, threat model, schema (all Draft today) |

**Proposed content of ADR-0008 (for your review, not yet written):**

1. Roles: `migrator` (owns objects, used by Alembic only); `app_user` (API; `NOBYPASSRLS`; DML on tenant tables only; INSERT only on append-only tables); `app_worker` (workers; `NOBYPASSRLS`; same grants plus claiming jobs through functions); `app_auth` (owns access to the `auth` schema: users, sessions, OTP challenges); `readonly_report` (unchanged). No role used by the application has `BYPASSRLS` or superuser.
2. Cross-tenant lookups go only through a small, named set of `SECURITY DEFINER` functions owned by `migrator`, each returning the minimum needed (for example `society_for_pay_token(hash)`, `society_for_provider_order(provider, order_id)`, `claim_next_job(queue)`, `due_societies_for(job_kind)`). After the lookup, code sets `app.society_id` and continues under RLS. Each function has its own test and is in the sensitive-area list.
3. Platform console: a separate `platform` schema for platform tables, with access through `app_platform` policies, never through tenant routes; support reads tenant data only inside a grant, under that society's context.
4. Partitions: `app_user` and `app_worker` have no privileges on partitions directly.
5. Grants are written in the schema file, and a CI test fails if any application role can UPDATE or DELETE an append-only table or has `BYPASSRLS`.

**Proposed content of ADR-0009 (for your review):** see FD-1 in section 13.

---

## 7. Documentation change plan (Phase 8)

All changes edit existing files except the two ADRs. The contract changes follow the existing process: edit `generate_api_spec.py`, regenerate `openapi.yaml` and `endpoint-catalogue.md`, record it as a contract change. Existing requirement and acceptance IDs are kept; new ones are added.

| # | File | Existing | Problem | Proposed change | Pri | Reason | Related tests | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CP-01 | `docs/05-delivery/decisions/ADR-0009-second-factor-and-step-up.md` (new) | None | SR-01, SR-02, SR-13, C-01, C-02 | Write the decision of FD-1 | P0 | Shapes auth contract and sprint 1 screens | AT-PLT-05 (updated), AT-PLT-17 | Yes (FD-1) |
| CP-02 | `docs/04-specs/api/generate_api_spec.py`, then regenerate | `/auth/otp/verify`, `/auth/step-up/*`, `/me/mfa/*` | No TOTP challenge; no recovery; no reset | Additive: `/auth/mfa/verify` (TOTP or recovery code after OTP when required), step-up accepts TOTP, `/me/mfa/recovery-codes/regenerate`, `S/members/{id}/mfa-reset` (two officers); `x-scope` extension on every operation; `Idempotency-Key` on `notices/{id}/send` and `reminders/send-now` | P0 (auth), P2 (rest) | Contract-first | AT-PLT-17, AT-PLT-20 | Yes (contract change) |
| CP-03 | `docs/03-engineering/39-backend-conventions.md` 39.2, 39.4, 39.5, 39.8 | Auth, tenancy, idempotency, logging rules | MFA, sessions, OTP hash, context hygiene, idempotency scope | 39.2: point to ADR-0009; per-request session check; OTP stored as HMAC; per-phone failure cap; refresh grace window of a few seconds. 39.4: point to ADR-0008; `SET LOCAL` only; jobs re-check society. 39.5: key scope `(society_id, user_id, scope, key)` with request hash. 39.1: write 403 within a society and 404 across societies. Pydantic `extra='forbid'` on write models | P0/P2 | Single source for implementers | AT-PLT-18, AT-PLT-25 | No |
| CP-04 | `docs/05-delivery/decisions/ADR-0008-database-roles-and-access-paths.md` (new) | None | SR-03, SR-04, SR-19, SR-20, C-04 | Content in section 6 | P0 | Most expensive to retrofit | AT-PLT-25, AT-PLT-26, grant test | Yes (FD-2) |
| CP-05 | `docs/04-specs/schema/wave-1-schema.sql` and `schema/README.md` | Roles commented; no grants; triggers on journal and evidence only | SR-04 to SR-09, SR-16, SR-19, SR-20, recovery codes | Roles and grants per ADR-0008; immutability triggers on `core_audit_event`, `core_approval`, `fin_receipt`, `fin_payment_allocation` plus a statement-level TRUNCATE guard; partial unique indexes on `reverses_entry_id` and `reverses_allocation_id`; fix `fin_account_balance` key; deferred non-empty entry check; `approved_by <> created_by` checks; idempotency primary key; partial unique on valid inbound events; `plt_mfa_recovery_code` (hashed); missing composite foreign keys; README checks list extended | P2 before W1-S5-02 (platform and core) and W1-S7 (finance) | Schema is the migration target | AT-FIN-22, AT-FIN-34, AT-FIN-35, AT-FIN-37 | No (technical), founder approves the Draft |
| CP-06 | `docs/03-engineering/40-database-design.md` 40.2, 40.3 | Old ledger SQL; revoke shown as done | C-03, C-11 | Replace 40.2 SQL with a pointer to the schema; 40.3 adds partitions, grants test, roles from ADR-0008 | P2 | Stops AI copying stale SQL | RLS coverage test | No |
| CP-07 | `docs/04-specs/permissions/capability-matrix.md` | M on all finance rows; invitations unrestricted; SUP import | SR-12, SR-13, SR-31, custom role ceiling, platform staff | Mark only money-moving or approving capabilities M; invitations limited; custom roles cannot hold platform capabilities and get `requires_mfa` derived automatically; SUP imports exclude opening balances; platform staff MFA enforced at sign-in; role changes notify all officers | P0 (M flag), P2 (rest) | Conflicts and escalation | AT-PLT-04, AT-PLT-21, AT-PLT-23 | Yes (FD-1 for MFA scope) |
| CP-08 | `docs/01-product/30-non-functional-requirements.md` NFR-10, NFR-13, NFR-14; `modules/12-plt-platform.md` PLT-09 | Mixed MFA scope; "impersonation"; absolute residency | C-01, C-06, C-07 | Align NFR-10 to ADR-0009; PLT-09 wording; NFR-14 residency wording | P0 (NFR-10), P3 (NFR-14) | Requirements must match specs | n/a | Yes (requirement change) |
| CP-09 | `docs/04-specs/flows/03-user-flows-admin.md` D-20; `screens/admin/01-access-and-shell.md` A-01; `screens/admin/09-settings-and-privacy.md` A-12, A-48 | Enrol after phone sign-in; no TOTP step | SR-01, SR-02 | Add TOTP step for enrolled users; officer roles pending until enrolment; MFA reset and recovery screens; export confirmation dialog | P0 | Built on mocks in sprint 1 | E2E sign-in journeys | With FD-1 |
| CP-10 | `docs/04-specs/acceptance/wave-1-acceptance-tests.md` | AT-PLT-01 to 16, AT-FIN-01 to 33 | Missing security criteria | Add AT-PLT-17 to AT-PLT-26 and AT-FIN-34 to AT-FIN-38 (section 8) | P0 (IDs), filled by gate | Traceability | Itself | Founder approves |
| CP-11 | `docs/07-security-compliance/threat-model-wave-1.md` | T1 to T20 | New threats | Add T21 to T26 (section 3 rows 2, 3, 5, 6, 7, 9); update T3, T8, T15, T17 controls; add "committee as attacker" residual | P0 | Threat model drives tests | Links to AT IDs | No |
| CP-12 | `docs/04-specs/accounting/reconciliation-rules.md` 1 and 5; `posting-rules.md` invariants; `payments/direct-upi.md` | No continuity or tie-out | SR-14 | Running-balance continuity on import (reject or flag); closing balance invariant; auto-verify default off; second officer for bulk accepts above a limit; new invariants: unique reversals, allocations within limits | P2 before W1-S11 | Malicious treasurer | AT-FIN-38 | Yes (FD-5) |
| CP-13 | `docs/04-specs/flows/06-system-sequences.md` D-61; `ADR-0002` note | Webhook verify and fetch | SR-15 | Secret resolution per gateway account; merchant, society and amount match on the fetched payment; invalid events stored without blocking the id | P2 before W1-S10-02 | Payment integrity | AT-FIN-36 | No |
| CP-14 | `docs/04-specs/api/endpoint-catalogue.md` (generated) and `docs/01-product/11-product-wide-requirements.md` GEN-08, GEN-20 | Files `signed_in`; export under `plt.society.update` | SR-11, SR-17 | File access follows the owning object; export needs step-up, notifies officers, link life 15 minutes | P2 | BOLA, exfiltration | AT-PLT-22, AT-PLT-24 | No |
| CP-15 | `docs/03-engineering/43-security-privacy.md` 43.1 to 43.4 | Checklist | Gaps above | Add rows: own-record suite, file authorisation, export step-up, Actions hardening, SAST; 43.2 residency wording and CERT-In; 43.4 pen test gate "before real resident data" | P1/P3 | Release gates | Release checklist | No |
| CP-16 | `docs/03-engineering/44-testing-release.md` 44.1, 44.4 | Test layers; DoD item 7 | SR-24, SR-25 | Add layers: dependency audit (pip-audit, pnpm audit), Semgrep with project rules, zizmor for workflows, IaC scan when `infra/` exists; DoD item 7 per FD-3 | P1 | Free, catches AI mistakes | CI | Yes (FD-3) |
| CP-17 | `docs/05-delivery/backlog/wave-1.md` | Tickets | Controls need homes | Extend W1-S0-02 (security CI); add W1-S0-09 "Security baseline in CI" if you prefer a separate ticket; extend W1-S5-02, S5-03, S5-04, S5-06, S6-04, S6-09, S10-02, S11-01, S15-01, S15-02 acceptance with the new AT IDs | P1 | One process, no parallel tracker | n/a | Founder approves backlog |
| CP-18 | `docs/05-delivery/gstack-operating-model.md` sections 3, 5, 8 | Ticket loop | No security step | Section 10 of this audit | P1 | Workflow | n/a | Yes (adopt `/cso`) |
| CP-19 | `CLAUDE.md` | Sections 3 to 6 | Security rules scattered | Section 11 of this audit | P1 | Every session reads it | n/a | Yes |
| CP-20 | `docs/03-engineering/41-frontend-web-mobile.md` 41.2 | Auth bullet | SR-30 | Same registrable domain; cookie attributes; middleware is UX only; `no-store`; relative redirects only | P2 before W1-S5-03 | Web session safety | E2E | No |
| CP-21 | `docs/03-engineering/45-observability-operations.md` 45.2; `docs/06-operations/runbooks.md` RB-07 | Alerts, breach steps | SR-26, SR-33 | Security alerts list; RB-07 adds CERT-In 6-hour step, a 24-hour target to inform societies, evidence preservation for 180 days | P3 | Compliance and detection | Drill | Lawyer confirms |
| CP-22 | `docs/07-security-compliance/privacy-dpdp.md`, `legal-and-compliance-checklist.md` | Plan and checklist | SR-26 to SR-29 | Correct notification date (13 November 2025, G.S.R. 846(E)); add CERT-In, fiduciary role for platform processing, minors, erasure design; audit stores ids not values | P3 | Legal readiness | n/a | Lawyer |
| CP-23 | `docs/06-operations/environments-and-access.md` | Secrets, access | Infra gaps | Only the payment worker role reads `society/<id>/gateway`; GitHub OIDC to AWS when AWS opens; KMS key for cross-region copies; Claude Code settings deny reading `.env*` | P1/P3 | Least privilege | IaC scan | No |
| CP-24 | `.github/workflows/docs.yml` (not under `docs/`) | Tag-pinned actions, default permissions | SR-25 (my own earlier work) | Pin to commit SHAs, add `permissions: contents: read` | P1 | Same standard everywhere | CI | No |
| CP-25 | `docs/00-index.md`, `docs/05-delivery/CHANGELOG.md`, `docs/02-business/35-open-questions-decisions.md`, `docs/09-discussions/` | Index and records | New files and decisions | Index rows for ADR-0008, ADR-0009 and this audit record; changelog bullet; D-13 onward for FD-1 to FD-5 | P0 | `check_docs.py` requires index rows | `mkdocs build --strict`, `check_docs.py` | No |

---

## 8. Security acceptance-test matrix

Existing IDs keep their meaning. Proposed IDs (in bold) continue the current numbering.

| Control | Requirement | Acceptance test | Stage |
| --- | --- | --- | --- |
| Code limits | PLT-01, NFR-10 | AT-PLT-02 (extend: per-phone cap across challenges) | P2, W1-S5-03 |
| TOTP at sign-in for MFA roles; officer role pending until enrolled | PLT-01, NFR-10 | **AT-PLT-17** | P2, W1-S5-03 (designed P0) |
| Step-up uses TOTP for MFA roles | NFR-10 | AT-PLT-05 (update wording) | P2, W1-S5-03 |
| Refresh reuse revokes the family; revoked session refused on the next request | PLT-01 | **AT-PLT-18** | P2, W1-S5-03 |
| Role end takes effect on the next request; sessions revoked | PLT-04 | **AT-PLT-19** | P2, W1-S6-04 |
| Own-record scope, generated from `x-scope` | NFR-10 | **AT-PLT-20** | P2, W1-S6 onward |
| Invitation cannot grant a role above the inviter | PLT-04, PLT-05 | **AT-PLT-21** | P2, W1-S6-04 |
| File access follows the owning object | GEN-08 | **AT-PLT-22** | P2, W1-S5-06 |
| Support grant: before approval nothing, after `ends_at` nothing, never finance | PLT-09 | **AT-PLT-23** | P2, W1-S15-02 |
| Full export needs step-up and notifies officers | GEN-20 | **AT-PLT-24** | P2, W1-S15-01 |
| Tenant context empty at the start of every pooled transaction; no session `SET` | NFR-11 | **AT-PLT-25** | P2, W1-S5-01 |
| Worker processes only its job's society; system lookups via named functions only | NFR-11 | **AT-PLT-26** | P2, W1-S5-02 |
| Society isolation (generated) | NFR-11 | AT-PLT-03 | P2, W1-S6-06 |
| Capability enforcement (generated) | NFR-10 | AT-PLT-04 | P2, W1-S5-04 |
| Beneficiary conflict | NFR-10 | AT-PLT-06 | P2 |
| Feature-off closed; kill switch reach | GEN-14, PLT-23 | AT-PLT-13, AT-PLT-14 | P2 |
| Maker-checker | FIN-04 | AT-FIN-02 | P2 |
| Journal immutability | FIN | AT-FIN-22 | P2 |
| Double reversal rejected | FIN | **AT-FIN-34** | P2, W1-S7 |
| Audit, approval, receipt, allocation immutable, including TRUNCATE | FIN, NFR-08 | **AT-FIN-35** | P2, W1-S5-02 and S7 |
| Forged, replayed and cross-merchant webhooks rejected; genuine event still processed | FIN-07 | **AT-FIN-36** | P2, W1-S10-02 |
| Creator cannot approve, enforced by the database too | FIN-04 | **AT-FIN-37** | P2, W1-S7 |
| Statement continuity and closing-balance tie-out | FIN-08, FIN-09 | **AT-FIN-38** | P2, W1-S11 |
| Claims never mark paid; no bank record, no payment | FIN-08, FIN-38 | AT-FIN-12, AT-FIN-33 | P2 |
| Duplicate statement | FIN-08 | AT-FIN-16 | P2 |
| Upload scanning, no SVG, size and type checks, attachment disposition | GEN-08 | Upload tests (give them an ID inside AT-PLT-22) | P2 |
| CSV formula injection | GEN-20 | Export test (T10) | P2 |
| Restore drill, runbooks rehearsed | NFR-09 | W1-S15-06 | P3 |
| External penetration test, no open high findings | NFR-13 | W1-S15-05 | P3 (before real data) |

---

## 9. Updated secure development plan (P0 to P4)

**P0, before bootstrapping (documents and decisions only):**

1. Founder decisions FD-1, FD-2, FD-3 (section 13).
2. Write ADR-0008 and ADR-0009; update capability matrix MFA scope, NFR-10, D-20, A-01, A-48.
3. Contract additions for auth (CP-02, auth part) and regenerate; mocks then include the new states.
4. Add the new AT IDs and threat rows (CP-10, CP-11).
5. Index, changelog and decision records; `check_docs.py` and `mkdocs build --strict` pass.

**P1, phase 0 bootstrap (inside the existing tickets W1-S0-01 and W1-S0-02):**

1. CI: gitleaks (exists), `pip-audit` and `pnpm audit` (fail on critical), Semgrep CE with project rules (raw SQL outside approved files, `SET` without `LOCAL`, `set_config(..., false)`, router without `require(`, `float` near `_paise`, `BYPASSRLS` or `disable row level security` in migrations), zizmor on workflows. All free.
2. Every workflow: Actions pinned to commit SHAs, `permissions: contents: read` by default, no secrets in pull requests from forks, Dependabot alerts and version updates on.
3. Lockfiles committed and enforced (`uv lock --check` or equivalent, `pnpm install --frozen-lockfile`).
4. `.env*` ignored; Claude Code project settings deny reading `.env*` and production paths.
5. Branch protection (exists), plus required review per FD-3.
6. Skeleton `core/db.py` stub uses `SET LOCAL` only; the lint rule exists before any real query.
7. CLAUDE.md security section (section 11) committed.

**P2, before each sensitive feature (gates on existing tickets):**

| Before | Must exist |
| --- | --- |
| W1-S5-01 core kernel | Context hygiene test (AT-PLT-25); idempotency scope; RFC 9457 security codes |
| W1-S5-02 platform and core migrations | ADR-0008 roles, grants and SECURITY DEFINER functions; immutability triggers for audit and approvals; partition privileges; grants test; RLS coverage including partitions |
| W1-S5-03 auth | ADR-0009 implemented; AT-PLT-17, AT-PLT-18; recovery codes; MFA reset; cookie and domain rules; per-request session check |
| W1-S5-04 permissions | Custom role ceiling; derived `requires_mfa`; `x-scope` in generator |
| W1-S5-06 files | Object-derived file access (AT-PLT-22); parser limits; attachment disposition |
| W1-S6 resident endpoints | Own-record suite (AT-PLT-20) generated and green |
| W1-S6-04 invitations and roles | AT-PLT-19, AT-PLT-21; officer notifications |
| W1-S6-09 owner console | Platform staff TOTP; console session separation; audited `platform_roles` |
| W1-S7 finance migrations | Unique reversals, DB maker-checker, non-empty entries, balance table key fix, receipts and allocations immutable (AT-FIN-34, 35, 37) |
| W1-S10-02 gateway | Webhook rules (AT-FIN-36); gateway secrets readable only by the payment worker |
| W1-S11 statement import | Continuity and tie-out (AT-FIN-38); auto-verify default per FD-5 |
| W1-S15-01 privacy and exports | Export step-up (AT-PLT-24); erasure design approved by lawyer |
| W1-S15-02 support | AT-PLT-23 |

**P3, before the pilot with real resident data:**

1. External specialist review of `core/auth`, `core/tenancy`, `core/permissions`, ADR-0008 functions and `fin/posting` (per FD-3).
2. External penetration test (W1-S15-05) with no open high findings; full `/cso` comprehensive run beforehand.
3. Lawyer sign-off: DPA, privacy notice, fiduciary role, CERT-In applicability, retention periods (OQ-9), minors.
4. Production: AWS SSO with MFA, root locked, GuardDuty on, S3 public access block at account level, KMS for backups and cross-region copies, 180-day log retention in India, break-glass tested, restore drill done.
5. Security alerts (CP-21) live; RB-07 rehearsed once as a table-top exercise.
6. Sub-processor list published; residency wording corrected.

**P4, before paid production launch:**

1. Fix all medium findings from the pen test or accept them in writing.
2. Release checklist includes security gates (exists) and the new AT IDs.
3. Cyber insurance (legal checklist item 15) in place.
4. Annual pen test and quarterly `/cso` comprehensive runs on the calendar.

---

## 10. Security inside gstack

**Verified:** gstack is **not installed** in this environment (`.claude/skills` holds only `feature-forge`, `founder-cfo` and `the-fool`), so I could not run any gstack command. The upstream gstack repository has a `/cso` (Chief Security Officer) skill with `--diff`, `--scope`, `--owasp` and `--supply-chain` modes, according to its published `SKILL.md`. Confirm the exact names after install with `/gstack-upgrade` and the README, as `gstack-operating-model.md` already instructs. `/cso` is not mentioned in the operating model today.

**Proposed ticket loop (edits section 3 of `gstack-operating-model.md`, no new tracker):**

| Step | What | Skill or check |
| --- | --- | --- |
| 1 | Read requirement, spec and the security contract: capability, `x-scope`, `x-feature`, threat rows, AT IDs | Ticket prompt (add the line "List trust boundaries, capabilities and security AT IDs in the plan") |
| 2 | Identify trust boundaries and affected permissions | `/plan-eng-review` with a security question set: tenant context, capability and scope, money effects, personal data, external input |
| 3 | Decide the security acceptance tests | Plan lists AT-PLT and AT-FIN IDs; missing ones become a spec question, not an invention |
| 4 | Engineering plan review | `/plan-eng-review`; `the-fool` red-team for money and access flows (already planned) |
| 5 | Implement with tests first | Claude Code; `/careful` or `/guard` and `/freeze` in sensitive paths (exists) |
| 6 | Review for security regressions | `/review`, then `/cso --diff` on any ticket touching section 5 sensitive paths |
| 7 | Run tests | CI: generated suites (isolation, capability, own-record, feature-off), Semgrep, audits |
| 8 | Specialist human review | Per FD-3, for core auth, tenancy, permissions, DB functions, finance posting, webhooks, infra |
| 9 | Release readiness | `/ship` with the release checklist; `/cso` comprehensive before each wave gate and before the pilot |

The vendored "AI-Generated Code Security Auditor" planned for phase 0 overlaps with `/cso --diff`. I recommend dropping it and using `/cso` (one fewer third-party file to vet) unless `/cso` turns out not to fit after install.

---

## 11. Proposed CLAUDE.md amendments

**Add** a short section after section 3 (keeps every existing rule):

```markdown
## 3a. Security rules (always)

Details: docs/07-security-compliance/threat-model-wave-1.md, ADR-0008, ADR-0009, docs/03-engineering/43-security-privacy.md.

- Tenancy: set context only with `SET LOCAL` (or `set_config(..., true)`) inside the transaction. Never use a role with BYPASSRLS, never connect as the owner, never disable RLS. Cross-society lookups only through the named database functions in ADR-0008.
- Authorisation: every operation has `x-capability`, `x-scope` and `x-feature`; the server checks all three. Hiding a button is never security. Files, exports and jobs follow the owning record's rules.
- Identity: MFA roles verify the authenticator code at sign-in and for step-up (ADR-0009). Never weaken OTP limits, token rotation or session checks.
- Money: amounts come from the server. Postings only through `fin/posting.py`; append-only tables are never updated or deleted; one reversal per entry.
- Input: Pydantic models forbid unknown fields on writes; no raw SQL outside approved files; uploads and imports go through the scanning and parser limits.
- Integrations: verify the webhook signature, then confirm with the provider; outbound calls only to allow-listed provider hosts, only from jobs.
- Secrets: never read, print or commit `.env*`, tokens or keys; no production credentials or data in any session.
- Every security-relevant change adds or updates a test named with its AT ID; generated security suites must stay green.
- Never trade a security control for convenience, speed or a passing build. If a rule blocks the work, stop and ask.
```

**Clarify** in section 3, "Ledger" bullet: keep the sentence, add "(enforced by database triggers; see the schema)". In section 4, add "and the database functions defined by ADR-0008". In section 6, add "`/cso --diff` for sensitive-area changes; `/cso` comprehensive before each wave gate". **Remove:** nothing.

---

## 12. Pre-bootstrap security checklist

Phase 0 may start when every box is ticked:

- [ ] FD-1 (second factor), FD-2 (database access paths) and FD-3 (review model) decided and recorded.
- [ ] ADR-0008 and ADR-0009 written and Accepted.
- [ ] Capability matrix, NFR-10, D-20, A-01 and A-48 agree on one MFA rule.
- [ ] Auth contract additions generated; `openapi.yaml` regenerated, not hand-edited; Redocly lint passes.
- [ ] New AT IDs and threat rows added and indexed.
- [ ] CLAUDE.md security section added; no existing rule removed.
- [ ] W1-S0-02 acceptance includes the P1 CI security steps; `docs.yml` hardened.
- [ ] Specialist reviewer engaged, or the FD-3 alternative booked (phase 0 step 1 already requires this).
- [ ] `python3 tools/docs-site/check_docs.py` and `mkdocs build --strict` pass.

Items that do **not** block phase 0 (they have later gates): schema DDL fixes (before W1-S5-02 and W1-S7), privacy and legal work (P3), production infrastructure (sprint 13 onward under D-10).

---

## 13. Founder decisions required

### FD-1 Second factor and step-up

- **Recommended:** members whose roles hold money capabilities (approve, verify, reverse, publish, pay, close, manage roles) and all platform staff must enrol an authenticator app (TOTP) with 10 hashed recovery codes. Sign-in becomes: phone code, then TOTP. Step-up asks for TOTP. Residents keep phone code only. New officers' roles stay pending until enrolment, and other officers are notified when a role becomes active.
- **Alternatives:** (b) TOTP only for step-up, phone code at sign-in: cheaper UX, but a SIM-swapper can still read all society data. (c) SMS step-up as today: no protection against SIM swap. (d) Passkeys now: strongest, but more build work and uneven support on low-end Android; plan for wave 2.
- **Security:** (a) closes SR-01 and SR-02; (b) protects money but not data; (c) leaves T3 open.
- **Cost and complexity:** (a) about 2 to 3 extra days in W1-S5-03 and two screens; no running cost (TOTP is free, unlike SMS).
- **Why:** treasurers and presidents are the high-value targets, SIM swap is a known fraud pattern in India, and TOTP also saves SMS cost on step-up.

### FD-2 Database access paths for system work

- **Recommended:** ADR-0008 as outlined (no BYPASSRLS anywhere; named SECURITY DEFINER lookups; separate worker, auth and platform roles; grants in the schema).
- **Alternative:** one `app_system` role with BYPASSRLS for workers and platform code. Simpler, but any bug in a worker or console becomes a cross-tenant leak, and RLS stops being the safety net in exactly the code that runs unattended.
- **Cost:** about 1 to 2 days of design and tests inside W1-S5-01 and W1-S5-02; no running cost.
- **Why:** this is the one decision that is genuinely expensive to change after tables and workers exist.

### FD-3 Review model for a solo founder

- **Recommended:** keep a paid part-time backend reviewer (already in phase 0 step 1) but limit mandatory human review to a short list: `core/auth`, `core/tenancy`, `core/permissions`, ADR-0008 functions and grants, `fin/posting` and reconciliation, webhooks, `infra/`. Batch reviews weekly. Everything else: `/review` plus `/cso --diff` plus green generated suites. Rewrite DoD item 7 accordingly.
- **Alternatives:** (b) AI review only until the pen test: cheapest, highest risk in exactly the areas AI hides mistakes. (c) Human review of everything: not affordable.
- **Cost:** for budgeting, assume a few hours a week during sprints 5 to 11, then less. This is an assumption to check against real quotes.
- **Why:** it matches 37.4's own honest note on skills and risk.

### FD-4 Account and society recovery policy

- **Recommended:** a lost authenticator is reset by two other officers plus a 24-hour delay with notifications to all officers; a society with no remaining admin is recovered by the platform only with a signed general body or committee resolution and two officers' confirmation, recorded in the audit log.
- **Alternative:** the platform admin resets on request. Faster, but it is the social-engineering path attackers use.
- **Cost:** small; one screen and one runbook.

### FD-5 Statement import trust

- **Recommended:** auto-verify off by default for new societies; an imported statement must pass running-balance continuity; bulk acceptance above a limit you set (for example Rs 50,000 in one import) needs a second officer; a monthly closing-balance tie-out invariant blocks period close.
- **Alternative:** keep as specified (one treasurer imports and accepts): fastest for treasurers, weakest against insider fraud.
- **Cost:** about 1 day in W1-S11; slight extra work for treasurers in large months.
- **Why:** treasurer fraud is the realistic insider risk this product exists to reduce.

---

## 14. Where outside expertise is required

| Need | Who | When |
| --- | --- | --- |
| DPDP role split (processor vs fiduciary for platform processing), minors, retention periods (OQ-9), DPA and notices, CERT-In applicability and reporting format | Indian technology and privacy lawyer | P3, book during sprints 10 to 12 |
| Review of auth, tenancy, ADR-0008 functions and ledger posting | Senior backend engineer (FD-3) | P2 gates from sprint 5 |
| Penetration test | External tester | P3, sprint 15 |
| Accounting treatment of reversals, tie-outs and invariants | Chartered accountant (already required before sprint 7) | Before W1-S7 |
| Razorpay partner sub-merchant webhook model | Razorpay partner support | Before W1-S10-02 |

---

## 15. Verification notes and sources

**Verified in the repository:**

- Schema: line numbers cited above.
- Contract: parsed `openapi.yaml`. It has 240 operations, all with `x-capability`, and 7 public or webhook operations. `notices/{id}/send` and `reminders/send-now` have no `Idempotency-Key`, and `S/files/{file_id}` uses `signed_in`.
- Other documents: `capability-matrix.md` lines 20, 24, 37, 76, 122; `flows/03-user-flows-admin.md` D-20; `screens/admin/01-access-and-shell.md` A-01; `endpoint-catalogue.md` rows 14 to 29 and 101 to 103.

**Retraction:** an early pass suggested there was no endpoint to end a role assignment. That was wrong: `post_role_assignments_assignment_id_end` exists. It is not in this report.

**Outside sources:**

- **AWS, Avoiding pinning an RDS Proxy:** RDS Proxy does not pin on `SET LOCAL`. For PostgreSQL, a session `SET` and prepared statements do pin.
- **DPDP Rules 2025:**
  - The Rules were notified 13 November 2025 (G.S.R. 846(E)). Rules 3, 5 to 16, 22 and 23 apply from 13 May 2027.
  - Breach reporting: an intimation to the Board without delay, then a detailed report within 72 hours.
  - Sources: Mondaq (Ikigai Law, Mansukhlal Hiralal), AZB, Bar and Bench, AMLEGALS.
- **CERT-In Directions of 28 April 2022:** incidents must be reported within 6 hours, and ICT logs kept for 180 days. Sources: Mondaq, AZB, PSA Legal, Internet Society brief.
- **gstack `/cso` skill:** the published `SKILL.md` template and listings (raw.githubusercontent.com garrytan/gstack `cso/SKILL.md.tmpl`; skills registries). To be re-checked after installation.
- **CVE-2025-29927 (Next.js middleware bypass):** cited from my knowledge and not re-checked in this session. Verify before quoting it in the docs.

---

## 16. Founder decisions, consistency check and outcome (12 November 2026)

### Decisions

| Decision | Founder's answer | Where it now lives |
| --- | --- | --- |
| FD-1 | Approved: TOTP at sign-in and step-up for financial and privileged roles and platform staff. Residents stay on phone codes unless their privileges require more | ADR-0009 sections 1 to 3 |
| FD-2 | Approved on condition: explicit roles, least privilege, narrow cross-tenant functions, after a deeper SECURITY DEFINER review | ADR-0008 (section 6 holds the review, tested on PostgreSQL 16.15); final acceptance is D-15 |
| FD-3 | Approved: automated reviews throughout, independent human review for critical components, with when each is required | `gstack-operating-model.md` section 5a; DoD items 7, 8, 8a; `44-testing-release.md` 44.4 |
| FD-4 | Approved with changes: recovery designed for one, two or more officers; never permanently unrecoverable; resistant to social engineering | ADR-0009 section 4 |
| FD-5 | Approved with changes: auto-verify off by default; statements untrusted; continuity alone not proof; independent verification and maker-checker thresholds | `reconciliation-rules.md` section 8; D-14 for the default thresholds |

### Consistency check before editing

Each decision was checked against the requirements (BRD and PRD), the finance workflows and the accepted ADRs. **Nothing contradicted an approved requirement, so nothing needed a stop for approval.** What was found and how it was handled:

1. **FD-1 against NFR-10.** NFR-10 requires multi-factor for "committee and platform staff". A narrow reading of FD-1 (financial roles only) would have dropped committee members and auditors. Resolution: the second factor is required for any member holding a capability with scope `Y` outside the resident baseline. That covers the president, secretary, treasurer, manager, committee member and auditor. It meets NFR-10 as written and FD-1's clause on privileges. **Consequence to note:** committee members and auditors who never touch money will also need an authenticator.
2. **FD-1 against PLT-01 (email and password option for committee and auditors).** The password is only a first factor; the authenticator still follows. No conflict.
3. **FD-4 against RES-16** (phone recovery, wave 2) **and A-48** (phone change with a code). No scope change. A lost number is handled in wave 1 by moving the roles to a new account under the same approval thresholds. Changing the number while the person still controls the old one stays as specified; members who require a second factor also give an authenticator code.
4. **FD-4 against the setup wizard** (at least two money approvers before billing) **and `plt.member.last_admin`.** Both kept. One-officer societies exist only before billing starts, and the N = 1 and N = 0 recovery paths cover them.
5. **FD-5 against FIN-38** ("confirmation by bank statement auto-match") **and A-04 settings** (auto-verify off by default). Auto-verify was already off by default, and matching stays automatic: only verification needs a person (or auto-verify within limits when a society turns it on). ADR-0006 is still Proposed, and it now has a security addendum.
6. **FD-5 against FIN-09 and the capability matrix.** Consistent. A new capability `fin.statement.attest` (president, secretary, treasurer) was added to the Draft matrix.
7. **FD-3 against DoD item 7** ("a second person"). Replaced by the review table, as decided.
8. **PLT-09 "consented impersonation view".** Clarified under ADR-0001 precedence (the capability matrix governs) without changing the requirement text: a support view with SUP capabilities, never acting as the user.
9. **NFR-14 "data residency in India".** Requirement text unchanged; scope clarified (database, files, backups); the sub-processor question went to the lawyer (legal checklist item 19).
10. **Pen test timing.** 43.4 said "before the first paying society"; the backlog already had it before the pilot. The stricter gate (before any real resident data) was adopted.
11. **New open questions:** Razorpay's webhook secret model for partner sub-merchants (OQ-21) and the installed name of gstack's security skill (OQ-22).

### Corrections to this audit found while implementing

- **SR-03 and the first ADR-0008 sketch** proposed SECURITY DEFINER functions "owned by `migrator`". The PostgreSQL 16 tests showed that, with forced RLS, a function owned by the table owner sees nothing. The functions are therefore owned by a dedicated `xt_lookup` role with role-targeted policies, in their own schema (ADR-0008 section 6, findings 1 and 2).
- **Section 3, row 9** suggested job claiming through a function. The final design uses a role-targeted policy on the queue for `app_worker`, which is simpler and was tested.

### Outcome

The documents were updated in dependency order (ADRs, schema, contract generator, specifications, delivery documents, CLAUDE.md). The readiness verdict is in `docs/07-security-compliance/pre-bootstrap-security-readiness.md`.

## 17. Targeted final review (12 November 2026, afternoon)

The founder accepted the architecture in principle and asked for four focused checks before authorising Phase 0.

1. **ADR-0008 implementation.**
   - Method: the schema was applied with only the documented infrastructure step, and every privilege of every role was listed.
   - Ten defects were found and fixed, all by narrowing privileges (ADR-0008 section 7).
   - The most important: the migration model was incomplete (the earlier harness hid it); the API could read every society's webhook payloads; a society could write its own platform invoices, subscription, owner overrides and status; the platform role could activate support access without the society; webhook verification was assigned to the API, which cannot read gateway secrets.
2. **Refresh-token grace (confirmed defect).** Returning the newer token pair for a reuse within 10 seconds would also hand it to a thief replaying in that window, and the session id cannot tell them apart. Corrected: a rotated token never yields tokens, a single benign race gets 409 without revocation, any other reuse revokes the family, and clients refresh one at a time (Web Locks). ADR-0009 section 5, AT-PLT-18, T27.
3. **Recovery threat model.** The earlier design let documents plus a single platform admin, or one officer plus a platform check against records that officer controls, move privileges to a new account. Corrected:
   - low-risk and high-risk recoveries are separated;
   - member attestations from long-standing owners of different units are required for high-risk cases with one or no other officer;
   - documents and the registered email are never enough;
   - identity is matched to records as they stood 30 days earlier;
   - the platform cannot complete a case (enforced in the database);
   - a small-society fallback uses outside documents and longer cooling-off.

   ADR-0009 section 4, AT-PLT-27, R-17, T25, T28.
4. **MFA scope** recorded as D-16. No document changed meaning: ADR-0009 section 1 already derived exactly this list.

The corrections are listed for founder confirmation as D-17.
