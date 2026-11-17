// Late fees (docs/04-specs/accounting/calculation-rules.md section 7): simple interest on the outstanding principal of a regular
// invoice, on the first charge date (due date plus grace days) and on the same day of each following month.
import { addDays, addMonths, type Day } from "./calendar.ts";
import { Fraction, roundHalfUp } from "./fraction.ts";

/** Charge dates on or before `asOf`. A day that does not exist in a month becomes that month's last day. */
export function chargeDays(due: Day, graceDays: number, asOf: Day): Day[] {
  const first = addDays(due, graceDays);
  const days: Day[] = [];
  for (let k = 0; ; k++) {
    const day = addMonths(first, k);
    if (day > asOf) return days;
    days.push(day);
  }
}

/** round_half_up(principal x rate_bp / 10000), in paise. */
export function percentFee(principalPaise: number, rateBp: number): number {
  return Number(roundHalfUp(new Fraction(BigInt(principalPaise) * BigInt(rateBp), 10000n), 1n));
}
