# Environments, accounts and access

Status: Draft. Complete during phase 0 (`docs/05-delivery/phase-0-bootstrap.md`).

## Environments

| Environment | URL (placeholder) | Data | Deploys | Access |
| --- | --- | --- | --- | --- |
| Local | `localhost` | Seed and demo data | Developer | Developer |
| Dev | `brand.domains.dev_app`, `brand.domains.dev_api` | Demo data | Every merge to `main` | Founder, reviewers |
| Staging | `brand.domains.staging_app` | Demo data only | Release tag, approval | Founder, reviewers, pilot committee previews |
| Production | `brand.domains.app`, `brand.domains.api` | Real data | Release tag after staging sign-off | Founder (break-glass only for data access) |

**Timing (D-10, option A):** dev runs locally until sprint 13; staging and production on AWS start then (the AWS free plan lasts 6 months; see `docs/02-business/pre-launch-spend-plan.md`).

Domains are not written anywhere else: they live in `config/platform/brand.json` (ADR-0005). Until real domains are bought, the reserved `platform.example` placeholders are used.

## Accounts to create (owner: founder; record in a password manager, never in the repo)

| Account | Notes |
| --- | --- |
| Domain and DNS | Route 53 hosted zone |
| AWS organisation with separate accounts for dev-staging and production | SSO with multi-factor; billing alerts; root account locked away |
| GitHub organisation | Branch protection on `main`: pull request, passing checks, no force push |
| Vercel team | Linked to the GitHub repository; production domain |
| Sentry | Separate projects for backend, web, mobile; data scrubbing on |
| Payment gateway partner account | Sandbox first |
| Meta Business and WhatsApp Cloud API | Test number first |
| SMS provider with DLT registration | Start early |
| Amazon SES | Domain verified; SPF, DKIM, DMARC |
| Google Play and Apple developer accounts | Wave 2 |

## Secrets

- Stored in AWS Secrets Manager (backend) and Vercel environment variables (web, public values only).
- Local development uses `.env.local` files that are git-ignored; the repo contains `.env.example` with names and fake values only.
- Rotation: provider API keys yearly or on any suspicion; database passwords managed by RDS integration.
- Per-society gateway credentials: stored in Secrets Manager under `society/<id>/gateway`, referenced by name from `fin_gateway_account.credentials_secret_ref`. Only the payment worker's IAM role may read secrets under `society/*`; the API's role may not. The secret name is always built from the society id in context and checked against that pattern, never taken as free text.
- CI deploys to AWS with GitHub OIDC (short-lived credentials), never stored access keys.
- Database roles and their passwords follow ADR-0008: `migrator` is used only by the deploy step; the API and workers use `app_user`, `app_auth`, `app_platform` and `app_worker`, none of which can bypass row-level security.

## Access policy

- Production database access only through a break-glass role with multi-factor, time limit and an audit trail; used only for incidents.
- Support access to a society's data only through consented support sessions in the product (S-02).
- AI coding assistants never receive production credentials or production data. The repository's Claude Code settings deny reading `.env*` files and any path holding credentials.
- Platform staff roles (`plt_user.platform_roles`) are changed only by the founder, with a second factor, through this runbook; every change is audited and alerts (engineering 45.2).
- Backups and the daily cross-region snapshot copies are encrypted with a customer-managed KMS key in each region; restoring needs break-glass.
