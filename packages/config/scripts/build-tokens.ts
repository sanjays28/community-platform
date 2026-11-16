// Writes generated/tokens.css, tokens.ts and email.css from config/platform/theme.json (W1-S0-06). Run by `make tokens`.
// Usage: node scripts/build-tokens.ts [--out DIR] [--config DIR]. The output is committed, and CI fails if it is stale.
import { mkdirSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

import { defaultConfigDir, loadConfigFromDir } from "../src/load.ts";
import { buildTokens } from "../src/tokens.ts";

function option(name: string, fallback: string): string {
  const at = process.argv.indexOf(name);
  if (at < 0) return fallback;
  const value = process.argv[at + 1];
  // A flag with no value must not fall back to the default folder (it would overwrite the committed files).
  if (!value || value.startsWith("--")) {
    console.error(`build-tokens: ${name} needs a value`);
    process.exit(2);
  }
  return value;
}

const out = option("--out", fileURLToPath(new URL("../generated", import.meta.url)));
const { theme } = loadConfigFromDir(option("--config", defaultConfigDir()));
const { css, ts, email } = buildTokens(theme);

mkdirSync(out, { recursive: true });
writeFileSync(`${out}/tokens.css`, css);
writeFileSync(`${out}/tokens.ts`, ts);
writeFileSync(`${out}/email.css`, email);
console.log(`wrote tokens.css, tokens.ts and email.css to ${out}`);
