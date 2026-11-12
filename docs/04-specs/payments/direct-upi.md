# Direct UPI collection (no payment gateway fee)

Status: Draft. Decision: ADR-0006 (proposed). Requirements: FIN-38 (wave 1), FIN-39 (wave 2). The payment gateway (FIN-07, Razorpay with Cashfree as fallback, ADR-0002) stays in the product as an optional method; nothing here removes it.

## 1. Why

A gateway charges about 2% plus GST on every payment (about Rs 59 on a Rs 2,500 maintenance bill), several times our own subscription per flat. Most residents already pay with Google Pay, PhonePe, Paytm or BHIM. If they pay straight into the society's own bank account by UPI, the money moves bank to bank with no gateway in between. The work we must do ourselves is **confirming** the payment, because without a gateway there is no automatic success message.

## 2. Research findings (checked 12 November 2026)

| Finding | What it means for us |
| --- | --- |
| UPI is free for payers. NPCI announced a 0.4% merchant fee (MDR) on person-to-merchant UPI payments above Rs 2,000, capped at Rs 300, from 15 October 2026, then deferred it until after Diwali with no new date yet. Payments up to Rs 2,000 stay free by law; person-to-person payments stay free | Direct UPI may cost a society about Rs 10 on a Rs 2,500 bill once the fee starts, against about Rs 59 through a gateway. The fee is the society's bank's charge, not ours, and merchants may not pass it to the payer |
| UPI "collect" requests (asking for money by UPI ID) end for one-time payments on Android and desktop from 28 February 2026 | We use the two methods that remain: a pay link that opens the UPI app (intent) and a QR code |
| A standard `upi://pay?pa=...&pn=...&am=...&tn=...&tr=...&cu=INR` link (or the same data as a QR) opens Google Pay, PhonePe, Paytm, BHIM and bank apps with payee, amount and note filled in. App-specific links exist (for example `tez://upi/pay`, `phonepe://pay`), which iPhones need because iOS does not hand the generic `upi://` link to an app chooser | One instruction, many apps. On iPhone we show app buttons; on Android one button plus the app chooser; on a laptop, a QR to scan with the phone |
| Personal (P2P) UPI IDs have low daily receiving limits (for example 50 incoming UPI payments in 24 hours at one large bank) and some apps warn payers when paying an unknown personal ID | A society must use a **merchant UPI ID from its own bank** (most banks offer one free with a current or savings account, often with a merchant app that announces each payment). Personal IDs are allowed only for very small societies, with a warning |
| Banks offer corporate APIs: credit notifications (one bank documents about 25 minutes after the credit), statement fetch, and UPI collection APIs with a callback per payment. One bank's collection API is already used by a fintech serving over 200 cooperative societies | Automatic confirmation is possible later through the society's bank (FIN-39), once we are a registered business with a bank partnership |

Sources are listed in section 9.

## 3. How it works (wave 1: FIN-38)

1. **Setup (A-14).** The treasurer adds the society's UPI ID to the bank account, with the payee name exactly as the bank shows it, and marks it merchant or personal. The screen recommends a merchant ID from the society's bank and warns about personal ID limits. The gateway can stay switched on or off independently.
2. **Instruction.** When a resident opens the WhatsApp pay link (P-03) or the dues page (R-04), the server creates a `fin_upi_pay_reference`: a short unique code such as `A101-N26-7K2Q` (unit, period, random), the exact amount from open invoices, and an expiry (7 days). It returns the UPI link with `pa` (society UPI ID), `pn` (payee name), `am` (amount in rupees with two decimals), `tn` (the reference plus society short name, within 50 characters), `tr` (the reference) and `cu=INR`, plus app-specific links.
3. **Pay.** The resident taps "Pay with UPI" (or an app button, or scans the QR on a laptop). Their app shows the society's name and the amount; they enter their UPI PIN. Money lands directly in the society's bank account.
4. **Report.** Back on our page, the resident taps "I have paid" and enters the 12-digit UPI reference number (UTR) from their app, optionally with a screenshot. This creates a payment claim (`source = public_pay_link` or `member`) linked to the reference. Reminders for that unit pause. The page says "Payment reported. Your committee will confirm it", never "Paid".
5. **Confirm.** The treasurer imports the bank statement (or, from wave 2, the bank API delivers credits). Auto-match uses, in order: UTR equal; reference code found in the narration; amount equal with payer UPI ID seen before for that unit within 3 days. A match proposal appears in reconciliation (A-29); the treasurer accepts, which verifies the claim and posts the payment (existing posting rules for verified claims). Unmatched credits go to suspense as today.
6. **Receipt.** Only after verification: receipt on WhatsApp, invoice updated, reminders stop.

