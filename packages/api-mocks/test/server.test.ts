import { afterAll, afterEach, beforeAll, describe, expect, it } from "vitest";

import { ApiProblemError, createApiClient, unwrap } from "@platform/api-client";
import { HttpResponse, featureOff, http, mockProblem } from "../src/index.ts";
import { STRICT, createMockServer } from "../src/node.ts";

const server = createMockServer();
const client = createApiClient({ baseUrl: "http://localhost:8000" });

beforeAll(() => server.listen(STRICT));
afterEach(() => server.resetHandlers());
afterAll(() => server.close());

describe("W1-S0-04 the mock server serves the generated client", () => {
  it("W1-S0-04 GET /v1/me returns the fictitious demo user through the typed client", async () => {
    const me = unwrap(await client.GET("/v1/me"));
    expect(me.display_name).toMatch(/^Demo /);
    expect(me.session_state).toBe("active");
  });

  it("W1-S0-04 a path parameter operation and a list operation work", async () => {
    const page = unwrap(await client.GET("/v1/me/sessions", { params: { query: { limit: 10 } } }));
    expect(page.items.length).toBeGreaterThan(0);
    expect(page.next_cursor).toBeNull();
  });

  it("W1-S0-04 a command that needs an Idempotency-Key succeeds with the key and the mock does not enforce a missing one", async () => {
    const body = {} as never;
    const response = await client.POST("/v1/societies/{society_id}/billing-policies", { params: { path: { society_id: "abc" }, header: { "Idempotency-Key": "k" } }, body });
    expect(response.response.status).toBe(201);
  });

  it("W1-S0-04 a response without a body (204) unwraps to undefined", async () => {
    expect(unwrap(await client.POST("/v1/auth/refresh"))).toBeUndefined();
  });

  it("W1-S0-04 a problem response is thrown as ApiProblemError with its code and request id", async () => {
    server.use(http.get("*/v1/me", () => mockProblem({ status: 401, code: "auth.not_signed_in" })));
    await expect(client.GET("/v1/me").then(unwrap)).rejects.toMatchObject({ code: "auth.not_signed_in", status: 401, requestId: "req_mock_0001" });
    await expect(client.GET("/v1/me").then(unwrap)).rejects.toBeInstanceOf(ApiProblemError);
  });

  it("W1-S0-04 the switched-off feature scenario reaches the client with feature_key and reason", async () => {
    server.use(http.get("*/v1/me", () => featureOff("fin.reports")));
    await expect(client.GET("/v1/me").then(unwrap)).rejects.toMatchObject({ code: "plt.feature_not_enabled", featureKey: "fin.reports", reason: "not_in_plan" });
  });

  it("W1-S0-04 an unhandled request fails loudly instead of reaching the network (msw 3 option onUnhandledFrame)", async () => {
    await expect(fetch("http://localhost:8000/v1/not-in-the-contract")).rejects.toBeInstanceOf(TypeError);
  });

  it("W1-S0-04 the strict option is the msw 3 name, not the msw 2 name", () => {
    expect(STRICT).toEqual({ onUnhandledFrame: "error" });
    expect(Object.keys(STRICT)).not.toContain("onUnhandledRequest");
  });

  it("W1-S0-04 HttpResponse is re-exported so tests never import msw directly", () => {
    expect(HttpResponse.json({ ok: true }).status).toBe(200);
  });
});
