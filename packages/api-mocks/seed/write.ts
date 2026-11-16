// Writes a data set as fixtures: one envelope file per resource, `{ "society_id": ..., "items": [ ... ] }` with one record per line
// (a regeneration then gives a readable diff), a manifest with a hash of every file, and the allow list of names for the fiction scan.
import { createHash } from "node:crypto";
import { mkdirSync, writeFileSync } from "node:fs";

import { iso } from "./calendar.ts";
import { AS_OF, FILES, type Dataset } from "./dataset.ts";
import { ALL_GIVEN_NAMES, FAMILY_NAMES } from "./names.ts";

export function serialize(societyId: string, items: readonly unknown[]): string {
  return `{"society_id":${JSON.stringify(societyId)},"items":[\n${items.map((i) => JSON.stringify(i)).join(",\n")}\n]}\n`;
}

export function writeDataset(dataset: Dataset, outDir: string): void {
  const dir = `${outDir}/${dataset.slug}`;
  mkdirSync(dir, { recursive: true });
  const files: Record<string, { count: number; bytes: number; sha256: string }> = {};
  for (const name of FILES) {
    const items = dataset.files[name] as unknown[];
    const text = serialize(dataset.society_id, items);
    writeFileSync(`${dir}/${name}.json`, text);
    files[name] = { count: items.length, bytes: Buffer.byteLength(text), sha256: createHash("sha256").update(text).digest("hex") };
  }
  const manifest = { slug: dataset.slug, society_id: dataset.society_id, seed: dataset.seed, as_of: iso(AS_OF), generator: "packages/api-mocks/seed (make seed-demo)", files };
  writeFileSync(`${dir}/manifest.json`, `${JSON.stringify(manifest, null, 2)}\n`);
  const allow = { given_names: [...ALL_GIVEN_NAMES].sort(), family_names: [...FAMILY_NAMES].sort() };
  writeFileSync(`${outDir}/fiction-allowlist.json`, `${JSON.stringify(allow, null, 2)}\n`);
}
