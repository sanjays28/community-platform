# Feature control: whole platform, each community, each committee

Status: Draft. Decision: ADR-0007. Config: `../config/starter/config/platform/features.json` and `presets.json`. Requirements: PLT-16 (moved to wave 1), PLT-18 to PLT-21, PLT-23. Screens: S-04 to S-07, A-49. Tests: AT-PLT-07 to AT-PLT-12. Tickets: W1-S1-08, W1-S6-07, W1-S6-09, W1-S6-10.

## 1. Who can switch what

| Who | Where | Can switch | Cannot |
| --- | --- | --- | --- |
| Owner (platform role `admin`) | Owner console S-04 to S-07 | Any catalogue feature for the whole platform (on, off, early-access rollout); any feature for one or many societies (with reason, start and end dates); community type; add-ons and trials | Core (platform, ledger, security, audit, tenancy); a society's data |
| Platform `support` | Read-only view of S-05 | Nothing | Any switch |
| Committee (society role with `plt.features.manage`, default president and secretary) | Features page A-49 | Self-service features, within what the owner and plan allow; start an add-on trial; request a feature | Anything not marked self-service; beyond the plan |
| Everyone else | | Nothing | |

## 2. The decision order (one function, `entitlements(society_id)`)

1. Core: always on, not in the catalogue.
2. Platform-wide state for the feature (`plt_platform_feature`): `off` means off everywhere, whatever comes below (kill switch); `rollout` means on only for societies in its early-access list; `on` or no row means continue.
3. Allowed by plan or add-on: the feature's module is in the society's plan (`plans.json`), or the feature (or its module) is an active add-on or trial (`plt_subscription_addon`).
4. Default: the community type's `features_on` or `features_off` (`presets.json`), otherwise the catalogue `default`.
5. Owner override for this society (`plt_society_feature`, scope `platform`), active between its start and end dates. It may grant a feature the plan does not include.
6. Committee choice (`plt_society_feature`, scope `society`), only if the feature is `self_service`, and only to turn off something allowed, or turn on something allowed but off by default.
7. Dependencies: if any `requires` feature is off, this one is off with reason `needs:<key>`.

The result lists every feature with `enabled`, `source` (core, platform_off, rollout, plan, addon, trial, preset, default, owner_override, committee) and, when off because of a dependency, `blocked_by`. It is cached per society for at most 60 seconds, and every change in steps 2 to 6 is broadcast to all servers so their caches are cleared at once (section 10.1). The platform-wide state (step 2) is never served from a stale cache.

## 3. What "off" means

- **Hidden, never deleted.** Menus, pages and notifications for the feature disappear; its data stays and is still included in exports and audits.
- **API refuses** with `plt.feature_not_enabled` (403): reads and writes for every switched-off feature, except finance history, which stays readable (mode `reads_allowed`) because the books must stay complete for audit and law; finance writes are still refused. Each operation's guard and mode is written in the API contract (`x-feature`, `x-feature-mode`) and in the endpoint catalogue. Section 9 has the full security rules.
- **Money features switch off at the end of the billing period** (`off_behaviour: end_of_period`): the change is scheduled for the first day of the next period, and the console shows the date. Turning off direct UPI or the gateway never strands a payment in progress.
- **Switching on again restores everything** as it was.
- **Everyone affected is told:** society admins get an in-app notice and email for any owner change; residents see nothing broken.

## 4. Owner console screens

- **S-04 Platform features.** Catalogue table: feature, module, wave, platform state (on, off, rollout), number of societies with it on, usage in the last 30 days. Actions: switch platform-wide (step-up code required; reason required), manage the early-access list, "kill switch" button for features with a live incident.
- **S-05 Community features.** For one society: community type, plan, add-ons with trial end dates, and every feature with its state and source; switch with reason, start date and optional end date; history of changes. Bulk mode from S-01 search results: apply one change to many societies.
- **S-06 Community types.** Read-only view of presets (from config) with the societies of each type; "change type" on a society with the choice "keep current switches" or "re-apply defaults".
- **S-07 Feature requests and trials.** Requests from committees (A-49) and trials ending in the next 7 days, as a simple sales list.

## 5. Committee Features page (A-49)

Under Settings. Shows modules and features the society has, those available as add-ons (price per unit and trial length), and those coming soon. Self-service switches with a short reason; "Start 30-day free trial" for add-ons with a trial; "Request this" for anything else. Every switch is audited and the other admins are notified.

## 6. Add-ons and trials

- An add-on is a catalogue feature with an `addon` price. Starting it creates a `plt_subscription_addon` row with status `trial` (if a trial exists) or `active`.
- Trials end automatically at `trial_ends_on`. Seven days and one day before, admins get a reminder; at the end the feature switches off (by its off behaviour) unless the committee confirms. The owner can extend a trial from S-05.
- Active add-ons appear on the platform invoice (A-47) at their price per billable unit, prorated by days in the first month.

