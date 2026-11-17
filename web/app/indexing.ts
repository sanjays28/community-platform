// Keeps every non-production deployment out of search engines (W1-S0-03). Only APP_ENV=prod is indexable: an unset, empty or
// misspelled value is treated as "not production", so a mistake hides the site instead of publishing it.
export const NOINDEX_VALUE = "noindex, nofollow, noarchive";

export function isIndexable(appEnv: string | undefined): boolean {
  return appEnv === "prod";
}

export interface HeaderRule {
  source: string;
  headers: Array<{ key: string; value: string }>;
}

/** The Next.js `headers()` rules for this rule: a noindex header on every path outside production, nothing in production. */
export function indexingHeaders(appEnv: string | undefined): HeaderRule[] {
  return isIndexable(appEnv) ? [] : [{ source: "/:path*", headers: [{ key: "X-Robots-Tag", value: NOINDEX_VALUE }] }];
}
