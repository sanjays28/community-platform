# Configuration: brand, theme, locales, plans and features

Status: Draft. Decision: ADR-0005. Starter files: `starter/` (copy `starter/config/` to the repository root as `config/`, and `starter/scripts/config/` to `scripts/config/`, in ticket W1-S0-06).

## 1. The rule in one line

Anything the product shows about itself, and any value a designer or the business may want to change, lives in `config/`. Application code reads it through one loader per runtime and never contains the product name or a raw colour.

## 2. Layout

```text
config/
  platform/
    brand.json        names, tagline, company, support, domains, sender names, mobile app IDs, assets
    theme.json        design tokens: colour (light and dark), typography, space, radius, elevation, breakpoints, contrast checks
    locales.json      enabled and available languages, default, currency and grouping, time zone
    plans.json        plans, modules per plan, limits, default prices, trial and grace days
    features.json     feature catalogue: key, module, kind, wave, default, dependencies, self-service, off behaviour, add-on price and trial
    presets.json      community types (apartment, villa layout, plotted layout, mixed township, under-construction, government housing) with default unit types, billing basis and switches
  partners/           level 3 white label (wave 2 or 3); one folder per partner with only the differences
    _example/         template, inactive; never served
  schema/             JSON Schema for each platform file (CI validates against these)
  assets/brand/       logo.svg, logo-mark.svg, favicon.svg, app-icon-1024.png, email-header.png
scripts/config/
  validate_config.py  schema, cross-file rules, WCAG contrast for every theme and partner, asset presence
  brand_lint.py       blocks brand names and raw colours in application code
```

The starter values are the current working values: working name "CommunityOS", domains on the reserved `.example` domain until real ones are bought, theme from `design/design-system.md`, plans and prices from BRD section 5 (Essential Rs 10 per unit with a Rs 2,500 society minimum, Complete Rs 15 with Rs 4,000, Enterprise custom). Trial 30 days and grace 15 days are defaults for the founder to confirm (D-7).

## 3. What goes where

| Kind of value | Lives in | Changed by | Takes effect |
| --- | --- | --- | --- |
| Product name, logo, colours, fonts, support details, domains | `config/platform/` | Pull request | Next deploy (web and backend); next store build (native app name and icon) |
| Languages offered | `config/platform/locales.json` | Pull request | Next deploy |
| Plan contents, limits, default prices | `config/platform/plans.json` | Pull request | Next deploy; existing subscriptions keep their recorded price |
| Feature catalogue and defaults | `config/platform/features.json` | Pull request | Next deploy |
| A society's name, logo, settings, billing rules | Database (`plt_society`, finance setup) | Authorised society admin in the app | Immediately |
| A society's feature override (switch on early, switch off) | Database (`plt_society_feature`) | Platform staff, with a reason | Immediately |
| Ledger rules, permissions, tenancy, security | Code with tests | Approved ticket and review | Next deploy |

## 4. Loaders (the only code that reads `config/`)

| Runtime | Loader | Exposes |
| --- | --- | --- |
| Web (Next.js) and shared TypeScript | `packages/config` | `brand`, `theme`, `locales`, `plans`, `features` typed from the JSON Schemas; `resolveBrand(host)` for partners (wave 2 or 3) |
| Token build | `packages/config/scripts/build-tokens.ts` (run by `make tokens`, part of `make setup` and CI) | `generated/tokens.css` (CSS variables for every mode, used by Tailwind and shadcn/ui), `generated/tokens.ts` (React Native theme), `generated/email.css` (email and PDF templates) |
| Backend (Python) | `backend/app/core/config_loader.py` and `brand.py` | Pydantic models of the same files, loaded once at start-up and validated; `get_brand(society_id=None)` for templates, emails and PDFs |
| Mobile (Expo) | `app.config.ts` imports `packages/config` | App name, icon, splash, scheme, package and bundle IDs at build time; runtime theme from `generated/tokens.ts` |

Rules for the loaders:
- Files are read once at start-up (or at build time) and cached; nothing reads them per request.
- A failed validation stops the process at start-up with a clear message, so a bad config can never half-work in production.
- Generated token files are never edited by hand and are excluded from the lint.