## 7. Community types and villa basics (wave 1)

- `plt_society.community_type` is set at sign-up (A-04 setup wizard asks "What kind of community is this?") from `presets.json`; it sets unit types offered in A-06 to A-09, the default billing basis in A-17, and the default switches.
- Units gain type `plot`, `plot_area_sqft` and `built_status` (vacant plot, under construction, built). Billing gains basis `plot_area`, and existing multipliers can charge vacant plots differently (for example 50%), as in `../accounting/calculation-rules.md`.
- Wave 2 villa modules (already in the catalogue): construction and renovation approvals (RES-19), location-tagged layout requests (HLP), water management (FAC), phases or clusters with their own budget and committee (PLT-22), several gates and patrol checkpoints (GATE, wave 3).

## 8. Developer rules (every module, from the first ticket)

1. A new feature is added to `features.json` first (key, module, dependencies, self-service, off behaviour, add-on), validated by CI.
2. Every endpoint of a switchable feature declares `require_feature("key")` next to its capability check. A test proves it returns `plt.feature_not_enabled` when off.
3. Screens read `entitlements` from `/v1/me` per society (and `GET S/entitlements`) to hide navigation; never compare plan names or community types in code.
4. Background jobs (reminders, late fees, message sending) check the feature before acting, per society.
5. Never put core behaviour behind a switch.

## 9. Security: a switched-off feature is closed, not just hidden

Hiding a menu is only for comfort. Security comes from the server refusing every way in.

**Order of checks on every request** (in `core/`, one place, same order everywhere):

1. Authentication (valid session or token), or the signed public token for pay links, or the webhook signature.
2. Tenancy: the society in the path is the user's society for this request; row-level security is set (`app.society_id`). Other societies' ids return 404.
3. **Feature:** the operation's `x-feature` must be enabled for this society by `entitlements` (all seven steps, including the platform kill switch and dependencies). If not: 403 `plt.feature_not_enabled`, before any business code runs. Unknown or missing feature keys are refused (deny by default).
4. Capability: the user's roles in this society grant the operation's capability (`x-capability`).
5. Record scope and beneficiary rules: own-record scope, block scope (the union of assigned blocks; rule 12 of the capability matrix) and the beneficiary rule (rules across roles).
6. Step-up code for money commands.

**Every way in is covered, not only the main API:**

| Entry point | Rule when the feature is off |
| --- | --- |
| Signed-in API | Step 3 above, generated from `x-feature` (a route without it fails to start) |
| Public pay links (`/pay/{token}`) | Checked against the token's society; a gateway or direct UPI action refuses with 403 and the page shows the methods still on |
| File downloads (`/files/{file_id}`) | A file belonging to an off feature (for example a helpdesk photo) is refused; finance documents stay downloadable |
| Search, exports, reports | Results and exports leave out data of off features, except the full data export for the society (GEN-20), which always includes everything |
| Background jobs (reminders, late fees, messages, trials) | Each job checks the feature per society before acting and records "skipped: feature off" |
| Notifications | No message is sent for an off feature; pending ones are cancelled |
| Webhooks from providers | Never blocked: money already in flight is always recorded, then handled by normal rules |
| Mobile apps and offline caches (wave 2 and 3) | `/me` and `/app-config` return entitlements; the app removes cached data of off features at next sync; the server refuses regardless |
| Platform support sessions | Support sees only what the society has on; never a way around a switch |

**Per person, not just per community.** Feature switches act per community. Access per person comes from roles and capabilities (what each person may do), own-record rules (only their own flat, tickets, claims), membership status (suspended members are refused everywhere in that society) and, for community posts, moderation (COM). A general per-person feature switch is not offered: roles already do that job, and a second mechanism would make access hard to reason about. If a real need appears (for example "this resident may not use bookings"), it becomes a capability or a moderation rule, not a new switch.

**Tests that prove it (CI, every pull request):**

- **Feature-off suite (AT-PLT-13),** generated from the contract like the isolation suite: for every operation with `x-feature`, switch that feature off for a test society, call it as a user who holds every capability, and assert 403 `plt.feature_not_enabled` (or success for reads in `reads_allowed` mode), with no rows written and no outbox events.
- **Kill switch test:** platform `off` wins over owner override, add-on, trial and committee choice.
- **Contract check:** `validate_config.py --openapi` fails if an operation has no `x-feature` (null for core), names an unknown feature, or lacks a 403 response.

## 9a. Block administration and collection coordination (PLT-24, FIN-40)

