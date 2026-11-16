import { describe, expect, it } from "vitest";

import { buildExample } from "../src/index.ts";

const schemas = {
  Color: { type: "string", enum: ["red", "green"] },
  Node: { type: "object", properties: { name: { type: "string" }, next: { $ref: "#/components/schemas/Node" }, children: { type: "array", items: { $ref: "#/components/schemas/Node" } } }, required: ["name"] },
  Box: { type: "object", properties: { color: { $ref: "#/components/schemas/Color" }, price_paise: { type: "integer", format: "int64", minimum: 0 } }, required: ["color"] },
};
const build = (schema: object) => buildExample(schema, schemas);

describe("W1-S0-04 example builder (deterministic placeholder data from a schema)", () => {
  it("W1-S0-04 the same schema always gives the same value", () => {
    expect(build({ $ref: "#/components/schemas/Box" })).toEqual(build({ $ref: "#/components/schemas/Box" }));
  });

  it("W1-S0-04 an enum gives its first value and a $ref is followed", () => {
    expect(build({ $ref: "#/components/schemas/Color" })).toBe("red");
    expect(build({ $ref: "#/components/schemas/Box" })).toMatchObject({ color: "red" });
  });

  it("W1-S0-04 integers start at their minimum, money stays an integer of paise", () => {
    expect(build({ type: "integer" })).toBe(0);
    expect(build({ type: "integer", minimum: 5 })).toBe(5);
    const box = build({ $ref: "#/components/schemas/Box" }) as { price_paise: number };
    expect(Number.isSafeInteger(box.price_paise)).toBe(true);
  });

  it("W1-S0-04 strings, formats, booleans and numbers have fixed placeholders", () => {
    expect(build({ type: "string" })).toBe("string");
    expect(build({ type: "string", format: "uuid" })).toMatch(/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/);
    expect(build({ type: "string", format: "date" })).toBe("2026-01-01");
    expect(build({ type: "string", format: "date-time" })).toBe("2026-01-01T00:00:00Z");
    expect(build({ type: "boolean" })).toBe(false);
    expect(build({ type: "number" })).toBe(0);
  });

  it("W1-S0-04 string length limits are respected", () => {
    expect((build({ type: "string", minLength: 12 }) as string).length).toBeGreaterThanOrEqual(12);
    expect((build({ type: "string", maxLength: 3 }) as string).length).toBeLessThanOrEqual(3);
  });

  it("W1-S0-04 an array has one element, or as many as its minItems", () => {
    expect(build({ type: "array", items: { type: "string" } })).toEqual(["string"]);
    expect(build({ type: "array", items: { type: "string" }, minItems: 3 })).toHaveLength(3);
  });

  it("W1-S0-04 a nullable value still gets a real value (null is the exception, not the default)", () => {
    expect(build({ type: "string", nullable: true })).toBe("string");
  });

  it("W1-S0-04 a self-referencing schema ends instead of looping forever", () => {
    const value = build({ $ref: "#/components/schemas/Node" });
    expect(JSON.stringify(value).length).toBeLessThan(20000);
    expect(value).toMatchObject({ name: "string" });
  });

  it("W1-S0-04 an object with only additionalProperties is an empty map", () => {
    expect(build({ type: "object", additionalProperties: { type: "string" } })).toEqual({});
  });

  it("W1-S0-04 an unresolvable $ref gives null instead of throwing", () => {
    expect(build({ $ref: "#/components/schemas/Missing" })).toBeNull();
  });
});
