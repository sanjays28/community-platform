# Threat model (wave 1)

Status: Draft (updated 12 November 2026 after the pre-bootstrap security audit, `docs/09-discussions/2026-11-12-pre-bootstrap-security-audit.md`; decisions in ADR-0008 and ADR-0009). Controls listed here are **specified, not implemented**: each counts only when its test passes in CI. Review before the external penetration test and whenever a new module or integration is added. Method: list assets, entry points, threats by category (STRIDE), and the control that answers each. Full background: architecture spec section 14; engineering section 43.

## Assets

| Asset | Why it matters |
| --- | --- |
| Society ledgers and payment records | Wrong numbers cause disputes, fraud and loss of trust |
| Resident personal data (names, phones, units, tenancy, proof documents) | DPDP obligations; harassment risk if leaked |
| Payment gateway credentials of each society | Could redirect or refund money |
| Sessions and one-time codes | Account takeover |
| Approval authority (maker-checker) | Bypass enables misappropriation |
| Audit log | Evidence in disputes |

## Entry points

Public web pages (sign-in, join, pay link, receipt verification), authenticated API, webhooks (gateway, WhatsApp), file uploads, statement imports, WhatsApp inbound (wave 2 interactive), platform console, CI/CD and cloud accounts, AI coding assistants operating on the repository.

## Threats and controls

