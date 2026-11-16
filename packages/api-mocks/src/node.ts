// The node server for tests (Vitest). Never imported by app code: mocks are never shipped (no service worker, no mock switch yet).
import { setupServer } from "msw/node";

import { createHandlers } from "./handlers.ts";
import type { Overrides } from "./handlers.ts";

/**
 * Options for server.listen(): an unhandled request fails loudly instead of reaching the network.
 * msw 3 renamed the msw 2 option onUnhandledRequest to onUnhandledFrame.
 */
export const STRICT = { onUnhandledFrame: "error" } as const;

export function createMockServer(overrides: Overrides = {}) {
  return setupServer(...createHandlers(overrides));
}
