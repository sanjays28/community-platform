// One MSW handler per operation of the contract, generated data driven (generated/operations.ts and schemas.json).
// Mocks are stateless in this ticket: a write does not change a later read. Fixtures and in-memory state come with S0-05.
import type { OperationId } from "@platform/api-client";
import { HttpResponse, http } from "msw";
import type { HttpHandler, HttpResponseResolver } from "msw";

import { mockOperations } from "../generated/operations.ts";
import schemas from "../generated/schemas.json" with { type: "json" };
import { buildExample } from "./example.ts";
import { getMe } from "./overrides/me.ts";

/** Replace the default response of one operation. Receives the msw resolver info (request, params). */
export type Overrides = Partial<Record<OperationId, HttpResponseResolver>>;

const DEFAULTS: Overrides = { get_me: getMe };

/** A literal path must be tried before a parameter path of the same shape (msw uses the first match). */
const parameterCount = (path: string): number => path.split("/").filter((part) => part.startsWith(":")).length;

export function createHandlers(overrides: Overrides = {}): HttpHandler[] {
  const resolvers: Overrides = { ...DEFAULTS, ...overrides };
  const ordered = [...mockOperations].sort((a, b) => parameterCount(a.path) - parameterCount(b.path));
  return ordered.map((operation) => {
    const method = operation.method.toLowerCase() as "get" | "post" | "put" | "patch" | "delete" | "options" | "head";
    const resolver: HttpResponseResolver =
      resolvers[operation.operationId as OperationId] ??
      (() => {
        if (operation.schema === null) return new HttpResponse(null, { status: operation.status });
        const body = buildExample(operation.schema as object, schemas as Record<string, Record<string, unknown>>) as Record<string, unknown> | null;
        // A list is one page: the example's next_cursor would be a placeholder string.
        if (body && Array.isArray(body["items"]) && "next_cursor" in body) body["next_cursor"] = null;
        return HttpResponse.json(body, { status: operation.status });
      });
    return http[method](`*${operation.path}`, resolver);
  });
}
