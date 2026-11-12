# Evaluation of msitarzewski/agency-agents

Date: 12 November 2026. Question: is this library of about 330 agent personalities helpful now?

**Findings**
- Persona prompts (roles with a voice), not workflows; most overlap gstack roles (backend architect, code reviewer, reality checker, product manager).
- Installing many agents makes Claude Code pick the wrong one more often and costs context.
- No coverage of India's DPDP Act; privacy and bookkeeping agents follow GDPR and US GAAP, so they would give confident advice for the wrong country.
- The desktop app auto-updates prompts; agents run with repository access, so any adopted agent must be pinned.
- One agent fits: AI-Generated Code Security Auditor (read-only; hunts secrets in client bundles, row-level security gaps and client-controlled roles in AI-written code).
- Sales Discovery Coach is useful reading before committee interviews.

**Outcome:** do not install now. Add the security auditor as one pinned, read-only agent at phase 0 and run it before merging sensitive-area changes.

**Landed in:** `05-delivery/gstack-operating-model.md` section 8 (planned skills), `.claude/skills/VENDORED.md`.
