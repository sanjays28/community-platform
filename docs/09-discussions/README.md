# Discussions, brainstorms and research

This folder keeps the reasoning behind the project: what was asked, what options were considered, what was found, and where the outcome landed. It exists so nothing discussed is lost and so Claude Code and gstack can read the background later.

**How to use it**

- These records are background, not instructions. When a discussion and a spec or ADR disagree, the spec or ADR wins (precedence in ADR-0001; discussions rank below everything else).
- Each record has: date, question, options, findings, outcome, and "landed in" links to the docs that carry the decision.
- Parked ideas (`parked-ideas.md`) are ideas the founder chose not to add yet. Do not build them without a new decision.
- Add a new file per discussion: `YYYY-MM-DD-short-topic.md`.

**Records**

| File | Topic | Outcome |
| --- | --- | --- |
| `2026-11-12-skills-evaluation.md` | Jeffallan/claude-skills (6 skills) | Adopted feature-forge and the-fool; OpenAPI lint added to CI |
| `2026-11-12-agency-agents-evaluation.md` | msitarzewski/agency-agents | Not installed; security auditor agent planned at phase 0 |
| `2026-11-12-founder-skill-and-unit-economics.md` | Jakeschincariol/founder-skill and the first unit economics | Adopted founder-cfo; model in `02-business/unit-economics/` |
| `2026-11-12-registration-timing.md` | When to register the business | Build first on sandboxes; register at sprint 12 |
| `2026-11-12-project-management.md` | Jira or GitHub | GitHub Issues plus GitHub Projects |
| `2026-11-12-naming.md` | Product name ("Namma" options) | Decide later; name lives in config |
| `2026-11-12-config-and-white-label.md` | Rename any time, white label, theme in config | ADR-0005 |
| `2026-11-12-gaps-brainstorm.md` | What else is missing (founder plus developer view) | Most items added; two parked |
| `2026-11-12-readiness-reviews.md` | "Are we ready to develop?" (twice) | Ready for phase 0 after repo, gstack and spec approvals |
| `2026-11-12-spending-and-claude-offer.md` | Free tiers versus spending; Claude open source offer | D-10 option A; keep the repo private |
| `2026-11-12-direct-upi-research.md` | Avoid gateway fees with direct UPI | ADR-0006 (proposed), FIN-38, FIN-39 |
| `2026-11-12-feature-control-and-villas.md` | Owner feature switches, community types, villas, API security | ADR-0007, feature-control spec |
| `2026-11-12-online-docs-synced.md` | Online BRD/PRD and architecture docs brought in line with the repository | ADR-0001 (repository is master) |
| `2026-11-12-pre-bootstrap-security-audit.md` | Security audit before Phase 0, founder decisions FD-1 to FD-5, consistency check | ADR-0008, ADR-0009, D-13 to D-15, reconciliation-rules.md section 8 |
| `earlier-sessions.md` | Earlier work: BRD, differentiators, mobile, flows, docs structure | Pointers to where each landed |
| `parked-ideas.md` | Ideas deliberately not added yet | Revisit at the next wave gate |
| `2026-11-12-block-administration-proposal-v2.md` | Block administration and collection coordination, proposal v2 | Approved as the design baseline (B1 to B7, C1 to C7); ADR-0010, PLT-24, FIN-40 |
| `2026-11-28-s0-07-prototype-decisions.md` | Navigation, wave tags and ready exception for the W1-S0-07 prototype | PROPOSED, prototype only, not a spec change; D-21 |
