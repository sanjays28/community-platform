# Unit economics: sources and assumptions

Checked 12 November 2026. Every input in the `*.json` files is either from a source below or marked ESTIMATE in its label. Re-check before publishing prices (OQ-3).

## Rules used

- Rs 94 per US dollar (mid-market, early November 2026). AWS, Vercel and Apple bill in dollars or dollar-linked amounts, so a weaker rupee raises fixed costs.
- 18% GST is added to every bought service, because CommunityOS is not GST-registered yet and cannot claim input credit. Once registered, most of this becomes recoverable (costs fall by about 15%), but GST must then be charged to societies on top of the price.
- Payment gateway fees on residents' dues are not our cost. Residents pay into the society's own account (BRD 05 and USP 7, "zero-fee payments"); any gateway fee is the society's choice and shown before payment. The only gateway fee in the model is on our own monthly invoice to the society, and it is zero if the society pays by NEFT.
- Not included: the founder's time and salary, the Claude subscription used to build, and income tax. Profit here is before paying the founder anything.

## Messaging

| Input | Value used | Source |
| --- | --- | --- |
| WhatsApp utility message, India | Rs 0.115 + GST = Rs 0.136 | Meta India rate effective 1 January 2026, reported by Monty Mobile and QuickReply; resellers such as AiSensy charge Rs 0.145. From 1 October 2026 utility templates are charged even inside the 24-hour window |
| WhatsApp marketing message, India | Rs 0.8631 + GST = Rs 1.018 | Same sources. Used only in the stress case where Meta classes society notices as marketing (see `docs/04-specs/notifications/wave-1-templates.md`) |
| SMS via MSG91 | Rs 0.20 + GST = Rs 0.236 | MSG91 list pricing: Rs 0.25 at 5,000 SMS, Rs 0.18 to 0.20 at about 30,000, lower with sales pricing |
| Email via Amazon SES | USD 0.10 per 1,000 | AWS SES list price |
| Messages per flat per month | 7.6 (ESTIMATE) | Built from the wave 1 templates: 1 bill, 0.7 + 0.5 + 0.6 reminders, 1.5 claim and receipt, 2 notices, 0.5 acknowledgement reminders, 0.6 helpdesk, 0.2 polls. Replace with the pilot's measured count (metrics plan: "message cost per society") |
| Share delivered on WhatsApp | 90% (ESTIMATE) | The rest fall back to SMS |

## Infrastructure (AWS Mumbai, on-demand)

The "planned" setup is the pilot tier in `docs/03-engineering/42-infrastructure-scaling.md` (2 API tasks in different zones, 1 worker, Multi-AZ RDS with RDS Proxy, load balancer, separate staging account). The "lean" setup is an alternative for the first societies only; it is not approved (see D-9).

| Input | Value used | Source |
| --- | --- | --- |
| Fargate ARM | USD 0.03238 per vCPU-hour, 0.00356 per GB-hour, plus 15% for Mumbai (ESTIMATE) | Vantage, Fargate pricing (US East list); Asia Pacific regions run 10 to 30% higher per Cloudburn |
| RDS PostgreSQL db.t4g.small, Mumbai | USD 31 a month single-AZ, doubled for Multi-AZ | Bytebase RDS price table (July 2026) |
| Application Load Balancer | USD 0.0225 an hour plus capacity units (ESTIMATE about USD 6) | Infratally, Egresscost |
| NAT gateway | USD 40 a month (ESTIMATE; list USD 0.045 an hour plus USD 0.045 per GB, Mumbai slightly higher) | Cloudburn, Egresscost |
| Public IPv4 | USD 0.005 per address-hour | Cloudburn VPC pricing |
| RDS Proxy | USD 0.015 per vCPU-hour, 2 vCPU minimum (ESTIMATE) | AWS list price as recalled; confirm in the AWS calculator |
| EC2 t4g.small (lean setup) | USD 0.0184 an hour (ESTIMATE) | Confirm in the AWS calculator |
| Vercel Pro | USD 20 per seat a month; Hobby is not allowed for commercial use | Vercel Pro plan docs |
| Apple Developer Program, Google Play | USD 99 a year; USD 25 once | Apple and Google list prices |

## Other one-off costs (all ESTIMATES; get quotes)

Business registration Rs 12,000; SMS DLT entity registration Rs 5,900; chartered accountant review Rs 15,000; lawyer for privacy notice, terms and data processing agreement Rs 25,000; external security test Rs 75,000 (quotes vary from about Rs 50,000 to Rs 1.5 lakh); pilot posters and printing Rs 5,000; dev environment during an 8-month build at USD 40 a month.

## Volume (ESTIMATE, replace with real numbers)

A 500-flat RGHCL society as the pilot, free for 3 months, then billed; one more 500-flat society every 2 months, reaching 2,500 billed flats in month 12. RGHCL society sizes vary: use your own society's real flat count.

## Links

- Meta India rates: https://montymobile.com/blogs/whatsapp-business-api-pricing-in-india-inr-rates-gst-and-the-2026-currency-migration-deadline
- October 2026 utility change: https://m.aisensy.com/blog/whatsapp-pricing-update-october-2026/
- MSG91 rates: https://getpulsesignal.com/pricing/msg91
- Razorpay standard pricing: https://razorpay.com/blog/razorpay-payment-gateway-pricing-explained/
- Fargate: https://www.vantage.sh/blog/fargate-pricing
- RDS db.t4g.small: https://www.bytebase.com/dbcost/rds/instance/db.t4g.small.md
- NAT gateway: https://cloudburn.io/blog/aws-nat-gateway-pricing
- Load balancer: https://infratally.com/articles/hidden-aws-costs/
- Vercel Pro: https://vercel.com/docs/plans/pro-plan
- Exchange rate: https://currencybeacon.com/rates/USD/INR
