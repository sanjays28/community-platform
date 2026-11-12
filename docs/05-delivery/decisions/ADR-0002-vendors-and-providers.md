# ADR-0002: Vendors and providers for wave 1

Status: Proposed. Each line must be confirmed with written pricing and terms before integration (open questions OQ-3, OQ-4, OQ-5 in `docs/02-business/35-open-questions-decisions.md`).
Date: 2026-11-12

Every provider sits behind an interface in `backend/app/integrations/` (BRD section 24), so any choice below can be replaced without touching module code. Build each integration first against a **fake provider** used by all tests.

| Need | Proposed first choice | Fallback | Why | Must check before signing |
| --- | --- | --- | --- | --- |
| Payment collection | Razorpay (each society onboarded as its own merchant through the partner programme) | Cashfree Payments | Mature UPI, payment links, webhooks, virtual accounts, partner model so money settles to the society, not to CommunityOS | Partner terms, per-society onboarding time and documents, fees by method, whether societies without GST can onboard, settlement time, RBI payment aggregator compliance (the platform must never hold funds) |
| Virtual account per unit (FIN-10, wave 2) | The same gateway's virtual account product, or a bank partner | ICICI, HDFC or Yes Bank collection APIs | Automatic matching of bank transfers | Per-account cost, minimum volumes |
| WhatsApp | Meta WhatsApp Cloud API directly | A business solution provider (Gupshup, Interakt or similar) | No markup, official API, one integration | Template approval process, per-conversation pricing in India, display-name approval, quality rating rules |
| SMS (OTP and fallback) | MSG91 | Another DLT-registered provider | Common in India, OTP product | **TRAI DLT registration is mandatory**: register the business entity, sender ID (header) and every template before any SMS can be sent. Start this in sprint 0; it can take days to weeks |
| Email | Amazon SES (Mumbai region) | Postmark | Cheap, same cloud | Domain verification, SPF, DKIM, DMARC set up |
| Push notifications (wave 2) | Firebase Cloud Messaging and Apple Push through Expo Notifications | None needed | Standard | Apple developer account |
| File storage | Amazon S3 (Mumbai), private buckets | None | Same cloud, lifecycle rules | |
| PDF generation (invoices, receipts, reports) | WeasyPrint (HTML and CSS to PDF, Python) | Playwright print to PDF | Deterministic output from templates, Kannada font support with Noto Sans Kannada | Embed fonts; test Kannada rendering |
| Malware scan for uploads | ClamAV in a worker container | A managed scanning API | Free, runs in our account | Signature updates scheduled |
| Error tracking | Sentry | None | Backend, web and mobile in one place | Data scrubbing settings for personal data |
| Product analytics | First-party events in PostgreSQL (ANL-12) | PostHog (self-hosted) later | No third party receives resident data in wave 1 | |
| Hosting: API, workers, database | AWS Mumbai (ECS Fargate, RDS PostgreSQL, S3, SES, Secrets Manager) | None in wave 1 | Data residency in India, managed database | Budget alerts on from day one |
| Hosting: web app | Vercel with functions pinned to the Mumbai region | AWS (CloudFront plus containers) | Fastest path for a solo developer; the web app holds no data of its own | Region pinning; environment variables kept out of client bundles |
| Source control and CI | GitHub and GitHub Actions | None | Works with Claude Code and gstack | Branch protection on `main` |
| Domain and DNS | Route 53 | Cloudflare | Same cloud | |

## Payment model reminder

CommunityOS never receives residents' money. A payment goes from the resident through the gateway to the **society's own bank account**. CommunityOS receives the webhook, records evidence, verifies and allocates (architecture spec section 11). Platform subscription fees are invoiced separately to the society (PLT-07).
