# 17. Module 6: Helpdesk and maintenance (HLP)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 17. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

**Purpose.** Give residents one place to raise problems and see them fixed, and give managers the workflow, vendors and evidence to fix them on time.

**Users.** Residents, manager, committee, technicians, vendors.

## 17.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| HLP-01 | Raise a ticket | Category, description, photos or voice note, unit or common area, urgency | P0 | W1 |
| HLP-02 | Categories and routing | Plumbing, electrical, lift, security, housekeeping, parking, noise, others; auto-assign to team or vendor | P0 | W1 |
| HLP-03 | Status workflow | New, assigned, in progress, waiting, resolved, closed, reopened; configurable | P0 | W1 |
| HLP-04 | SLA and escalation | Target times per category and priority; escalation to manager and committee; breach report | P0 | W2 |
| HLP-05 | Conversation thread | Residents, staff and committee comment with attachments; internal notes | P0 | W1 |
| HLP-06 | Resident confirmation and rating | Resident confirms resolution and rates; reopen within a window | P0 | W1 |
| HLP-07 | Common-area issues | Report with location tag and photo; duplicate detection and merge | P1 | W2 |
| HLP-08 | Work orders | Convert a ticket to a work order with vendor, cost estimate, approval, completion proof | P1 | W2 |
| HLP-09 | Vendor directory | Approved vendors with category, rates, documents, ratings, contract period | P1 | W2 |
| HLP-10 | Quotes and comparison | Request quotes from vendors, compare, approve, convert to purchase order | P1 | W3 |
| HLP-11 | Preventive maintenance | Schedules for lifts, pumps, generators, fire equipment, STP, water tanks, pest control; checklists and reminders | P1 | W3 |
| HLP-12 | Asset register | Equipment with location, make, serial number, purchase date, warranty, AMC, service history, QR tag | P1 | W3 |
| HLP-13 | AMC and contract tracker | Contracts with renewal dates, scope, cost and alerts | P1 | W3 |
| HLP-14 | Inventory and spares | Consumables and spares with stock levels, reorder alerts, issue to work orders | P2 | W3 |
| HLP-15 | Complaints against residents | Noise, parking, pets, rule violations; evidence; warning, fine and escalation workflow | P1 | W3 |
| HLP-16 | Fines and penalties | Rule-based fines posted to the unit ledger with approval and appeal | P1 | W3 |
| HLP-17 | Suggestion box | Anonymous or named suggestions to the committee with status | P2 | W3 |
| HLP-18 | Helpdesk analytics | Volume by category, time to resolve, SLA compliance, repeat issues, vendor performance | P1 | W2 |
| HLP-19 | Technician app view | Assigned tasks, accept, update, complete with photo, parts used | P1 | W3 |
| HLP-20 | Emergency issue flow | High-priority issues (water leak, power failure) notify the on-duty team immediately | P0 | W2 |
| HLP-21 | Warranty and defect claims | For new buildings, track builder-liability defects with deadlines and evidence for claims | P2 | W4 |
| HLP-22 | Insurance register | Policies for building, equipment and staff with expiry and claim log | P2 | W4 |
| HLP-23 | Location-tagged layout requests | Streetlight, road, drain, borewell and common-area requests pinned on a layout map or location list instead of a flat number, so field staff find them (villa and plotted layouts) | P1 | W2 |

## 17.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a resident I can report a leak with a photo so that the right person is called | The ticket reaches the assigned person in under a minute; I get a ticket number and see status changes |
| As a manager I can see every ticket past its SLA so that I can act today | The overdue view lists tickets by age and category with the assignee; one click reassigns or escalates |
| As a committee member I can review vendor performance so that renewals are based on facts | Vendor page shows tickets handled, time to close, rating and repeat-issue count for any period |
| As a technician I can close a task with a photo so that the manager sees proof | Completion requires at least one photo or note; the resident is asked to confirm |

## 17.3 Business rules

- A ticket cannot be closed by staff without a resolution note; the resident gets 3 days (configurable) to confirm or reopen before it closes automatically.
- Safety categories (fire, lift entrapment, gas, electrical hazard) start at the highest priority and cannot be lowered without a reason.
- Fines apply only for rules in the society's published rule set, need committee approval and are posted to the ledger as a separate charge head with appeal window.
- A work order above the society's approval limit needs the configured approvers before a vendor starts.
- Complaints against a resident are visible only to the committee and the person complained about, not to the whole society.
- A block representative sees tickets of their blocks, comments publicly, raises tickets for residents and marks a ticket in progress or waiting; they escalate to the society's administrators but cannot assign, resolve, close, rate or read internal notes (PLT-24). A ticket's block is its unit's block when raised; a common-area ticket carries the block chosen by the reporter.

## 17.4 Key screens

Resident: raise ticket, my tickets, ticket thread. Manager: ticket board, assignment, SLA view, work orders, vendor directory, asset register, maintenance calendar. Technician: task list. Committee: analytics, complaints against residents, fine approvals.

## 17.5 Notifications, reports, entities and integrations

- **Notifications:** ticket raised, assigned, updated, resolved, reopened, SLA warning and breach, work order approval, maintenance due, contract expiring, fine imposed.
- **Reports:** ticket summary, SLA compliance, vendor performance, asset list and warranty expiry, maintenance compliance, repeat issues, complaints and fines, spend by category.
- **Entities:** Ticket, TicketComment, Category, SlaPolicy, WorkOrder, Quote, Vendor, VendorContract, Asset, MaintenanceSchedule, ChecklistRun, SparePart, StockMovement, Complaint, Fine, Suggestion, InsurancePolicy.
- **Integrations:** push and WhatsApp for updates, QR tags for assets, vendor payment through FIN, optional telephony for emergency calls.
