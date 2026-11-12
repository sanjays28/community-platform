# 12. Module 1: Platform and administration (PLT)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 12. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

**Purpose.** The foundation every other module stands on: accounts, societies, roles, plans, billing of the platform itself, onboarding and support tools.

**Users.** Platform admin, society admin, committee, support staff, builder and FM company owners.

## 12.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| PLT-01 | Sign-up and login | Phone number with one-time code as the default; email option for committee and auditors; device trust and session list | P0 | W1 |
| PLT-02 | Society creation | Guided setup: name, address, legal form, registration number, GST details, bank details, financial year | P0 | W1 |
| PLT-03 | Hierarchy builder | Phases, towers, blocks, floors, units with types, area, ownership share | P0 | W1 |
| PLT-04 | Roles and permissions | Default roles per section 10, custom roles, per-module toggles, delegation with end date | P0 | W1 |
| PLT-05 | Invitations and joining | Invite by link or code; join request with approval by admin; unit claim with proof | P0 | W1 |
| PLT-06 | Plans and entitlements | Essential, Complete, Enterprise tiers; module flags; trial, grace, suspension and reactivation | P0 | W1 |
| PLT-07 | Platform billing | Invoices to societies for subscription and add-ons with GST; payment by bank transfer or online | P0 | W1 |
| PLT-08 | Onboarding wizard | Checklist from empty society to first bill, with import of units and residents | P0 | W1 |
| PLT-09 | Support console | Search society, user or unit; consented impersonation view; trace of messages and jobs; case notes | P1 | W1 |
| PLT-10 | Society settings | Branding, languages, notification defaults, fiscal calendar, holidays, quiet hours | P1 | W1 |
| PLT-11 | Multi-society console | One login across many societies with a switcher; portfolio dashboard for FM companies and builders | P1 | W3 |
| PLT-12 | White label | Custom name, logo, colours, domain and app store listing for builders and FM firms | P2 | W4 |
| PLT-13 | Admin analytics | Society health score, activation, usage and churn signals for the platform team | P1 | W2 |
| PLT-14 | Data migration | Import from other platforms and spreadsheets with mapping templates for common competitor exports | P1 | W2 |
| PLT-15 | Tenant lifecycle | Offboarding, export bundle, retention timer and certified deletion | P0 | W1 |
| PLT-16 | Feature release control | Platform-wide switch per feature (on, off as a kill switch, early-access rollout to chosen societies), in-app announcement of changes. Moved to wave 1 as part of feature control (ADR-0007) | P0 | W1 |
| PLT-17 | Developer portal | API keys, webhooks, sandbox society | P2 | W3 |
| PLT-18 | Owner console for features | Owner switches any catalogue feature for one community or many (bulk), with reason, start date and optional end date; sees each community's features with their source and history; usage per feature (ADR-0007, S-04, S-05) | P0 | W1 |
| PLT-19 | Community types | Apartment, villa layout, plotted layout, mixed township, under-construction, government housing; chosen at setup; sets unit types, billing basis and default features; changeable by the owner (S-06) | P0 | W1 |
| PLT-20 | Add-ons and free trials | Features sold separately per unit per month with an optional free trial that ends automatically; shown on the platform invoice; started by the committee (A-49) or the owner (S-05) | P1 | W1 |
| PLT-21 | Committee self-service and requests | Committee switches self-service features within what is allowed and requests others; requests reach the owner as leads (A-49, S-07) | P1 | W1 |
| PLT-22 | Phases and sub-communities | Phases or clusters inside one community with their own committee, budget and billing, rolling up to the association (large villa layouts and townships) | P1 | W2 |
| PLT-23 | Safe feature switching | A switched-off feature is closed on the server, not only hidden: every entry point refuses it (API, public pay links, files, search, exports, jobs, notifications), except provider webhooks and finance history reads. A platform kill switch takes effect on every server within 2 seconds. Before any switch is applied, the owner or committee sees its impact (which other features turn off with it, how many communities and active users are affected) and confirms. People who reach a switched-off feature see a friendly "not available in your community" page, never an error (ADR-0007, feature-control spec sections 9 and 10) | P0 | W1 |
| PLT-24 | Block administration | Optional per community, native from wave 1: block representatives (a resident, or any member, assigned to one or more blocks) coordinate tickets, draft block notices, see an operational summary of their blocks and, only if the committee turns it on, coordinate maintenance-dues collection (FIN-40). Access is by a third capability scope, `block`, that is the union of the person's assignments and never widens to the society or to another block. A block role may hold only a fixed allowlist of capabilities (no money, no administration), enforced in the service and by a database trigger. Society-level row-level security stays the primary boundary. Representatives need an authenticator (decision B2). Residents see who represents their block. Phases and clusters stay with PLT-22 (wave 2) and build on the same scope. Feature `res.block_admin`, in every plan, off by default (decision B1). Design: capability-matrix.md, block administration section; screens R-18, R-19, A-05, A-12, A-28 | P0 | W1 |

