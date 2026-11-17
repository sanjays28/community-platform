import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { Ajv, type ValidateFunction } from "ajv";
import addFormats from "ajv-formats";
import { parse } from "yaml";

export const CONTRACT = fileURLToPath(new URL("../../../docs/04-specs/api/openapi.yaml", import.meta.url));
export const GENERATE = fileURLToPath(new URL("../scripts/generate.ts", import.meta.url));
export const GENERATED = fileURLToPath(new URL("../generated", import.meta.url));

export type Json = Record<string, unknown>;
export const contract = parse(readFileSync(CONTRACT, "utf-8")) as { components: { schemas: Record<string, Json> }; paths: Record<string, Record<string, Json>> };

/** Rewrite "#/components/..." references so they point into the registered contract document. */
function point(node: unknown): unknown {
  if (Array.isArray(node)) return node.map(point);
  if (node && typeof node === "object") {
    return Object.fromEntries(Object.entries(node).map(([k, v]) => [k, k === "$ref" && typeof v === "string" ? v.replace(/^#\//, "contract#/") : point(v)]));
  }
  return node;
}

const ajv = new Ajv({ strict: false, allErrors: true });
addFormats.default(ajv);
ajv.addSchema(point({ $id: "contract", components: contract.components }) as object);

const compiled = new WeakMap<object, ValidateFunction>();

/** Validate a value against a contract schema (OpenAPI 3.0: nullable is understood). Returns the list of problems. The compiled validator is cached per schema. */
export function problems(schema: unknown, value: unknown): string[] {
  let validate = compiled.get(schema as object);
  if (!validate) {
    validate = ajv.compile(point(schema) as object);
    compiled.set(schema as object, validate);
  }
  return validate(value) ? [] : (validate.errors ?? []).map((e) => `${e.instancePath || "/"} ${e.message}`);
}

/** Every value whose key ends with _paise, anywhere in a body. */
export function paiseValues(body: unknown, found: Array<[string, unknown]> = [], path = ""): Array<[string, unknown]> {
  if (Array.isArray(body)) body.forEach((item, i) => paiseValues(item, found, `${path}[${i}]`));
  else if (body && typeof body === "object") {
    for (const [key, value] of Object.entries(body)) {
      if (key.endsWith("_paise")) found.push([`${path}.${key}`, value]);
      else paiseValues(value, found, `${path}.${key}`);
    }
  }
  return found;
}
