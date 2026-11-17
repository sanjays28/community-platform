// The node server for tests (Vitest). Never imported by app code: mocks are never shipped (no service worker, no mock switch yet).
import { readFileSync, readdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { setupServer } from "msw/node";

import { datasetFrom } from "./dataset.ts";
import type { Dataset, FixtureFile } from "./dataset.ts";
import { createHandlers } from "./handlers.ts";
import type { HandlerOptions, Overrides } from "./handlers.ts";

/** The committed Sunrise Residency fixtures (make seed-demo). A function, not a constant: importing this module must never touch the file system (the web tests import it under a browser-like environment). */
export const defaultFixturesFolder = (): string => fileURLToPath(new URL("../fixtures/sunrise-residency", import.meta.url));

/** Read a folder of fixture files into a dataset. Tests and demos only; the browser bundle gets its data another way. */
export function loadFixtures(folder: string = defaultFixturesFolder()): Dataset {
  const files: Record<string, FixtureFile> = {};
  for (const name of readdirSync(folder).sort()) {
    if (!name.endsWith(".json") || name === "manifest.json") continue;
    files[name.slice(0, -".json".length)] = JSON.parse(readFileSync(`${folder}/${name}`, "utf-8")) as FixtureFile;
  }
  return datasetFrom(files);
}

/**
 * Options for server.listen(): an unhandled request fails loudly instead of reaching the network.
 * msw 3 renamed the msw 2 option onUnhandledRequest to onUnhandledFrame.
 */
export const STRICT = { onUnhandledFrame: "error" } as const;

export function createMockServer(overrides: Overrides = {}, options: HandlerOptions = {}) {
  return setupServer(...createHandlers(overrides, options));
}
