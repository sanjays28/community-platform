# 8. Prioritisation: what to build and when

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 8. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

Finance is the revenue engine and the gate is the daily-use anchor, so the real choice is which comes first; the balanced route starts with finance plus a lightweight visitor flow, then builds the full gate once the base exists. The founder decides; this section gives the evidence.

## 8.1 Module scoring

[Diagram in the online BRD: module priorities · value against effort, 13 modules]

Scores are my judgement on a 1 to 5 scale (effort: 5 is heaviest) and should be challenged in review.

| Module | Customer value | Revenue potential | Effort | Differentiation vs incumbents | Depends on | Suggested wave |
| --- | --- | --- | --- | --- | --- | --- |
| PLT Platform | 5 | 4 | 3 | Medium: self-serve onboarding, transparent pricing | None | W1 |
| RES Residents | 4 | 2 | 2 | Medium: absentee owners, villas and plots | PLT | W1 |
| FIN Finance | 5 | 5 | 4 | High: auditor-grade books, honest payment states | PLT, RES | W1 |
| COM Community | 3 | 2 | 2 | Low | PLT, RES | W1 |
| HLP Helpdesk | 4 | 3 | 2 | Medium | PLT, RES | W1 |
| FAC Facilities | 3 | 3 | 3 | Low | FIN, RES | W2 |
| STF Staff and vendors | 3 | 2 | 3 | Low | PLT | W2 |
| GOV Governance | 3 | 2 | 2 | Medium: handover, state rules | PLT, COM | W2 |
| ANL Analytics and organisations | 3 | 4 | 3 | High for builders and operators | All data modules | W2 |
| INT Integrations | 3 | 3 | 3 | Medium | Stable API | W2 |
| GATE Gate and security | 5 | 4 | 5 | Low at first: matches incumbents | PLT, RES, STF, native apps | W3, with a lite flow in W1 |
| IOT Smart infrastructure | 3 | 4 | 5 | Low | GATE, INT | W4 |
| MKT Marketplace | 3 | 4 | 4 | Low | RES, FIN, installed base | W4 |

## 8.2 Three possible sequences

| Option | Order | Strengths | Weaknesses | Choose if |
| --- | --- | --- | --- | --- |
| **A. Finance-led** | Finance, community, helpdesk first; gate in W3 | Earliest revenue; lowest hardware risk; matches the existing design | Weaker daily-use pull; residents open it monthly | Cash is tight and accounting is the wedge |
| **B. Gate-led** | Platform, residents and full gate with native apps first; finance in W2 | Daily engagement, as incumbents win | Heaviest build first; head-on fight with incumbents; hardware dependence; revenue arrives late; a gate failure is a security incident | Funded, strong mobile team, a builder partner for distribution |
| **C. Balanced (recommended)** | Finance, community, helpdesk and residents first, plus a lightweight visitor flow (QR or OTP pre-approval, guard web page); full gate in W3 | Earliest revenue and a daily-use hook; tests gate demand cheaply | The lite flow is limited; gate is built in two steps | Default choice |

## 8.3 Recommended waves

Effort is in person-months and is an assumption.

| Wave | Contents | Effort (person-months) | Exit gate |
| --- | --- | --- | --- |
| **W1 Core** | PLT, RES, FIN, COM, HLP, ANL basics, WhatsApp, PWA, admin web | 28 to 36 | Pilot runs a real billing cycle; 10 paying societies in reach |
| **W2 Operate and sell to operators** | Visitor lite, FAC, GOV, INT v1, accounting-as-a-service, resident native app | 20 to 26 | 100 societies; first builder or operator pilot |
| **W3 Gate** | Full GATE, STF, guard app, hardware adapters v1, core IOT devices and meters, marketplace service booking pilot | 25 to 32 | Gate live at two societies for three months without a severity-one incident |
| **W4 Scale and layers** | Remaining IOT and MKT, fintech partners, white label, extra native features | 15 to 20 | Each item backed by measured need |
| **Total** |  | **88 to 114** |  |

This total is higher than the rough range given in conversation because native apps and quality assurance are now counted explicitly. A team of four to six engineers plus a designer, a QA engineer and a product owner would take roughly 18 to 24 months for W1 to W3. These are assumptions; section 32 refines them.

## 8.4 Dependencies and long-lead items

- **GATE** depends on correct unit and party data (RES), guard accounts (STF), and native apps with reliable push.
- **FAC** needs charges and payments (FIN) and resident data (RES).
- **IOT** needs GATE and a stable integration layer.
- **MKT** needs an installed base and payments.
- **ANL and white label** need data from every module they summarise.
- **Long-lead items to start early:** payment gateway onboarding, WhatsApp number and templates, bank statement samples, hardware partner agreements, app store accounts, and legal opinions on data protection, police verification and state housing law.
