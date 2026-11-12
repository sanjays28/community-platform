# 13. Module 2: Residents, units and directory (RES)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 13. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

**Purpose.** The master record of who lives where, who owns what, and how to reach them. Every other module reads from it.

**Users.** Committee, manager, residents, guards (limited view).

## 13.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| RES-01 | Unit master | Unit number, type, area, parking slots, meter numbers, status (occupied, vacant, rented, under renovation) | P0 | W1 |
| RES-02 | Owner and tenant records | Owner, co-owners, tenant, occupants with relationship, contact, move-in and move-out dates | P0 | W1 |
| RES-03 | Ownership transfer | Workflow for sale or inheritance: NOC check, dues clearance, transfer fee, new owner KYC, ledger carry-over rules | P0 | W2 |
| RES-04 | Tenant onboarding and exit | Agreement upload, police verification record, deposit tracking, NOC and dues clearance on exit | P1 | W2 |
| RES-05 | Move-in and move-out | Booking of lift and time slot, deposit, checklist, damage notes | P1 | W2 |
| RES-06 | Resident directory | Searchable directory with per-person privacy settings (hide phone, show to committee only) | P0 | W1 |
| RES-07 | Family and occupants | Add family members with their own login, ages for facility rules, emergency contacts | P1 | W2 |
| RES-08 | Vehicles | Registered vehicles per unit with plate, type, sticker or tag number, parking slot | P0 | W1 |
| RES-09 | Pets | Pet registry with vaccination date and society pet rules | P2 | W3 |
| RES-10 | Parking management | Slot master, allocation, visitor parking, EV bays, waiting list, violations and fines | P1 | W2 |
| RES-11 | Emergency data | Voluntary emergency contact and special-assistance flag, visible to security and committee only during an incident | P2 | W3 |
| RES-12 | Document vault per unit | Sale deed copy, agreement, NOC, KYC, with access limited to owner and committee | P1 | W2 |
| RES-13 | Communication preferences | Language, channels, quiet hours, digest, per-category opt-in | P0 | W1 |
| RES-14 | Bulk operations | Bulk import, bulk edit, merge duplicates, de-activate on move-out | P0 | W1 |
| RES-15 | Resident verification | Optional ID check on joining, with documents stored under privacy rules | P1 | W2 |
| RES-16 | Account recovery | Change phone number with verification by committee or alternate channel | P1 | W2 |
| RES-17 | Assisted actions (on behalf of a resident) | An officer or manager can do common resident actions for a resident without a smartphone: report a payment, raise a request, record acknowledgement of a notice, update contact details. Every such action records who entered it for whom; the resident is told by SMS where possible. Voting on behalf is never allowed (only formal proxies under GOV-04) | P1 | W2 (OQ-19) |
| RES-18 | Villas and plots | Unit types villa and plot with plot area and built status (vacant plot, under construction, built); labels and columns follow the community type; plot-area billing basis with different charges for vacant plots (FIN, `fin.plot_billing`) | P0 | W1 |
| RES-19 | Construction and renovation approvals | For villa and plotted layouts: owner submits house plans against the layout's architectural rules; committee review and approval; contractor and vehicle entry passes; working hours and debris rules; deposit and refund; site photos and completion check. Sold as an add-on | P1 | W2 |

## 13.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a treasurer I can see the current responsible payer of each unit so that bills go to the right person | The directory shows owner, tenant and the billing contact chosen per unit; changes are dated and kept in history |
| As a committee member I can process an ownership transfer so that the ledger stays correct | Transfer cannot complete while dues are open unless a recorded exception is approved; the previous owner's history stays readable |
| As a resident I can hide my phone number from the directory so that I control my privacy | Hidden numbers do not appear to other residents; committee and guards still reach me through the platform for official purposes |
| As a tenant I can register my vehicle so that the guard recognises it | The vehicle appears on the guard app for that unit after approval, and is removed on move-out |

## 13.3 Business rules

- A unit always has exactly one billing contact. Defaults to the owner, with a tenant override recorded by date.
- Move-out is blocked while dues, deposits or open damage claims exist, unless the committee approves an exception.
- Parking slots belong to a unit or to the society pool; a slot cannot be allocated to two units at once.
- Directory data shown to other residents follows each person's privacy settings; committee views are logged.
- Records of former residents are retained for the period set by the retention policy, then minimised.
- A block representative sees the names and unit numbers of residents in their blocks only; phone numbers appear only when the resident's directory visibility allows it or the resident opted in to share with their block representative (decision B4). Units without a block are never visible to a representative (PLT-24).

## 13.4 Key screens

Unit list and detail, resident profile, family and vehicle editor, tenant onboarding wizard, ownership transfer wizard, move-in booking, parking map, import wizard, directory.

## 13.5 Notifications and reports

- **Notifications:** join request, approval, transfer started, tenant agreement expiring, vehicle approval, move-in reminder.
- **Reports:** resident list, tenant list with agreement expiry, vehicle list, parking allocation, vacancy report, move-in and move-out register.

## 13.6 Data entities and integrations

Unit, UnitMembership, Person, Family relation, Vehicle, Pet, ParkingSlot, ParkingAllocation, Transfer, TenantAgreement, MoveRequest, Document, ConsentRecord. Integrations: identity verification partner (later), e-signature for agreements (later).
