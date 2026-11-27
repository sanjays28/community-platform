# 35. Open questions and decisions needed

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 35. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

Decisions (D) belong to the founder. Open questions (OQ) need research or evidence from pilots or advisers. Each has an owner type and the date by which it blocks work.

## 35.1 Founder decisions

| ID | Decision | Options | Recommendation | Blocks |
| --- | --- | --- | --- | --- |
| D-1 | Wave sequence | A finance-led, B gate-led, C balanced (section 8) | C | W1 planning |
| D-2 | First target segment | Small associations, mid-size societies, large townships, builders and FM companies | Mid-size societies for pilots; small associations through self-serve; enterprise from W2 | Pilot selection |
| D-3 | Team and funding | 4 to 6 engineers over 18 to 24 months, self-funded, partner-funded or external funding | Decide funding runway before the gate-build commitment | W2 hiring |
| D-4 | Own hardware or partners | Partner adapters only, resell partner hardware, own-brand device | Partners only until 20 societies are live on gate | W3 |
| D-5 | Marketplace entry | Services only, add commerce and brand placements, or defer | Services first (MKT-01 to MKT-04) | W3 |
| D-6 | Company structure and brand | Product name, entity, trademark, domain, data protection officer | Settle before the first paid pilot | W1 |
| O-3 | Ad-free versus sponsored | Ad-free promise, opt-in sponsored placements with society control, open advertising | Keep ads as an option for later; decide once the resident base and trust are established | MKT-07, COM policy |
| D-7 | Free tier | None, limited free tier for tiny associations, free trial only | Free trial first; decide a free tier with acquisition data | Pricing page |
| D-8 | Single app or two apps | One React Native app with role switch, or separate resident and guard apps | Decided: two apps sharing a core, Android first (ADR-0004) | W2 build |
| D-9 | Infrastructure for the first societies | A: planned setup from the start (Multi-AZ, 2 zones, staging account; about Rs 34,700 a month). B: lean setup for the first societies (one small server plus single-zone database; about Rs 11,300 a month), moving to A at a trigger such as 1,500 billed flats or the first paying society beyond RGHCL | Decide after the pilot society is confirmed; B needs an ADR that states the lower availability and the restore time, and the migration trigger (`unit-economics/README.md`) | Phase 0 infrastructure tickets |
| D-10 | How the cash need is funded, and when spending starts | A: free tiers until launch, only the Claude subscription before then, one-off launch costs (about Rs 1.1 to 2.1 lakh) set aside monthly; B: paid hosting and providers from the start (about Rs 6,000 to 9,000 a month extra) | **Decided (12 Nov 2026): A.** Details and the free tier limits (AWS free plan closes after 6 months, so open AWS only around sprint 13): `pre-launch-spend-plan.md` | Sprint 12 spend |
| D-11 | Support promise and pilot terms | Support hours and languages (for example Kannada and English, Monday to Saturday 9:00 to 19:00), response times by severity, emergency contact for payment or access failures, refund and cancellation policy for paid plans, what a society gets if it leaves | Decide before the pilot agreement is drafted; keep promises a solo founder can keep | Pilot agreement |
| D-12 | Where to host the documentation site | A: local build or CI artifact only (free, private). B: Cloudflare Pages or Netlify with access control. C: GitHub Pages on a paid plan. The site must never be public (pricing and strategy inside). Recommended: A until a second person needs it | Founder | Before sharing docs outside the repo |
| D-13 | Security decisions from the pre-bootstrap audit (FD-1 to FD-5) | As set out in `docs/09-discussions/2026-11-12-pre-bootstrap-security-audit.md` section 13 | **Decided 12 November 2026.** FD-1 approved (ADR-0009); FD-2 approved on condition (ADR-0008, see D-15); FD-3 approved (`gstack-operating-model.md` section 5a); FD-4 approved with changes (recovery by number of officers, ADR-0009 section 4); FD-5 approved with changes (statements untrusted, `reconciliation-rules.md` section 8) | Phase 0 |
| D-14 | Default reconciliation thresholds (society settings) | Single-officer limit per statement line; auto-verify limit when a society turns it on; days to attest a statement | Start with Rs 25,000, Rs 10,000 and 7 days; tune with pilot statements and the chartered accountant | W1-S11 |
| D-15 | Final acceptance of ADR-0008 | Accept after reading its section 6 review of SECURITY DEFINER functions, or ask for changes | Accept: every finding was tested on PostgreSQL 16 and the design follows them | W1-S5-02 (before any migration that uses ADR-0008 section 4) |
| D-16 | Who must use an authenticator (MFA scope) | As in ADR-0009 section 1 | **Decided 12 November 2026:** mandatory for presidents, secretaries, treasurers, managers, committee members, auditors, platform staff, and custom roles holding equivalent privileged capabilities; resident owners and tenants keep phone codes unless additional privileges require MFA | W1-S5-03 |
| D-17 | Corrections from the targeted security review (refresh tokens never issued on reuse; hardened recovery with member attestations; narrowed database privileges) | Accept as written in ADR-0008 section 7 and ADR-0009 sections 4 and 5, or ask for changes | Accept | Phase 0 authorisation |
| D-18 | Block administration (ADR-0010): decisions B1 to B7 | Approved by the founder on 12 November 2026 as recommended: in every plan, off by default; authenticator required; notices need committee approval by default; resident phone numbers by directory setting or opt-in; operational summaries only; phases and clusters stay in wave 2; representatives use the resident experience | Approved | Phase 0 authorisation |
| D-19 | Collection coordination (ADR-0010): decisions C1 to C7 | Approved by the founder on 12 November 2026 as recommended: status only, never amounts; activated by two officers including the treasurer; named reminders; in-app first; reminder limits; 24-month follow-up retention and resident visibility (C6 and C7 pending legal validation) | Approved | Lawyer confirmation of C6 and C7 before the pilot |
| D-20 | Narrow worker `DELETE` on the follow-up log, new capability `fin.block_collection.manage`, ticket ID W1-S12-08 and the preset correction (ADR-0010, conflicts 1 to 4) | Accept as written, or object | **Accepted by the founder on 13 November 2026 (in the Claude Code prompt that authorised Phase 0)** | Phase 0 authorisation |
| D-21 | S0-07 prototype only: navigation, greyed "Coming soon" modules, placements, wave tags, following Draft specs for C1 to C16, and the founder exception to the ready rules (`09-discussions/2026-11-28-s0-07-prototype-decisions.md`) | Keep as proposed, change, or withdraw | **Proposed (28 November 2026): prototype only, not a spec change.** The BRD differences stay open | W1-S0-07 |

