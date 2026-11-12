# Screen specs

Status of every file: Draft, needs founder approval before build.

Each screen spec gives: purpose, who can open it (capability), route, the API operations it uses (names from `../api/endpoint-catalogue.md`), layout, fields or columns, actions with their confirmation wording, states, validation and acceptance criteria. Visual rules come from `../design/design-system.md`.

Rules for building any screen:

1. Use only the generated API client. If the spec needs data the API does not provide, stop and change the contract first (ADR-0003).
2. Every screen has loading, empty, error and permission-denied states.
3. Every amount uses the `Money` component; every status uses `StatusBadge`.
4. All text through i18n keys; English values first.
5. Each acceptance criterion becomes a component or Playwright test named with the page ID (for example `A-19 approve button hidden for creator`).

| File | Pages |
| --- | --- |
| `admin/01-access-and-shell.md` | A-01, A-02, A-03 |
| `admin/02-society-setup.md` | A-04, A-05 |
| `admin/03-residents.md` | A-06 to A-11 |
| `admin/04-finance-setup.md` | A-14 to A-17 |
| `admin/05-billing.md` | A-18 to A-21, A-29 |
| `admin/06-collections.md` | A-22 to A-28 |
| `admin/07-expenses-ledger-reports.md` | A-30 to A-37 |
| `admin/08-community-helpdesk.md` | A-38 to A-43 |
| `admin/09-settings-and-privacy.md` | A-12, A-13, A-44 to A-48 |
| `resident/resident-web.md` | R-01 to R-19 |
| `public/public-pages.md` | P-01 to P-05 |
| `platform/platform-console.md` | S-01 to S-03 |
