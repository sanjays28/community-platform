import { cpSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";

import { ConfigError, defaultConfigDir, loadConfigFromDir } from "../src/load.ts";
import { copyConfig, edit, neutralName, REAL_CONFIG_DIR } from "./helpers.ts";

function expectError(dir: string, phrase: string): void {
  try {
    loadConfigFromDir(dir);
  } catch (error) {
    expect(error).toBeInstanceOf(ConfigError);
    expect((error as ConfigError).problems.join("\n")).toContain(phrase);
    return;
  }
  throw new Error(`expected a ConfigError containing: ${phrase}`);
}

describe("W1-S0-06 loader", () => {
  afterEach(() => {
    vi.unstubAllEnvs();
  });

  it("W1-S0-06 loads and validates the real config", () => {
    const config = loadConfigFromDir(REAL_CONFIG_DIR);
    expect(Object.keys(config).sort()).toEqual(["brand", "features", "locales", "plans", "presets", "theme"]);
    expect(config.features.features.length).toBeGreaterThan(10);
  });

  it("W1-S0-06 the default folder is found from the code location, not the working directory", () => {
    const here = process.cwd();
    process.chdir(mkdtempSync(join(tmpdir(), "w1-s0-06-cwd-")));
    try {
      expect(defaultConfigDir()).toBe(REAL_CONFIG_DIR);
      expect(() => loadConfigFromDir(defaultConfigDir())).not.toThrow();
    } finally {
      process.chdir(here);
    }
  });

  it("W1-S0-06 APP_CONFIG_DIR overrides the default folder", () => {
    vi.stubEnv("APP_CONFIG_DIR", "/somewhere/else");
    expect(defaultConfigDir()).toBe("/somewhere/else");
  });

  it("W1-S0-06 changing product.name changes what the loader returns, with no other edit", () => {
    const dir = copyConfig();
    const name = neutralName();
    edit(dir, "platform/brand.json", (b) => {
      b.product.name = name;
      b.product.short_name = name;
    });
    expect(loadConfigFromDir(dir).brand.product.name).toBe(name);
  });

  it("W1-S0-06 a missing required brand field is refused", () => {
    const dir = copyConfig();
    edit(dir, "platform/brand.json", (b) => delete b.product.name);
    expectError(dir, "brand");
  });

  it("W1-S0-06 an unknown field is refused", () => {
    const dir = copyConfig();
    edit(dir, "platform/plans.json", (p) => (p.surprise = true));
    expectError(dir, "plans");
  });

  it("W1-S0-06 a missing file is refused with its name", () => {
    // A copy of config/ that leaves out locales.json (nothing is deleted).
    const dir = mkdtempSync(join(tmpdir(), "w1-s0-06-config-missing-"));
    cpSync(REAL_CONFIG_DIR, dir, { recursive: true, filter: (source) => !source.endsWith("locales.json") });
    expectError(dir, "locales.json");
  });

  it("W1-S0-06 a default language that is not enabled is refused", () => {
    const dir = copyConfig();
    edit(dir, "platform/locales.json", (l) => {
      l.enabled = ["en"];
      l.default = "kn";
    });
    expectError(dir, "default kn is not enabled");
  });

  it("W1-S0-06 a duplicate feature key is refused", () => {
    const dir = copyConfig();
    edit(dir, "platform/features.json", (f) => f.features.push({ ...f.features[0] }));
    expectError(dir, "duplicate key");
  });

  it("W1-S0-06 a feature that requires an unknown feature is refused", () => {
    const dir = copyConfig();
    edit(dir, "platform/features.json", (f) => f.features[0].requires.push("zzz.unknown"));
    expectError(dir, "requires unknown feature zzz.unknown");
  });

  it("W1-S0-06 a feature dependency cycle is refused", () => {
    const dir = copyConfig();
    edit(dir, "platform/features.json", (f) => {
      const [a, b] = f.features.filter((x: any) => x.kind === "capability");
      a.requires = [b.key];
      b.requires = [a.key];
    });
    expectError(dir, "dependency cycle");
  });

  it("W1-S0-06 the plt module cannot be a switchable feature", () => {
    const dir = copyConfig();
    edit(dir, "platform/features.json", (f) =>
      f.features.push({ ...f.features[0], key: "plt.module", module: "plt", kind: "module", requires: [] }),
    );
    expectError(dir, "plt module is core");
  });

  it("W1-S0-06 a plan without the plt module is refused", () => {
    const dir = copyConfig();
    edit(dir, "platform/plans.json", (p) => (p.plans[0].modules = ["res"]));
    expectError(dir, "must include the plt module");
  });

  it("W1-S0-06 a public plan without a price is refused", () => {
    const dir = copyConfig();
    edit(dir, "platform/plans.json", (p) => {
      p.plans[0].public = true;
      p.plans[0].price_per_unit_paise = null;
    });
    expectError(dir, "needs a price");
  });

  it("W1-S0-06 a module that no plan or add-on provides is refused", () => {
    const dir = copyConfig();
    edit(dir, "platform/plans.json", (p) => p.plans.forEach((plan: any) => (plan.modules = plan.modules.filter((m: string) => m !== "res"))));
    expectError(dir, "is in no plan and is not an add-on");
  });

  it("W1-S0-06 a preset that names an unknown feature is refused", () => {
    const dir = copyConfig();
    edit(dir, "platform/presets.json", (p) => p.presets[0].features_on.push("zzz.unknown"));
    expectError(dir, "unknown feature zzz.unknown");
  });

  it("W1-S0-06 a preset that switches a feature both on and off is refused", () => {
    const dir = copyConfig();
    edit(dir, "platform/presets.json", (p) => {
      p.presets[0].features_on = ["res.module"];
      p.presets[0].features_off = ["res.module"];
    });
    expectError(dir, "both on and off");
  });

  it("W1-S0-06 a default preset that does not exist is refused", () => {
    const dir = copyConfig();
    edit(dir, "platform/presets.json", (p) => (p.default = "nope"));
    expectError(dir, "default nope is not a preset");
  });
});
