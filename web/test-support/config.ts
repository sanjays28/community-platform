import { randomUUID } from "node:crypto";
import { cpSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";

// Tests run with web/ as the working folder (jsdom does not give import.meta.url a file: scheme).
const REAL_CONFIG_DIR = resolve(process.cwd(), "..", "config");

/** A fresh copy of the real config/ in a temporary folder (never deleted here). */
export function copyConfig(): string {
  const dir = mkdtempSync(join(tmpdir(), "w1-s0-06-web-config-"));
  cpSync(REAL_CONFIG_DIR, dir, { recursive: true });
  return dir;
}

/** Edit one JSON file of a config copy. */
export function edit(dir: string, file: string, change: (data: Record<string, unknown>) => void): void {
  const path = join(dir, file);
  const data = JSON.parse(readFileSync(path, "utf-8"));
  change(data);
  writeFileSync(path, JSON.stringify(data, null, 2));
}

/** A neutral value created at run time, so no product name is ever written in a test. */
export function neutralName(): string {
  return "Name" + randomUUID().replaceAll("-", "").slice(0, 8);
}
