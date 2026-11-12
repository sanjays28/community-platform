# 38. Repository and code structure

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 38. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

One repository (a monorepo) holds the backend, web app, mobile apps, shared packages and infrastructure. One repository means one pull request can change an API and its clients together, and AI assistants can see everything they need.

## 38.1 Top-level layout

```text
community-platform/        neutral repository name (ADR-0005): never the product name
  CLAUDE.md                 rules for AI assistants (section 46.1)
  README.md                 how to run everything locally
  docs/
    adr/                    architecture decision records, one file each
    runbooks/               operational how-tos (section 45)
  backend/                  Python FastAPI modular monolith
  web/                      Next.js app: admin web and resident web
  mobile/
    resident/               Expo app for residents
    guard/                  Expo app for guards (offline-first)
  config/                   brand, theme, locales, plans, features, schemas, brand assets (ADR-0005; docs/04-specs/config/README.md)
  scripts/config/           validate_config.py and brand_lint.py (run in CI)
  packages/
    config/                 the only TypeScript reader of config/; token build to generated/ (CSS variables, RN theme, email CSS)
    api-client/             TypeScript client generated from backend OpenAPI
    ui/                     shared components (use tokens from packages/config, never raw values)
    i18n/                   translation catalogues (en, kn, hi, ta, te, ml, mr, bn)
  infra/
    terraform/              AWS infrastructure per environment
    docker/                 Dockerfiles and local docker-compose
  .github/workflows/        CI and deployment pipelines
```

**Neutral identifiers (ADR-0005):** the product name never appears in the repository name, package names (`@platform/ui`, `@platform/config`, `@platform/api-client`), Python packages, database names, environment variable prefixes (`APP_`), cookie names, queue names, storage buckets or API paths.

JavaScript workspaces are managed with pnpm; the backend uses uv. A single `make` (or `just`) file at the root offers the common commands: `setup`, `dev`, `test`, `lint`, `migrate`, `gen-client`, `tokens`, `check-config`.

## 38.2 Backend layout

The backend is one deployable application split into modules matching sections 12 to 24. Each module has the same internal layers. A module may call another module only through that module's `service.py` public functions or by reacting to its events, never by importing its models or touching its tables.

```text
backend/
  pyproject.toml
  alembic/                  migrations (one folder, numbered revisions)
  app/
    main.py                 creates the FastAPI app, mounts module routers
    core/                   shared kernel
      config.py             settings from environment variables (secrets, URLs per environment)
      config_loader.py      loads and validates config/ at start-up (brand, theme for emails and PDFs, plans, features)
      brand.py              get_brand(): brand for templates, emails and PDFs (partner-aware from wave 2 or 3)
      db.py                 engine, session, tenant context (SET LOCAL)
      auth.py               token checks, current user
      permissions.py        role and capability checks
      tenancy.py            society context resolution
      audit.py              audit event writer
      errors.py             error types and handlers
      idempotency.py        idempotency key handling
      outbox.py             event outbox and publisher
      jobs.py               job queue registration
      money.py              Paise type and helpers
      pagination.py         cursor pagination helpers
      notify.py             notification service interface
    integrations/           provider interfaces and adapters (section 24)
      messaging/  payments/  banking/  storage/  telephony/
    modules/
      plt/  res/  gate/  fin/  com/  hlp/  fac/  stf/  gov/  iot/  mkt/  anl/  bld/
  tests/
    conftest.py             test database, factories, tenant fixtures
    isolation/              cross-society isolation tests (release gate)
```

Every module folder looks like this:

```text
modules/fin/
  __init__.py
  router.py        HTTP endpoints only: parse input, call service, return schema
  schemas.py       Pydantic request and response models
  service.py       business rules and transactions; the module's public API
  repository.py    database queries for this module's tables only
  models.py        SQLAlchemy table models
  events.py        events this module publishes and handlers it subscribes to
  jobs.py          background jobs (billing run, reminders)
  permissions.py   capabilities this module defines (for example fin.demand.approve)
  tests/
    test_service.py   rules and acceptance criteria
    test_api.py       endpoint behaviour
    test_invariants.py property tests (ledger only)
```

**Layer rules.**

| Layer | May do | Must not do |
| --- | --- | --- |
| router | Validate input with schemas, check permission, call one service function, map result to response | Contain business rules, run SQL, call other modules |
| service | Apply business rules, open a transaction, call own repository, call other modules' services, publish events | Know about HTTP, return database models to routers |
| repository | Read and write this module's tables | Commit transactions, apply business rules |
| models | Define tables, columns, constraints | Contain logic |
| jobs and events | Call own service functions | Bypass service rules |

An automated import check (import-linter) enforces these boundaries in CI, so a shortcut written by an AI assistant fails the build instead of slipping in.

## 38.3 Web app layout

```text
web/
  app/
    (auth)/login/            sign-in and join
    (admin)/[societyId]/     committee and manager screens, one folder per module
      fin/billing/  fin/collections/  fin/reports/  hlp/tickets/  com/notices/ ...
    (resident)/[societyId]/  resident screens: dues, pay, tickets, notices, visitors
    api/                     only for web-specific needs (for example auth cookies)
  components/                shared components built on packages/ui
  features/                  feature folders mirroring backend modules (hooks, forms, tables)
  lib/                       api client setup, auth helpers, formatting (rupees, dates)
  messages/                  links to packages/i18n
  tests/                     Playwright end-to-end tests for the journeys in section 26
```

## 38.4 Mobile layout

```text
mobile/resident/
  app/                       Expo Router screens (tabs: Home, Pay, Visitors, Helpdesk, More)
  features/                  same feature folders as web where logic is shared
  lib/                       api client, secure storage, push registration, deep links
mobile/guard/
  app/                       screens: Scan, Walk-in, Pending, Deliveries, Patrol, Handover
  offline/                   local database schema, sync queue, conflict rules
  lib/                       device registration, camera, printer and hardware bridges
```

## 38.5 Naming conventions

| Item | Convention | Example |
| --- | --- | --- |
| Python files and functions | snake\_case | `create_demand_run` |
| Python classes | PascalCase | `DemandRun` |
| Database tables | snake\_case, singular, module prefix | `fin_demand`, `res_unit` |
| API paths | plural nouns, kebab-case | `/v1/societies/{society_id}/demand-runs` |
| Permissions | module.object.action | `fin.demand.approve` |
| Events | module.object.past\_tense | `fin.payment.verified` |
| TypeScript components | PascalCase files | `DemandPreviewTable.tsx` |
| Translation keys | module.screen.label | `fin.billing.publishButton` |
| Requirement references | in commit messages and test names | `test_fin_04_preview_matches_published_total` |
