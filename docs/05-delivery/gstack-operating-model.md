# Operating model: running CommunityOS with gstack

Status: Accepted (founder to confirm).

gstack (Garry Tan, MIT licence) is a set of Claude Code skills that act as CEO, designer, engineering manager, release manager, documentation engineer and QA. CommunityOS uses gstack as its engineering team. This file maps gstack's skills onto this project's documents and rules. The founder is the decision maker and final approver.

> Skill names below are from the gstack README at the time of writing. gstack changes often: run `/gstack-upgrade` regularly and check its README; if a skill was renamed, use the current equivalent for the same role.

## 1. Install (once)

1. Install Claude Code.
2. Install gstack globally: `git clone https://github.com/garrytan/gstack ~/.claude/skills/gstack && cd ~/.claude/skills/gstack && ./setup` (exact current command in the gstack README).
3. In the CommunityOS repository, commit gstack into `.claude/skills/gstack` as the README describes, so the setup is versioned with the project.
4. Keep the "gstack" section in the root `CLAUDE.md` (already written) so every session knows the skills and the project rules.
5. Check that the security skill is present: gstack publishes `/cso` (Chief Security Officer review, with modes such as `--diff`, `--scope` and `--supply-chain`). Confirm the exact name and modes in the installed version's README and record them in this file. If it was renamed, use the current equivalent. This was **not verified in this repository**, because gstack was not installed when this was written (12 November 2026).

## 2. Roles and where they read

| gstack role | Typical skill | Reads first | Must respect |
| --- | --- | --- | --- |
| CEO or founder review | `/plan-ceo-review` | `docs/01-product` (BRD), `docs/02-business`, the epic's requirement IDs | Scope by wave; business rules; decisions in `docs/02-business/35-open-questions-decisions.md` |
| Engineering manager review | `/plan-eng-review` | `docs/03-engineering`, `docs/04-specs`, ADRs | Module boundaries, ledger rules, tenancy, contract-first API |
| Designer | `/design-review` | `docs/04-specs/design`, the screen spec | Design system tokens and patterns; accessibility; Kannada fit |
| Code reviewer | `/review` | `CLAUDE.md`, engineering sections 38 to 44, review checklist (engineering section 46.4) | No regression and no breaking change; tests named with requirement IDs |
| QA | `/qa` with `/browse` | Acceptance tests, screen specs | Every acceptance criterion exercised on the running app |
| Investigator | `/investigate` | Runbooks, logs, request ids | Reproduce with a failing test first |
| Release manager | `/ship` | Release checklist (`release-checklist.md`) | All gates green; migrations expand-only; changelog |
| Documentation engineer | `/document-release` | Changed specs and code | Update docs and changelog in the same release |
| Retrospective | `/retro` | Backlog, metrics | Weekly; actions become tickets |
| Safety tools | `/careful`, `/freeze`, `/guard`, `/unfreeze` | Runbooks | Use for production work and for edits in sensitive areas (see section 5) |

## 3. The loop for every ticket

```text
 1. Pick the next Ready ticket from docs/05-delivery/backlog/wave-1.md
    (Ready includes its security contract: trust boundaries, capabilities, x-scope, x-step-up, threat rows, AT IDs)
 2. If the ticket starts an epic or changes a spec: /plan-ceo-review, then /plan-eng-review on the plan.
    The engineering review answers the security questions in section 5a. Money or access flows: the-fool red-team first.
 3. Ask Claude Code to implement, using the ticket prompt in section 4 (tests first, including the security AT IDs)
 4. /review the diff (and /design-review for screens); /cso --diff when the diff touches a sensitive path (section 5)
 5. CI: generated isolation, own-record, capability, step-up and feature-off suites; database security checks;
    Semgrep, dependency audit, gitleaks. /qa on dev with /browse for anything with a UI; API tests for backend
 6. Independent human review before merge when section 5 says so (critical components)
 7. Founder reads the summary, checks the review checklist, approves
 8. /ship (opens the pull request, runs checks, merges when green)
 9. /document-release if specs, docs or the changelog need updating
10. Mark the ticket Done in the backlog with the pull request link
11. Weekly: /retro. Before each wave gate, before the pilot and before paid launch: /cso comprehensive
```

Work on one ticket at a time until the routine is reliable. Parallel sessions (gstack supports them) come later, and never on two tickets that touch the same module's migrations.

## 4. Prompt to start a ticket

