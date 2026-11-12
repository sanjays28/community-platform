# Pre-launch spend plan (decision D-10)

Status: Decided by the founder on 12 November 2026: **Option A, free tiers until launch**, with the Claude subscription as the only regular cost. Option B is kept for reference in case the plan changes (for example, a paid pilot comes early).

Figures checked on 12 November 2026; prices change, so check again before paying. Rs 94 per US dollar.

## 1. The two options

| | Option A: free tiers until launch (chosen) | Option B: spend from the start |
| --- | --- | --- |
| Idea | Build and demo on local machines and free plans; start paying only when the pilot is about to go live | Use paid hosting and real providers from early on, closer to production |
| Monthly cost during the build | Claude subscription only (plus about Rs 100 a month for a domain, optional) | Claude subscription plus about Rs 6,000 to 9,000 a month including GST (small AWS environment of USD 40 to 60, Vercel Pro, domain) |
| Demo quality | Runs from the founder's laptop or a free host; WhatsApp to up to 5 test numbers; payments in test mode | Always-on demo site with a real domain; still test payments |
| Risk | Demos depend on the laptop; the AWS free plan must be timed well (below) | Money spent before anyone has agreed to pilot |
| When it fits | Now: validating with committees and building on mocks | If a paying pilot is confirmed early and needs a stable staging site |

## 2. What is free during the build (Option A)

| Need | Free option | Limit to remember |
| --- | --- | --- |
| Code, issues, project board, CI | GitHub free private repository and free monthly Actions minutes | Keep CI efficient; minutes are limited |
| Backend, database, files, email and SMS catchers | Local Docker (phase 0 step 4: PostgreSQL 16, MinIO, mail and SMS catchers) | Runs only while the laptop runs |
| Web demo | Vercel Hobby (free) | Non-commercial use only: fine for pre-launch demos; switch to Pro at launch |
| WhatsApp | Meta Cloud API test number: free messages to up to 5 verified numbers, no payment method needed | Enough for the founder and 4 committee members; whole-society demos need a verified business number (needs registration) |
| Payments | Razorpay test mode; direct UPI design can be demonstrated with a Re 1 payment to your own UPI ID | No real money moves in test mode |
| SMS | Fake provider (already in the specs) | Real SMS needs DLT registration |
| Email | Mail catcher locally; Amazon SES sandbox later (verified addresses only) | Fine for demos |
| Error tracking | Sentry free developer plan | Fine at our size |
| AWS | New accounts: a Free plan with USD 100 credit plus up to USD 100 more; it **closes after 6 months** or when credits run out, and data is deleted 90 days after that unless upgraded | **Do not open the AWS account at the start.** Open it around sprint 13, when staging is needed, so the free months cover staging, pilot preparation and the first live month. Upgrade to the Paid plan before the 6 months end |

## 3. Spend that cannot be avoided, and when

| Item | Estimate | When | Can it wait? |
| --- | --- | --- | --- |
| Claude subscription | Your current plan | Monthly, from now | No: it is the engineering team |
| Domain | About Rs 1,000 a year | Optional now; needed by sprint 13 | Yes, until staging |
| Business registration | About Rs 12,000 | Sprint 12 (W1-S12-06) | Until sprint 12 |
| SMS DLT entity registration | About Rs 5,900 | Right after registration | Until sprint 12 |
| Chartered accountant review of accounting specs | About Rs 15,000 | Before sprint 7 (ledger) | Partly: a short review before sprint 7 is strongly advised, because ledger mistakes are expensive to undo |
| Lawyer: privacy notice, terms, data processing agreement | About Rs 25,000 | Before real resident data (pilot) | Until the pilot |
| External security test | About Rs 50,000 to 1.5 lakh | Sprint 15, before the pilot | Until the pilot; do not skip |
| Production hosting after the free plan | About Rs 11,000 (lean) to 35,000 (planned) a month (unit economics, D-9) | From the pilot | Until the pilot |
| Vercel Pro | About Rs 2,200 a month | From launch | Until launch |
| Apple developer account, Google Play | About Rs 9,300 a year; Rs 2,350 once | Wave 2 mobile apps | Yes |

**Total before the pilot can start:** about Rs 1.1 to 2.1 lakh of one-off costs, nearly all in the last two months before the pilot. Set aside a fixed amount every month from now (write it in the weekly update), so the money is there by sprint 12.

## 4. Rules for Option A

1. No paid service without a ticket that says why and when (same rule as dependencies).
2. Set AWS Budgets alerts at Rs 500 and Rs 2,000 the day the AWS account is opened.
3. Keep test and real accounts separate: the test WhatsApp number, Razorpay test keys and the SES sandbox are never used for real residents.
4. Re-check this plan at every wave gate.
