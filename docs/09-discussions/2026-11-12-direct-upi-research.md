# Avoiding gateway fees with direct UPI

Date: 12 November 2026. Founder direction: focus on Google Pay, PhonePe and other UPI apps paying directly; keep the gateway for now.

**Findings**
- Gateway: about 2% plus GST per payment (about Rs 59 on Rs 2,500).
- UPI: free for payers; NPCI announced 0.4% MDR on merchant UPI above Rs 2,000 (cap Rs 300) from 15 October 2026, then deferred it after Diwali with no new date. Payments up to Rs 2,000 and person-to-person payments stay free.
- UPI collect requests end for one-time payments on Android and desktop from 28 February 2026: use intent links and QR codes.
- Personal UPI IDs have low daily receiving limits (about 50 per day at one bank): societies need a merchant UPI ID from their bank.
- Confirmation is the real gap: wave 1 by resident-reported UTR plus statement import with auto-match; wave 2 by bank notification or collection APIs.

**Outcome:** ADR-0006 (proposed): direct UPI first, gateway optional. FIN-38 (wave 1), FIN-39 (wave 2), OQ-20.

**Landed in:** `04-specs/payments/direct-upi.md`, API additions, `fin_upi_pay_reference`, screens P-03, P-04, R-04, A-14, tests AT-FIN-30 to 33, tickets W1-S10-05 and W1-S11-06.
