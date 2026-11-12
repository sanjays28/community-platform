# Free tiers versus spending; Claude open source offer

Date: 12 November 2026.

**Founder direction:** spend nothing before launch except the Claude subscription.

**Findings**
- Free during the build: GitHub, local Docker, Vercel Hobby (non-commercial), WhatsApp test number (5 recipients, no payment method), Razorpay test mode, fake SMS, SES sandbox, Sentry free plan.
- AWS for new accounts: a free plan with USD 100 plus up to USD 100 credits that closes after 6 months; data deleted 90 days later unless upgraded. So open AWS only around sprint 13.
- Unavoidable at launch: registration, DLT, chartered accountant, lawyer, security test, production hosting (about Rs 1.1 to 2.1 lakh of one-off costs, mostly in the two months before the pilot).
- Claude for Open Source: six months of Claude Max 20x for maintainers of public projects with about 5,000 stars or 1 million monthly npm downloads, or a discretionary ecosystem-impact track; individuals only. A new startup repository would not qualify, and making it public would expose specs, pricing, strategy and the security model.

**Outcome:** D-10 decided as option A (free tiers until launch), option B kept for reference. Keep `community-platform` private. A genuinely useful separate open-source library could qualify later on its own merit.

**Landed in:** `02-business/pre-launch-spend-plan.md`, D-10, phase 0 step 6, environments doc.