```text
Ticket: <ticket id> <title>
No regression and no breaking change is allowed.

Read first: CLAUDE.md; docs/00-index.md; the ticket's references (requirement IDs, spec files, screen IDs).
Follow docs/04-specs as the contract. If a spec is missing, unclear or conflicts with another document,
stop and ask me; do not invent rules (precedence: docs/05-delivery/decisions/ADR-0001).

Plan first and show me the plan. The plan must list: the trust boundaries crossed, the capabilities,
x-scope and x-step-up of each operation, the threat-model rows that apply and the security AT IDs.
Never bypass, weaken or skip a security control (CLAUDE.md section 3a) to make something work; stop and ask.
Then:
1. Write tests first, named with the requirement or acceptance test IDs (security AT IDs included).
2. Implement in the module layout of docs/03-engineering/38-repository-structure.md.
3. Run lint, type checks and the full test suite; show the results.
4. List every changed file, any spec you think needs updating, and anything you were unsure about.
Do not change merged migrations, the OpenAPI contract or public behaviour unless the ticket says so.
```

## 5. Sensitive areas (always slow down)

Changes in these paths need: `/careful` (or `/guard`) during the session, `/freeze` to the relevant directory, `/review` plus the specialist backend reviewer (engineering section 37.4) before merge:

- `backend/app/core/auth.py`, `tenancy.py`, `permissions.py`, `db.py`, `idempotency.py`, `outbox.py`
- `backend/app/modules/fin/` (ledger, posting, calculations, payments, reconciliation)
- `backend/alembic/` (migrations)
- `infra/` (Terraform, deployment)
- Anything touching webhooks or payment providers
- `mobile/guard/offline/` (sync engine and conflict rules)

### 5a. Security review requirements (founder decision FD-3)

| Review | By | Required when |
| --- | --- | --- |
| Automated checks: lint, types, tests, generated isolation, own-record, capability, step-up and feature-off suites, database security checks, Semgrep project rules, dependency audit, gitleaks, workflow audit | CI | Every pull request. Merge is blocked on any failure |
| `/review` | gstack | Every pull request |
| `/cso --diff` | gstack | Every pull request that touches a sensitive path above, adds or upgrades a dependency, or changes a CI workflow |
| `the-fool` red-team | Third-party skill | Before building a money or access flow: payments, reconciliation, recovery, support access, role changes, guard offline sync |
| Engineering plan review with security questions (which tenant context, which capability and scope, money effects, personal data, external input, failure modes) | `/plan-eng-review` | Every ticket that starts an epic or changes a spec |
| **Independent human review before merge** | Paid backend and security reviewer (37.4) | Any change to: `core/auth`, `core/tenancy`, `core/permissions`, `core/db`, `core/idempotency`; ADR-0008 roles, grants, policies and `xt` functions, and their migrations; `fin/posting`, payments, reconciliation and webhooks; `infra/` IAM, network and secrets; CI workflow permissions. Batched weekly; urgent fixes within 2 working days. Recorded in the pull request; the block-scope filter and role ceiling (`core/permissions`, `plt_role_ceiling`) and the collection projection read path (`fin` collection coordination, ADR-0010) |
| Founder approval | Founder | Every merge |
| `/cso` comprehensive | gstack | Before each wave gate, before the pilot, before paid launch, then quarterly |
| External penetration test | External tester | Before any real resident data (W1-S15-05), then yearly |
| Chartered accountant | CA | Accounting specs before W1-S7; reconciliation thresholds before W1-S11 |
| Lawyer | Lawyer | Legal checklist items 6, 7, 17 to 20 before the pilot |

## 6. What gstack must never do on this project

- Edit or delete merged migrations or posted ledger data.
- Change `docs/04-specs/api/openapi.yaml` without regenerating from `generate_api_spec.py` and noting it as a contract change.
- Mark a spec Approved; only the founder does that.
- Use production credentials or production data.
- Merge with failing checks or skipped tests.

## 7. Cadence

| When | What |
| --- | --- |
| Daily | One to three tickets through the loop |
| End of each sprint (2 weeks) | Demo on staging to yourself or a pilot committee; `/retro`; update the backlog |
| End of each wave | Gate review against `docs/02-business/32-delivery-plan.md`; `/plan-ceo-review` of the next wave's scope; write next wave's specs before building |
| Before each wave gate, before the first pilot, before any pricing change | `the-fool` pre-mortem ("Find the failure modes"); actions become tickets |

## 8. Extra skills next to gstack

gstack runs the project. Three small third-party skills fill gaps gstack does not cover. Details and pinned versions: `.claude/skills/VENDORED.md`.

