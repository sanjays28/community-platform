# Evaluation of six Claude skills (Jeffallan/claude-skills)

Date: 12 November 2026. Question: are Feature Forge, Spec Miner, The Fool, Architecture Designer, API Designer and Microservices Architect useful for us?

**Findings**
- The repository (MIT, about 67 skills) was cloned into an isolated folder and the six skills read in full; all are markdown only.
- Feature Forge: structured requirement interviews in EARS format; useful for new features after wave 1; default output folder had to move to `docs/04-specs/features/`.
- The Fool: pre-mortems, red-team and assumption checks; the most useful for a solo founder.
- Microservices Architect: requires a database per service, which contradicts our modular monolith with one PostgreSQL and row-level security; would add cost and failure modes.
- Architecture Designer and API Designer overlap with our ADRs, `/plan-eng-review` and the generated contract. API Designer's Redocly lint was run on our contract: valid, two cosmetic warnings, and it exposed one real issue (unbounded failed-recipient list in the notice delivery report).
- Spec Miner targets undocumented legacy code; not relevant while we write specs first.

**Outcome**
- Adopted and pinned: `feature-forge` (adapted), `the-fool` (`.claude/skills/VENDORED.md`).
- OpenAPI lint added to CI (`docs/04-specs/api/redocly.yaml`); delivery report now returns a failed count with a paged failed-recipients endpoint.

**Landed in:** `05-delivery/gstack-operating-model.md` section 8, `.claude/skills/VENDORED.md`, `04-specs/screens/admin/08-community-helpdesk.md` (A-39).
