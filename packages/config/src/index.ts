// The config of this build, read once when the module loads (at build time for the web app) and validated against the
// JSON Schemas. Nothing else in the repository reads config/ from TypeScript (ADR-0005).
import brandJson from "../../../config/platform/brand.json" with { type: "json" };
import featuresJson from "../../../config/platform/features.json" with { type: "json" };
import localesJson from "../../../config/platform/locales.json" with { type: "json" };
import plansJson from "../../../config/platform/plans.json" with { type: "json" };
import presetsJson from "../../../config/platform/presets.json" with { type: "json" };
import themeJson from "../../../config/platform/theme.json" with { type: "json" };
import { validateConfig } from "./validate.ts";

export { ConfigError } from "./validate.ts";
export type { Config } from "./rules.ts";
export type { Brand, Features, Locales, Plans, Presets, Theme } from "../generated/schema-types.ts";

export const config = validateConfig({
  brand: brandJson,
  theme: themeJson,
  locales: localesJson,
  plans: plansJson,
  features: featuresJson,
  presets: presetsJson,
});

export const { brand, theme, locales, plans, features, presets } = config;
