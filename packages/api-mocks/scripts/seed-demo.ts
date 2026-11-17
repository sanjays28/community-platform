// Generates the demo fixtures (W1-S0-05). Run by `make seed-demo`.
// Usage: node scripts/seed-demo.ts [--out DIR] [--shape sunrise|small|large]
// Everything is validated first (the books reconcile, every record fits the contract); nothing is written if anything fails.
// The output is deterministic and is committed; CI fails if it is stale.
import { fileURLToPath } from "node:url";

import { generateDataset } from "../seed/dataset.ts";
import { LARGE_BLOCKS, SMALL_RWA, SUNRISE, type Shape } from "../seed/society.ts";
import { validateDataset } from "../seed/validate.ts";
import { outputProblem, writeDataset } from "../seed/write.ts";

/** The fixed seed of the committed fixtures (the as-of date written as a number). Changing it changes every file. */
const SEED = 20261130;
const SHAPES: Record<string, Shape> = { sunrise: SUNRISE, small: SMALL_RWA, large: LARGE_BLOCKS };

function option(name: string, fallback: string): string {
  const at = process.argv.indexOf(name);
  if (at < 0) return fallback;
  const value = process.argv[at + 1];
  // A flag with no value must not fall back to the default folder (it would overwrite the committed fixtures).
  if (!value || value.startsWith("--")) {
    console.error(`seed-demo: ${name} needs a value`);
    process.exit(2);
  }
  return value;
}

const out = option("--out", fileURLToPath(new URL("../fixtures", import.meta.url)));
const shapeName = option("--shape", "sunrise");
const shape = Object.hasOwn(SHAPES, shapeName) ? SHAPES[shapeName] : undefined; // own keys only: "constructor" and "__proto__" are not shapes
if (!shape) {
  console.error(`seed-demo: unknown shape ${shapeName} (use sunrise, small or large)`);
  process.exit(2);
}

const problem = outputProblem(shapeName, process.argv.includes("--out"));
if (problem) {
  console.error(`seed-demo: ${problem}`);
  process.exit(2);
}

const dataset = generateDataset(shape, SEED);
if (dataset.problems.length > 0) {
  console.error(`seed-demo: the books do not reconcile, nothing written:\n${dataset.problems.join("\n")}`);
  process.exit(1);
}
const contract = fileURLToPath(new URL("../../../docs/04-specs/api/openapi.yaml", import.meta.url));
const invalid = validateDataset(dataset, contract);
if (invalid.length > 0) {
  console.error(`seed-demo: records that do not fit the contract, nothing written:\n${invalid.join("\n")}`);
  process.exit(1);
}
writeDataset(dataset, out);
console.log(`wrote ${shape.name} fixtures to ${out}/${dataset.slug}`);
