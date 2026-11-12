# 1. Executive summary

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 1. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

CommunityOS is a complete, multi-tenant platform that runs an Indian residential community end to end: gate security, finance, helpdesk, facilities, communication, governance and services, for a 50-flat building as well as a 5,000-flat township.

## 1.1 The opportunity in four facts

1. **The category is proven and large.** Three incumbents each advertise roughly 25,000 or more communities and millions of homes (section 2). MyGate alone reports FY26 revenue of Rs 232 crore, up 34 percent.
2. **Software subscriptions are not where the money is.** Analysts size India's whole property management software market at about USD 92 million in 2025, which is small. The incumbents earn through payments, advertising and marketplace, smart devices and white-label deals. The opportunity is the platform plus the revenue layers on top of it (section 5).
3. **Incumbent positions leave openings.** Residents and committees complain about advertising, platform fees, opaque pricing, install friction and shallow accounting (section 6). Each is a product opportunity, not a reason to stay out.
4. **Compliance is moving.** India's data protection rules and the RBI's payment rules are raising the bar for vendors that handle resident data and money, which favours a product built for them from the start.

## 1.2 The product

Thirteen modules on one platform, delivered through a resident app, a guard app, an admin web console, WhatsApp and a PWA:

- **Run the gate:** visitors, deliveries, daily help, vehicles, guards, emergencies.
- **Run the money:** billing, collections, reconciliation, expenses, ledger, audit-ready reports.
- **Run the community:** notices, polls, events, documents, directory.
- **Run the building:** helpdesk, maintenance, assets, amenities, parking, utilities, staff, vendors.
- **Run the governance:** meetings, resolutions, elections, NOCs, compliance.
- **Grow the platform:** smart devices, marketplace, analytics, builder and facility-company dashboards, public API.

## 1.3 Why this can win (hypotheses to prove)

| # | Hypothesis | How it is tested |
| --- | --- | --- |
| H1 | Treasurers will switch for accounting that an auditor accepts without rework | Pilot books reproduced to the paisa; auditor review |
| H2 | Residents pay faster when the bill is explainable and the link opens without an install | Link-to-payment conversion in the pilot |
| H3 | Transparent per-unit pricing with no resident-side fees is a sales advantage | Interview and pricing tests |
| H4 | A privacy-first stance appeals, though ADDA already claims it | Win/loss notes |
| H5 | Builders and facility-management companies will pay for a white-label multi-society console | 5 to 10 buyer interviews |
| H6 | Small societies and tier 2 and tier 3 cities are underserved by premium-oriented incumbents | Pipeline and conversion by city tier |

## 1.4 How it earns

A per-unit subscription as the base, plus payment-linked fees, a marketplace, smart-device and hardware partnerships, white-label licences for builders and facility companies, and fintech-adjacent products (section 5). Revenue figures in this document are assumptions until the pilot proves them.

## 1.5 What we recommend and what the founder decides

The full catalogue is documented so any module can be picked at any time. The recommended order (section 8) puts a revenue-generating core first: finance, communication and helpdesk, then residents and facilities, then the gate with native apps, then smart devices and marketplace. The founder owns the decisions listed in section 35, chiefly the build order, the team and budget, the first customer segment, and which revenue layers to turn on.
