import type { NextConfig } from "next";

import { indexingHeaders } from "./app/indexing";

const nextConfig: NextConfig = {
  transpilePackages: ["@platform/i18n", "@platform/config"],
  // Outside production every response says "do not index" (W1-S0-03). APP_ENV is read when the rules are asked for.
  async headers() {
    return indexingHeaders(process.env["APP_ENV"]);
  },
};

export default nextConfig;
