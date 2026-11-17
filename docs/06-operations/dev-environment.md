# Dev environment (W1-S0-03, decision D-10)

Status: Draft. Written with ticket W1-S0-03 (local services, API image, dev web deploy). Environments and accounts are in `environments-and-access.md`; the spending rule is in `docs/02-business/pre-launch-spend-plan.md`.

Until sprint 13 (decision D-10, option A) the "dev environment" means free tiers only:

| Part | Where it runs | Cost |
| --- | --- | --- |
| Database and mail catcher | Docker on your machine (`make services-up`) | Free |
| API | Your machine (`make dev`). A container image is built and run in CI to prove it can be deployed. No cloud API until W1-S13-07 | Free |
| Web | Your machine (`make dev`), and the dev web app on Vercel Hobby, updated by every merge to `main` | Free |

No AWS account is opened for this ticket. Nothing here holds real resident data, and no secret is written anywhere in the repository.

## Local services

You need Docker (Docker Desktop, or Colima with the Docker command line). `make dev` does not need Docker.

1. Copy `.env.example` to `.env` and set `APP_DB_PASSWORD` to a password of your own. `.env` is ignored by git and by Docker builds, and the repository never contains a real value. Do not paste the file into chats or tickets.
2. `make services-up` starts PostgreSQL 16 and a mail catcher and waits until both are healthy. `make services-status` shows them. `make services-down` stops them and keeps the database volume (like the other two it needs the same `.env`, because compose reads the password variable even to stop).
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

## Dev web app on Vercel Hobby

Every merge to `main` updates the dev web app on Vercel (Hobby plan, Git integration). Vercel builds `web/` from the repository with the settings in `web/vercel.json`: the same locked install as CI (`--frozen-lockfile --ignore-scripts --ignore-pnpmfile`) and `next build`. There is no Vercel token anywhere in GitHub, and no secret in Vercel's environment variables for this ticket. The only variable is `APP_ENV=dev`. The site is also hidden whenever Vercel's own `VERCEL_ENV` is not `production`, so even a mistaken `APP_ENV=prod` on Preview builds stays hidden. The noindex rules are decided when the app is built or started, so a changed value needs a new deployment.

What it shows: the placeholder pages only. It calls no API, sets no cookie, holds no real data, and the mocks are never part of it (the mock guard in CI keeps them out of app code). The site name on the page comes from `config/platform/brand.json`; no address is written in the repository (ADR-0005).

Who may see it: the production address of a Hobby project cannot be password protected (only preview addresses can), so treat the dev site as **public to anyone who guesses the address**. It is for you and reviewers only. To limit the exposure the project name is neutral with a random suffix, every response carries `X-Robots-Tag: noindex, nofollow, noarchive`, and `/robots.txt` disallows everything. Only `APP_ENV=prod` removes both, and an unset or misspelled value keeps the site hidden. Vercel's Hobby plan is for non-commercial use, so committee demos run from the laptop (decision D-10).

### One-time setup (founder). The screens may be worded slightly differently.

1. Sign up at Vercel with GitHub, on the **Hobby** plan. Add no payment card. Turn on two-factor sign-in in Account Settings, Security.
2. Add New, Project, Import Git Repository. When Vercel asks to install its GitHub App choose **Only select repositories** and pick this repository only.
3. Project settings: Root Directory `web`; tick **Include source files outside of the Root Directory in the Build Step**; Framework Next.js; Node.js Version 26.x; a neutral project name with a random suffix.
4. Environment Variables: `APP_ENV` = `dev` for Production and Preview. Add nothing else, and never `prod` for Preview.
5. Deployment Protection: **Vercel Authentication, Standard Protection** on. Git: Production Branch `main`. Security: keep **Git Fork Protection** on.
6. GitHub, Settings, Billing and plans: the Actions spending limit stays at $0.
7. After the first deployment: GitHub, repository Settings, Secrets and variables, Actions, tab Variables, New repository variable `DEV_WEB_URL` with the project's production address (https, no path). It is a plain variable, not a secret, and is never written into the repository. Why: Vercel Authentication also protects the per-deployment address that GitHub reports, so without the variable the smoke check would get a 401 on a healthy site.

### Checking a deployment

The `dev-smoke` workflow (`.github/workflows/dev-smoke.yml`) runs by itself after Vercel reports a successful Production deployment made by the Vercel app. It checks that the page answers over https, has a title, says `noindex`, that `/robots.txt` disallows everything and that no mock service worker is served. It cannot stop a deployment (the repository has no branch protection on this plan), so a red run is the alarm. It runs only from the default branch, so it starts working after the first merge. A run is skipped, not failed, when the deployment's environment name does not start with `Production` or the deployment was not created by the Vercel app; a skipped run is grey on the Actions page, so look there after the first deployment and ask for a fix if none ran. It uses `DEV_WEB_URL` when that variable is set, and the address GitHub reports otherwise. It retries each request and refuses an address that is not https or has a user name.

To check by hand, set the address in your shell (never in a file) and run:

```
DEV_URL=<the address Vercel shows for the production deployment>
curl -sI "$DEV_URL" | grep -i x-robots-tag
curl -s "$DEV_URL/robots.txt"
curl -s -o /dev/null -w '%{http_code}\n' "$DEV_URL/mockServiceWorker.js"
```

Expect the noindex header, `Disallow: /`, and `404`.

### Limits that could cost money

A Hobby project cannot be billed: Vercel limits it instead (100 deployments a day, and a 30-day wait after a limit is exceeded; figures from Vercel's Hobby plan documentation, read on 17 November 2026, so check them again before relying on them). Adding a payment card or upgrading is the only way to pay, so do neither. Check the usage page of the project now and then.

## Not in this environment yet

The cloud API, staging and production (AWS, Terraform) come with W1-S13-07, when the AWS account is opened and budget alerts are set the same day. Custom domains wait for the same sprint.
