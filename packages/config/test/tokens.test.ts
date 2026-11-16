import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

import { loadConfigFromDir } from "../src/load.ts";
import { buildTokens } from "../src/tokens.ts";
import { REAL_CONFIG_DIR } from "./helpers.ts";

const theme = () => structuredClone(loadConfigFromDir(REAL_CONFIG_DIR).theme);
const generated = (name: string) => readFileSync(fileURLToPath(new URL(`../generated/${name}`, import.meta.url)), "utf-8");

describe("W1-S0-06 token build", () => {
  it("W1-S0-06 colours become --color-<group>-<step> variables inside an @theme block", () => {
    const { css } = buildTokens(theme());
    expect(css).toContain("@theme {");
    expect(css).toMatch(/--color-brand-600: #[0-9A-Fa-f]{6};/);
    expect(css).toMatch(/--color-ink-900: #[0-9A-Fa-f]{6};/);
  });

  it("W1-S0-06 a colour group that is itself a token (on_brand) becomes --color-on-brand", () => {
    expect(buildTokens(theme()).css).toMatch(/--color-on-brand: #[0-9A-Fa-f]{6};/);
  });

  it("W1-S0-06 space, radius, type, shadow, breakpoint and touch target variables follow the naming rules", () => {
    const { css } = buildTokens(theme());
    expect(css).toMatch(/--space-8: 8px;/);
    expect(css).toMatch(/--radius-card: 8px;/);
    expect(css).toMatch(/--font-size-body: 16px;/);
    expect(css).toMatch(/--font-weight-heading: 600;/);
    expect(css).toMatch(/--shadow-menu: 0 4px 12px rgba\(/);
    expect(css).toMatch(/--breakpoint-md: 768px;/);
    expect(css).toMatch(/--touch-target-min: 44px;/);
  });

  it("W1-S0-06 dark mode is left out while it is disabled, and emitted under [data-theme=dark] when enabled", () => {
    const light = theme();
    expect(light.modes.dark.enabled).toBe(false);
    expect(buildTokens(light).css).not.toContain('[data-theme="dark"]');
    const dark = theme();
    dark.modes.dark.enabled = true;
    expect(buildTokens(dark).css).toContain('[data-theme="dark"]');
  });

  it("W1-S0-06 the React Native theme exposes theme.color.brand[600] and numeric spacing", () => {
    const { ts } = buildTokens(theme());
    expect(ts).toContain("export const theme = {");
    expect(ts).toMatch(/brand: \{[^}]*600: "#[0-9A-Fa-f]{6}"/s);
    expect(ts).toMatch(/onBrand: "#[0-9A-Fa-f]{6}"/);
    expect(ts).toMatch(/space: \{[^}]*8: 8/s);
  });

  it("W1-S0-06 email css has resolved literal values and no CSS variables", () => {
    const { email } = buildTokens(theme());
    expect(email).toMatch(/#[0-9A-Fa-f]{6}/);
    expect(email).not.toContain("var(");
  });

  it("W1-S0-06 no token file leaks the raw token objects", () => {
    const { css, ts, email } = buildTokens(theme());
    for (const text of [css, ts, email]) {
      expect(text).not.toContain("$value");
      expect(text).not.toContain("$type");
    }
  });

  it("W1-S0-06 the build is deterministic", () => {
    expect(buildTokens(theme())).toEqual(buildTokens(theme()));
  });

  it("W1-S0-06 the committed generated token files are up to date with theme.json", () => {
    const { css, ts, email } = buildTokens(theme());
    expect(generated("tokens.css")).toBe(css);
    expect(generated("tokens.ts")).toBe(ts);
    expect(generated("email.css")).toBe(email);
  });

  it("W1-S0-06 every contrast-checked colour exists in the generated variables", () => {
    const t = theme();
    const { css } = buildTokens(t);
    for (const pair of t.checks.contrast_pairs) {
      for (const token of [pair.fg, pair.bg]) {
        const name = "--" + token.replaceAll("_", "-").replaceAll(".", "-");
        expect(css).toContain(name + ":");
      }
    }
  });
});

describe("W1-S0-06 token build safety (review findings)", () => {
  it("W1-S0-06 two theme keys that become the same CSS variable name are refused", () => {
    const t = theme();
    (t.radius_px as Record<string, number>)["card_extra"] = 4;
    (t.radius_px as Record<string, number>)["card-extra"] = 6;
    expect(() => buildTokens(t)).toThrow(/same token name/);
  });

  it("W1-S0-06 two theme keys that become the same TypeScript key are refused", () => {
    const t = theme();
    (t.radius_px as Record<string, number>)["card_extra"] = 4;
    (t.radius_px as Record<string, number>)["cardExtra"] = 6;
    expect(() => buildTokens(t)).toThrow(/same token name/);
  });

  it("W1-S0-06 build-tokens refuses a flag that has no value instead of writing to the default folder", () => {
    const script = fileURLToPath(new URL("../scripts/build-tokens.ts", import.meta.url));
    for (const flag of ["--out", "--config"]) {
      let failed = false;
      try {
        execFileSync("node", [script, flag], { stdio: "pipe" });
      } catch (error) {
        failed = true;
        expect(String((error as { stderr?: Buffer }).stderr)).toContain(flag);
      }
      expect(failed).toBe(true);
    }
  });
});