- **`res.block_admin`** (module `res`, self-service, off by default in every plan and every community type, decision B1) switches on block representatives, the "My blocks" screens and the block operations. It can be switched on only when the society has at least one block. Switching off makes assignments dormant (kept, granting nothing) and the block operations return `plt.feature_not_enabled`; society-level roles are untouched; switching on again restores current assignments and notifies role managers.
- **`fin.block_collection`** (module `fin`, requires `fin.module` and `res.block_admin`, off by default) switches on the three collection capabilities. It is self-service **only through the activation flow**: the committee's ordinary switch (`PATCH S/features/{feature_key}`) refuses to turn it on with `fin.block_collection.use_activation`, because it changes who sees payment status. Activation is requested and approved by two different holders of `fin.block_collection.manage` with step-up, including the holder of `fin.account.manage`; all officers are notified. Switching it off, or removing capabilities or tightening limits, takes one holder and is immediate (off behaviour `immediate`, not end of period: it moves no money). Turning it off cancels queued representative reminders and keeps follow-up history.
- The owner can still override both features for a community (platform decision, audited); an owner override of `fin.block_collection` does not bypass the per-capability choice stored in the society's collection settings.
- The settings and activation operations (`S/block-collection/*`) live under `fin.module`, not under `fin.block_collection`, so a society can reach them to turn the feature on.
- Jobs that act for a representative (queued reminders, scheduled drafts) check the feature, the capability, the assignment and the unit's status when they run (section 8, rule 4).

## 10. Switch safety (PLT-23)

### 10.1 Instant kill switch on every server

- **Problem:** we run at least two API servers and several workers; clearing a cache on one does not clear the others, so a switched-off feature could keep working elsewhere for up to a minute.
- **Rule:** every change to `plt_platform_feature`, `plt_society_feature` or `plt_subscription_addon` is written in the same transaction as an outbox row and a broadcast on the channel `feature_changed` (payload: feature key and society id, or `*` for platform-wide). Every API server and worker listens on that channel and clears the matching cache entries immediately.
  - Wave 1: PostgreSQL `LISTEN` and `NOTIFY` (no new service).
  - Wave 2: Redis publish and subscribe when Redis is added (engineering section 42); keep the PostgreSQL path as a fallback.
- **Safety net:** the platform-wide state (step 2) is held in a tiny separate cache with a 2-second lifetime, so even a missed broadcast cannot keep a kill-switched feature alive longer than 2 seconds. If the listener connection drops, the server stops using cached entitlements until it reconnects (it reads from the database instead).
- **Jobs:** workers check the platform-wide state again immediately before each external action (sending a message, calling a provider), not only when the job starts.
- **Test:** AT-PLT-14.

### 10.2 Impact preview before any switch

- **Problem:** switching off a feature that others depend on (for example `res.module`) silently switches off billing, notices and helpdesk too.
- **Rule:** every switch in the owner console (S-04, S-05, bulk) and on the committee Features page (A-49) first calls a preview endpoint and shows, in plain words:
  - the features that will turn on or off with it (dependencies), each with its reason;
  - for platform-wide or bulk changes, how many communities are affected;
  - how many people used the feature in the last 30 days;
  - for money features, the date the change takes effect (start of the next billing period);
  - anything that cannot be switched (core, not self-service, beyond the plan), with why.
- Nothing changes until the person confirms. The confirmation shows the same numbers ("This will also switch off 9 features for 1 community, used by 214 people this month"). The apply call sends the preview's `preview_token`; if the situation changed since the preview (for example another admin changed a switch), the apply call is refused with `plt.feature_preview_stale` and the preview is shown again.
- **API:** `POST /platform/features/{feature_key}/preview`, `POST /platform/societies/{society_id}/features/{feature_key}/preview`, `POST /platform/features/{feature_key}/bulk/preview`, `POST S/features/{feature_key}/preview`.
- **Test:** AT-PLT-15.

### 10.3 Friendly "not available" page

- **Problem:** a person opening an old link or bookmark to a switched-off feature must not see a raw error.
- **Rule:** the web and mobile clients map `plt.feature_not_enabled` (and any 403 whose `x-feature` is off in the person's entitlements) to one shared page pattern, `FeatureUnavailable` in `packages/ui` (design system section 4):
  - Residents: "This isn't available in your community. Ask your committee if you need it." with a button back to Home.
  - Committee members: who switched it off and when, in plain words ("Paused by the platform on 12 Nov", "Turned off by your committee", "Needs Billing, which is off", "Available as an add-on: start a 30-day trial"), with a link to the Features page (A-49).
  - Public pay links: the page shows the payment methods that are still on; if none, "Online payment is not available for your community right now. Please pay as your committee advises."
- The error response carries `feature_key` and `reason` (`platform_off`, `not_in_plan`, `owner_off`, `committee_off`, `needs:<key>`, `scheduled_off`) so the page can say the right thing without another call.
- **Test:** AT-PLT-16.

