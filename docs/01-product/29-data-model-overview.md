# 29. Data model overview

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 29. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

This is a map, not a schema. The detailed ledger and payment tables are in the architecture specification (section 8); the rest are designed per module as each wave starts.

## 29.1 Conventions

- Every table has a society identifier and row-level security keyed on it. Platform-level tables (plans, providers, partners) are the exception and are not readable by society users.
- Primary keys are time-sortable unique identifiers. Money is integer paise with a currency code. Times are UTC.
- Business tables carry created and updated stamps and the actor. Deletion is by archive flag unless a privacy workflow requires erasure.
- State changes that matter (approvals, payments, entries) write an append-only event row as well as updating current state.
- High-volume tables (visitor entries, device readings, message logs, audit events) are partitioned by time and have retention jobs.

## 29.2 Entity map by module

| Module | Core entities | Key relationships | Volume class |
| --- | --- | --- | --- |
| PLT | User, Society, Phase, Tower, Unit, Role, RoleAssignment, Plan, Subscription, AuditEvent | Society has many Units; User has role assignments per Society | Low, audit high |
| RES | Person, UnitMembership, Vehicle, Pet, ParkingSlot, Transfer, TenantAgreement, MoveRequest | Unit has many memberships over time; Vehicle belongs to Unit | Low to medium |
| GATE | Gate, VisitorPass, VisitorEntry, DeliveryEntry, StaffAttendance, WatchlistEntry, PatrolScan, Incident, SosEvent | Entry belongs to Gate and Unit; Pass belongs to Unit and creator | Very high |
| FIN | Account, JournalEntry, Posting, ChargeHead, RateRule, Demand, Invoice, PaymentClaim, Evidence, Verification, Allocation, Receipt, Expense, Vendor, Budget, Fund | Posting belongs to JournalEntry and Account; Allocation links Receipt to Demand | Medium, ledger grows steadily |
| COM | Notice, NoticeDelivery, Acknowledgement, Post, Comment, Event, Poll, PollVote, Listing | Notice has many Deliveries per recipient and channel | High (deliveries) |
| HLP | Ticket, TicketComment, SlaPolicy, WorkOrder, Quote, Asset, MaintenanceSchedule, Complaint, Fine | Ticket may create WorkOrder; WorkOrder links Vendor and Expense | Medium |
| FAC | Amenity, Slot, Booking, Deposit, Membership, Waitlist, Blackout | Booking belongs to Amenity and Unit; fee links to Demand | Medium |
| STF | StaffMember, Agency, AgencyContract, RosterEntry, AttendanceRecord, PayrollRun, Payslip, DomesticHelp, HelpAssignment | DomesticHelp links to many Units; Attendance links to Gate scans | Medium to high |
| GOV | CommitteeTerm, Meeting, Minute, Resolution, Vote, Election, Document, Register, ComplianceItem | Resolution links Meeting and effects in FIN or rules | Low |
| IOT | Device, Adapter, Reading, Alert, AlertRule, MeterAssignment, Tariff | Reading belongs to Device; MeterAssignment links Device and Unit | Very high (readings) |
| MKT | Provider, Listing, MarketBooking, Order, Payout, Commission, Dispute, Placement, Campaign | Order belongs to Provider and Unit; Payout aggregates Orders | Medium |
| ANL | ReportDefinition, ReportRun, MetricSnapshot, Dashboard, BenchmarkCohort | Snapshots derived from other modules | Medium |
| INT | ProviderConfig, ExternalCall, MessageLog, WebhookEndpoint, WebhookDelivery, ApiKey | ExternalCall references the triggering record | Very high |

## 29.3 Cross-module links

| From | To | Link |
| --- | --- | --- |
| HLP WorkOrder | FIN Expense | Work order cost becomes a vendor bill and expense |
| HLP Fine, FAC Booking fee, MKT revenue share | FIN Demand or JournalEntry | Charges post to the unit ledger or other income |
| GATE VisitorEntry | RES Unit, Vehicle | Entry references unit and recognised vehicle |
| STF DomesticHelp | GATE StaffAttendance | Gate scans become attendance records |
| IOT Reading | FIN Demand (utility) | Meter readings feed utility charges |
| IOT Alert | HLP Ticket | Rule can create a ticket from an alert |
| GOV Resolution | FIN RateRule, GOV HouseRule | Approved resolution can change a rate or a rule |
| COM Notice | All modules | Any module can request a notice through the notification service |

## 29.4 Retention and privacy classes

| Class | Examples | Default retention | Notes |
| --- | --- | --- | --- |
| Financial records | Ledger, invoices, receipts, evidence | At least 8 years, per accounting practice, to be confirmed with an accountant | Never erased on request while the legal period runs; minimised afterwards |
| Identity and contact | Names, phones, documents | While a relationship exists, then minimised | Consent and purpose recorded |
| Visitor and vehicle | Visitor name, phone, photo, plate | 90 days default, set by society | Photos deleted first; summary counts kept |
| Staff | Documents, attendance, payroll | Employment plus statutory period | Access limited to manager and committee |
| Operational | Tickets, bookings, notices | 5 years, then archived | Searchable archive |
| Device and telemetry | Readings, alerts | Raw 13 months, aggregates kept | Raw data downsampled |
| Logs | Message logs, audit events, external calls | Audit 8 years, others 13 months | Audit log is append-only |

Retention periods are proposals pending legal advice (section 9.4).
