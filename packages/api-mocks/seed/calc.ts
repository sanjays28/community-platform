// Per-unit rate components (docs/04-specs/accounting/calculation-rules.md section 3). Pure, exact until one rounding step.
// Only what the demo policy needs is built: a rate per square foot or a flat rate, multipliers in basis points, rounding to the
// paisa or the rupee, and a floor and a cap. Pool components (largest remainder, section 4) are not built: the demo policy has none.
import { Fraction, roundHalfUp } from "./fraction.ts";

export interface RateComponent {
  /** Paise per square foot (basis "area") or paise per unit (basis "flat"). */
  rate: number;
  basis: "flat" | "area";
  rounding: "paisa" | "rupee";
  minPaise?: number;
  maxPaise?: number;
}

/** `areaHundredths` is the area in hundredths of a square foot (1,125.00 sq ft is 112500n). `multipliersBp` are the factors that match. */
export function componentAmount(c: RateComponent, areaHundredths: bigint, multipliersBp: readonly number[]): number {
  let value = new Fraction(BigInt(c.rate)).mul(c.basis === "flat" ? new Fraction(1n) : new Fraction(areaHundredths, 100n));
  for (const bp of multipliersBp) value = value.mul(new Fraction(BigInt(bp), 10000n));
  let amount = Number(roundHalfUp(value, c.rounding === "rupee" ? 100n : 1n));
  if (c.minPaise !== undefined) amount = Math.max(amount, c.minPaise);
  if (c.maxPaise !== undefined) amount = Math.min(amount, c.maxPaise);
  return amount;
}
