# ADR-0006: Direct UPI first, payment gateway optional

Status: Proposed (founder direction, 12 November 2026). Becomes Accepted after the pilot society confirms it can get a merchant UPI ID from its bank and a chartered accountant reviews the verification flow.

## Context

A payment gateway costs about 2% plus GST per payment, which on typical maintenance bills is several times our own subscription per flat. Residents in our market already pay with Google Pay, PhonePe, Paytm and BHIM. UPI payments straight into the society's own bank account carry no gateway fee. A small merchant fee on person-to-merchant UPI payments above Rs 2,000 (0.4%, capped at Rs 300) was announced for 15 October 2026 and then deferred with no new date. Without a gateway there is no automatic success callback, so confirmation must come from the bank.

## Decision

1. **Direct UPI is the default way to pay** in the pay page (P-03) and the resident dues page (R-04): a UPI link and QR with the society's own UPI ID, the exact amount and a unique reference. Design: `docs/04-specs/payments/direct-upi.md`.
2. **Confirmation is by bank record only.** Wave 1: resident reports the UTR, the treasurer imports the bank statement, auto-match by UTR, reference and amount. Wave 2 (FIN-39): bank notification or collection APIs per bank, once we are a registered business with a bank partnership.
3. **The payment gateway stays** (FIN-07, ADR-0002, sprint 10 tickets unchanged) as an optional method each society can switch on for cards, net banking and instant confirmation. Any gateway fee is the society's choice and shown before payment.
4. **Societies are guided to a merchant UPI ID from their own bank.** Personal UPI IDs are allowed with a warning about daily receiving limits.
5. **We never hold residents' money** (unchanged): money goes straight to the society's account.

## Consequences

- Positive: no gateway fee for most payments; no gateway onboarding needed to start a society; works on every UPI app; strong USP (zero-fee payments, USP 7).
- Negative: confirmation is not instant in wave 1; the treasurer must import statements (minutes, with auto-match); residents must report the UTR for fastest confirmation; screenshots cannot be trusted, so nothing is shown as paid before a bank record.
- Watch: the date and final shape of the UPI merchant fee; app behaviour changes for UPI links; bank API availability for the banks our societies use (OQ-20).

## Security addendum (12 November 2026)

Founder decision FD-5: imported bank statements are untrusted evidence. Auto-verify stays off by default. A different officer attests each statement blind, and a second officer confirms matches above the single-officer limit. A bank tie-out invariant blocks period close on a mismatch. Rules: `docs/04-specs/accounting/reconciliation-rules.md` section 8; test AT-FIN-38.
