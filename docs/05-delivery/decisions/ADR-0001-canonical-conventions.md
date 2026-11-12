# ADR-0001: Canonical conventions and document precedence

Status: Accepted (founder to confirm)
Date: 2026-11-12
Deciders: Founder (Sanjay), acting engineering lead

## Context

CommunityOS was specified in two documents written at different times:

1. **Architecture specification v1** (`docs/03-engineering/architecture-spec-v1.md`), finance-first, which uses the word `association` and its own naming.
2. **BRD and PRD** (`docs/01-product`, `docs/02-business`, `docs/03-engineering/37` to `47`), the full product, which uses `society` and module-prefixed table names.

They disagree in a few places. AI assistants that read both would produce inconsistent code. This ADR fixes one answer for each conflict.

## Decision 1: Precedence when documents disagree

From highest to lowest:

1. `docs/05-delivery/decisions/` (ADRs, newest first)
2. `docs/04-specs/` (approved specs)
3. `docs/03-engineering/37` to `47` (engineering blueprint)
4. `docs/01-product/` and `docs/02-business/` (requirements)
5. `docs/03-engineering/architecture-spec-v1.md` (reference for deep finance design)

**This repository's `docs/` folder is the master from now on.** The online BRD document is a snapshot of 12 November 2026 and is not updated further. Changes to requirements are made here by pull request.

## Decision 2: Canonical terms and names

| Topic | Canonical choice | Notes |
| --- | --- | --- |
| Tenant word | `society` in product text, UI and code (`society_id`) | Means the same as "association" in the architecture spec and "RWA" in sales material |
| Table names | `<module>_<entity>`, singular, snake_case (`fin_invoice`) | Architecture spec names map one to one: `invoices` becomes `fin_invoice`, `journal_lines` becomes `fin_journal_line` |
| Primary keys | `id uuid` (UUIDv7) plus `unique (society_id, id)`; foreign keys between tenant tables are composite `(society_id, x_id)` | Equivalent protection to the spec's composite primary key, simpler for the ORM |
| Ledger lines | `fin_journal_line` with `debit_paise` and `credit_paise`, exactly one positive per line | Replaces the signed `amount_paise` posting in BRD section 40.2. Accountants and AI both read debit and credit columns more reliably |
| Payment model | Claim, evidence, verification, payment, allocation, receipt (architecture spec section 11.3) | Mandatory. A resident is never shown "paid" before verification |
| Billing engine | Policy versions with components, largest remainder rounding (architecture spec section 11.1) | See `docs/04-specs/accounting/calculation-rules.md` |
| Error format | RFC 9457 `application/problem+json` with extra members `code`, `request_id`, `errors[]` | Replaces the custom error object in BRD section 39.1. See `docs/04-specs/api/error-codes.md` |
| State changes | Command endpoints `POST .../{id}/approve` (slash, not colon) | Router friendly; the architecture spec's `:approve` form is not used |
| Optimistic locking | `version` integer in the request body of updates and commands; 409 `stale_version` on mismatch; responses also return `ETag: "<version>"` | One mechanism for web, mobile and AI-written clients |
| Job queue | In-house PostgreSQL queue with `SKIP LOCKED` and an outbox table (architecture spec section 13) | Procrastinate is not used. One less dependency, design already written |
| Real-time | Polling in wave 1; Redis pub/sub and WebSocket from wave 2 | BRD section 31 |
| Mobile | Resident PWA in wave 1; native Expo resident app from wave 2; guard app wave 3 | BRD section 31 overrides the architecture spec's "PWA until measured need" for the gate |
| Money | Integer paise everywhere, `_paise` suffix, INR only | Unchanged |
| Time | `timestamptz` UTC; business dates as `date` in `Asia/Kolkata` | Unchanged |

## Decision 3: Wave 1 scope is the admin dashboard first

Wave 1 delivers the admin web dashboard end to end (setup, residents, finance, notices, helpdesk, reports), the resident web app (PWA) and WhatsApp notifications. Gate features start in wave 2. See `docs/05-delivery/backlog/wave-1.md`.

## Consequences

- `docs/03-engineering/39-backend-conventions.md` and `docs/03-engineering/40-database-design.md` remain valid for structure and patterns, but their error object and posting table are replaced by the specs named above. Notes at the top of those files point here.
- Any AI assistant that finds a conflict must follow this precedence and mention the conflict in its summary instead of silently choosing.
