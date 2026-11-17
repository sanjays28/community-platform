# Dev environment (W1-S0-03, decision D-10)

Status: Draft. Written with ticket W1-S0-03. Environments and accounts are in `environments-and-access.md`; the spending rule is in `docs/02-business/pre-launch-spend-plan.md`.

Until sprint 13 (decision D-10, option A) the "dev environment" means free tiers only:

| Part | Where it runs | Cost |
| --- | --- | --- |
| Database and mail catcher | Docker on your machine (`make services-up`) | Free |
| API | Your machine (`make dev`). A container image is built and run in CI to prove it can be deployed. No cloud API until W1-S13-07 | Free |
| Web | Your machine (`make dev`) |  Free |

No AWS account is opened for this ticket. Nothing here holds real resident data, and no secret is written anywhere in the repository.

## Local services

You need Docker (Docker Desktop, or Colima with the Docker command line). `make dev` does not need Docker.

1. Copy `.env.example` to `.env` and set `APP_DB_PASSWORD` to a password of your own. `.env` is ignored by git and by Docker builds, and the repository never contains a real value. Do not paste the file into chats or tickets.
2. `make services-up` starts PostgreSQL 16 and a mail catcher and waits until both are healthy. `make services-status` shows them. `make services-down` stops them and keeps the database volume.
3. Everything is published on `127.0.0.1` only: the database on `APP_DB_PORT` (default 5432), mail on `APP_MAIL_SMTP_PORT` (1025) and its web page on `APP_MAIL_UI_PORT` (8025).

To erase the local database completely, run `docker compose --env-file .env -f infra/docker/docker-compose.yml down -v` yourself. There is deliberately no make target for it.

**The database user is a local superuser.** It is called `local_superuser_never_for_the_app` so nobody mistakes it for an application role. The application must never connect as it: ADR-0008 says no role the application uses may bypass row-level security. The ADR-0008 roles (`migrator`, `app_user`, `app_auth`, `app_platform`, `app_worker`) arrive with the first migration ticket, which must also prove that the schema applies as `migrator` after only the documented infrastructure step. Until then no application code talks to this database.

Only PostgreSQL 16 and a mail catcher run. There is no object storage emulator (the choice is deferred to the files ticket), no Redis (wave 2) and no SMS catcher (SMS goes through a fake provider in code).

## The API image

`infra/docker/api/Dockerfile` builds the API as a container image: locked production dependencies only, the app and `config/`, a non-root user, a health check, and no `.env` file (see `.dockerignore`). Build it from the repository root with `docker build -f infra/docker/api/Dockerfile .`.

Nothing is hosted from it yet. The `api-image` job in CI builds it, runs it, and checks that `/v1/health` answers, that the interactive docs are off, that it runs as user 10001 and that no `.env` is inside. The same job starts the local services with a throwaway password, checks that both are healthy and that their ports are on loopback, and removes them.

## Checks in CI

`tools/ci/check_infra_docker.py` fails the build if a Docker file loses a safety rule: images pinned by tag and digest and never `latest`, ports bound to `127.0.0.1`, no literal password (a password must be a required reference such as `${APP_DB_PASSWORD:?message}`), no trust authentication, no privileged mode, host namespace, Docker socket or host bind mount, a non-root user in the final stage, no `ADD` of a URL, no `.env` copied in, and a `.dockerignore` that leaves `.env` files out. Its proof rows are in `tools/ci-proof/run-ci.sh`. Dependabot proposes new image tags and digests weekly, never younger than 7 days (`.github/dependabot.yml`).

## Images in use

| Image | Tag | Digest | Pushed | Licence | Used for |
| --- | --- | --- | --- | --- | --- |
| `postgres` | `16.15-trixie` | `sha256:f9a7b9eb...` | 7 Nov 2026 | PostgreSQL | Local database |
| `axllent/mailpit` | `v1.33.1` | `sha256:aef2aacc...` | 7 Nov 2026 | MIT | Mail catcher |
| `python` | `3.13.18-slim-trixie` | `sha256:e48f59cd...` | 8 Nov 2026 | PSF | API image base |
| `ghcr.io/astral-sh/uv` | `0.13.7` | `sha256:96f40d39...` | 3 Nov 2026 | MIT or Apache-2.0 | Installs the locked dependencies (the same uv version CI uses) |

Full digests are in the files. To update an image, take the newest tag that is at least 7 days old, read its digest from the registry (not from a mirror), change tag and digest together, and let CI run.

## Not in this environment yet

The cloud API, staging and production (AWS, Terraform) come with W1-S13-07, when the AWS account is opened and budget alerts are set the same day. Custom domains wait for the same sprint.
