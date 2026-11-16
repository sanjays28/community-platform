// Checks every record of a data set against its schema in docs/04-specs/api/openapi.yaml (OpenAPI 3.0, so `nullable` is understood).
// Used by the command before anything is written; the tests use the same approach in test/helpers.ts.
import { readFileSync } from "node:fs";
import { Ajv, type ValidateFunction } from "ajv";
import addFormats from "ajv-formats";
import { parse } from "yaml";

import { FILES, SCHEMA_OF, type Dataset } from "./dataset.ts";

type Json = Record<string, unknown>;

/** Point "#/components/..." references into the registered contract document. */
function point(node: unknown): unknown {
  if (Array.isArray(node)) return node.map(point);
  if (node && typeof node === "object") return Object.fromEntries(Object.entries(node).map(([k, v]) => [k, k === "$ref" && typeof v === "string" ? v.replace(/^#\//, "contract#/") : point(v)]));
  return node;
}

export function validateDataset(dataset: Dataset, contractPath: string): string[] {
  const contract = parse(readFileSync(contractPath, "utf-8")) as { components: { schemas: Record<string, Json> } };
  const ajv = new Ajv({ strict: false, allErrors: false });
  addFormats.default(ajv);
  ajv.addSchema(point({ $id: "contract", components: contract.components }) as object);
  const problems: string[] = [];
  for (const name of FILES) {
    const schema = contract.components.schemas[SCHEMA_OF[name]];
    if (!schema) {
      problems.push(`${name}: schema ${SCHEMA_OF[name]} is not in the contract`);
      continue;
    }
    const validate: ValidateFunction = ajv.compile(point(schema) as object);
    for (const [i, record] of (dataset.files[name] as unknown[]).entries()) {
      if (!validate(record)) {
        const e = validate.errors?.[0];
        problems.push(`${name}[${i}]: ${e?.instancePath || "/"} ${e?.message}`);
        if (problems.length >= 20) return problems;
      }
    }
  }
  return problems;
}
