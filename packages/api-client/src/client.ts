// The one way to call the API. Types come from the contract (generated/schema.ts); never hand-write request or response types.
import createClient, { type Client } from "openapi-fetch";

import type { paths } from "../generated/schema.ts";

export type ApiClient = Client<paths>;

export interface ApiClientOptions {
  /** The API origin. Required: where the web app finds it is decided with its first screen (the client never guesses). */
  baseUrl: string;
  /** For tests and special runtimes. By default the global fetch is looked up on every call. */
  fetch?: (request: Request) => Promise<Response>;
}

export function createApiClient(options: ApiClientOptions): ApiClient {
  return createClient<paths>({
    baseUrl: options.baseUrl,
    // The session is an httpOnly cookie (Eng 41).
    credentials: "include",
    // Looked up on every call, not once at creation: openapi-fetch otherwise keeps the fetch that existed when the client was made,
    // so a mock server that patches fetch later (MSW) would be bypassed and the real network would be hit.
    fetch: options.fetch ?? ((request) => globalThis.fetch(request)),
  });
}
