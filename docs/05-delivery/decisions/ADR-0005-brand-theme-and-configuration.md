# ADR-0005: Brand, theme and configuration

Status: Accepted (founder, 12 November 2026)

## Context

The product name is not decided. The founder wants to rename at any time, white-label the platform for partners later, and keep the system easy to maintain and scale. Today the working name "CommunityOS" appears in specs, message templates, domains and mobile app IDs, colours are written as raw values in the design system, subscription plans are a fixed list in a database check, and feature flags (GEN-14, wave 1) have no storage at all.

## Decision

1. **One place for brand and theme.** Everything the product shows about itself lives in versioned files under `config/` at the repository root, validated by JSON Schemas in CI. Full specification: `docs/04-specs/config/README.md`.
   - `config/platform/brand.json`: names, tagline, legal entity, support contacts, domains, sender names, deep-link scheme, mobile app IDs.
   - `config/platform/theme.json`: all design tokens (colour for light and dark, typography, space, radius, elevation, breakpoints).
   - `config/platform/locales.json`: enabled languages and default.
   - `config/platform/plans.json`: plans, the modules each includes, limits and default prices.
   - `config/platform/features.json`: every feature flag with its default and the plan that unlocks it.
   - `config/assets/brand/`: logo, mark, favicon, app icon source, email header.
2. **One loader per runtime.** `packages/config` (TypeScript, for web and mobile) and `backend/app/core/brand.py` plus `config_loader.py` (Python) read the same files. Theme tokens are compiled by a small script in `packages/config` into CSS variables (web, shadcn/ui), a TypeScript theme (React Native) and a CSS file for email and PDF templates. No other code reads the files directly.
3. **No brand or raw values in code.** CI fails a pull request if the configured product name, a former product name, or a raw colour value (hex, `rgb()`, `hsl()`) appears in application code outside `config/` and the generated token files. User-facing text gets the name through `{brand}` interpolation in i18n catalogues and `{{brand_name}}` in message templates.
4. **Neutral technical identifiers, forever.** Repository, database, schema, API paths, cookie names, environment variable prefixes, storage buckets, queue names, Python and npm package names never contain the brand. Error `type` URIs are relative (`/errors/{code}`) so a domain change is not an API change. Mobile app IDs are chosen once, at the first store build, from the company's own domain, and recorded in `brand.json`; they never change afterwards.
5. **Config, data and code have separate jobs.**
   - Config (files, change by pull request and deploy): brand, theme, locales, plans, feature catalogue.
   - Data (database, change at runtime by authorised users): each society's name, logo and settings, billing rules, categories, per-society feature overrides.
   - Code (never configurable): ledger and posting rules, permission checks, tenancy, security controls. Making these configurable is how money and privacy bugs happen.
6. **Plans and feature flags become configuration plus data.** The database no longer hard-codes plan names; the application validates plan codes against `plans.json`. A society's effective features are: plan modules from `plans.json`, then defaults from `features.json`, then per-society overrides in the new table `plt_society_feature` (who, when, why). New endpoint `GET /v1/societies/{society_id}/entitlements` tells clients which modules and limits apply.
7. **White-label in three levels.**
   - Level 1, product brand: edit `config/platform/` and assets. Wave 1, from the first commit.
   - Level 2, society branding: society name and logo on bills, receipts and notices. Already in wave 1 specs (data, not config).
   - Level 3, partner white label: a builder or facility management company gets its own name, logo, colours and domain. Designed now (`config/partners/{partner}/` holds only the differences; the web app and backend choose the partner by request host or by the society's partner), built in wave 2 or 3 when a paying partner asks. Partner native apps need their own store builds and are priced accordingly.
8. **Theme safety.** CI checks every text and background pair in every theme (platform and partners, light and dark) for WCAG 2.1 AA contrast. A partner colour that fails cannot ship.

## What a rename still needs outside the code

WhatsApp display name and template approval, SMS sender ID and DLT templates, app store listings (review), domain, trademark and the business name on invoices. Steps: runbook RB-11 in `docs/06-operations/runbooks.md`.

## Planning documents

"CommunityOS" stays as the working name in planning prose (`docs/01-product`, `docs/02-business`, `docs/03-engineering/architecture-spec-v1.md`). Code-facing specs (`docs/04-specs`) use brand tokens such as `{{brand.name}}`, so AI assistants never copy a name into code. When the name is decided, update `brand.json` and run a find-and-replace on the planning prose.

## Consequences

- Positive: renaming the product is a one-file change plus external re-registration; partners can be added without code changes to screens; plans and features change without migrations; consistent theming across web, mobile, email and PDF.
- Negative: a small build step for tokens; every new string and colour must go through i18n and tokens (enforced by CI, so it costs discipline once, not repeatedly); runtime partner resolution adds one lookup per request (cached).
- Not chosen: storing brand and theme in the database for wave 1 (adds an admin UI and caching for no current need), and a third-party token tool such as Style Dictionary (a short script is enough today; revisit if the token build grows).
