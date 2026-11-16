import { describe, expect, it } from "vitest";

import { featureOff, mockProblem, stepUpRequired } from "../src/index.ts";
import { contract, problems } from "./helpers.ts";

const problemSchema = contract.components.schemas["Problem"];

async function body(response: Response) {
  return (await response.json()) as Record<string, unknown>;
}

describe("W1-S0-04 mock problem responses (RFC 9457)", () => {
  it("W1-S0-04 mockProblem is application/problem+json with the request id in the body and the X-Request-Id header", async () => {
    const response = mockProblem({ status: 409, code: "fin.billing_run.self_approval" });
    expect(response.status).toBe(409);
    expect(response.headers.get("content-type")).toContain("application/problem+json");
    const json = await body(response);
    expect(response.headers.get("X-Request-Id")).toBe(json["request_id"]);
    expect(json["code"]).toBe("fin.billing_run.self_approval");
    expect(json["errors"]).toEqual([]);
  });

  it("W1-S0-04 the type is the relative URI /errors/{code}, never an absolute URL (ADR-0005)", async () => {
    const json = await body(mockProblem({ status: 404, code: "common.not_found" }));
    expect(json["type"]).toBe("/errors/common.not_found");
    expect(String(json["type"])).not.toMatch(/^[a-z]+:/i);
  });

  it("W1-S0-04 every mock problem validates against the Problem schema of the contract", async () => {
    const samples = [
      mockProblem({ status: 422, code: "common.validation_failed", errors: [{ field: "lines[2].amount_paise", code: "must_be_positive", message: "Must be positive" }] }),
      featureOff("fin.reports"),
      stepUpRequired(),
    ];
    for (const response of samples) expect(problems(problemSchema, await body(response))).toEqual([]);
  });

  it("W1-S0-04 featureOff returns plt.feature_not_enabled with the feature key and a reason", async () => {
    const response = featureOff("fin.reports", "owner_off");
    expect(response.status).toBe(403);
    expect(await body(response)).toMatchObject({ code: "plt.feature_not_enabled", feature_key: "fin.reports", reason: "owner_off" });
  });

  it("W1-S0-04 stepUpRequired returns auth.step_up_required with status 403", async () => {
    const response = stepUpRequired();
    expect(response.status).toBe(403);
    expect(await body(response)).toMatchObject({ code: "auth.step_up_required" });
  });
});
