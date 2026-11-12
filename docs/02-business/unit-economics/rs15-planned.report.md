# Unit economics: CommunityOS (Rs 15 per flat, planned AWS setup)

Every number below comes from the input file. Nothing is looked up or guessed.

## One flat

| line | per flat |
| --- | ---: |
| Price | Rs 15.00 |
| WhatsApp messages (7.6 per flat, 90% delivered on WhatsApp) | -Rs 0.93 |
| SMS fallback (10% of messages) | -Rs 0.18 |
| Sign-in OTP by SMS (0.5 per flat) | -Rs 0.12 |
| Email via SES (3 per flat) | -Rs 0.03 |
| Storage and compute that grows with flats (ESTIMATE) | -Rs 0.05 |
| Collecting our own invoice by gateway, 2.36% of price (zero if the society pays by NEFT) | -Rs 0.35 |
| **Contribution** (what each flat leaves to pay the fixed costs) | **Rs 13.34** (89%) |

## The margin that matters

Fixed costs: Rs 34,714 a month (Fargate: 2 API tasks + 1 worker Rs 5,517, RDS PostgreSQL db.t4g.small Multi-AZ + 20 GB storage Rs 7,454, RDS Proxy (ESTIMATE) Rs 2,429, Application Load Balancer (ESTIMATE incl. capacity units) Rs 2,465, NAT gateway (ESTIMATE, Mumbai hourly + data) Rs 4,437, Public IPv4 addresses (3) Rs 1,215, Logs, secrets, keys, DNS, S3, image registry, backup copy (ESTIMATE) Rs 2,218, Staging account, run part-time (ESTIMATE) Rs 5,546, Vercel Pro, 1 seat Rs 2,218, Domain (ESTIMATE, Rs 1,200 a year) Rs 100, Phone line for the WhatsApp Business number (ESTIMATE) Rs 200, Apple Developer Program, USD 99 a year Rs 915, Error tracking (Sentry free tier) Rs 0).

- **Break-even: 2,603 flats a month.** Below that you lose money every month.
- **Profit margin at your plan** (2,500 a month): **-4%** of every sale, after every cost.

## Year 1, month by month

| month | flats a month | revenue | profit | cumulative (after Rs 178,129 startup) |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | Rs 0 | -Rs 34,714 | -Rs 212,843 |
| 2 | 0 | Rs 0 | -Rs 34,714 | -Rs 247,557 |
| 3 | 0 | Rs 0 | -Rs 34,714 | -Rs 282,271 |
| 4 | 500 | Rs 7,500 | -Rs 28,045 | -Rs 310,316 |
| 5 | 500 | Rs 7,500 | -Rs 28,045 | -Rs 338,361 |
| 6 | 1,000 | Rs 15,000 | -Rs 21,376 | -Rs 359,737 |
| 7 | 1,000 | Rs 15,000 | -Rs 21,376 | -Rs 381,113 |
| 8 | 1,500 | Rs 22,500 | -Rs 14,707 | -Rs 395,820 |
| 9 | 1,500 | Rs 22,500 | -Rs 14,707 | -Rs 410,527 |
| 10 | 2,000 | Rs 30,000 | -Rs 8,038 | -Rs 418,565 |
| 11 | 2,000 | Rs 30,000 | -Rs 8,038 | -Rs 426,603 |
| 12 | 2,500 | Rs 37,500 | -Rs 1,369 | -Rs 427,972 |

- **Year 1 operating profit: -Rs 249,843** on Rs 187,500 of revenue.
- After the Rs 178,129 startup spend: -Rs 427,972.
- Startup money earned back: not within year 1.
- Cash you need before it pays for itself: **Rs 427,972**.

## What if

| scenario | margin at plan | break-even a month | year 1 profit |
| --- | ---: | ---: | ---: |
| Base plan | -4% | 2,603 | -Rs 249,843 |
| Price -10% | -15% | 2,933 | -Rs 268,593 |
| Volume -20% | -27% | 2,603 | -Rs 283,188 |
| Unit costs +15% | -5% | 2,653 | -Rs 252,959 |

## Red flags

- Year 1 loses money on operations (-Rs 249,843).
- The startup spend is not earned back within year 1.
