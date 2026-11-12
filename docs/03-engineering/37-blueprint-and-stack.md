# 37. Engineering blueprint (Part B): read this first

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 37. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

Sections 1 to 36 say **what** to build. Sections 37 to 47 say **how** to build it: the stack, the code layout, the rules every piece of code follows, the database, the apps, the hosting, security, testing, operations, how to work with AI coding assistants, and a sprint-by-sprint plan for wave 1. They are written so that a developer, or an AI assistant given a section and a requirement ID, can produce consistent code without guessing.

## 37.1 How to use Part B

1. Pick a requirement ID from sections 11 to 25 or 36 (for example FIN-04).
2. Read its module section for the business rules and acceptance criteria.
3. Read sections 38 to 40 for where the code goes and how it must be written.
4. Give the AI assistant the template in section 46 with those three pieces.
5. Review the output with the checklist in section 46.4, then run the tests (section 44).

## 37.2 Design goals

| Goal | What it means in practice |
| --- | --- |
| Correct money | Double-entry ledger, integer paise, no balance ever edited directly, every change audited |
| Isolation | One society can never see another's data, enforced in the database as well as the code |
| Scale | Start small and cheap, grow to hundreds of thousands of homes by adding machines, not rewriting code |
| Simplicity | One backend codebase (modular monolith), one database engine, few moving parts until load requires more |
| AI-friendly | Strict, repeated patterns, typed everything, generated API clients, tests beside code, so AI output can be checked mechanically |
| Replaceable vendors | Every outside service behind an interface (section 24) |

## 37.3 Technology stack

Use the latest stable release of each item at project start and pin exact versions in lock files. Upgrade deliberately, one item at a time, with tests passing.

| Layer | Choice | Why | Alternatives rejected |
| --- | --- | --- | --- |
| Backend language | Python 3.12 or later | Readable, strong typing with type hints, large talent pool, good AI support | Node.js (decided earlier in favour of Python) |
| Web framework | FastAPI | Async, automatic OpenAPI documentation, Pydantic validation | Django (heavier, less natural for API-first) |
| Validation and settings | Pydantic v2, pydantic-settings | One way to define request, response and config shapes | Marshmallow |
| ORM and migrations | SQLAlchemy 2 (async, with asyncpg) and Alembic | Mature, explicit SQL control, versioned migrations | Raw SQL only (slower to build safely) |
| Database | PostgreSQL 16 or later | Transactions for money, row-level security, JSON, full-text search, partitioning | MySQL (weaker RLS), MongoDB (no multi-row transactions fit for ledgers at this simplicity) |
| Job queue | Postgres-backed queue (Procrastinate library, or the in-house SKIP LOCKED design in the architecture specification) | No extra infrastructure in wave 1; jobs commit atomically with data (outbox) | Celery with RabbitMQ (more to run) |
| Cache and real-time | Redis 7 (from wave 2) | Pub/sub for gate approvals, rate limits, short-lived codes | Kafka (overkill) |
| Package and tooling | uv (packages), Ruff (lint and format), mypy or Pyright (types), pytest, Hypothesis (property tests) | Fast, consistent, enforced in CI | pip and Poetry |
| Web frontend | Next.js (App Router) with React and TypeScript | Server rendering for fast first load on low-end phones, one framework for admin and resident web | Plain React SPA |
| Web UI kit | Tailwind CSS and shadcn/ui components | Copy-in components you own; no lock-in | Material UI |
| Forms and data | React Hook Form with Zod; TanStack Query | Typed forms, server-state caching and retries | Redux for server data |
| API client | Generated from the backend OpenAPI file (openapi-typescript with openapi-fetch, or Orval) | Frontend types always match backend; AI cannot invent fields | Hand-written fetch calls |
| Mobile | React Native with Expo (Expo Router, EAS Build and Updates) | One TypeScript codebase for Android and iOS, shares types and logic with web | Flutter (second language), native Kotlin and Swift (two teams) |
| Mobile offline store | expo-sqlite with a small sync layer (guard app) | Reliable local queue for gate entries | Realm |
| Push | Firebase Cloud Messaging and Apple Push, through Expo Notifications | Standard, free at this scale | Third-party push vendors |
| Hosting | AWS Mumbai region (ap-south-1) | Data stays in India, managed Postgres and Redis, mature | Single VPS (no failover) |
| Infrastructure as code | Terraform | Repeatable environments, reviewable changes | Manual console setup |
| CI/CD | GitHub Actions | Close to the code, cheap | Jenkins |
| Errors and monitoring | Sentry (errors), OpenTelemetry with Grafana or CloudWatch (metrics, logs, traces) | Trace a user complaint to the failing line | Logs only |

## 37.4 Honest note on skills and risk

The founder is a frontend developer and plans to use AI assistants for backend, database, mobile and infrastructure work. This is workable for most of the product because Part B fixes the patterns. Three areas carry risks that AI output can hide and a non-specialist will not see in review:

1. **The ledger and payment flows (FIN).** A subtle bug loses or misstates money.
2. **Tenant isolation and authentication.** A gap leaks one society's data to another.
3. **Infrastructure and security settings.** One wrong setting exposes the database or files.

Recommendation: engage an experienced backend engineer, at least part-time or as a paid reviewer, to review every change in these three areas before release, and commission an external security test before the first paying society. Budget for this from wave 1. Everything else can be built with AI assistance under the rules in section 46.
