import { format } from "@platform/i18n";
import { describe, expect, it } from "vitest";

describe("W1-S0-06 i18n format helper", () => {
  it("W1-S0-06 fills {brand} style placeholders", () => {
    expect(format("Sign in to {brand}", { brand: "X" })).toBe("Sign in to X");
    expect(format("{a} and {a} and {b}", { a: "1", b: "2" })).toBe("1 and 1 and 2");
  });

  it("W1-S0-06 leaves a placeholder without a value untouched, and plain text alone", () => {
    expect(format("Hello {who}", {})).toBe("Hello {who}");
    expect(format("No placeholders", { brand: "X" })).toBe("No placeholders");
  });

  it("W1-S0-06 does not treat a value as a template (no recursive filling)", () => {
    expect(format("{a}", { a: "{b}", b: "no" })).toBe("{b}");
  });
});
