// Reads config/ from a folder (Node only: build scripts, tests and servers). The web app uses the static copy in index.ts.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

import type { Config } from "./rules.ts";
import { ConfigError, FILES, validateConfig } from "./validate.ts";

export { ConfigError } from "./validate.ts";
export type { Config } from "./rules.ts";

/** APP_CONFIG_DIR if set, else config/ at the repository root, found from this file's location (never the working directory). */
export function defaultConfigDir(): string {
  return process.env["APP_CONFIG_DIR"] || fileURLToPath(new URL("../../../config", import.meta.url));
}

/** Read and validate every platform file in a config folder. Throws ConfigError on any problem. */
export function loadConfigFromDir(dir: string = defaultConfigDir()): Config {
  const raw: Record<string, unknown> = {};
  const problems: string[] = [];
  for (const name of FILES) {
    const path = `${dir}/platform/${name}.json`;
    try {
      raw[name] = JSON.parse(readFileSync(path, "utf-8"));
    } catch (error) {
      problems.push(`${name}: cannot read ${path} (${(error as Error).message})`);
    }
  }
  if (problems.length) throw new ConfigError(problems);
  return validateConfig(raw as Record<(typeof FILES)[number], unknown>);
}
