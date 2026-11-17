import { afterEach, describe, expect, it, vi } from "vitest";

import nextConfig from "../next.config";
import { NOINDEX_VALUE, indexingHeaders, isIndexable } from "./indexing";
import robots from "./robots";

afterEach(() => vi.unstubAllEnvs());

describe("W1-S0-03 the dev site is kept out of search engines", () => {
  it("W1-S0-03 only APP_ENV=prod is indexable; unset, empty and every other value are not", () => {
    expect(isIndexable("prod")).toBe(true);
    for (const value of [undefined, "", "dev", "staging", "preview", "PROD", "production", " prod"]) expect(isIndexable(value), String(value)).toBe(false);
  });

  it("W1-S0-03 outside production every path gets a noindex header", () => {
    for (const env of [undefined, "dev", "staging"]) {
      const rules = indexingHeaders(env);
      expect(rules).toHaveLength(1);
      expect(rules[0]?.source).toBe("/:path*");
      expect(rules[0]?.headers).toEqual([{ key: "X-Robots-Tag", value: NOINDEX_VALUE }]);
    }
    expect(NOINDEX_VALUE).toContain("noindex");
    expect(NOINDEX_VALUE).toContain("nofollow");
  });

  it("W1-S0-03 in production no header is added by this rule", () => {
    expect(indexingHeaders("prod")).toEqual([]);
  });

  it("W1-S0-03 robots.txt disallows everything outside production and allows crawling in production", () => {
    vi.stubEnv("APP_ENV", "dev");
    expect(robots().rules).toEqual({ userAgent: "*", disallow: "/" });
    vi.stubEnv("APP_ENV", "prod");
    expect(robots().rules).toEqual({ userAgent: "*", allow: "/" });
    vi.stubEnv("APP_ENV", "");
    expect(robots().rules).toEqual({ userAgent: "*", disallow: "/" });
  });

  it("W1-S0-03 robots.txt never lists a sitemap or any address", () => {
    vi.stubEnv("APP_ENV", "dev");
    const result = robots();
    expect(result.sitemap).toBeUndefined();
    expect(result.host).toBeUndefined();
  });

  it("W1-S0-03 the Next config reads APP_ENV when headers are asked for, and keeps its existing settings", async () => {
    expect(nextConfig.transpilePackages).toEqual(["@platform/i18n", "@platform/config"]);
    vi.stubEnv("APP_ENV", "dev");
    expect(await nextConfig.headers?.()).toEqual(indexingHeaders("dev"));
    vi.stubEnv("APP_ENV", "prod");
    expect(await nextConfig.headers?.()).toEqual([]);
  });
});
