# Roadmap

Status: Living document. Detailed reasoning: `docs/02-business/32-delivery-plan.md` and `docs/01-product/08-prioritisation.md`. Dates are not fixed; each wave ends when its gate is met.

| Wave | Focus | Exit gate | Backlog |
| --- | --- | --- | --- |
| Phase 0 | Bootstrap repo, gstack, CI, environments, first approvals | `phase-0-bootstrap.md` complete | `phase-0-bootstrap.md` |
| W1 | Admin dashboard end to end, resident web app, WhatsApp, finance core, notices, helpdesk, Open Books, zero-fee payments | A pilot society runs a full billing cycle with reconciliation and auditor-accepted exports | `backlog/wave-1.md` |
| W2 | Visitor lite, facilities, governance core, integration layer, accounting service, resident native app, Handover and Defect Shield, Construction Tracker, Reserve Fund Planner, Fraud Shield | 100 societies live; first builder or FM pilot | Mobile: `backlog/mobile-waves-2-3.md`; rest written at W2 start from `docs/04-specs/design/page-inventory.md` |
| W3 | Full gate and guard app (offline), staff, maintenance and assets, IoT meters, marketplace service pilot, Report Card, benchmarks, public API | Gate live at two societies for three months without a severity 1 incident | Mobile: `backlog/mobile-waves-2-3.md`; rest written at W3 start |
| W4 | Remaining IoT and marketplace, fintech partners, white label, predictive insights, integration marketplace | Each item backed by measured need | Written at W4 start |

## Before each new wave

1. `/plan-ceo-review` of the wave scope against business results so far.
2. Write and approve the wave's specs (screens, API additions, schema additions, acceptance tests) using `templates/`.
3. Add ADRs for decisions listed in `docs/02-business/31-architecture-v2-changes.md` section 31.4 that the wave needs.
4. Write the wave backlog in the same format as `backlog/wave-1.md`.
