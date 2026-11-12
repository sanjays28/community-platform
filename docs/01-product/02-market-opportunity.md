# 2. Market opportunity and why now

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 2. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

The incumbents show that Indian housing societies will adopt and pay for a society platform, and that a blended revenue of roughly Rs 400 per home per year is achievable at scale once payments, advertising and devices are layered on a subscription. The total number of societies in India is not established by any source I could open, so the size of the long tail is the first thing to measure.

## 2.1 What the incumbents report

All figures are vendor-advertised (ADV) or press-release reproductions unless marked. Dates are as published; none was audited by me.

| Company | Reported scale | Reported revenue and funding | Source and evidence |
| --- | --- | --- | --- |
| **MyGate** | 27,000+ societies and 5 million+ homes; a vendor-cited report claims an 82 percent share of its category | FY26 revenue Rs 232 crore (up 34 percent); raised USD 23.6 million in June 2026 on top of USD 80 million earlier; target 10 million homes | [MyGate about page](https://mygate.com/about-us) (ADV); [funding report](https://www.pulse.bot/entrepreneurship/news/mygate-secures-225-cr-to-fuel-footprint-expansion-928a0f8c-4dfc-423f-b5b6-b5eb29ab9801/) (secondary, ADV) |
| **NoBrokerHood** | 25,000+ societies, 50 lakh+ households; claims 45 percent of the gated-community market in major metros | Over 5,000 brands advertised on the platform; PCI-DSS level 1 and ISO 27001 claimed | [Outlook Business press feature](https://www.outlookbusiness.com/spotlight/news-wire/from-gated-communities-to-connected-ones-how-india-s-premium-societies-are-becoming-hyperlocal-marketplaces) (sponsored, ADV) |
| **ADDA** | Site claims 25,000+ communities and 7.5 million+ users across 8 countries; a 2024 business-press report said its India client base exceeds 3,500 communities | Profitable per its CEO; planned Rs 15 crore India expansion in 2024 | [ADDA why page](https://ind.adda.io/why-adda) (ADV); [Business Standard, Nov 2024](https://business-standard.com/companies/news/adda-to-invest-rs-15-cr-for-expansion-in-india-s-society-management-market-124110100520_1.html) (press) |

The 25,000 and 3,500 figures for ADDA disagree. Either the 25,000 counts maintenance collection accounts across countries, or the two sources count different things. Treat all three "communities" numbers as marketing until a demo or customer reference confirms them (NV).

## 2.2 What the numbers imply

- **Blended revenue per home is about Rs 400 a year at the leader.** Rs 232 crore over about 5.7 million homes is roughly Rs 407 per home per year, about Rs 34 a month (INF: derived from two figures with different dates and definitions). That blends subscription, payment fees, advertising, devices and services. A pure subscription of Rs 5 to Rs 8 per unit per month is Rs 60 to Rs 96 a year, so subscription alone is a minority of the blended figure.
- **The software-only market is small.** Ken Research sizes India's property management software at [USD 92 million in 2025, growing 4.3 percent a year](https://www.kenresearch.com/india-property-management-software-market). This covers institutional and landlord software too, so it understates society spend, but it confirms that subscription revenue is not the prize.
- **The prize is the layers on top.** NoBrokerHood explicitly monetises brands through the app; MyGate reports advertiser demand rising and sells smart locks; both process large payment volumes. MyGate's own [site](https://mygate.com/?p=1049397) cites Rs 27,775 crore raised across nearly 4 crore invoices (undated, ADV).
- **Three players claim similar scale.** At 25,000 or more claimed communities each, this suggests heavy overlap or inflated counts. The addressable pool is therefore either much larger than the combined claims or already crowded. Which one is true is unknown.

## 2.3 Unknowns to close before committing capital

| Unknown | How to close it |
| --- | --- |
| Total number of housing societies and units in India, by size and city tier | Municipal and RERA registries, a market report, or a sampling study in 3 cities |
| Share of societies still on spreadsheets or no software | Door-to-door or RWA federation survey in two cities |
| Real churn and switching cost between incumbents | Interviews with 10 committees that switched |
| Willingness to pay by society size | Pricing interviews and pilot offers |
| Payment volume per unit per month | Pilot data |

## 2.4 Illustrative revenue scenarios

These are planning scenarios, not forecasts. Every input is an assumption until the pilot gives real data.

| Scenario (year 3) | Societies | Units | Blended revenue per unit per year (Rs) | Annual revenue |
| --- | --- | --- | --- | --- |
| Conservative | 400 | 100,000 | 150 | Rs 1.5 crore |
| Base | 1,000 | 250,000 | 250 | Rs 6.25 crore |
| Stretch | 3,000 | 750,000 | 400 | Rs 30 crore |

The stretch case needs a blended Rs 400 per unit, which is the leader's rough current figure after years of layering revenue. A new entrant should plan on the base case and treat the rest as upside.

## 2.5 Why now

- **Regulation favours trustworthy vendors.** Data protection rules apply in phases from 2027, and payment rules push platforms away from holding funds, which rewards a design that does neither (architecture specification, sections 11 and 14).
- **WhatsApp is now the default channel for residents, and business messaging is productised through providers.**
- **Incumbent advertising and platform fees are creating an opening** for a transparent alternative built around money and trust (section 36).
- **Large new township supply, and growing tier 2 and tier 3 cities**, add societies faster than incumbents can serve them (INF: MyGate reports expansion into Nashik, Lucknow and Mohali).