Rules:
- **Never show "paid" before verification.** This is the existing rule and matters more here, because screenshots can be faked.
- **Statements are untrusted too.** A bank statement uploaded by an officer is evidence from that officer, not from the bank. Confirmation follows `../accounting/reconciliation-rules.md` section 8: auto-verify off by default, blind attestation by a different officer, a second officer above the single-officer limit, and a bank tie-out before period close.
- The amount in the link is fixed by the server; if the resident changes it in their app, matching still works on UTR and the difference stays as an advance or outstanding.
- One reference per instruction; reusing an expired link creates a new reference.
- The reference never contains a name or phone number (it appears in the payer's bank statement).
- Partial payments follow the society's partial payment setting.

## 4. Confirmation options, cheapest first

| Option | Cost | Speed | Needs | Wave |
| --- | --- | --- | --- | --- |
| A. Resident reports UTR, treasurer imports statement (CSV, Excel or PDF) | Free | Same day to weekly | Nothing new: claims and statement import already specified | 1 |
| B. Treasurer forwards the bank's merchant app or SMS alerts | Free | Daily | Manual; useful as a habit, not a feature | 1 (guide only) |
| C. Bank credit notification or UPI collection API with callback for the society's account (FIN-39) | Usually free or a small fee per transaction, by bank | Minutes | Registered business, bank partnership per bank, society consent | 2 |
| D. Account Aggregator statement fetch | Small fee per fetch | Hours | Regulated partner, consent per society | 2 or 3 (only if C is not available for a bank) |
| E. Payment gateway (existing FIN-07) | About 2% plus GST, which the society may pass on transparently | Seconds | Gateway onboarding per society | 1, optional |

## 5. Screens touched

- **P-03 pay page:** "Pay with UPI" first (with app buttons and QR), "Pay by card or net banking" second only if the gateway is on; "I have paid" form for the UTR.
- **P-04 result:** a new state "Payment reported, awaiting confirmation".
- **R-04 dues:** the same UPI block for signed-in residents.
- **A-14 bank accounts:** UPI ID, payee name, merchant or personal, test button ("Pay Re 1 to yourself" instructions), and the confirmation method.
- **A-29 reconciliation:** reference and UTR shown on proposals; "Matched by UTR" badge.
- **A-03 home:** count of "reported, awaiting confirmation" UPI payments.

## 6. API and data (additive, see `openapi.yaml`)

- `GET /pay/{token}` returns an optional `upi` block (`UpiPayInstruction`).
- `POST /pay/{token}/upi-report` (public, idempotent) records the UTR and creates the claim.
- `GET S/units/{unit_id}/upi-pay` returns the instruction for signed-in residents.
- `BankAccount` gains `upi_payee_name`, `upi_vpa_kind`, `upi_confirmation`.
- Tables: `fin_upi_pay_reference` (new); `fin_payment_claim` gains `source` and `upi_reference_id`; `created_by` may be empty only for public pay link claims.

## 7. Risks and how we handle them

| Risk | Handling |
| --- | --- |
| Fake screenshot or wrong UTR | Nothing is verified without a bank record; a rejected claim restarts reminders and is visible to the committee |
| Resident forgets to report | Statement auto-match still finds the credit by reference or amount; the claim is optional for matching, helpful for speed |
| Some apps strip or shorten the note | UTR and amount matching do not depend on the note |
| iPhone app links behave differently | App buttons per app; QR fallback; tested on the 4 main apps before pilot |
| The merchant fee starts | Shown transparently to the society; still several times cheaper than a gateway; small bills (Rs 2,000 or less) stay free by law |
| A personal UPI ID hits daily limits | Setup warns; recommend merchant ID; spread reminders over days |
| Treasurer work increases | Statement import plus auto-match keeps it to minutes; FIN-39 removes it later |

## 8. Tests

AT-FIN-30 to AT-FIN-33 in `acceptance/wave-1-acceptance-tests.md`.

## 9. Sources (checked 12 November 2026)

- NPCI MDR framework: SCC Online, "UPI MDR explained", 16 September 2026; Moneylife, 16 September 2026; Business Today, 15 September 2026.
- MDR deferral: CA Alley and Moneylife, 13 October 2026; The Federal (no new date).
- Collect flow sunset: FintechPrimitives BillDesk integration notes.
- UPI intent and app-specific links: Solidgate UPI Intent documentation; PayU and Eximpe intent guides.
- P2P inward limit example: HDFC Bank UPI P2P inward limit page.
- Bank APIs: Axis Bank API portal (debit and credit notification API); ICICI Bank corporate API suite and collection API case study for credit societies; HDFC SmartHub Vyapar (zero MDR on UPI, instant settlement, payment alerts).
