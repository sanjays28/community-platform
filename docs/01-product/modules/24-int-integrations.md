# 24. Module 13: Integrations and ecosystem (INT)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 24. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

**Purpose.** Connect the platform to the outside world in a controlled, observable way: messaging, payments, banks, accounting tools, government and partner systems, and customer-built extensions.

**Users.** Platform engineering, society admins (for setup), partners and developers.

## 24.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| INT-01 | Provider interface pattern | Every external service sits behind an internal interface with at least one fallback or a no-op mode | P0 | W1 |
| INT-02 | Messaging providers | WhatsApp business provider, SMS gateway, email service, push service, with templates, delivery receipts and cost tracking | P0 | W1 |
| INT-03 | Payment gateway | Collection links, refunds, settlement reports and webhook handling | P0 | W1 |
| INT-04 | Banking partner | Virtual accounts, statement feed or upload, and payout files | P1 | W2 |
| INT-05 | Accounting exports | Tally, Zoho Books, CSV vouchers and masters | P1 | W2 |
| INT-06 | Telephony and IVR | Calls for visitor approval and emergencies with fallbacks | P1 | W3 |
| INT-07 | Hardware adapters | Barriers, RFID, ANPR, meters, sensors through the IOT adapter framework | P1 | W3 |
| INT-08 | E-signature and KYC | Agreement signing and identity verification through partners | P2 | W3 |
| INT-09 | Maps and geocoding | Society location, vendor distance, directions | P2 | W3 |
| INT-10 | Public API | Versioned REST API with scoped keys, rate limits and usage reports | P2 | W3 |
| INT-11 | Webhooks | Outbound events (payment received, ticket closed, visitor entered) with signing and retries | P2 | W3 |
| INT-12 | Integration marketplace | Catalogue of certified integrations with install flows and permission scopes | P2 | W4 |
| INT-13 | Government and statutory portals | Filing aids and data export for GST, TDS, registrar filings; submission through partners | P2 | W4 |
| INT-14 | Single sign-on | SSO for enterprise customers and FM companies | P2 | W4 |
| INT-15 | Bulk import connectors | Importers for common competitor and spreadsheet formats | P1 | W2 |
| INT-16 | Integration health | Dashboard of provider status, failure rates, costs and alerts | P1 | W2 |
| INT-17 | Sandbox | Test society with fake data and provider mocks for developers and partners | P2 | W3 |
| INT-18 | Calendar and email sync | ICS feeds and optional calendar integration for meetings and bookings | P2 | W3 |

## 24.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a platform engineer I can swap the WhatsApp provider without changing module code so that a vendor change does not stall releases | Only the provider adapter and configuration change; module tests pass unchanged |
| As a treasurer I can export vouchers for my accountant so that the books flow into Tally | The export imports into a reference Tally setup with ledgers mapped, and totals match the platform trial balance |
| As a partner developer I can read ticket events through webhooks so that I can build an integration | Events arrive signed, retry with back-off, and can be replayed from the portal |

## 24.3 Business rules

- No module calls an external service directly; calls go through the integration layer, which records requests, responses, cost and failures.
- Credentials are stored encrypted, scoped per provider and rotated on a schedule; society admins never see raw secrets.
- Webhooks and APIs enforce per-key rate limits and scopes, and every access is logged.
- Partners receive only the data fields their scope allows. Personal data sharing needs a recorded legal basis and processor agreement.
- Integration failures degrade gracefully: the user sees a clear state, and retries run in the background without duplicates.

## 24.4 Key screens

Integration settings, provider status, message log and cost, webhook manager, API keys, partner marketplace, sandbox.

## 24.5 Entities

Provider, ProviderConfig, ExternalCall, MessageLog, WebhookEndpoint, WebhookDelivery, ApiKey, ApiUsage, Partner, PartnerInstall.
