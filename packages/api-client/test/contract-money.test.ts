import { readFileSync } from "node:fs";
import { parse } from "yaml";
import { describe, expect, it } from "vitest";

import { CONTRACT } from "./helpers.ts";

type Json = Record<string, unknown>;
const contract = parse(readFileSync(CONTRACT, "utf-8")) as Json;

/** Every property or parameter whose name ends in _paise, anywhere in the contract, with where it is. */
function paiseSchemas(node: unknown, path: string, found: Array<{ where: string; schema: Json }>): Array<{ where: string; schema: Json }> {
  if (Array.isArray(node)) node.forEach((item, i) => paiseSchemas(item, `${path}[${i}]`, found));
  else if (node && typeof node === "object") {
    const object = node as Json;
    const properties = object["properties"];
    if (properties && typeof properties === "object") {
      for (const [name, schema] of Object.entries(properties as Json)) if (name.endsWith("_paise")) found.push({ where: `${path}.properties.${name}`, schema: schema as Json });
    }
    if (typeof object["name"] === "string" && object["name"].endsWith("_paise") && object["schema"]) found.push({ where: `${path} parameter ${object["name"]}`, schema: object["schema"] as Json });
    for (const [key, value] of Object.entries(object)) paiseSchemas(value, `${path}.${key}`, found);
  }
  return found;
}

describe("W1-S0-04 money in the contract is an integer number of paise", () => {
  const fields = paiseSchemas(contract, "#", []);

  it("W1-S0-04 the contract has money fields to check", () => {
    expect(fields.length).toBeGreaterThanOrEqual(100);
  });

  it("W1-S0-04 every *_paise field is an integer, never a float or a string (so the generated type is number)", () => {
    const wrong = fields.filter(({ schema }) => schema["type"] !== "integer").map(({ where }) => where);
    expect(wrong).toEqual([]);
  });

  it("W1-S0-04 where a format is given it is int64, and a maximum never passes the safe integer range", () => {
    const wrong = fields
      .filter(({ schema }) => (schema["format"] !== undefined && schema["format"] !== "int64") || (typeof schema["maximum"] === "number" && schema["maximum"] > Number.MAX_SAFE_INTEGER))
      .map(({ where }) => where);
    expect(wrong).toEqual([]);
  });
});
