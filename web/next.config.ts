import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  transpilePackages: ["@platform/i18n", "@platform/config"],
};

export default nextConfig;
