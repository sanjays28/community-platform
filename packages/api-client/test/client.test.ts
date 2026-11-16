import { afterEach, describe, expect, expectTypeOf, it, vi } from "vitest";

import type { components } from "../generated/schema.ts";
import { createApiClient, newIdempotencyKey } from "../src/index.ts";

const me = { user_id: "u", display_name: "Test Person" };
const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json" } });

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("W1-S0-04 api client factory", () => {
  it("W1-S0-04 the client binds fetch lazily: a fetch installed after the client was created is used (MSW patches fetch after import)", async () => {
    const client = createApiClient({ baseUrl: "http://localhost:8000" });
    const stub = vi.fn(async (_request: Request) => json(me));
    vi.stubGlobal("fetch", stub);
    const { data } = await client.GET("/v1/me");
    expect(stub).toHaveBeenCalledTimes(1);
    expect((data as { display_name?: string } | undefined)?.display_name).toBe("Test Person");
  });

  it("W1-S0-04 requests send the session cookie (credentials include)", async () => {
    const stub = vi.fn(async (request: Request) => json({ credentials: request.credentials }));
    const client = createApiClient({ baseUrl: "http://localhost:8000", fetch: stub });
    await client.GET("/v1/me");
    expect(stub.mock.calls[0]?.[0].credentials).toBe("include");
  });

  it("W1-S0-04 the base URL is explicit and used as given", async () => {
    const stub = vi.fn(async (_request: Request) => json(me));
    const client = createApiClient({ baseUrl: "http://127.0.0.1:9", fetch: stub });
    await client.GET("/v1/me");
    expect(stub.mock.calls[0]?.[0].url).toBe("http://127.0.0.1:9/v1/me");
  });

  it("W1-S0-04 a custom fetch can be injected", async () => {
    const custom = vi.fn(async () => json(me));
    const client = createApiClient({ baseUrl: "http://localhost:8000", fetch: custom });
    await client.GET("/v1/me");
    expect(custom).toHaveBeenCalledTimes(1);
  });

  it("W1-S0-04 the Idempotency-Key header is required by type on a money or messaging command, and sent when given", async () => {
    const stub = vi.fn(async (_request: Request) => json({}, 201));
    const client = createApiClient({ baseUrl: "http://localhost:8000", fetch: stub });
    const body = {} as components["schemas"]["BillingPolicyCreate"];
    const key = newIdempotencyKey();
    await client.POST("/v1/societies/{society_id}/billing-policies", { params: { path: { society_id: "s" }, header: { "Idempotency-Key": key } }, body });
    expect(stub.mock.calls[0]?.[0].headers.get("Idempotency-Key")).toBe(key);
    // The next call does not compile without the key; at run time nothing adds one behind your back (Eng 41: the key is made when the form opens).
    await client.POST("/v1/societies/{society_id}/billing-policies", {
      // @ts-expect-error the Idempotency-Key header is required by the contract
      params: { path: { society_id: "s" } },
      body,
    });
    expect(stub.mock.calls[1]?.[0].headers.get("Idempotency-Key")).toBeNull();
  });
});

describe("W1-S0-04 money is an integer number of paise", () => {
  it("W1-S0-04 generated *_paise fields are typed number (no bigint, no string)", () => {
    expectTypeOf<components["schemas"]["SocietySettings"]["auto_verify_limit_paise"]>().toEqualTypeOf<number>();
  });
});
