# 22. Module 11: Marketplace and services (MKT)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 22. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

**Purpose.** Turn the society's captive, trusted audience into a local commerce and services channel that earns revenue (streams R8, R9 and R11 in section 5) and saves residents time, without compromising privacy or trust.

**Users.** Residents, local vendors and service providers, brands, committee (as gatekeeper), platform operations.

## 22.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| MKT-01 | Service directory | Verified local providers (plumber, electrician, carpenter, tutor, pest control, salon at home) with ratings from residents | P1 | W3 |
| MKT-02 | Service booking | Request, quote or fixed price, schedule, visitor pass created automatically, payment, rating | P1 | W3 |
| MKT-03 | Provider onboarding | KYC, documents, service area, price list, verification by platform or society | P1 | W3 |
| MKT-04 | Provider ledger and payouts | Provider earnings, platform commission, payout cycle, tax documents | P1 | W3 |
| MKT-05 | Grocery and daily needs | Society-level partner stores, bulk ordering windows, delivery to gate or door | P2 | W4 |
| MKT-06 | Bulk and group buying | Group orders for water cans, gas, milk, groceries, with minimum quantity and cut-off | P2 | W4 |
| MKT-07 | Sponsored placements | Labelled brand placements in defined slots, with society opt-in, audience targeting by society and category, no personal data shared | P2 | W4 |
| MKT-08 | Offers and coupons | Vendor offers for residents with redemption tracking | P2 | W4 |
| MKT-09 | Rental and resale | Furniture and appliance rental partners, sell-your-home leads with society consent | P2 | W4 |
| MKT-10 | Tenant and owner services | Rental listings, agreement, police verification and move services through partners | P2 | W4 |
| MKT-11 | Home insurance, utilities and finance leads | Partner referrals, with explicit resident consent per lead | P2 | W4 |
| MKT-12 | Society purchases | Procurement marketplace for housekeeping supplies, repairs and equipment with quotes | P2 | W4 |
| MKT-13 | Dispute and refund | Resident raises a dispute; evidence from both sides; platform or society decision | P1 | W3 |
| MKT-14 | Provider scorecard | Ratings, repeat bookings, complaints, response time | P1 | W3 |
| MKT-15 | Revenue share reporting | Society share of marketplace revenue, shown in the ledger as other income | P1 | W4 |
| MKT-16 | Marketplace analytics | Demand by category, conversion, average order, provider utilisation | P2 | W4 |

## 22.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a resident I can book a verified plumber for tomorrow morning so that I do not call strangers | I see price, rating and slots; booking creates a gate pass for the provider; I pay or confirm after the job |
| As a committee member I can choose which brands may advertise so that residents are not spammed | Sponsored slots are off by default; the committee approves categories and sees every active placement |
| As a provider I can see my earnings and payout dates so that I trust the platform | Earnings update after each job, with commission and payout status visible and downloadable |

## 22.3 Business rules

- The marketplace never sends residents' contact details to a provider without a booking and consent. Brands never receive resident-level data; they receive aggregated reach and engagement only.
- Sponsored content is labelled, limited in frequency and subject to the society's category blocklist (for example no alcohol, tobacco or gambling).
- Providers must pass verification before they receive bookings; the society can add its own blocklist or approved list.
- Platform commission and fees are shown to the provider before acceptance. Prices shown to residents include all fees.
- Marketplace funds flow through a licensed payments partner. The platform does not hold money outside that arrangement.
- Decision O-3 (ad-free versus sponsored) in section 35 must be settled before MKT-07 is built.

## 22.4 Key screens

Resident: services, provider page, booking, order tracking, offers. Provider: jobs, earnings, profile. Committee: marketplace settings, approvals, revenue share. Platform: provider verification, disputes, commissions.

## 22.5 Notifications, reports, entities and integrations

- **Notifications:** booking requested, accepted, reminder, job complete, payment, rating request, dispute update, offer relevant to category (opt-in only).
- **Reports:** orders and revenue, commissions, provider performance, dispute rate, sponsored reach, society revenue share.
- **Entities:** Provider, ProviderDocument, ServiceCategory, Listing, Booking, Quote, Order, Payout, Commission, Dispute, Rating, Offer, Placement, Campaign.
- **Integrations:** payments partner with split settlement, KYC partner, logistics partners for delivery, maps, SMS and WhatsApp.
