import { randomUUID } from "node:crypto";
import { cpSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

export const REAL_CONFIG_DIR = fileURLToPath(new URL("../../../config", import.meta.url));

/** A fresh copy of the real config/ in a temporary folder (never deleted here). */
export function copyConfig(): string {
  const dir = mkdtempSync(join(tmpdir(), "w1-s0-06-config-"));
  cpSync(REAL_CONFIG_DIR, dir, { recursive: true });
  return dir;
}

/** Edit one JSON file of a config copy. */
export function edit(dir: string, file: string, change: (data: any) => void): void {
  const path = join(dir, file);
  const data = JSON.parse(readFileSync(path, "utf-8"));
  change(data);
  writeFileSync(path, JSON.stringify(data, null, 2));
}

/** A neutral value created at run time, so no product name is ever written in a test. */
export function neutralName(): string {
  return "Name" + randomUUID().replaceAll("-", "").slice(0, 8);
}
