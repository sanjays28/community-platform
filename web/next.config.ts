import type { NextConfig } from "next";

import { indexingHeaders } from "./app/indexing";

const nextConfig: NextConfig = {
  transpilePackages: ["@platform/i18n", "@platform/config"],
  // Outside production every response says "do not index" (W1-S0-03). Next.js asks for these rules when the app is built or
  // started, so the environment of that build or start decides.
  async headers() {
    return indexingHeaders(process.env["APP_ENV"], process.env["VERCEL_ENV"]);
  },
};

export default nextConfig;