## 35.2 Open questions

| ID | Question | How to resolve | Owner | Needed by |
| --- | --- | --- | --- | --- |
| OQ-1 | Which part of the product do committees pay for first? | Interviews and pilot willingness to pay | Founder | Before W1 pricing |
| OQ-2 | How many small societies will self-serve profitably? | Pilot data on onboarding and support hours | Founder, support lead | End of W1 |
| OQ-3 | Are the cost assumptions (messaging, gateway, hosting, support, hardware partners) realistic? | Quotes from providers, a measured pilot month. First model: `unit-economics/README.md` (Nov 2026). | Technical lead, finance | Before pricing is published |
| OQ-4 | Which payment partners and bank partners support direct settlement and virtual accounts at acceptable fees and onboarding time? | Partner calls, written terms | Founder, technical lead | Before W1 build of FIN-07 and FIN-10 |
| OQ-5 | What does a WhatsApp business provider cost per message category at expected volumes, and how are templates approved? | Provider quotes, sample templates. First estimate from Meta list rates: Rs 0.115 per utility message plus GST (`unit-economics/sources.md`). | Technical lead | Before W1 reminders |
| OQ-6 | Which hardware vendors have usable APIs for barriers, RFID, ANPR and meters? | Vendor review and a test rig | Technical lead | Before W3 |
| OQ-7 | What privacy position is acceptable for visitor photos and plates? | Lawyer review, resident survey in pilots | Founder, counsel | Before W2 gate lite |
| OQ-8 | Do auditors accept the platform's exports and drill-down? | Review with two or three chartered accountants | Treasurer of a pilot society | Before W1 exit |
| OQ-9 | What are the retention periods we must apply to financial, visitor and staff data? | Counsel and accountant advice | Counsel | Before W1 launch |
| OQ-10 | Is the gate a deciding feature for mid-size societies, or a hygiene feature? | Pilot interviews, demo reactions | Founder | Before committing to W3 date |
| OQ-11 | How strong is lock-in to incumbents (data, habits, resident installs) and what migration help is enough? | Switching pilot, interviews | Founder | W2 |
| OQ-12 | How do cooperative, apartment owners and society laws differ by target state, and which templates are needed? | Legal memo for the first two or three states | Counsel | Before GOV build |
| OQ-13 | Which tax and statutory features are required for societies of different forms (GST registration, TDS)? | Chartered accountant memo | Accountant | Before FIN-24 |
| OQ-14 | What verification do domestic help and tenants need in each target state? | Police and legal guidance | Counsel | Before STF-11, RES-04 |
| OQ-15 | Which cities first, and how many languages at launch? | Pilot pipeline and founder network | Founder | W1 |
| OQ-16 | Do construction-tracking or buyer-community tools already serve Indian under-construction projects, and will builders or buyer groups pay for the Construction Tracker? | Market scan of construction and snag-list apps; interviews with two builders and three to five buyer groups | Founder | Before W2 build of USP-06 |
| OQ-17 | Has the Karnataka Apartment (Ownership and Management) Bill 2026 received assent and been notified, and in what final form? | Check the Gazette and get a legal memo | Counsel | Before USP-04 and USP-21 |
| OQ-18 | What share of dues in RGHCL societies is paid in cash, and who collects it today (door-to-door collector, office counter, treasurer)? Decides whether collector mode (FIN-37) moves into wave 1 | Customer interviews (add to the interview guide), pilot society records | Founder | Before sprint 11 |
| OQ-19 | How many residents have no smartphone or rely on a family member's phone? Decides the priority of assisted actions (RES-17) and voice help (GEN-21) | Interviews, a quick count in the pilot society | Founder | Before sprint 12 |
| OQ-20 | Which banks do target societies use, do those banks give a free merchant UPI ID to an association account, and which offer credit notification or UPI collection APIs to a partner like us? Also track the new date and final form of the UPI merchant fee (deferred in October 2026) | Ask the pilot society's bank branch; bank API portals; NPCI circulars | Founder | Before sprint 10 (UPI ID); before wave 2 (APIs) |
| OQ-21 | How does Razorpay sign webhooks for sub-merchants onboarded through the partner programme (one partner secret, or one per merchant), and which payload field names the merchant account? | Ask Razorpay partner support; test in sandbox | Founder | W1-S10-02 |
| OQ-22 | What are the exact name and modes of gstack's security skill (`/cso`) in the installed version? | **Answered (13 November 2026):** the skill is `/cso` (skill version 3.0.0, in gstack 1.99.2.0); modes `--diff`, `--comprehensive`, `--supply-chain` and `--scope` recorded in `gstack-operating-model.md` section 1 | Founder | Phase 0 step 3 |

## 35.3 Founder actions that cost little and settle a lot

- Sit in on a billing cycle and an annual general meeting at two societies.
- Watch demos of the main competitors and note where the committee workflow breaks.
- Interview six to ten treasurers and secretaries on collection, reconciliation and audit pain.
- Ask two chartered accountants to review the sample audit pack.
- Get written quotes from one WhatsApp provider, one gateway and one banking partner.
