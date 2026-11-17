# Phase 0: bootstrap, step by step

Goal: from an empty folder to a repository where gstack and Claude Code can build wave 1 safely. Do these in order. Each step says how to check it is done.

## Step 1: accounts and legal starters (founder, in parallel with steps 2 to 6)

Create the accounts in `docs/06-operations/environments-and-access.md`. Start TRAI DLT registration and the WhatsApp Business account now; they take time (legal checklist items 3 and 4). Engage a part-time senior backend reviewer.
**Done when:** GitHub, AWS (with billing alert), Vercel and Sentry exist; DLT application submitted; reviewer agreed.

## Step 2: repository

1. Create the GitHub repository `community-platform` (private). The repository name stays neutral even after the product is named (ADR-0005).
2. Copy this `docs/` folder and the root `CLAUDE.md` into it.
3. Add `.gitignore` (Python, Node, `.env*` except `.env.example`), `README.md` (one paragraph plus "start with docs/00-index.md").
4. Protect `main`: pull requests required, checks required, no force push.
**Done when:** the first commit contains docs and `CLAUDE.md`, and a direct push to `main` is rejected.

## Step 3: install gstack

Follow `gstack-operating-model.md` section 1. gstack stays global (no project copy); its version and commit are pinned in `.claude/skills/VENDORED.md`.
**Done when:** a Claude Code session in the repo lists the gstack skills, `/autoplan` is available, and `/cso` is confirmed and recorded in `gstack-operating-model.md` section 1 (no project copy of gstack).

## Step 4: skeleton (first ticket W1-S0-01, built with Claude Code)

Create the monorepo layout of `docs/03-engineering/38-repository-structure.md` (including `config/` copied from `docs/04-specs/config/starter/config/` and `scripts/config/` from `docs/04-specs/config/starter/scripts/config/`; ticket W1-S0-06 wires the loaders): `backend/` (FastAPI hello endpoint, uv, Ruff, pytest), `web/` (Next.js, TypeScript, Tailwind, shadcn/ui, Vitest), `packages/ui`, `packages/api-client`, `packages/api-mocks`, `packages/i18n`, `infra/docker/docker-compose.yml` (PostgreSQL 16, mail and SMS catchers, MinIO for S3), root `Makefile` with `setup`, `dev`, `test`, `lint`, `gen-client`, `seed-demo`.
**Done when:** `make setup && make dev` serves the web page and `/v1/health` locally; `make test` passes.

## Step 5: CI

GitHub Actions: lint, type check, tests (backend with a PostgreSQL service, web), OpenAPI generation check (`python docs/04-specs/api/generate_api_spec.py` then `git diff --exit-code`), OpenAPI lint (`npx @redocly/cli lint docs/04-specs/api/openapi.yaml --config docs/04-specs/api/redocly.yaml`, zero warnings), secret scanning (gitleaks), dependency audit, config check and brand lint (`docs/04-specs/config/README.md` section 8), dependency licence check against the allow list (engineering section 44).
Plus the security baseline of ticket W1-S0-09: Semgrep project rules, dependency audit, zizmor, Actions pinned to SHAs with `permissions: contents: read`, Dependabot, lockfiles enforced, Claude Code settings that deny `.env*`.
**Done when:** a pull request shows all checks and blocks merge on failure, and each security check is proven by a deliberately failing sample.

## Step 6: environments

Dev environment deployed from `main` (web on Vercel, API container on AWS ECS with RDS PostgreSQL, or a single small instance for dev only). Staging later in wave 1 (sprint 13).

**Decision D-10, option A (free tiers until launch):** until sprint 13, "dev environment" means the local Docker setup plus the web app on Vercel Hobby, and demos run from the laptop. Do not open the AWS account yet: the AWS free plan closes after 6 months. Open it around sprint 13 for staging, add budget alerts the same day, and upgrade to the paid plan before the 6 months end. See `docs/02-business/pre-launch-spend-plan.md`.
**Done when:** merging to `main` updates the dev web app on Vercel Hobby automatically; the local services start with `make services-up`; CI builds the API image and checks `/v1/health` on it. The hosted `https://api.dev.../v1/health` comes with W1-S13-07 (staging on AWS, sprint 13).

## Step 7: generate the API client and mocks

Generate `packages/api-client` (openapi-typescript and openapi-fetch) and MSW handlers in `packages/api-mocks` from `docs/04-specs/api/openapi.yaml`; seed fixtures from the demo data script (stub first).
**Done when:** the web app can call a mocked `GET /v1/me` and render the result.

## Step 8: approve the first specs

Read and approve (status line) at least: ADR-0001, ADR-0003, ADR-0008 (after reading its section 6 review), ADR-0009, design system, information architecture, screen specs for sprint 1 and 2 pages, capability matrix, threat model. The security readiness gate is `docs/07-security-compliance/pre-bootstrap-security-readiness.md`. Accounting specs must be approved (with a chartered accountant's comments) before sprint 7.
**Done when:** `docs/04-specs/README.md` shows those as Approved.

Phase 0 is complete when steps 2 to 8 are done. Then start sprint 1 of `backlog/wave-1.md`.
