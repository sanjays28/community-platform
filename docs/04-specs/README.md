# Specs (the build contract)

Specs turn requirements (`docs/01-product`) into exact, testable instructions. **No code is written for a feature whose spec is not Approved.** Approval means the founder (and for finance, a chartered accountant) has read it and changed the status line at the top of the file to `Approved, <name>, <date>`.

## Status

| Spec | Path | Status | Approver needed |
| --- | --- | --- | --- |
| Chart of accounts | `accounting/chart-of-accounts.md` | Draft | Founder, chartered accountant |
| Posting rules | `accounting/posting-rules.md` | Draft | Founder, chartered accountant |
| Calculation rules | `accounting/calculation-rules.md` | Draft | Founder, chartered accountant |
| Reconciliation rules | `accounting/reconciliation-rules.md` | Draft | Founder |
| State machines | `state-machines.md` | Draft | Founder |
| Capability matrix | `permissions/capability-matrix.md` | Draft | Founder |
| Database schema | `schema/wave-1-schema.sql` | Draft, applied to PostgreSQL 16 | Founder, specialist backend reviewer |
| API contract | `api/openapi.yaml` (from `api/generate_api_spec.py`), `api/endpoint-catalogue.md` | Draft, validated OpenAPI 3.0.3 | Founder |
| Error codes | `api/error-codes.md` | Draft | Founder |
| Feature control (owner console, community types, add-ons) | `platform/feature-control.md` | Draft | Founder |
| Direct UPI collection | `payments/direct-upi.md` | Draft | Founder, chartered accountant |
| Analytics event catalogue | `analytics/event-catalogue.md` | Draft | Founder |
| Config: brand, theme, locales, plans, features | `config/README.md` and `config/starter/` | Draft | Founder |
| Design system | `design/design-system.md` | Draft | Founder |
| Information architecture | `design/information-architecture.md` | Draft | Founder |
| Page inventory (all waves) | `design/page-inventory.md` | Draft | Founder |
| Screen specs, wave 1 | `screens/` | Draft | Founder |
| Notification templates | `notifications/wave-1-templates.md` | Draft; Kannada and Hindi to be written | Founder, native speakers |
| Reports | `reports/wave-1-report-specs.md` | Draft | Founder, chartered accountant |
| Import templates | `data/import-templates.md` | Draft | Founder |
| Seed and demo data | `data/seed-and-demo-data.md` | Draft | Founder |
| Acceptance tests | `acceptance/wave-1-acceptance-tests.md` | Draft | Founder |
| Flows, journeys and sequences (58 diagrams) | `flows/` | Draft, all rendered without errors | Founder |
| Mobile architecture (waves 2 and 3) | `mobile/mobile-architecture.md` | Draft | Founder, specialist reviewer |
| Resident app screens | `mobile/resident-app-screens.md` | Draft | Founder |
| Guard screens | `mobile/guard-app-screens.md` | Draft | Founder |
| Guard offline sync | `mobile/guard-offline-sync.md` | Draft | Founder, specialist reviewer |
| Mobile and gate API and data additions | `mobile/mobile-api-and-data-additions.md` | Draft (moves into the contract at wave 2 start) | Founder |

## How specs change

1. Open a branch, edit the spec, regenerate derived files (for the API run `python docs/04-specs/api/generate_api_spec.py`).
2. Run the gstack planning reviews on the change (see `docs/05-delivery/gstack-operating-model.md`).
3. Founder approves in the pull request; the status line is updated.
4. Only then do build tickets referencing the spec move to Ready.

## Later waves

Wave 2 to 4 pages are listed in `design/page-inventory.md`. At the start of each wave, write their specs with the templates in `docs/05-delivery/templates/` (or the `feature-forge` skill, saving to `features/`) and add them to this table.
