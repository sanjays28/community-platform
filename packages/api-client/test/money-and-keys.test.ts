import { describe, expect, it } from "vitest";

import { isPaise, newIdempotencyKey } from "../src/index.ts";

describe("W1-S0-04 idempotency keys", () => {
  it("W1-S0-04 a key is a UUID and every call gives a new one", () => {
    const keys = new Set(Array.from({ length: 50 }, () => newIdempotencyKey()));
    expect(keys.size).toBe(50);
    for (const key of keys) expect(key).toMatch(/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/);
  });
});

describe("W1-S0-04 paise guard", () => {
  it("W1-S0-04 a safe integer is paise", () => {
    for (const value of [0, 1, 150000, Number.MAX_SAFE_INTEGER]) expect(isPaise(value)).toBe(true);
  });

  it("W1-S0-04 floats, strings, bigint, NaN, Infinity and values past 2^53 are not paise", () => {
    for (const value of [1.5, 0.1 + 0.2, "100", 10n, Number.NaN, Number.POSITIVE_INFINITY, Number.MAX_SAFE_INTEGER + 1, null, undefined]) {
      expect(isPaise(value)).toBe(false);
    }
  });
});
