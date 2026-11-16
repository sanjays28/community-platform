// Deterministic placeholder data built from a schema of the contract. The contract has no examples, so mock responses start from
// this builder; realistic data (the demo society) comes later from the S0-05 fixtures. No randomness, so a test never flakes.
type Schema = Record<string, unknown>;
type Schemas = Record<string, Schema>;

const MAX_REF_REPEATS = 2; // how many times one schema may appear inside itself before the builder cuts the branch
const UUID = "00000000-0000-4000-8000-000000000001";

function resolveRef(ref: string, schemas: Schemas): { name: string; schema: Schema } | undefined {
  const match = /^#\/components\/schemas\/(.+)$/.exec(ref);
  const name = match?.[1];
  const schema = name ? schemas[name] : undefined;
  return name && schema ? { name, schema } : undefined;
}

function build(schema: Schema, schemas: Schemas, stack: string[]): unknown {
  if (typeof schema["$ref"] === "string") {
    const target = resolveRef(schema["$ref"], schemas);
    if (!target) return undefined;
    if (stack.filter((name) => name === target.name).length >= MAX_REF_REPEATS) return undefined;
    return build(target.schema, schemas, [...stack, target.name]);
  }
  const alternative = (schema["oneOf"] ?? schema["anyOf"]) as Schema[] | undefined;
  if (alternative?.[0]) return build(alternative[0], schemas, stack);

  const enumValues = schema["enum"] as unknown[] | undefined;
  if (enumValues && enumValues.length > 0) return enumValues[0];

  const type = schema["type"] ?? (schema["properties"] ? "object" : undefined);
  switch (type) {
    case "string": {
      const format = schema["format"];
      if (format === "uuid") return UUID;
      if (format === "date") return "2026-01-01";
      if (format === "date-time") return "2026-01-01T00:00:00Z";
      let value = "string";
      const min = schema["minLength"];
      if (typeof min === "number" && value.length < min) value = value.padEnd(min, "x");
      const max = schema["maxLength"];
      if (typeof max === "number" && value.length > max) value = value.slice(0, max);
      return value;
    }
    case "integer":
    case "number": {
      let value = typeof schema["minimum"] === "number" ? (schema["minimum"] as number) : 0;
      if (typeof schema["maximum"] === "number" && value > (schema["maximum"] as number)) value = schema["maximum"] as number;
      return value;
    }
    case "boolean":
      return false;
    case "array": {
      const item = build((schema["items"] ?? {}) as Schema, schemas, stack);
      const count = Math.max(1, typeof schema["minItems"] === "number" ? (schema["minItems"] as number) : 1);
      return item === undefined ? [] : Array.from({ length: count }, () => structuredClone(item));
    }
    case "object": {
      const result: Record<string, unknown> = {};
      for (const [name, property] of Object.entries((schema["properties"] ?? {}) as Schemas)) {
        const value = build(property, schemas, stack);
        if (value !== undefined) result[name] = value;
      }
      return result;
    }
    default:
      return undefined;
  }
}

/** A value that fits the schema. A reference that cannot be resolved, or a cut-off cycle, gives null at the top and is left out inside. */
export function buildExample(schema: object, schemas: Schemas): unknown {
  return build(schema as Schema, schemas, []) ?? null;
}
