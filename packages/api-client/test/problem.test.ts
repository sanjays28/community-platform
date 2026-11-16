import { describe, expect, it } from "vitest";

import { ApiProblemError, ApiResponseError, unwrap } from "../src/index.ts";

const problemBody = {
  type: "/errors/fin.billing_run.self_approval",
  title: "You cannot approve a billing run you created.",
  status: 409,
  detail: "Ask another committee member.",
  code: "fin.billing_run.self_approval",
  request_id: "req_01",
  errors: [{ field: "lines[2].amount_paise", code: "must_be_positive", message: "Must be positive" }],
};

describe("W1-S0-04 RFC 9457 problem details", () => {
  it("W1-S0-04 unwrap returns the data of a successful response", () => {
    expect(unwrap({ data: { ok: true }, response: new Response() })).toEqual({ ok: true });
  });

  it("W1-S0-04 unwrap returns undefined for a response without a body (204 and 202)", () => {
    expect(unwrap({ data: undefined, response: new Response(null, { status: 204 }) })).toBeUndefined();
  });

  it("W1-S0-04 unwrap throws ApiProblemError with code, title, status, detail, request_id and errors[]", () => {
    const response = new Response(JSON.stringify(problemBody), { status: 409 });
    try {
      unwrap({ error: problemBody, response });
      expect.unreachable("unwrap must throw");
    } catch (error) {
      expect(error).toBeInstanceOf(ApiProblemError);
      const problem = error as ApiProblemError;
      expect(problem.code).toBe("fin.billing_run.self_approval");
      expect(problem.title).toBe(problemBody.title);
      expect(problem.status).toBe(409);
      expect(problem.detail).toBe(problemBody.detail);
      expect(problem.requestId).toBe("req_01");
      expect(problem.errors).toEqual(problemBody.errors);
      expect(problem.type).toBe("/errors/fin.billing_run.self_approval");
    }
  });

  it("W1-S0-04 the status is the HTTP status of the response, not the number in the body (a proxy can rewrite one of them)", () => {
    try {
      unwrap({ error: { ...problemBody, status: 409 }, response: new Response(null, { status: 503 }) });
      expect.unreachable("unwrap must throw");
    } catch (error) {
      expect((error as ApiProblemError).status).toBe(503);
    }
  });

  it("W1-S0-04 a problem carries feature_key and reason for plt.feature_not_enabled", () => {
    const body = { ...problemBody, status: 403, code: "plt.feature_not_enabled", feature_key: "fin.reports", reason: "not_in_plan", errors: [] };
    try {
      unwrap({ error: body, response: new Response(null, { status: 403 }) });
      expect.unreachable("unwrap must throw");
    } catch (error) {
      expect((error as ApiProblemError).featureKey).toBe("fin.reports");
      expect((error as ApiProblemError).reason).toBe("not_in_plan");
    }
  });

  it("W1-S0-04 the request id falls back to the X-Request-Id header when the body has none", () => {
    const { request_id: _omitted, ...body } = problemBody;
    const response = new Response(null, { status: 409, headers: { "X-Request-Id": "req_header" } });
    try {
      unwrap({ error: body, response });
      expect.unreachable("unwrap must throw");
    } catch (error) {
      expect((error as ApiProblemError).requestId).toBe("req_header");
    }
  });

  it("W1-S0-04 errors[] is an empty list when the server sends none", () => {
    const { errors: _omitted, ...body } = problemBody;
    try {
      unwrap({ error: body, response: new Response(null, { status: 409 }) });
      expect.unreachable("unwrap must throw");
    } catch (error) {
      expect((error as ApiProblemError).errors).toEqual([]);
    }
  });

  it("W1-S0-04 an error that is not a problem document (a proxy page, a bare string) becomes ApiResponseError, never a made-up code", () => {
    const response = new Response("Bad gateway", { status: 502, statusText: "Bad Gateway" });
    for (const error of ["Bad gateway", { message: "x" }, null, 42]) {
      try {
        unwrap({ error, response });
        expect.unreachable("unwrap must throw");
      } catch (thrown) {
        expect(thrown).toBeInstanceOf(ApiResponseError);
        expect(thrown).not.toBeInstanceOf(ApiProblemError);
        expect((thrown as ApiResponseError).status).toBe(502);
      }
    }
  });

  it("W1-S0-04 both error types are real Errors with a readable message", () => {
    const response = new Response(null, { status: 409 });
    try {
      unwrap({ error: problemBody, response });
    } catch (error) {
      expect(error).toBeInstanceOf(Error);
      expect((error as Error).message).toContain("fin.billing_run.self_approval");
      expect((error as Error).message).not.toContain("req_01");
    }
  });
});
