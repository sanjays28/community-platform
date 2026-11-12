# Unit economics: CommunityOS (Rs 15 per flat, lean pilot AWS setup)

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

Fixed costs: Rs 11,273 a month (One EC2 t4g.small running API + worker in Docker (ESTIMATE) Rs 1,490, RDS PostgreSQL db.t4g.small single-AZ + 20 GB storage Rs 3,727, Public IPv4 address (1) Rs 405, Logs, secrets, DNS, S3, backup copy (ESTIMATE) Rs 1,109, Staging on demand only (ESTIMATE) Rs 1,109, Vercel Pro, 1 seat Rs 2,218, Domain (ESTIMATE, Rs 1,200 a year) Rs 100, Phone line for the WhatsApp Business number (ESTIMATE) Rs 200, Apple Developer Program, USD 99 a year Rs 915, Error tracking (Sentry free tier) Rs 0).

- **Break-even: 846 flats a month.** Below that you lose money every month.
- **Profit margin at your plan** (2,500 a month): **59%** of every sale, after every cost.

## Year 1, month by month

| month | flats a month | revenue | profit | cumulative (after Rs 178,129 startup) |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | Rs 0 | -Rs 11,273 | -Rs 189,402 |
| 2 | 0 | Rs 0 | -Rs 11,273 | -Rs 200,675 |
| 3 | 0 | Rs 0 | -Rs 11,273 | -Rs 211,948 |
| 4 | 500 | Rs 7,500 | -Rs 4,604 | -Rs 216,552 |
| 5 | 500 | Rs 7,500 | -Rs 4,604 | -Rs 221,156 |
| 6 | 1,000 | Rs 15,000 | Rs 2,065 | -Rs 219,091 |
| 7 | 1,000 | Rs 15,000 | Rs 2,065 | -Rs 217,026 |
| 8 | 1,500 | Rs 22,500 | Rs 8,734 | -Rs 208,292 |
| 9 | 1,500 | Rs 22,500 | Rs 8,734 | -Rs 199,558 |
| 10 | 2,000 | Rs 30,000 | Rs 15,403 | -Rs 184,155 |
| 11 | 2,000 | Rs 30,000 | Rs 15,403 | -Rs 168,752 |
| 12 | 2,500 | Rs 37,500 | Rs 22,072 | -Rs 146,680 |

- **Year 1 operating profit: Rs 31,449** on Rs 187,500 of revenue.
- After the Rs 178,129 startup spend: -Rs 146,680.
- Startup money earned back: not within year 1.
- Cash you need before it pays for itself: **Rs 221,156**.

## What if

| scenario | margin at plan | break-even a month | year 1 profit |
| --- | ---: | ---: | ---: |
| Base plan | 59% | 846 | Rs 31,449 |
| Price -10% | 54% | 953 | Rs 12,699 |
| Volume -20% | 51% | 846 | -Rs 1,896 |
| Unit costs +15% | 57% | 862 | Rs 28,333 |

## Red flags

- The startup spend is not earned back within year 1.
