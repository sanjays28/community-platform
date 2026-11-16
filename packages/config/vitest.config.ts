import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    environment: "node",
    include: ["test/**/*.test.ts"],
    // process.chdir() is used by one test, and is not available in worker threads
    pool: "forks",
  },
});
