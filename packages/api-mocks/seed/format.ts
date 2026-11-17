// Text helpers for the demo data (explanations shown on invoices). Money stays in whole paise; this only formats it.
/** 350000 paise -> "Rs 3,500.00" with Indian digit grouping (1,00,000.00). */
export function rupees(paise: number): string {
  const sign = paise < 0 ? "-" : "";
  const abs = Math.abs(paise);
  const whole = String(Math.floor(abs / 100));
  const cents = String(abs % 100).padStart(2, "0");
  const last3 = whole.slice(-3);
  const rest = whole.slice(0, -3);
  const grouped = rest ? `${rest.replace(/\B(?=(\d{2})+(?!\d))/g, ",")},${last3}` : last3;
  return `${sign}Rs ${grouped}.${cents}`;
}

/** "1000.00" -> hundredths of a square foot as a BigInt (100000n). */
export function hundredths(area: string): bigint {
  const [whole = "0", frac = ""] = area.split(".");
  return BigInt(whole) * 100n + BigInt(frac.padEnd(2, "0").slice(0, 2));
}
