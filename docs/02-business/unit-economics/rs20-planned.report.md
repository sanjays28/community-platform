# Unit economics: CommunityOS (Rs 20 per flat, planned AWS setup)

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

Fixed costs: Rs 34,714 a month (Fargate: 2 API tasks + 1 worker Rs 5,517, RDS PostgreSQL db.t4g.small Multi-AZ + 20 GB storage Rs 7,454, RDS Proxy (ESTIMATE) Rs 2,429, Application Load Balancer (ESTIMATE incl. capacity units) Rs 2,465, NAT gateway (ESTIMATE, Mumbai hourly + data) Rs 4,437, Public IPv4 addresses (3) Rs 1,215, Logs, secrets, keys, DNS, S3, image registry, backup copy (ESTIMATE) Rs 2,218, Staging account, run part-time (ESTIMATE) Rs 5,546, Vercel Pro, 1 seat Rs 2,218, Domain (ESTIMATE, Rs 1,200 a year) Rs 100, Phone line for the WhatsApp Business number (ESTIMATE) Rs 200, Apple Developer Program, USD 99 a year Rs 915, Error tracking (Sentry free tier) Rs 0).

- **Break-even: 1,906 flats a month.** Below that you lose money every month.
- **Profit margin at your plan** (2,500 a month): **22%** of every sale, after every cost.

## Year 1, month by month

| month | flats a month | revenue | profit | cumulative (after Rs 178,129 startup) |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | Rs 0 | -Rs 34,714 | -Rs 212,843 |
| 2 | 0 | Rs 0 | -Rs 34,714 | -Rs 247,557 |
| 3 | 0 | Rs 0 | -Rs 34,714 | -Rs 282,271 |
| 4 | 500 | Rs 10,000 | -Rs 25,604 | -Rs 307,875 |
| 5 | 500 | Rs 10,000 | -Rs 25,604 | -Rs 333,479 |
| 6 | 1,000 | Rs 20,000 | -Rs 16,494 | -Rs 349,973 |
| 7 | 1,000 | Rs 20,000 | -Rs 16,494 | -Rs 366,467 |
| 8 | 1,500 | Rs 30,000 | -Rs 7,384 | -Rs 373,851 |
| 9 | 1,500 | Rs 30,000 | -Rs 7,384 | -Rs 381,235 |
| 10 | 2,000 | Rs 40,000 | Rs 1,726 | -Rs 379,509 |
| 11 | 2,000 | Rs 40,000 | Rs 1,726 | -Rs 377,783 |
| 12 | 2,500 | Rs 50,000 | Rs 10,836 | -Rs 366,947 |

- **Year 1 operating profit: -Rs 188,818** on Rs 250,000 of revenue.
- After the Rs 178,129 startup spend: -Rs 366,947.
- Startup money earned back: not within year 1.
- Cash you need before it pays for itself: **Rs 381,235**.

## What if

| scenario | margin at plan | break-even a month | year 1 profit |
| --- | ---: | ---: | ---: |
| Base plan | 22% | 1,906 | -Rs 188,818 |
| Price -10% | 13% | 2,141 | -Rs 213,818 |
| Volume -20% | 4% | 1,906 | -Rs 234,368 |
| Unit costs +15% | 20% | 1,934 | -Rs 192,156 |

## Red flags

- Year 1 loses money on operations (-Rs 188,818).
- The startup spend is not earned back within year 1.
