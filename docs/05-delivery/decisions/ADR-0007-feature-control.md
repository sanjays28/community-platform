# ADR-0007: Feature control for the whole platform and each community

Status: Accepted (founder, 12 November 2026). Extends ADR-0005 (configuration) and replaces the narrower entitlement rule in `docs/04-specs/config/README.md` section 6. Full specification: `docs/04-specs/platform/feature-control.md`.

## Context

The founder, as platform owner, must be able to switch features on and off for the whole platform and for each community, give each kind of community (apartments, villa layouts, plotted layouts, mixed townships, under-construction projects, government housing) the right defaults, sell add-ons with free trials, and let committees switch off what they do not want. This must be in the product from the first sprints, not added later, because every module will check it.

## Decision

1. **One catalogue of switchable features** in `config/platform/features.json`: every module (except the core platform) and every meaningful capability, each with its dependencies, whether committees may switch it themselves, how it switches off (immediately, or at the end of the billing period for money features), and its add-on price and trial length if it is sold separately. Keep the list coarse (tens of features, not hundreds).
2. **Community types** in `config/platform/presets.json` (apartment, villa layout, plotted layout, mixed township, under-construction, government housing). A society's type sets its starting defaults: unit types, billing basis and features on or off. Changing the type later can re-apply defaults only when the owner chooses.
3. **One function decides** whether a feature is on for a society, `entitlements(society_id)`, in a fixed order:
   1. Core is always on (platform, ledger, security, audit, tenancy) and is not in the catalogue.
   2. **Platform-wide switch** (owner): `off` turns the feature off everywhere at once (kill switch); `rollout` turns it on only for listed early-access societies; `on` is normal.
   3. **Plan and add-ons:** the plan's modules plus active add-ons (including trials).
   4. **Community type defaults**, then the catalogue default.
   5. **Owner override for one society** (can grant beyond the plan, for goodwill, pilots or trials, with a reason and optional end date).
   6. **Committee choice** (only for features marked self-service, and only within what steps 2 to 5 allow).
   7. **Dependencies:** a feature whose required feature is off is off, and shown as "needs X".
4. **The owner console** (platform console screens S-04 to S-07) controls steps 2, 3 (add-ons and trials), 4 (community type) and 5, with bulk actions, scheduled changes, usage per feature, and an audit trail. Committees get a Features page (A-49) for step 6 and can request features, which reach the owner as leads.
5. **Switching off never deletes data.** The data is hidden and the menus disappear; switching on restores everything. Money features switch off only at the end of a billing period. Every change is audited and the society's admins are told in plain words.
6. **Enforced on the server only.** Every module endpoint checks `require_feature(key)`; screens hide what is off, but the API is the guard (`plt.feature_not_enabled`).
7. **Plot and villa basics are in wave 1** because they are small: unit type `plot`, plot area and built status on units, and a `plot_area` billing basis. Larger villa modules (construction and renovation approvals, location-tagged layout requests, water management, phases with their own budgets) are in wave 2, already in the catalogue so they can be sold as add-ons when built.
8. **Switch safety (PLT-23):** switch changes are broadcast to every server so the kill switch takes effect within 2 seconds; every switch shows an impact preview and needs confirmation; people reaching a switched-off feature see a friendly "not available" page (feature-control section 10).

## Consequences

- Positive: one place to run the business (pilots, trials, add-ons, early access, incident kill switch); villa and government housing pitches are possible early; pricing can follow real usage.
- Negative: every module must call the feature check and handle "off" states; more combinations to test. Mitigation: coarse catalogue, presets, dependency rules in config validated by CI, and a test matrix per preset (AT-PLT-07 to AT-PLT-12).
- Not chosen: a third-party feature flag service (adds a vendor and personal data flow for something a table and one function do well at our size).
