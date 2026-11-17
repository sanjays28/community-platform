import type { MetadataRoute } from "next";

import { isIndexable } from "./indexing";

// robots.txt: crawlers are told to stay away everywhere except production (see indexing.ts). This is a static route, so it is
// built once at `next build` with the environment of that build. No sitemap and no host are listed, so no address is ever written here.
export default function robots(): MetadataRoute.Robots {
  return isIndexable(process.env["APP_ENV"], process.env["VERCEL_ENV"]) ? { rules: { userAgent: "*", allow: "/" } } : { rules: { userAgent: "*", disallow: "/" } };
}
