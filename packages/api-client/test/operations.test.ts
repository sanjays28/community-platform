import { readFileSync } from "node:fs";
import { parse } from "yaml";
import { describe, expect, it } from "vitest";

import { operations } from "../generated/operations.ts";
import { CONTRACT } from "./helpers.ts";

type Op = Record<string, unknown> & { operationId: string; parameters?: Array<{ name: string }> };
const contract = parse(readFileSync(CONTRACT, "utf-8")) as { paths: Record<string, Record<string, Op>> };
const methods = ["get", "put", "post", "patch", "delete"];
const fromContract = Object.entries(contract.paths).flatMap(([path, item]) =>
  methods.filter((method) => item[method]).map((method) => ({ path, method: method.toUpperCase(), op: item[method] as Op })),
);

describe("W1-S0-04 operation table (the x- extensions the generated types do not carry)", () => {
  it("W1-S0-04 has one entry per operation of the contract", () => {
    expect(operations.length).toBe(fromContract.length);
    expect(new Set(operations.map((o) => o.operationId)).size).toBe(operations.length);
  });

  it("W1-S0-04 every entry matches its operation: path, method, capability, scope, step-up, feature, feature mode and requirements", () => {
    const byId = new Map<string, (typeof operations)[number]>(operations.map((o) => [o.operationId, o]));
    for (const { path, method, op } of fromContract) {
      const entry = byId.get(op.operationId);
      expect(entry, op.operationId).toBeDefined();
      expect(entry?.path).toBe(path);
      expect(entry?.method).toBe(method);
      expect(entry?.capability).toBe(op["x-capability"]);
      expect(entry?.scope).toBe(op["x-scope"]);
      expect(entry?.stepUp).toBe(op["x-step-up"] ?? null);
      expect(entry?.feature).toBe(op["x-feature"] ?? null);
      expect(entry?.featureMode).toBe(op["x-feature-mode"] ?? null);
      expect(entry?.requirements).toEqual(op["x-requirements"]);
    }
  });

  it("W1-S0-04 idempotent is true exactly for the operations that declare an Idempotency-Key header", () => {
    const declared = new Set(fromContract.filter(({ op }) => op.parameters?.some((p) => p.name === "Idempotency-Key")).map(({ op }) => op.operationId));
    expect(declared.size).toBeGreaterThanOrEqual(85); // a floor: v1 only grows
    expect(new Set(operations.filter((o) => o.idempotent).map((o) => o.operationId))).toEqual(declared);
  });

  it("W1-S0-04 get_me is the core operation the web proof relies on", () => {
    const me = operations.find((o) => o.operationId === "get_me");
    expect(me).toMatchObject({ method: "GET", path: "/v1/me", capability: "signed_in", scope: "self", feature: null });
  });
});