## 5. Using brand and theme in code

| Need | Do | Never |
| --- | --- | --- |
| Product name in a screen | i18n string with interpolation: `t("signin.title", { brand: brand.product.short_name })` | `"Welcome to CommunityOS"` |
| Product name in a message template | `{{brand_name}}` filled by the notification service from the loader | Typing the name into template text |
| A colour in web code | Tailwind class mapped to a token (`bg-brand-600`, `text-ink-900`) or `var(--color-brand-600)` | `#0F766E`, `rgb(...)` |
| A colour in React Native | `theme.color.brand[600]` from `generated/tokens.ts` | Literal colour values |
| Logo | `brand.assets.logo` through the `Logo` component in `packages/ui` | Importing an image file directly |
| A link to the app or API | `brand.domains.app` (or the request host) | A typed domain |
| Error `type` in API responses | Relative URI `/errors/{code}` | An absolute URI containing a domain |

## 6. Plans, features and entitlements

Superseded in detail by ADR-0007 and `../platform/feature-control.md`, which define the full decision order (platform-wide switch and kill switch, plan and add-ons, community type defaults, owner override, committee choice, dependencies), what "off" means, the owner console and the committee Features page. In short: features and community types live in `config/platform/features.json` and `presets.json`; a society's switches and add-ons live in the database; one function, `entitlements(society_id)`, decides; every endpoint of a switchable feature checks it; plan codes and community types are validated by the application, never hard-coded.

## 7. White label

| Level | What | How it resolves | When |
| --- | --- | --- | --- |
| 1 Product | Whole platform brand | `config/platform/` | Wave 1 |
| 2 Society | Society name and logo on bills, receipts, notices | Database (already specified) | Wave 1 |
| 3 Partner | Partner name, logo, colours, domain, support details | Web and API: request host matched to `partners/*/brand.json` `partner.hosts`. Messages and PDFs sent outside a request: the society's partner (column added when level 3 is built). Partner files hold only the differences and are deep-merged over the platform files | Wave 2 or 3, when a paying partner asks |

Partner native apps need their own store listings and builds (Expo build profiles per partner); plan and price them per partner. The validator merges and re-checks every partner (schema, contrast, unique hosts) on every pull request, so a broken partner theme cannot ship.

## 8. CI checks (W1-S0-02 and W1-S0-06)

1. `python scripts/config/validate_config.py config --openapi docs/04-specs/api/openapi.yaml`: schemas, cross-file rules, WCAG 2.1 AA contrast for every listed pair in every mode for the platform and every partner, asset files present, and every API operation guarded by a catalogue feature or marked core (ADR-0007).
2. `python scripts/config/brand_lint.py config backend web mobile packages`: no product, former or partner names and no raw colour values in application code. A line can opt out with the comment `brand-lint: allow` and a reason; `/review` checks every opt-out.
3. `make tokens` then `git diff --exit-code packages/config/generated`: generated tokens are up to date.

## 9. How to

- **Rename the product:** edit `product`, `messaging`, `mobile.*.app_name` and assets in `brand.json`; add the old name to `former_names` (so the lint keeps catching it); deploy; then follow runbook RB-11 for WhatsApp, SMS, app stores, domain and legal steps.
- **Change a colour:** edit `theme.json`; run the validator (contrast is checked); run `make tokens`; check screens with `/design-review`.
- **Add a colour token:** add it to `theme.json` for every mode, add contrast pairs if it is used for text or on a background, run `make tokens`, then use it in components.
- **Turn on dark mode (wave 2):** set `modes.dark.enabled` to true and enable the `ui.dark_mode` feature.
- **Add a feature flag:** add an entry to `features.json` (key `module.name`, wave, default, description); read it only through `entitlements`.
- **Add or change a plan:** edit `plans.json`; existing subscriptions keep their stored price; announce changes to societies before they apply.
- **Add a partner (wave 2 or 3):** copy `partners/_example`, set `partner.slug`, `hosts`, `status`, and only the fields that differ; add assets under the partner folder; the validator does the rest.
