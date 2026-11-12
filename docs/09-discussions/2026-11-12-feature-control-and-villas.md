# Owner feature controls, community types and villas

Date: 12 November 2026. Founder direction: as owner, switch features on and off for the whole platform and for each community; target villa communities too; think ahead of competitors; everything in the bootstrap.

**Brainstorm highlights**
- Owner console with per-community switches, bulk changes, scheduled and expiring switches, audit and notices to the society.
- Community type presets (apartment, villa layout, plotted layout, mixed township, under-construction, government housing).
- Villa needs: plot-area billing with vacant-plot rates; construction and renovation approvals; location-tagged layout requests; water management; phases with their own budgets; multiple gates.
- Add-ons with free trials; committee self-service; early access; kill switch; usage per feature.
- "Off" means hidden, never deleted; money features switch off at period end; dependencies enforced.
- Cautions: keep switches coarse; never switch core; test matrix per preset.

**Follow-up on security:** a switched-off feature must be closed on the API, not only hidden. Every operation now declares `x-feature` and `x-feature-mode` in the contract (163 guarded, 73 core or webhooks), the validator cross-checks the contract against the catalogue, and a generated feature-off suite (AT-PLT-13) tests every entry point. Per-person access stays with roles, own-record rules, membership status and moderation, not a second switch system.

**Review of the API security design (same day):** the approach was judged right (one check, one place, generated tests, narrow exceptions, clear error codes). Three gaps found and fixed: (1) the kill switch was not instant across several servers because each server cached switches for up to 60 seconds; now every change is broadcast and the platform-wide state is cached at most 2 seconds; (2) no warning before a switch that turns off dependent features; now an impact preview with confirmation; (3) residents could see a raw error; now a friendly "not available in your community" page. Added to the BRD/PRD as PLT-23 with user stories and business rules.

**Landed in:** ADR-0007, `04-specs/platform/feature-control.md`, `features.json` (30 features), `presets.json`, owner console S-04 to S-07, Features page A-49, PLT-16 (now wave 1), PLT-18 to PLT-22, RES-18, RES-19, HLP-23, FAC-19, tests AT-PLT-07 to AT-PLT-16, PLT-23, tickets W1-S1-08, W1-S6-07, W1-S6-09 to W1-S6-12, W1-S8-07.
