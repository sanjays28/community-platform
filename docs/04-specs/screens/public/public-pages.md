# Public pages (no sign-in)

## P-01 Sign in

Specified in A-01.

## P-02 Join with invite

- **Route:** `/join/:token`. Shows society name, unit and role the invite is for; sign in with the invited phone number; then confirms join (no committee approval needed for invites). An expired token shows "This invite has expired. Ask your committee for a new one."

## P-03 Pay page from WhatsApp link

- **Route:** `/p/:token`. **API:** `get_pay_token`, `post_pay_token_order`.
- **Purpose:** let a resident pay dues in one tap from a WhatsApp or SMS link without installing anything or signing in (FIN-07 user story).
- **Content:** society name, unit number, payer first name only, open invoices (number, due date, outstanding), total due, language switch. **Payment methods, in this order (ADR-0006):** (1) "Pay Rs 3,500 with UPI" when the society has a UPI ID: on Android one button opening the app chooser; on iPhone buttons for Google Pay, PhonePe, Paytm and BHIM; on a laptop a QR to scan; payee name, amount and reference shown so the resident can check them in their app; then an "I have paid" form for the 12-digit UPI reference (UTR) and an optional screenshot (`post_pay_token_upi_report`). (2) "Pay by card or net banking" only when the society has switched the gateway on, with any fee shown before paying. If no online method is on: "Online payment is not available for your community right now. Please pay as your committee advises." (feature-control section 10.3). Specification: `../../payments/direct-upi.md`. No full name, phone, email or other units are shown.
- **Rules:**
  - The token is single-purpose, signed, tied to one unit and expires (default 7 days, or after successful payment).
  - Page weight under 150 KB before the gateway script; works on 3G.
  - The amount is always computed by the server.
  - Rate-limited per token and IP.
- **Acceptance:** from tapping the link to the gateway checkout in under 5 seconds on 3G; an expired link shows `fin.pay_link.expired` text and the society's contact.

## P-04 Payment result

- **Route:** `/p/:token/done`. Polls the order status for up to 60 seconds.
- **States:** "Payment reported. Your committee will confirm it, usually within a day. Your receipt will come on WhatsApp after that." (direct UPI with UTR reported); "Payment received. Your receipt will arrive on WhatsApp shortly." (gateway success, webhook pending or done); "Payment failed. No money was taken." with retry; "We are still checking" with reassurance and the gateway reference.
- **Rule:** the receipt is issued only after webhook verification; the page never claims success from the browser redirect alone.

## P-05 Receipt verification

- **Route:** `/verify/:receipt_code`. Shows: society name, receipt number, amount, date, status (valid or voided). No personal details. The receipt PDF carries a QR code with this link.