> **Clarification (12 November 2026):** under ADR-0001 precedence, the capability matrix governs PLT-09. The "consented impersonation view" is a support view: during an approved, time-boxed grant, support staff see the society through the SUP capabilities. They never act as a member and never hold finance capabilities. Second factor and recovery for all members follow ADR-0009.

## 12.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a society admin I can set up my society in one sitting so that I can send the first bill the same week | A new society with 100 units imported from a spreadsheet reaches a published first demand within 60 minutes of focused work; import errors are listed by row with fixes |
| As a resident I can join using my phone number so that I do not need an email | Joining by link needs only name, unit and phone; admin sees a request with the proof attached; approval triggers a welcome message |
| As platform support I can see what a resident saw so that I can solve their problem | Support must enter a reason and the society admin sees the access in their audit log; the session expires in 30 minutes |
| As an FM company owner I can switch between societies so that I do not need separate logins | The switcher lists only granted societies; actions are labelled with the society name |
| As the platform owner I can switch any feature off for everyone at once during an incident so that harm stops immediately | After the kill switch is confirmed, the next request to that feature on any server is refused within 2 seconds; committees see "Paused by the platform"; switching it back on restores everything |
| As the platform owner or a committee member I can see what a switch will affect before I apply it so that I never break a community by surprise | The impact preview lists every dependent feature that will also switch off, the number of communities and active users affected, and any scheduled date for money features; nothing changes until I confirm |
| As a president I can appoint a block representative for Block A so that residents have a local contact without handing out committee powers | The representative sees only Block A units, tickets and notices; cannot open finance, settings or other blocks; activates after enrolling an authenticator and a second officer confirms; ending the assignment takes effect on the next request |
| As a resident who opens a link to a switched-off feature I see a clear message so that I know whom to ask | A friendly page says the feature is not available in my community and to ask my committee; committee members see who switched it off and a link to the Features page |

## 12.3 Business rules

- A unit has at most one primary owner record at a time; joint owners are separate linked records. Tenancy periods cannot overlap for the same unit unless marked as separate portions.
- Only the society admin can transfer admin rights, and at least two admin-capable people must exist before the first bill.
- A society in suspension keeps read access to its data for export, with no new messages sent.
- Plan limits apply to units, not people; moving units between plans is prorated monthly.
- A feature switched off for a community is refused on the server at every entry point; hiding it on screen is never the only control (PLT-23).
- A block representative never receives a capability outside the fixed allowlist, whatever a custom role says. Block access is computed on every request, so removing an assignment, removing a block from it or switching the feature off takes effect on the next request, and queued work started by a representative checks again when it runs (PLT-24).
- A platform kill switch is never served from a cache: every server learns of it within 2 seconds.
- No switch is applied without an impact preview and a confirmation; switches that turn off dependent features say so in plain words.

## 12.4 Key screens

Sign-in and join, society setup wizard, hierarchy tree, unit directory, role editor, plan and billing page, settings, support console, portfolio dashboard, owner console (platform features, community features, community types, requests and trials), committee Features page, "not available in your community" page.

## 12.5 Data entities

User, Society, Phase, Tower, Block, Unit, UnitMembership (owner, tenant, family), Role, RoleAssignment, Plan, Subscription, Invoice (platform), Invitation, Session, AuditEvent, SupportAccessGrant.

## 12.6 Integrations

OTP delivery (SMS and WhatsApp), email delivery, payment gateway for platform invoices, GST e-invoicing partner (later), identity provider for committee single sign-on (later).
