import { readdirSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

import { addDays, addMonths, civil, dayOf, endOfMonth, fiscalYear, iso } from "../../seed/calendar.ts";
import { Fraction, floorDiv, roundHalfUp } from "../../seed/fraction.ts";
import { uuid } from "../../seed/ids.ts";
import { Rng } from "../../seed/rng.ts";

describe("W1-S0-05 seeded random numbers", () => {
  it("W1-S0-05 the same seed gives the same sequence, a different seed a different one", () => {
    const a = new Rng(20261130);
    const b = new Rng(20261130);
    const c = new Rng(1);
    const take = (r: Rng) => Array.from({ length: 20 }, () => r.next());
    expect(take(a)).toEqual(take(b));
    expect(take(new Rng(20261130))).not.toEqual(take(c));
  });

  it("W1-S0-05 int stays inside its range and pick and chance are deterministic", () => {
    const r = new Rng(7);
    for (let i = 0; i < 1000; i++) {
      const n = r.int(10);
      expect(n).toBeGreaterThanOrEqual(0);
      expect(n).toBeLessThan(10);
    }
    expect(new Rng(3).pick(["a", "b", "c", "d"])).toBe(new Rng(3).pick(["a", "b", "c", "d"]));
    const hits = Array.from({ length: 10000 }, () => r.chance(25)).filter(Boolean).length;
    expect(hits).toBeGreaterThan(2200);
    expect(hits).toBeLessThan(2800);
  });

  it("W1-S0-05 the generator source never reads the clock or an unseeded random source", () => {
    const dir = fileURLToPath(new URL("../../seed", import.meta.url));
    const forbidden = /Math\.random|Date\.now|new Date|performance\.now|crypto\.randomUUID|crypto\.getRandomValues|process\.hrtime/;
    const offenders = readdirSync(dir, { recursive: true, encoding: "utf-8" })
      .filter((f) => f.endsWith(".ts"))
      .filter((f) => forbidden.test(readFileSync(`${dir}/${f}`, "utf-8").replace(/\/\/.*$/gm, "")));
    expect(offenders).toEqual([]);
  });
});

describe("W1-S0-05 exact fractions (no float anywhere in money)", () => {
  it("W1-S0-05 arithmetic is exact: 1/3 + 1/3 + 1/3 is 1", () => {
    const third = new Fraction(1n, 3n);
    expect(third.add(third).add(third).equals(new Fraction(1n, 1n))).toBe(true);
  });

  it("W1-S0-05 round half up rounds 0.5 away from zero, to the paisa or to the rupee", () => {
    expect(roundHalfUp(new Fraction(5n, 2n), 1n)).toBe(3n);
    expect(roundHalfUp(new Fraction(168750n, 1n), 100n)).toBe(168800n); // calculation-rules example 3.1
    expect(roundHalfUp(new Fraction(168749n, 1n), 100n)).toBe(168700n);
    expect(roundHalfUp(new Fraction(7n, 3n), 1n)).toBe(2n);
  });

  it("W1-S0-05 floorDiv floors toward minus infinity", () => {
    expect(floorDiv(7n, 2n)).toBe(3n);
    expect(floorDiv(-7n, 2n)).toBe(-4n);
  });

  it("W1-S0-05 a zero denominator is refused", () => {
    expect(() => new Fraction(1n, 0n)).toThrow();
  });
});

describe("W1-S0-05 calendar without the clock", () => {
  it("W1-S0-05 days and civil dates convert both ways, including leap years", () => {
    expect(dayOf(1970, 1, 1)).toBe(0);
    expect(civil(dayOf(2024, 2, 29))).toEqual([2024, 2, 29]);
    expect(civil(dayOf(2026, 11, 30))).toEqual([2026, 11, 30]);
    expect(iso(dayOf(2026, 3, 9))).toBe("2026-03-09");
  });

  it("W1-S0-05 adding days and months clamps to the end of a short month", () => {
    expect(iso(addDays(dayOf(2026, 11, 20), 10))).toBe("2026-11-30");
    expect(iso(addMonths(dayOf(2026, 1, 31), 1))).toBe("2026-02-28");
    expect(iso(endOfMonth(dayOf(2028, 2, 10)))).toBe("2028-02-29");
  });

  it("W1-S0-05 the financial year runs April to March", () => {
    expect(fiscalYear(dayOf(2026, 3, 31))).toBe("2025-26");
    expect(fiscalYear(dayOf(2026, 4, 1))).toBe("2026-27");
    expect(fiscalYear(dayOf(2026, 12, 25))).toBe("2026-27");
  });
});

describe("W1-S0-05 deterministic ids", () => {
  it("W1-S0-05 an id is a UUID version 4, stable for the same inputs and unique across kinds and numbers", () => {
    const a = uuid("invoice", 1);
    expect(a).toMatch(/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/);
    expect(uuid("invoice", 1)).toBe(a);
    const seen = new Set<string>();
    for (const kind of ["invoice", "payment", "unit", "person"]) for (let i = 0; i < 3000; i++) seen.add(uuid(kind, i));
    expect(seen.size).toBe(12000);
  });
});
