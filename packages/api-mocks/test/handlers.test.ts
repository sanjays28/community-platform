import { describe, expect, it } from "vitest";
import { getResponse } from "msw";

import { operations } from "@platform/api-client";
import { HttpResponse, createHandlers } from "../src/index.ts";
import { contract, paiseValues, problems } from "./helpers.ts";

const concrete = (path: string) => `http://localhost:8000${path.replace(/\{[^}]+\}/g, "abc")}`;
const schemaOf = (operationId: string) => {
  for (const item of Object.values(contract.paths)) {
    for (const op of Object.values(item) as Array<Record<string, unknown>>) {
      if (op["operationId"] === operationId) {
        const responses = op["responses"] as Record<string, { content?: Record<string, { schema: unknown }> }>;
        const status = Object.keys(responses).find((s) => s.startsWith("2")) ?? "";
        return { status: Number(status), schema: responses[status]?.content?.["application/json"]?.schema };
      }
    }
  }
  throw new Error(`no operation ${operationId}`);
};

async function call(handlers: ReturnType<typeof createHandlers>, method: string, path: string) {
  const request = new Request(concrete(path), { method });
  return getResponse(handlers, request);
}

describe("W1-S0-04 generated mock handlers", () => {
  it("W1-S0-04 there is exactly one handler for every operation of the contract", () => {
    expect(createHandlers()).toHaveLength(operations.length);
    // A floor, not an exact count: v1 only ever grows, and removals are caught by the openapi-breaking job.
    expect(operations.length).toBeGreaterThanOrEqual(274);
  });

  it("W1-S0-04 every request is routed to its own operation, including literal paths next to parameter paths", async () => {
    const overrides = Object.fromEntries(operations.map((o) => [o.operationId, () => HttpResponse.json({ operationId: o.operationId })]));
    const handlers = createHandlers(overrides);
    const wrong: string[] = [];
    for (const o of operations) {
      const response = await call(handlers, o.method, o.path);
      const json = (await response?.json()) as { operationId?: string } | undefined;
      if (json?.operationId !== o.operationId) wrong.push(`${o.method} ${o.path} -> ${json?.operationId}`);
    }
    expect(wrong).toEqual([]);
  });

  it("W1-S0-04 the default response has the success status of the contract and a body that validates against its schema", async () => {
    const handlers = createHandlers();
    const bad: string[] = [];
    for (const o of operations) {
      const { status, schema } = schemaOf(o.operationId);
      const response = await call(handlers, o.method, o.path);
      if (response?.status !== status) bad.push(`${o.operationId}: status ${response?.status}, expected ${status}`);
      if (schema) {
        const found = problems(schema, await response?.json());
        if (found.length) bad.push(`${o.operationId}: ${found[0]}`);
      } else if (response && (await response.text()) !== "") bad.push(`${o.operationId}: expected an empty body`);
    }
    expect(bad).toEqual([]);
  });

  it("W1-S0-04 money in every default response is an integer number of paise (guard against floats, strings and bigint)", async () => {
    const handlers = createHandlers();
    let checked = 0;
    for (const o of operations) {
      const response = await call(handlers, o.method, o.path);
      if (!response?.headers.get("content-type")?.includes("json")) continue;
      for (const [where, value] of paiseValues(await response.json())) {
        checked += 1;
        expect(Number.isSafeInteger(value), `${o.operationId} ${where}`).toBe(true);
      }
    }
    expect(checked).toBeGreaterThan(50);
  });

  it("W1-S0-04 a list returns one page: items and next_cursor null", async () => {
    const list = operations.find((o) => o.path === "/v1/me/sessions" && o.method === "GET");
    expect(list).toBeDefined();
    const json = (await (await call(createHandlers(), "GET", list!.path))?.json()) as { items: unknown[]; next_cursor: unknown };
    expect(Array.isArray(json.items)).toBe(true);
    expect(json.next_cursor).toBeNull();
  });

  it("W1-S0-04 an override replaces the default for that operation only", async () => {
    const handlers = createHandlers({ get_me: () => HttpResponse.json({ replaced: true }) });
    expect(await (await call(handlers, "GET", "/v1/me"))?.json()).toEqual({ replaced: true });
    expect((await call(handlers, "GET", "/v1/me/sessions"))?.status).toBe(200);
  });

  it("W1-S0-04 mocks are stateless in this ticket: a write does not change a later read", async () => {
    const handlers = createHandlers();
    const before = await (await call(handlers, "GET", "/v1/me"))?.json();
    await call(handlers, "PATCH", "/v1/me");
    expect(await (await call(handlers, "GET", "/v1/me"))?.json()).toEqual(before);
  });
});

describe("W1-S0-04 the one hand-written realistic response: GET /v1/me", () => {
  it("W1-S0-04 validates against the Me schema and is clearly fictitious (no real name, phone number, email or address)", async () => {
    const response = await call(createHandlers(), "GET", "/v1/me");
    const me = (await response?.json()) as Record<string, unknown>;
    expect(problems(contract.components.schemas["Me"], me)).toEqual([]);
    expect(String(me["email"])).toMatch(/@example\.invalid$/);
    expect(String(me["phone_e164"])).toMatch(/^\+910{9,}\d$/);
    expect(String(me["display_name"])).toMatch(/^Demo /);
    const memberships = me["memberships"] as Array<{ society_name: string; capabilities: string[] }>;
    expect(memberships.length).toBeGreaterThan(0);
    expect(memberships[0]?.society_name).toMatch(/^Demo /);
  });
});
