# Information architecture and navigation

Status: Draft. Page IDs refer to `page-inventory.md`; wave 1 screen specs are in `../screens/`.

## 1. Applications and who uses them

| App | Users | Built with | Wave |
| --- | --- | --- | --- |
| Admin web | Committee, treasurer, secretary, manager, auditor | Next.js, route group `(admin)` | W1 |
| Resident web (installable PWA) | Owners, tenants, family | Next.js, route group `(resident)` | W1 |
| Public pages | Anyone with a link: pay page, join page, receipt verification | Next.js, route group `(public)` | W1 |
| Platform console (owner console) | Platform owner and support staff | Next.js, route group `(platform)`: S-01 search, S-02 support session, S-03 trace, S-04 platform features, S-05 community features, S-06 community types, S-07 requests and trials | W1 |
| Resident mobile app | Residents | Expo | W2 |
| Guard app | Guards, supervisors | Expo | W3 |
| Builder and FM console | Builders, FM companies, government housing bodies | Next.js | W3 |

## 2. Admin web navigation (wave 1)

Left sidebar (collapses to a drawer below 1024 px). Top bar: society switcher, global search (units, people, invoices by number), approvals inbox with count, notifications, language, profile.

```text
Home                                  A-03
Residents
  Units                               A-06, A-07
  People                              A-08, A-09
  Join requests                       A-11
  Imports                             A-10
Billing
  Billing runs                        A-18, A-19
  Invoices                            A-20, A-21
  Adjustments                         A-29
  Billing policies                    A-17
  Charge heads                        A-16
Collections
  Overview                            A-22
  Payment claims                      A-23
  Record payment                      A-24
  Bank reconciliation                 A-25
  Unidentified credits                A-26
  Receipts                            A-27
  Defaulters and reminders            A-28
  Cheques                             A-24 (tab)
Expenses
  Expenses                            A-30, A-31
  Vendors                             A-32
Accounts
  Ledger and journals                 A-33, A-34
  Reports                             A-35
  Periods                             A-36
  Chart of accounts                   A-14
  Opening balances                    A-15
  Open Books                          A-37
Community
  Notices                             A-38, A-39
  Polls                               A-40
Helpdesk
  Tickets                             A-41, A-42
  Settings                            A-43
Approvals                             A-44
Settings
  Society profile and settings        A-05  (tabs include Block administration and Collection coordination)
  Members and roles                   A-12  (tab: Block representatives)
  Messages and usage                  A-45
  Privacy requests                    A-46
  Plan and billing                    A-47
  Features                            A-49
  Audit log                           A-13
```

Menu items appear only when the user holds the capability for that page (`../permissions/capability-matrix.md`) **and** the feature is on for the society (`entitlements`, `../platform/feature-control.md`). Modules that are off do not appear at all; nothing shows a broken page. The setup wizard (A-04) replaces Home until the setup checklist is complete.

## 3. Resident web navigation (wave 1)

Bottom tab bar on phones, top navigation on larger screens.

```text
Home          R-03  dues summary, notices, quick actions
Pay           R-04  dues, pay now, report a payment (R-06), history (R-05, R-07)
Helpdesk      R-09  my tickets, raise (R-10), ticket detail (R-11)
Notices       R-08  list and detail, polls (R-12)
More          R-13  profile, language, my units and family, My blocks (R-18, R-19; block representatives only), directory (R-14), Open Books (R-15), privacy (R-16), sign out
```

## 4. Public routes

| Route | Page | Notes |
| --- | --- | --- |
| `/login` | P-01 sign in | Phone and code |
| `/join/:token` | P-02 join with invite | Or `/join` with society code |
| `/p/:token` | P-03 pay page | From WhatsApp; no sign-in; short-lived signed token |
| `/p/:token/done` | P-04 payment result | Shows "Payment received, awaiting confirmation" until the webhook verifies |
| `/verify/:receipt_code` | P-05 receipt verification | Anyone can check a receipt is genuine (number, amount, date, society; no personal details) |

## 5. URL conventions

- Admin: `/a/:societyId/<area>/<page>`; for example `/a/0193.../billing/runs/0193...`.
- Resident: `/r/:societyId/<page>`.
- Filters and tabs live in the query string so links can be shared between committee members.
- IDs in URLs are UUIDs; never unit numbers or phone numbers.
