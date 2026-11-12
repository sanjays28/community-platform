# 10. Personas, roles and permissions

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 10. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

The platform has seventeen roles across six groups. Each user holds one or more roles per society, and one person can hold roles in several societies (a resident who is also treasurer of another association).

## 10.1 Personas

| Persona | Group | Main goals | Main frustrations today | Primary channel |
| --- | --- | --- | --- | --- |
| Resident owner | Residents | Pay dues easily, see where money goes, get issues fixed, control visitors | Chasing receipts, no answers on complaints, strangers at the gate | Resident app, WhatsApp |
| Tenant | Residents | Pay rent-linked dues, raise requests, get gate access | Unclear who pays what, no voice in decisions | Resident app, WhatsApp |
| Absentee owner | Residents | Know dues, tenant status and repairs from far away | No visibility, delayed information | WhatsApp, email |
| Family member or co-resident | Residents | Invite guests, book facilities, receive notices | Sharing one login | Resident app |
| President or chairperson | Committee | Run the society smoothly, avoid disputes | Disputes over money, low participation | Admin web, app |
| Secretary | Committee | Notices, meetings, minutes, complaints | Manual coordination | Admin web, app |
| Treasurer | Committee | Accurate books, collections, audit readiness | Spreadsheets, reconciliation, late payers | Admin web |
| Block representative (volunteer resident) | Committee-appointed | Be the local contact for my block: track repairs, pass on notices, politely follow up on dues if the committee allows | Residents call the committee for everything; no way to see what is pending | Resident app, "My blocks" |
| Facility or society manager | Operators | Daily operations, vendors, staff, tickets | Paper registers, no accountability trail | Admin web, app |
| Security guard | Operators | Log visitors fast, avoid mistakes, hand over shifts | Slow registers, unclear instructions | Guard app |
| Security supervisor | Operators | Roster, incidents, patrols | No live view | Guard app, admin web |
| Service staff (housekeeping, gardener, technician) | Operators | Clear tasks, proof of work, attendance | Informal records | Staff app or QR |
| Vendor or contractor | External | Receive work orders, quotes, payment status | Delayed approvals | Link, WhatsApp |
| Domestic help | External | Quick entry, verified identity | Repeated gate checks | Pass or card |
| Auditor or accountant | External | Verify books and evidence | Missing support documents | Read-only portal |
| Builder or developer | Platform customers | Handover, maintenance during transition, brand | Fragmented tools across projects | Console |
| Facility-management company | Platform customers | Run many societies from one console | Per-site tools | Multi-society console |
| Platform support and admin | Platform | Onboard, support, monitor | Manual diagnosis | Internal console |

## 10.2 Role and permission matrix

Legend: **F** full manage, **C** create or edit, **A** approve, **V** view, **O** own records only, **R** raise or request, none means no access. Committee roles can be configured per society, so the matrix shows defaults.

| Capability | Resident | President | Secretary | Treasurer | Manager | Guard | Auditor | Platform support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| View own dues and receipts | O | O | O | O | none | none | none | V (audited) |
| Society ledger and reports | V (summary if enabled) | V | V | F | V | none | V | V (audited) |
| Create demands and run billing | none | A | none | C | none | none | none | none |
| Approve payment verification | none | none | none | A | none | none | none | none |
| Expenses and vendor payments | none | A | C | C | R | none | V | none |
| Notices and circulars | V | A | F | C | C | V | none | none |
| Complaints and tickets | R, O | V | C | V | F | R | none | V |
| Visitor invitations | C, O | C | C | C | C | none | none | none |
| Gate log and entry decisions | V, O | V | V | V | V | F | none | none |
| Facility bookings | R, O | A | A | V | F | V | none | none |
| Meetings, minutes, polls | V, vote | F | F | C | V | none | V | none |
| Staff, roster, payroll lite | none | V | V | C | F | V (roster) | V | none |
| Documents library | V (public) | F | F | C | C | none | V | none |
| Society settings, roles, units | none | A | C | none | C | none | none | C (support) |
| Audit log | none | V | V | V | V | none | V | V |
| Data export and erasure | O | A | none | none | none | none | none | C (workflow) |

A block representative is a resident (or any member) assigned to blocks; the exact capabilities, the fixed allowlist and the switches are in `docs/04-specs/permissions/capability-matrix.md` (block administration section), which governs this table.

## 10.3 Permission rules

- **Least privilege by default.** A new role starts with view access to nothing outside its job.
- **Maker-checker on money.** The person who creates a demand, expense or adjustment cannot approve it. A society may relax this only with a recorded decision.
- **Delegation with an end date.** A committee member can delegate a capability to another person for a period; the audit log shows both names.
- **Platform support access is time-boxed.** Support staff see a society only through a consented session with a reason; every view is logged.
- **Cross-society roles.** Facility-management and builder consoles see only societies that have granted them access, and each grant lists the scopes.
- **Block scope.** A block representative holds only the fixed block allowlist, limited to the blocks assigned, and never more than the committee has switched on. Collection visibility shows payment status, never amounts or financial records (PLT-24, FIN-40).
- **Role change effects.** Removing a role takes effect at the next request; pending approvals owned by that person are reassigned, not dropped.
