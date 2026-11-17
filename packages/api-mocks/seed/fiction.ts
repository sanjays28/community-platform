// The one place that makes values impossible to be real. tools/ci/check_fixtures_fiction.py checks the same rules in CI.
//  - phone: +91 followed by a number that starts with 0 (Indian numbers never start with 0)
//  - email: example.invalid, a name that can never resolve (RFC 2606)
//  - bank code: ZZZZ (not a bank), PAN with Z as the fourth letter, GSTIN with state code 00
//  - statement reference: 000000 plus six digits
export const EMAIL_DOMAIN = "example.invalid";

/** Number n (0, 1, 2 ...) to a unique impossible phone number "+910" plus nine digits. */
export function fakePhone(n: number): string {
  const nine = String((n * 7919 + 100003) % 1_000_000_000).padStart(9, "0");
  return `+910${nine}`;
}

export function fakeEmail(local: string, n: number): string {
  return `${local.toLowerCase().replace(/[^a-z0-9]+/g, ".")}.${n}@${EMAIL_DOMAIN}`;
}

/** An impossible UTR style statement reference: 000000 plus six digits. */
export function fakeUtr(n: number): string {
  return `000000${String(100000 + (n * 7919) % 900000).padStart(6, "0")}`;
}

export const FAKE_IFSC = "ZZZZ0000001";
export const FAKE_UPI = `demo.society@${EMAIL_DOMAIN}`;
export function fakePan(n: number): string {
  return `DEMZE${String(n).padStart(4, "0")}A`;
}
export function fakeGstin(n: number): string {
  return `00${fakePan(n)}1Z5`;
}