| Skill | Use it for | Do not use it for |
| --- | --- | --- |
| `feature-forge` | A new feature or a change request that has no spec yet (wave 2 and later, or a pilot society's request). Output goes to `docs/04-specs/features/` as a Draft spec, then through `/plan-ceo-review` and `/plan-eng-review` | Anything already specified in `docs/04-specs` (wave 1 is fully specified) |
| `the-fool` | Pre-mortems before gates; "attack this" red-team passes on money and access flows (payment claims, support access grants, guard offline sync) to add to the threat model; challenging a business decision before committing | Replacing `/review` or specialist human review |
| `founder-cfo` | Re-running the unit economics (`docs/02-business/unit-economics/`) when a cost, price or volume assumption changes, and monthly with real bills during the pilot | Pricing decisions on its own; check results with the chartered accountant |

Reviewed and not adopted, with reasons:

| Skill | Why not |
| --- | --- |
| `microservices-architect` | Its rules require a database per service and async calls between services. That contradicts our modular monolith with one PostgreSQL and row-level security (`docs/03-engineering/37-blueprint-and-stack.md`). Following it would add cost and failure modes with no benefit at our scale |
| `architecture-designer` | Overlaps with our ADRs, the ADR template and `/plan-eng-review`. Its useful idea (consider alternatives, avoid over-engineering) is already in the ADR template |
| `api-designer` | Our contract is generated and validated already. The one useful practice it brought, Redocly lint, is now in CI (`docs/04-specs/api/redocly.yaml`). Its default of cursor paging on every list is already our rule. Its example security uses JWT bearer only; we use cookie plus bearer by ADR, so loading it would risk conflicting advice |
| `spec-miner` | Built for undocumented legacy code. We have specs first. Revisit after wave 1 only if code and specs drift |

Planned, not installed yet:

| Skill | When | How |
| --- | --- | --- |
| Impeccable (`pbakaus/impeccable`, Apache 2.0) | Sprint 1, when the first screens exist | Pin the version; keep its automatic hooks off at first; make its `PRODUCT.md` and `DESIGN.md` short pointers to the BRD and `design-system.md`; record one shared detector ignore for the Inter font with the reason; use `critique`, `audit`, `harden`, `clarify` and `onboard` on app screens (Operate mode); keep `bolder`, `overdrive`, `delight` and `animate` for the future marketing site only. gstack `/design-review` stays the gate; Impeccable is the specialist tool. Its engine binary is downloaded from GitHub releases and checked against its checksum list; review that list when pinning |
| AI-Generated Code Security Auditor (`msitarzewski/agency-agents`) | Not planned now | Replaced by gstack `/cso --diff` (section 5a), which covers the same need without another third-party file. Reconsider only if `/cso` turns out not to fit after installation |

## 9. Startup operating rhythm (stage gates and weekly updates)

The whole project runs as a loop: validate, build the smallest sellable thing, pilot, get paid, repeat. Each stage has a gate written in advance, so the founder cannot fool himself.

| Stage | What happens | Gate to move on (decided in advance) |
| --- | --- | --- |
| 0. Validate (alongside phase 0) | 8 to 10 committee interviews and resident chats (`customer-interview-guide.md`) | At least 3 committees would pilot and at least 1 would pay Rs 10 to 20 after the pilot. If none would, stop and rethink before the backend |
| 1. Demo (sprints 0 to 4, milestone M1) | Admin dashboard on mock data; wireframe usability test (W1-S0-07) | Your own committee clicks through it and asks "when can we use it?" |
| 2. Build (sprints 5 to 15, milestones M2 to M4) | Real backend, ledger, payments in test mode | Acceptance tests pass, specialist review done, security test passed |
| 3. Pilot (sprint 16 plus 3 months) | One society, free, real residents | At least 60% of flats see their bills in the product, and the treasurer would be upset to lose it |
| 4. First revenue | Pilot converts to paid, plus 1 referral society | Two paying societies; unit economics re-run on real bills (`docs/02-business/unit-economics/`) |
| 5. Repeat | Next societies by referral | Break-even flats reached (846 to 2,603, depending on D-9) |

**Weekly rhythm**

- **Monday, 30 minutes:** choose the week's tickets from the board (Ready column only) and write one goal.
- **Monday to Thursday:** build, ticket by ticket, through the loop in section 3.
- **Friday:** demo to yourself on the dev site, `/retro`, then half a day on the business (interviews, committee calls, reviewer hunt, founder-task issues).
- **Every Friday:** a five-line update in `docs/05-delivery/updates/YYYY-MM-DD.md` from `templates/weekly-update-template.md`: shipped, learned, numbers, blockers, next week.

**Founder capacity.** Write down the hours per week you can give this project after client work and your studies, in the first weekly update, and re-plan the sprint dates with that number. Eight months for wave 1 assumes steady full-time-equivalent effort; at 20 hours a week, plan for about 14 to 16 months and say so to pilot societies.

**Two rules:** no work without an issue, and no issue without a requirement ID. New ideas go to the Backlog column and wait for Monday. Every decision gets written down (ADR or a D-number in `docs/02-business/35-open-questions-decisions.md`).

