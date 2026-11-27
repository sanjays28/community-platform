# S0-07 prototype decisions (PROPOSED)

Date: 28 November 2026. Status: **PROPOSED, S0-07 prototype only.** Decision D-21.

This record is not a spec change. It changes no ADR, spec, product requirement or config, and nothing in it applies to the product. Where it differs from an ADR or a spec, the ADR or spec still governs the product.

On 28 November 2026 the founder agreed to record decisions 1 to 7 below as proposed, prototype-only differences, including following Draft specs for decision 1. D-21 stays Proposed until the founder accepts it.

Ticket: W1-S0-07. Screens: A-03, A-19, A-23, A-25, R-03, R-04, P-03, R-10.

## Decisions

1. For items C1 to C16 below, the prototype follows the specs over the BRD. They count as wave 1 for the prototype, only as far as the specs describe (RES-07 viewing only; FIN-27 partly). The BRD differences stay open.
2. The committee menu has 7 items: Home, Residents, Billing, Collections, Expenses and books, Community and helpdesk, Settings. Approvals stay as the top bar icon from the spec and also appear in the Home inbox. Approvals are not hidden during setup: all approval entry points stay visible, so the second officer can reach opening balances.
3. Resident tabs are Home, Pay, Help, Notices, More. Visitors sits in More. This applies to the web prototype only, not the native app.
4. Demo prototype only: unbuilt modules appear greyed with a wave tag and a "Coming soon" card, in a collapsed "Coming soon" group in the committee sidebar and in More for residents. No fake data. This must never enter `web/` or `packages/`. The product rule that switched-off modules do not appear is unchanged. The prototype lives outside this repository (a design canvas, Figma or paper). No prototype code goes in this repository.
5. Wave 1 items with no page: Notice board in Notices; Fund accounting and Report catalogue in Expenses and books; resident dashboard in Home.
6. Wave tags for the prototype are in the table below.
7. W1-S0-07 is a requested exception: a prototype-only research ticket.

## Items C1 to C16 (decision 1)

| No. | Requirement | BRD wave | Where the specs place it in wave 1 |
| --- | --- | --- | --- |
| C1 | FIN-16 | 2 | A-31 |
| C2 | FIN-22 | 2 | A-36 |
| C3 | FIN-33 | 2 | A-21 |
| C4 | FIN-27 | 2 | A-28, partly |
| C5 | FIN-29 | 2 | A-29 |
| C6 | FIN-34 | 3 | A-14 |
| C7 | COM-03 | 2 | A-39, R-08 |
| C8 | COM-04 | 2 | A-38 |
| C9 | COM-09 | 2 | A-40, R-12, `com.polls` |
| C10 | COM-19 | 2 | A-38 |
| C11 | HLP-04 | 2 | A-41, A-43, `hlp.sla` |
| C12 | GEN-05 | 2 | A-02 |
| C13 | GEN-09 | 2 | A-44 |
| C14 | INT-16 | 2 | A-45 |
| C15 | USP-21 | 2 | A-17 |
| C16 | RES-07 | 2 | R-13, viewing only; adding family stays in wave 2 |

## Wave tags (decision 6)

| Module | Prototype tag | What else the specs say |
| --- | --- | --- |
| Staff | 3 | `stf.module` says wave 2; its page (A-71) is listed in wave 3 |
| Analytics basics | 1 | `anl.module` says wave 3; some basic screens are in wave 1 |
| Marketplace | 3 | `mkt.module` agrees |
| IoT core | 3 | `iot.module` and the page inventory agree |
| Builder | 2 | `bld.module` and page B-01 agree; the Builder and FM console is listed in wave 3 |

`features.json` is live product config and is not changed. Changing it needs separate approval.

## Differences from ADRs and specs

- **Decision 1:** ADR-0001 refers to approved specs. The screen specs are still Draft. Following them here is the founder's choice for the prototype.
- **Decision 2:** `04-specs/design/information-architecture.md` section 2 keeps Expenses, Accounts, Community and Helpdesk separate, with Approvals in the sidebar. The admin diagram in `04-specs/flows/07-navigation-maps.md` and the first acceptance check of A-02 also use separate names. The top bar icon matches A-02, and approvals in the Home list match "Needs your attention" on A-03. The specs also differ on Home during setup: the information architecture says the setup wizard replaces Home, while A-03 shows a setup checklist card on Home. This record does not settle that difference. Opening balances (A-15) need two officers.
- **Decision 3:** the information architecture and the resident web spec name the tab "Helpdesk". The native app spec (tabs Home, Pay, Visitors, Helpdesk, More) is not affected.
- **Decision 4:** ADR-0007 decision 5, information architecture section 2 and `04-specs/platform/feature-control.md` section 3 hide switched-off features. The committee Features page (A-49) already lists "coming soon" items.
- **Decision 5:** no conflict found in the documents checked; it fills placement gaps.
- **Decision 7:** `05-delivery/definition-of-ready-and-done.md` has no exception clause, and that file is not changed. The requested exception would cover ready items 1 (requirement and test IDs), 2 (Approved specs) and 7 (security contract), and the rule "no issue without a requirement ID" in `05-delivery/gstack-operating-model.md` section 9. It applies to W1-S0-07 only. Ready items 4 (dependencies) and 6 (blocking questions) have not been verified; check them before the ticket starts.

## Safeguards

1. Prototype screens use fictitious data only. This does not change decision 4: "Coming soon" cards show no data.
2. Test findings contain no participant names, phone numbers, flat numbers or other identifying details.
3. Before a session, each participant is told what is noted and agrees. Notes use codes (P1, P2), not names. No recordings or photos of participants. Notes are kept outside this repository, in the founder's private storage, and deleted once the findings are written into the screen specs.

## Note: testing plan differs between documents

Three plans differ. The W1-S0-07 ticket asks for tests with 3 committee members and 5 residents, including at least 2 older residents, with findings written into the screen specs before sprint 2. `05-delivery/startup-readiness-gap-analysis.md` line 15 asks for the 8 screens to be shown to 3 committee members before sprint 1, and line 18 asks for 5 residents and 3 committee members to try the M1 mock dashboard and resident web before the pilot. This record does not settle the difference.

Writing findings into the screen specs is a later, separate change.

## Open questions

1. Data-protection lawyer to confirm consent, storage and deletion for usability sessions with residents (personal data under India's data protection law).
2. Approvals during setup: the information architecture says the setup wizard replaces Home, while A-03 shows a setup checklist on Home. This record does not settle it.

**Landed in:** `02-business/35-open-questions-decisions.md` (D-21, Proposed) and the W1-S0-07 row of `05-delivery/backlog/wave-1.md`.
