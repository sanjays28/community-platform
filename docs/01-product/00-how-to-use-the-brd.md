# How to use this document

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section How to use. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

The document has two parts. **Part A (sections 1 to 36)** is the business and product requirements: what to build and why. **Part B (sections 37 to 47)** is the engineering blueprint: how to build it, for developers and AI coding assistants. Section 48 holds the glossary and sources.

Within Part A, sections 1 to 9 are the business requirements (why the product exists, who pays, how it earns, what to build first) and sections 10 to 36 are the product requirements (what every module must do, precisely enough to build and test).

## Who reads what

| Reader | Start with | Then |
| --- | --- | --- |
| Founder, investor, partner | Sections 1, 2, 5, 8, 32 | 9, 33, 35 |
| Product manager, analyst | Sections 7, 10, 11, then the module sections | 26, 27, 28, 34 |
| Designer | Sections 10, 25, 26 | Screens listed in each module section |
| Backend and frontend engineers | The module sections, 29, 30, 31 | The separate *System Architecture & Technical Design Specification* |
| QA | Acceptance rules and business rules in each module | 30 |
| Sales and support | Sections 3, 5, 6, 33 | 12, 13 |

## Conventions

| Item | Convention |
| --- | --- |
| Requirement IDs | Module prefix plus number: `PLT` platform, `RES` residents, `GATE` gate and security, `FIN` finance, `COM` community, `HLP` helpdesk, `FAC` facilities, `STF` staff and vendors, `GOV` governance, `IOT` smart infrastructure, `MKT` marketplace, `ANL` analytics and organisation, `INT` integrations, `APP` apps and channels, `NFR` non-functional. Example: `FIN-12` |
| Priority | **P0** the module cannot go live without it. **P1** expected by customers in the first year. **P2** valuable, can wait for evidence |
| Suggested wave | **W1** to **W4** is a recommended build order from section 8. It is a proposal: the founder chooses what to pick and when |
| Evidence labels | **DOC** vendor documentation read. **ADV** vendor-advertised claim. **USER** user review. **INF** inference. **NV** not verified. Used where this document makes a claim about a competitor |
| Currency and dates | Indian rupees (Rs); dates in the Indian financial year (April to March) where it matters |
| Estimates | Every effort, cost and revenue figure is an assumption unless a source is cited, and is marked as one |

## How the pieces relate

This document defines **what** and **why**. The companion *CommunityOS: Complete System Architecture & Technical Design Specification* defines **how** for the finance-led core (Python with FastAPI, Next.js, PostgreSQL, modular monolith, row-level-security tenancy). Section 31 lists what changes in that specification now that the scope is the full platform.
