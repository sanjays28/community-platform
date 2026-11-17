// Keeps every non-production deployment out of search engines (W1-S0-03). Two things must both hold for a site to be indexable:
// APP_ENV is exactly "prod", and, when the site runs on Vercel, VERCEL_ENV (set by Vercel itself) is "production". An unset, empty
// or misspelled value is treated as "not production", so a mistake hides the site instead of publishing it. The second condition
// stops a Preview build from being indexable if APP_ENV=prod is ever scoped to every Vercel environment by mistake.
export const NOINDEX_VALUE = "noindex, nofollow, noarchive";

export function isIndexable(appEnv: string | undefined, vercelEnv?: string): boolean {
  return appEnv === "prod" && (vercelEnv === undefined || vercelEnv === "production");
}

export interface HeaderRule {
  source: string;
  headers: Array<{ key: string; value: string }>;
}

/** The Next.js `headers()` rules for this rule: a noindex header on every path outside production, nothing in production. */
export function indexingHeaders(appEnv: string | undefined, vercelEnv?: string): HeaderRule[] {
  return isIndexable(appEnv, vercelEnv) ? [] : [{ source: "/:path*", headers: [{ key: "X-Robots-Tag", value: NOINDEX_VALUE }] }];
}
