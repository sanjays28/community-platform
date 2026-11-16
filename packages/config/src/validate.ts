// Schema validation with Ajv against the same JSON Schemas that CI uses (config/schema), then the cross-file rules.
import Ajv2020 from "ajv/dist/2020.js";
import addFormats from "ajv-formats";

import type { Config } from "./rules.ts";
import { crossFileProblems } from "./rules.ts";
import brandSchema from "../../../config/schema/brand.schema.json" with { type: "json" };
import featuresSchema from "../../../config/schema/features.schema.json" with { type: "json" };
import localesSchema from "../../../config/schema/locales.schema.json" with { type: "json" };
import plansSchema from "../../../config/schema/plans.schema.json" with { type: "json" };
import presetsSchema from "../../../config/schema/presets.schema.json" with { type: "json" };
import themeSchema from "../../../config/schema/theme.schema.json" with { type: "json" };

export const FILES = ["brand", "theme", "locales", "plans", "features", "presets"] as const;
export type FileName = (typeof FILES)[number];

const SCHEMAS: Record<FileName, object> = {
  brand: brandSchema,
  theme: themeSchema,
  locales: localesSchema,
  plans: plansSchema,
  features: featuresSchema,
  presets: presetsSchema,
};

export class ConfigError extends Error {
  readonly problems: string[];
  constructor(problems: string[]) {
    super(`Invalid configuration (${problems.length} problem${problems.length === 1 ? "" : "s"}):\n- ${problems.join("\n- ")}`);
    this.name = "ConfigError";
    this.problems = problems;
  }
}

const ajv = new Ajv2020({ allErrors: true, strict: false });
addFormats.default(ajv);
const validators = Object.fromEntries(FILES.map((name) => [name, ajv.compile(SCHEMAS[name])])) as Record<FileName, ReturnType<typeof ajv.compile>>;

/** Validate the six parsed files; throws ConfigError listing every problem. */
export function validateConfig(raw: Record<FileName, unknown>): Config {
  const problems: string[] = [];
  for (const name of FILES) {
    const validate = validators[name];
    if (!validate(raw[name])) {
      for (const e of validate.errors ?? []) problems.push(`${name}: ${e.message} at ${e.instancePath || "/"}`);
    }
  }
  if (problems.length) throw new ConfigError(problems);
  const config = raw as unknown as Config;
  const rules = crossFileProblems(config);
  if (rules.length) throw new ConfigError(rules);
  return config;
}
