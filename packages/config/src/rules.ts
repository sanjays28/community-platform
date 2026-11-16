// Cross-file rules for the config (ADR-0005, ADR-0007). They mirror scripts/config/validate_config.py, which runs in CI;
// the loader runs them again at start-up so a bad config can never half-work. Contrast, partner and asset checks stay in CI.
import type { Brand, Features, Locales, Plans, Presets, Theme } from "../generated/schema-types.ts";

export interface Config {
  brand: Brand;
  theme: Theme;
  locales: Locales;
  plans: Plans;
  features: Features;
  presets: Presets;
}

export function crossFileProblems(config: Config): string[] {
  const problems: string[] = [];
  const { locales, features, plans, presets } = config;

  if (!locales.enabled.includes(locales.default)) problems.push(`locales: default ${locales.default} is not enabled`);
  if (!locales.enabled.every((l) => locales.available.includes(l))) {
    problems.push("locales: enabled languages must be a subset of available");
  }

  const keys = features.features.map((f) => f.key);
  for (const key of new Set(keys)) {
    if (keys.filter((k) => k === key).length > 1) problems.push(`features: duplicate key ${key}`);
  }
  const planCodes = plans.plans.map((p) => p.code);
  if (planCodes.length !== new Set(planCodes).size) problems.push("plans: duplicate plan code");
  for (const plan of plans.plans) {
    if (!plan.modules.includes("plt")) problems.push(`plans: ${plan.code} must include the plt module`);
    if (plan.public && plan.price_per_unit_paise === null) problems.push(`plans: public plan ${plan.code} needs a price`);
  }

  const byKey = new Map(features.features.map((f) => [f.key, f]));
  for (const f of byKey.values()) {
    for (const required of f.requires) {
      if (!byKey.has(required)) problems.push(`features: ${f.key} requires unknown feature ${required}`);
    }
    if (f.kind === "module" && f.key !== `${f.module}.module`) {
      problems.push(`features: module feature ${f.key} must be named ${f.module}.module`);
    }
    if (f.module === "plt" && f.kind === "module") {
      problems.push("features: the plt module is core and cannot be a switchable feature");
    }
  }

  const cycles = new Set<string>();
  const visit = (key: string, path: string[]): void => {
    const at = path.indexOf(key);
    if (at >= 0) {
      cycles.add([...path.slice(at)].sort().join(", "));
      return;
    }
    for (const required of byKey.get(key)?.requires ?? []) visit(required, [...path, key]);
  };
  for (const key of byKey.keys()) visit(key, []);
  for (const loop of [...cycles].sort()) problems.push(`features: dependency cycle between ${loop}`);

  const planModules = new Set(plans.plans.flatMap((p) => p.modules));
  for (const f of byKey.values()) {
    if (f.kind === "module" && !planModules.has(f.module as never) && f.addon === null) {
      problems.push(`features: module ${f.key} is in no plan and is not an add-on, so no society could ever get it`);
    }
  }

  const presetCodes = presets.presets.map((p) => p.code);
  if (!presetCodes.includes(presets.default)) problems.push(`presets: default ${presets.default} is not a preset`);
  if (presetCodes.length !== new Set(presetCodes).size) problems.push("presets: duplicate preset code");
  for (const preset of presets.presets) {
    for (const key of [...preset.features_on, ...preset.features_off]) {
      if (!byKey.has(key)) problems.push(`presets: ${preset.code} refers to unknown feature ${key}`);
    }
    const both = preset.features_on.filter((k) => preset.features_off.includes(k)).sort();
    if (both.length) problems.push(`presets: ${preset.code} switches ${both.join(", ")} both on and off`);
    for (const lang of preset.default_locales ?? []) {
      if (!locales.available.includes(lang)) problems.push(`presets: ${preset.code} uses unavailable language ${lang}`);
    }
  }
  return problems;
}
