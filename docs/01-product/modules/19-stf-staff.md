# 19. Module 8: Staff, security workforce and HR lite (STF)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 19. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

**Purpose.** Manage the people who work for the society or inside it: employees, contract security, housekeeping, gardeners, technicians and domestic helps registered at the gate. Keep it light; this is not a full payroll product.

**Users.** Manager, committee, treasurer, security supervisor, staff, residents (for their own domestic help).

## 19.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| STF-01 | Staff master | Employees and contract workers with role, agency, ID documents, photo, phone, emergency contact, joining date | P0 | W3 |
| STF-02 | Agency contracts | Security, housekeeping and gardening agencies with contract, headcount, rates, SLA and renewal | P1 | W3 |
| STF-03 | Roster and shifts | Weekly roster, shift swaps, approvals, coverage warnings | P1 | W3 |
| STF-04 | Attendance | Gate-scan, app check-in or manual with approval; late, absent, overtime | P0 | W3 |
| STF-05 | Leave management | Leave balances, requests, approvals | P2 | W3 |
| STF-06 | Payroll lite | Salary structure, attendance-based computation, deductions, payslip, bank advice file, statutory fields as inputs | P1 | W3 |
| STF-07 | Statutory support | Provident fund and state insurance contribution registers and challan data export | P2 | W4 |
| STF-08 | Task assignment | Daily tasks per staff with checklists and photo proof | P1 | W3 |
| STF-09 | Performance and complaints | Resident feedback on staff, warnings, commendations | P2 | W4 |
| STF-10 | Training and compliance | Fire drill, first aid, background verification and uniform records | P2 | W4 |
| STF-11 | Domestic help registry | Residents register maids, cooks, drivers; society verifies; shared helps across units supported | P0 | W3 |
| STF-12 | Domestic help attendance and rating | Attendance via gate scan; residents mark leave; optional rating; wage tracking for the resident's convenience | P1 | W3 |
| STF-13 | Background verification | Optional partner-run verification with consent | P2 | W4 |
| STF-14 | Staff app | Simple mobile view for tasks, attendance, payslips and notices | P1 | W3 |
| STF-15 | Uniform and equipment | Issue and return of uniforms, radios, torches, keys | P2 | W4 |
| STF-16 | Exit and settlement | Notice, dues, final settlement, gratuity input, exit checklist | P2 | W4 |

## 19.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a manager I can see today's attendance for all staff so that I can fill gaps | The view shows present, absent and late staff by role with replacement suggestions from the roster |
| As a resident I can register my maid once and have the gate recognise her so that she is not stopped each day | After society verification, her QR or card works at the gate for my unit and any others I add |
| As a treasurer I can produce a salary advice file so that I can pay staff by bank transfer | The file totals match the payroll register and contain only approved, attendance-closed staff |

## 19.3 Business rules

- Staff documents and photos are visible only to the manager, committee and the supervisor, not to residents.
- Domestic help data entered by a resident belongs to that resident until the society verifies; a helper may be linked to many units with each unit's consent.
- Payroll lite computes from attendance and structure; statutory deductions are supplied as configured rates and are not legal advice. Statutory filing remains outside the product until a partner is integrated.
- Contract agency staff are tracked for attendance and performance but paid through the agency invoice, not through society payroll.

## 19.4 Key screens

Staff list and profile, roster calendar, attendance board, leave approvals, payroll run, payslip, agency contract, domestic help registry, task board.

## 19.5 Notifications, reports, entities and integrations

- **Notifications:** roster published, shift swap request, absence alert, leave outcome, payslip ready, helper registered or verified, contract expiry.
- **Reports:** attendance, overtime, payroll register, headcount against contract, agency invoice reconciliation, domestic help list, training records.
- **Entities:** StaffMember, Agency, AgencyContract, Shift, RosterEntry, AttendanceRecord, LeaveRequest, SalaryStructure, PayrollRun, Payslip, StaffTask, DomesticHelp, HelpAssignment, VerificationRecord.
- **Integrations:** gate scan from GATE, bank advice file format, background verification partner (later), statutory filing partner (later).
