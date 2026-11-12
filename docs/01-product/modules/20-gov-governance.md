# 20. Module 9: Governance and compliance (GOV)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 20. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

**Purpose.** Help committees run the society by its bye-laws: meetings, resolutions, elections, documents, registers and statutory filings, with a record that survives changes of committee.

**Users.** President, secretary, committee, members (residents), auditor.

## 20.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| GOV-01 | Committee setup | Committee members, designations, terms, powers, quorum and signing authority | P0 | W2 |
| GOV-02 | Meeting scheduler | General body, annual general and committee meetings; notice period rules by state template; agenda | P1 | W2 |
| GOV-03 | Minutes and action items | Minutes with resolutions, owners and due dates; approval and circulation | P1 | W2 |
| GOV-04 | Attendance and quorum | Mark attendance, proxy support, quorum check, member eligibility | P1 | W2 |
| GOV-05 | Voting | Online or hybrid voting on resolutions with eligibility (one vote per unit or by share), secrecy options, result certificate | P1 | W3 |
| GOV-06 | Elections | Nomination, scrutiny, withdrawal, poll, result, handover; election officer role | P2 | W3 |
| GOV-07 | Bye-law library | Society bye-laws and state template versions, searchable | P1 | W2 |
| GOV-08 | Rule set | Published house rules (pets, noise, parking, renovation) linked to fines in HLP | P1 | W2 |
| GOV-09 | Document library | Registration certificate, deed, plan approvals, occupancy certificate, insurance, audit reports, with access levels and expiry alerts | P0 | W2 |
| GOV-10 | Registers | Member register, share register, nominee register, transfer register, loan register in statutory formats | P1 | W3 |
| GOV-11 | Compliance calendar | Annual returns, audit deadlines, fire NOC renewals, lift licence, insurance, pollution board, labour registers | P1 | W3 |
| GOV-12 | Statutory filing support | Prepare data and drafts for filings; submission through partner or by the society | P2 | W4 |
| GOV-13 | Resolutions register | Searchable list of past resolutions and their effects | P1 | W2 |
| GOV-14 | Dispute handling | Record disputes between members or with the society, hearing dates, orders, link to legal documents | P2 | W4 |
| GOV-15 | Legal notices | Templates for default, violation and recovery notices with delivery proof | P2 | W3 |
| GOV-16 | Handover pack | One-click export of records for the incoming committee | P1 | W3 |
| GOV-17 | Builder handover support | Checklist and document pack for the transition from builder to association, with defect claims in HLP | P2 | W4 |
| GOV-18 | Sub-committees | Finance, security, facility, cultural committees with members and minutes | P2 | W3 |
| GOV-19 | Member consent flows | Collect consent from members on proposals (for example paid amenities) with record | P2 | W3 |
| GOV-20 | Transparency page | Selected financial summaries and decisions shown to all members | P1 | W2 |

## 20.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a secretary I can call the annual general meeting with proper notice so that decisions are valid | The scheduler warns when the notice period is too short for the configured rules and sends the agenda to all eligible members |
| As a member I can vote on a resolution from my phone so that I do not need to attend in person | One vote per eligible unit, a result summary, and an exported certificate with counts |
| As an incoming secretary I can see all decisions of the last three years so that I do not repeat disputes | The resolutions register is searchable and linked to minutes and documents |

## 20.3 Business rules

- Meeting notice rules, quorum, voting weight and eligibility come from a rule template per state and society type, editable by the society; the platform ships templates but does not certify their legal correctness.
- Minutes become final only after approval in the next meeting or by the authority named in the bye-laws; the draft and final versions are both kept.
- A resolution that changes charges or rules can trigger a linked change in FIN or GOV-08 only after final approval.
- Documents carry an access level (public to members, committee, admin) and are never visible to guards or vendors by default.
- Votes cannot be changed after the poll closes; audit data shows counts without exposing secret ballots.

## 20.4 Key screens

Committee page, meeting planner, agenda builder, minutes editor, voting booth, results certificate, election manager, bye-law library, compliance calendar, document library, registers, handover pack.

## 20.5 Notifications, reports, entities and integrations

- **Notifications:** meeting notice and reminder, agenda update, minutes circulated, vote open and closing, result, compliance due, document expiring, action item due.
- **Reports:** attendance, resolutions, action item status, compliance status, document expiry, election results, register extracts.
- **Entities:** CommitteeTerm, CommitteeMember, Meeting, Agenda, Minute, ActionItem, Resolution, Vote, Election, Candidate, ByeLaw, HouseRule, Document, Register, ComplianceItem, LegalNotice, Dispute.
- **Integrations:** e-signature, video meeting links, statutory portals through partners (later), document storage.
