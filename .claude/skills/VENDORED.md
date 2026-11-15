# Third-party skills in this folder

| Skill | Source | Pinned commit | Licence | Local changes |
| --- | --- | --- | --- | --- |
| `feature-forge` | github.com/Jeffallan/claude-skills | `078a25cc5bfd8011459be7b91d004e900c1d02d3` (30 Oct 2026) | MIT | Save path moved to `docs/04-specs/features/`; added "CommunityOS rules" block (read BRD and specs first, use our templates) |
| `the-fool` | github.com/Jeffallan/claude-skills | same | MIT | None |
| `founder-cfo` | github.com/Jakeschincariol/founder-skill | `fd9385b` (6 Oct 2026) | MIT | `unit_economics.py`: currency and volume period configurable through `currency` and `volume_period` in the input JSON (defaults unchanged; upstream's 29 tests still pass). Python standard library only, no network |

`feature-forge` and `the-fool` are markdown only. `founder-cfo` includes one Python script, reviewed. gstack is installed globally in `~/.claude/skills/gstack` and is not copied into this repository.

gstack: installed globally in `~/.claude/skills/gstack` (not copied into this repository), version 1.99.2.0, commit 4414f4c.

gstack `/cso` presence check (W1-S0-09, 15 November 2026): `gstack-cso-launcher doctor --repo .` reports the static snapshot ready, so `/cso --diff` runs in static mode. Not ready on this machine: Docker is not installed (isolation, runtime and scanner profiles need it), the gitleaks scanner profile is missing, and application preparation expects a `package-lock.json` while this repository uses `pnpm-lock.yaml`. `/cso --comprehensive` cannot run until those are resolved.

Rules:
- Do not update these by pulling the latest version blindly. To update: clone the repo at a new commit into a scratch folder, read the diff of the skill folder, then copy it in and re-apply the local changes above.
- Other founder-skill skills (board, consumer panel, pricing, offer, marketing, brand, ops, launch, plan) were reviewed and not adopted: they are built for consumer businesses, and the BRD already covers their ground.
- Reviewed and not adopted (see `docs/05-delivery/gstack-operating-model.md` section 8): `microservices-architect`, `architecture-designer`, `api-designer`, `spec-miner`.
- Planned (not installed): Impeccable at sprint 1 and the AI-Generated Code Security Auditor agent at phase 0. Details: `docs/05-delivery/gstack-operating-model.md` section 8.