| ID | Threat | Category | Control | Test |
| --- | --- | --- | --- | --- |
| T1 | Officer of society X reads society Y data by changing an id, or through a worker, cache, file or lookup | Information disclosure | Forced row-level security plus path-scoped context; 404 for foreign ids; no `BYPASSRLS` role; closed list of cross-tenant paths (ADR-0008); cache keys include the society | AT-PLT-03, AT-PLT-25, AT-PLT-26 |
| T2 | Resident reads another unit's dues, claims, files or tickets | Information disclosure | `x-scope` on every operation; own-record checks in services; files follow their owning record; pay links scoped to one unit and minimal data | AT-PLT-20, AT-PLT-22 |
| T3 | SIM swap or OTP interception takes over a treasurer, or an invited officer before enrolment | Spoofing | Authenticator (TOTP) checked at sign-in and for step-up for every member whose roles require it (ADR-0009); privileged roles activate only after enrolment and an officer's confirmation; session list and alerts | AT-PLT-17, AT-PLT-05 |
| T4 | OTP brute force or SMS pumping fraud | Spoofing, cost | Rate limits per number, IP and day; code attempts capped; country restricted to +91; CAPTCHA after repeated sends; platform-wide daily cap on OTP sends and SMS spend with an alert at 50% and automatic switch to WhatsApp-only codes at 100% | Rate-limit tests |
| T5 | One officer creates and approves a fake expense or waiver | Elevation, tampering | Maker-checker in services and database approval records; approval bands; audit; Fraud Shield (wave 2) | AT-FIN-02, AT-FIN-20 |
| T6 | Forged gateway webhook marks dues paid | Spoofing | Signature verification, order created by us, amount compared with order, dedupe on event id, poll provider to confirm | Webhook tests with bad signatures |
| T7 | Resident uploads a fake screenshot as payment proof | Spoofing | Claims never change balances; only evidence plus verification creates payments | AT-FIN-12 |
| T8 | Edited ledger, approval or audit trail hides theft | Tampering, repudiation | Append-only triggers for every role on journal, evidence, allocations, approvals and audit (including `TRUNCATE`); grants without update or delete; one reversal per entry; database maker-checker; nightly invariants | AT-FIN-22, AT-FIN-34, AT-FIN-35, AT-FIN-37 |
| T9 | Malicious file upload (malware, oversized, script in SVG) | Tampering | Pre-signed size-limited uploads, type sniffing, ClamAV scan, no SVG, metadata stripped, private buckets, signed download URLs | Upload tests |
| T10 | CSV formula injection in exports opened in Excel | Tampering | Prefix cells starting with `=`, `+`, `-`, `@` with an apostrophe | Export test |
| T11 | Injection (SQL, template) | Tampering | ORM and bound parameters; no string-built SQL; templating with autoescape | Lint rule, tests |
| T12 | Cross-site scripting through notices or ticket comments | Tampering | Markdown rendered with a safe subset; Content Security Policy; output encoding | XSS test strings in component tests |
| T13 | CSRF on cookie sessions | Tampering | SameSite cookies plus double-submit token on state-changing requests | API tests |
| T14 | Pay-link token leaked or guessed | Information disclosure | 128-bit random token stored hashed, expiry, minimal data shown, rate limits | Token tests |
| T15 | Support staff abuse | Elevation | Consented, time-boxed grants checked on every request; SUP capabilities only, as a support view; no finance or opening-balance imports; visible banner; audit visible to society | AT-PLT-23 |
| T16 | Cloud account or CI compromise | Elevation | SSO with multi-factor, least-privilege roles, secret scanning, branch protection, signed deployments, separate production account | Infrastructure review |
| T17 | AI assistant introduces a vulnerability or leaks secrets | Tampering, disclosure | `CLAUDE.md` security rules; generated isolation, own-record, capability, step-up and feature-off suites; Semgrep project rules; `/review` and `/cso --diff`; independent human review for critical components (gstack operating model section 5); no production secrets on developer machines; `.env` files git-ignored, scanned and denied to Claude Code | CI, review record |
| T18 | Denial of service on billing day | Denial of service | Autoscaling, rate limits, WAF, async jobs for heavy work, queue limits per society | Load test |
| T19 | Messaging provider account suspended (spam reports) | Denial of service | Opt-in records, quality monitoring, template discipline, SMS and email fallback | Delivery monitoring |
| T20 | Data exposure through logs or Sentry | Information disclosure | Log scrubbing, Sentry data scrubbing, no personal data in analytics events | Log review in CI with sample payloads |
| T21 | Compromised committee member exports everything or redirects payments (bank or UPI change) | Information disclosure, tampering | Per-action step-up for exports and bank or UPI changes; notification to every role manager; audit; 15-minute download links | AT-PLT-24 |
| T22 | Treasurer fabricates or edits a bank statement to mark units paid or hide diverted cash | Tampering | Statements are untrusted: continuity check, blind attestation by a different officer, second officer above the single-officer limit, auto-verify off by default, bank tie-out invariant, period close blocked on mismatch | AT-FIN-38 |
| T23 | Forged, replayed or cross-merchant gateway webhook | Spoofing | Signature verified by the payment worker with the account's secret (the API stores events but can neither read them back nor hold the secrets); dedupe only on verified events; payment fetched from the provider must match the order's merchant, society and amount | AT-FIN-36 |
| T24 | Privilege escalation through invitations or custom roles | Elevation | Invitations limited to what the inviter could assign; custom roles cannot hold platform capabilities; `requires_mfa` derived, not chosen | AT-PLT-21, AT-PLT-04 |
| T25 | Social-engineered account recovery: forged documents, compromised registered email, malicious requests, colluding officers, sole-officer societies | Spoofing, elevation | Low and high risk separated; member attestations from long-standing owners of different units for high risk with one or no other officer; documents and email never sufficient; identity matched to records as of 30 days earlier; one open request, expiry and requester limits; cooling-off up to 7 days; notices to every member; money freeze after completion (ADR-0009 section 4.7) | AT-PLT-27 |
| T28 | Unauthorised or compromised platform administrator restores an account | Elevation | The platform cannot complete a recovery (database policy); member attestations required for high risk; per-action authenticator; society audit and central logs; second admin once one exists; monthly review | AT-PLT-27, schema check G8 |
| T27 | Stolen refresh token replayed (from a device, a log or a proxy) | Spoofing | Single use; a rotated token never yields tokens; any reuse except one benign race within 10 seconds revokes the family and alerts; single-flight refresh on clients; refresh cookie `SameSite=Strict` and path-scoped; proof of possession on mobile (wave 2) | AT-PLT-18 |
| T29 | A representative of one block reads or acts on another block (horizontal escalation), through a list, an id, a file, a summary or a queued job | Information disclosure, elevation | One central block filter keyed on the unit's current block; block scope is a union and never widens; units without a block are invisible to representatives; files follow their owning record; queued jobs re-check the assignment; society RLS stays the primary boundary | AT-RES-03, AT-RES-07, AT-FIN-41 |
| T30 | A representative becomes an administrator or treasurer (a custom role, a bug, a direct write, or assigning themselves) | Elevation | Fixed allowlist with `block_scopable`, enforced by the service and by the `plt_role_ceiling` trigger; no `fin.invoice.read`; only three `fin.block_collection.*` capabilities; assignment needs `plt.role.manage` with step-up and another person's confirmation; authenticator mandatory | AT-RES-04, AT-FIN-42, schema checks B1 to B3 |
| T31 | Leakage of financial data through collection views, summaries, reminders, follow-up notes or screenshots | Information disclosure | Fixed projection with a generated contract allowlist (no amounts, ids of payments, evidence or bank data); status derived server-side; no export, print or share; templates only, billing contact only; notes limited to 280 characters; watermark; `no-store`; audit of every view | AT-FIN-39, AT-FIN-43, AT-RES-06 |
| T32 | Harassment or public shaming of residents through collection tools (repeated reminders, lists posted in groups, a grudge) | Repudiation, denial of service to residents | Per-unit, per-period and daily limits enforced in the service and by a database trigger; exclusions (paid, on hold, under verification, claims); quiet hours; block notices naming units with dues words need committee review; spike alerts; residents see reminders and can report; the committee removes a representative at once | AT-FIN-40, AT-FIN-44, schema checks B6 to B6d |
| T26 | Worker, lookup function or partition reads across societies | Information disclosure | Role-targeted policies only on queue and society list; `xt` functions pinned, ids only, exact match; partitions never granted (ADR-0008 section 6) | AT-PLT-26 |

## Residual risks to accept knowingly

- Committees may still collude (two officers approving together). Open Books and Fraud Shield make this visible; software cannot fully prevent it.
- Cash collection outside the system cannot be controlled; the product can only make cash visible once recorded.
- A committee that is itself the attacker (for example officers who agree to attest a false balance or to re-link residents' accounts) can only be made visible through audit, notifications and Open Books, not prevented.
- A block representative who may see that a neighbour has not paid can still talk about it or photograph their screen. The product limits what they see (status only, no amounts), watermarks the page, audits every view, offers no list export, and lets residents see and report reminders, but it cannot stop gossip. The association decides whether to turn collection coordination on (decision C2), and legal checklist item 21 covers the notice.
- Anyone holding a valid pay token or invitation token learns which society it belongs to; that is the purpose of the token (ADR-0008).
