# Unit economics: CommunityOS (Rs 20 per flat, lean pilot AWS setup)

Every number below comes from the input file. Nothing is looked up or guessed.

## One flat

| line | per flat |
| --- | ---: |
| Price | Rs 20.00 |
| WhatsApp messages (7.6 per flat, 90% delivered on WhatsApp) | -Rs 0.93 |
| SMS fallback (10% of messages) | -Rs 0.18 |
| Sign-in OTP by SMS (0.5 per flat) | -Rs 0.12 |
| Email via SES (3 per flat) | -Rs 0.03 |
| Storage and compute that grows with flats (ESTIMATE) | -Rs 0.05 |
| Collecting our own invoice by gateway, 2.36% of price (zero if the society pays by NEFT) | -Rs 0.47 |
| **Contribution** (what each flat leaves to pay the fixed costs) | **Rs 18.22** (91%) |

## The margin that matters

Fixed costs: Rs 11,273 a month (One EC2 t4g.small running API + worker in Docker (ESTIMATE) Rs 1,490, RDS PostgreSQL db.t4g.small single-AZ + 20 GB storage Rs 3,727, Public IPv4 address (1) Rs 405, Logs, secrets, DNS, S3, backup copy (ESTIMATE) Rs 1,109, Staging on demand only (ESTIMATE) Rs 1,109, Vercel Pro, 1 seat Rs 2,218, Domain (ESTIMATE, Rs 1,200 a year) Rs 100, Phone line for the WhatsApp Business number (ESTIMATE) Rs 200, Apple Developer Program, USD 99 a year Rs 915, Error tracking (Sentry free tier) Rs 0).

- **Break-even: 619 flats a month.** Below that you lose money every month.
- **Profit margin at your plan** (2,500 a month): **69%** of every sale, after every cost.

## Year 1, month by month

| month | flats a month | revenue | profit | cumulative (after Rs 178,129 startup) |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | Rs 0 | -Rs 11,273 | -Rs 189,402 |
| 2 | 0 | Rs 0 | -Rs 11,273 | -Rs 200,675 |
| 3 | 0 | Rs 0 | -Rs 11,273 | -Rs 211,948 |
| 4 | 500 | Rs 10,000 | -Rs 2,163 | -Rs 214,111 |
| 5 | 500 | Rs 10,000 | -Rs 2,163 | -Rs 216,274 |
| 6 | 1,000 | Rs 20,000 | Rs 6,947 | -Rs 209,327 |
| 7 | 1,000 | Rs 20,000 | Rs 6,947 | -Rs 202,380 |
| 8 | 1,500 | Rs 30,000 | Rs 16,057 | -Rs 186,323 |
| 9 | 1,500 | Rs 30,000 | Rs 16,057 | -Rs 170,266 |
| 10 | 2,000 | Rs 40,000 | Rs 25,167 | -Rs 145,099 |
| 11 | 2,000 | Rs 40,000 | Rs 25,167 | -Rs 119,932 |
| 12 | 2,500 | Rs 50,000 | Rs 34,277 | -Rs 85,655 |

- **Year 1 operating profit: Rs 92,474** on Rs 250,000 of revenue.
- After the Rs 178,129 startup spend: -Rs 85,655.
- Startup money earned back: not within year 1.
- Cash you need before it pays for itself: **Rs 216,274**.

## What if

| scenario | margin at plan | break-even a month | year 1 profit |
| --- | ---: | ---: | ---: |
| Base plan | 69% | 619 | Rs 92,474 |
| Price -10% | 65% | 696 | Rs 67,474 |
| Volume -20% | 63% | 619 | Rs 46,924 |
| Unit costs +15% | 67% | 628 | Rs 89,136 |

## Red flags

- The startup spend is not earned back within year 1.
