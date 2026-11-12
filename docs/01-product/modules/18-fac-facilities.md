# 18. Module 7: Facilities and amenities (FAC)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 18. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

**Purpose.** Let residents book and use shared amenities fairly, and let the society manage rules, fees, upkeep and usage.

**Users.** Residents, manager, committee, amenity staff.

## 18.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| FAC-01 | Amenity catalogue | Clubhouse, hall, gym, pool, courts, guest rooms, terrace, BBQ, co-working, EV charger, with photos, rules, capacity and hours | P0 | W2 |
| FAC-02 | Slot booking | Calendar with slots, duration, capacity, advance window, per-unit and per-day limits | P0 | W2 |
| FAC-03 | Pricing and payment | Free, fixed, hourly or deposit-based fees posted to the unit ledger or paid at booking | P0 | W2 |
| FAC-04 | Approval rules | Auto-approve, manager approval, committee approval for events; conflict detection | P1 | W2 |
| FAC-05 | Cancellation and refund | Policy windows, partial refunds, no-show fee | P1 | W2 |
| FAC-06 | Blackouts and maintenance | Block dates for repairs, society events or weather; notify affected bookings | P1 | W2 |
| FAC-07 | Check-in and usage | QR check-in at the amenity, attendance, capacity control | P2 | W3 |
| FAC-08 | Access control | Entry to gym, pool or clubhouse through app QR or RFID, with eligibility (dues clear, age, membership) | P2 | W3 |
| FAC-09 | Memberships | Paid membership for gym, pool, club; plans, renewal, freeze, family add-ons | P2 | W3 |
| FAC-10 | Guest room and hall rental | Rental to residents with security deposit, inventory checklist, handover and damage claims | P1 | W3 |
| FAC-11 | Coaching and classes | Schedule classes, enrolment, instructor, fees, attendance | P2 | W4 |
| FAC-12 | Waitlist | Join waitlist for full slots; automatic offer on cancellation | P2 | W3 |
| FAC-13 | Amenity feedback | Rate use, report issues from the booking, create tickets | P2 | W3 |
| FAC-14 | Utilisation analytics | Utilisation by amenity and hour, revenue, cancellations, peak times | P2 | W3 |
| FAC-15 | Rules acceptance | Resident accepts amenity rules at first booking; recorded | P1 | W2 |
| FAC-16 | EV charging | Charger inventory, session logging, tariff, billing to the unit | P2 | W4 |
| FAC-17 | Visitor and external use | Optional paid use by non-residents or outside groups with approval | P2 | W4 |
| FAC-18 | Parking booking | Short-term booking for visitor or event parking | P2 | W3 |
| FAC-19 | Water management | Borewell and tanker schedules, tank levels, water meter readings per house and usage-based water charges (villa and plotted layouts; IoT meters later). Sold as an add-on | P1 | W2 |

## 18.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a resident I can book the clubhouse for Saturday evening so that I can host a party | I see available slots, the fee and deposit, the rules and accept them; confirmation is immediate for auto-approved slots |
| As a manager I can block the pool for cleaning so that no one books it | Existing bookings in the block are listed with a one-click notify and refund option |
| As a treasurer I can see amenity income so that I can reconcile it | Bookings and fees appear as ledger entries and in an amenity income report |

## 18.3 Business rules

- A booking is confirmed only when the fee is posted to the ledger or paid, unless the amenity is free.
- Residents with dues above a threshold set by the society cannot book paid amenities (configurable, with override).
- A slot cannot exceed its capacity; overlapping bookings are rejected by the system, not by convention.
- Deposits are refunded on a checked handover; deductions need a reason and evidence.

## 18.4 Key screens

Amenity list, booking calendar, booking detail, manager approval queue, amenity setup, usage dashboard, membership manager, handover checklist.

## 18.5 Notifications, reports, entities and integrations

- **Notifications:** booking confirmed, approval needed, reminder, cancellation, refund, waitlist offer, blackout notice.
- **Reports:** bookings by amenity, utilisation, revenue, cancellations and no-shows, deposits held and refunded, member list.
- **Entities:** Amenity, Slot, Booking, BookingFee, Deposit, Membership, Waitlist, Blackout, AccessEvent, ClassSession, ChargerSession.
- **Integrations:** payment gateway, QR and RFID readers, EV charger network protocols (through partners), calendar export.
