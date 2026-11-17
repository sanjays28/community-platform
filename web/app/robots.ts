import type { MetadataRoute } from "next";

import { isIndexable } from "./indexing";

// robots.txt: crawlers are told to stay away everywhere except production (see indexing.ts). No sitemap and no host are listed,
// so no address is ever written here.
export default function robots(): MetadataRoute.Robots {
  return isIndexable(process.env["APP_ENV"]) ? { rules: { userAgent: "*", allow: "/" } } : { rules: { userAgent: "*", disallow: "/" } };
}
