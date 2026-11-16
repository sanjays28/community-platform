// RFC 9457 problem details (docs/04-specs/api/error-codes.md). The server sends `application/problem+json` with a stable
// `code`; clients translate the message from the code and show the request id under "Details" (Eng 41).
import type { components } from "../generated/schema.ts";

type Problem = components["schemas"]["Problem"];
export type FieldProblem = NonNullable<Problem["errors"]>[number];

/** An error response whose body is a problem document. */
export class ApiProblemError extends Error {
  readonly code: string;
  readonly title: string;
  readonly status: number;
  readonly detail: string | undefined;
  readonly requestId: string;
  readonly errors: FieldProblem[];
  readonly type: string | undefined;
  /** Only with `plt.feature_not_enabled`: the switched-off feature and why. */
  readonly featureKey: string | undefined;
  readonly reason: string | undefined;

  constructor(problem: Problem, response: Response) {
    // The message names the code only: titles and details may be shown to people, request ids belong under "Details".
    super(problem.code);
    this.name = "ApiProblemError";
    this.code = problem.code;
    this.title = problem.title;
    // The HTTP status of the response is the truth: a proxy can rewrite it and leave the body alone.
    this.status = response.status;
    this.detail = problem.detail;
    this.requestId = problem.request_id || response.headers.get("X-Request-Id") || "";
    this.errors = problem.errors ?? [];
    this.type = problem.type;
    this.featureKey = problem.feature_key;
    this.reason = problem.reason;
  }
}

/** An error response that is not a problem document (a proxy error page, a bare string): no code is made up for it. */
export class ApiResponseError extends Error {
  readonly status: number;
  readonly statusText: string;
  readonly requestId: string;

  constructor(response: Response) {
    super(`Unexpected response ${response.status}`);
    this.name = "ApiResponseError";
    this.status = response.status;
    this.statusText = response.statusText;
    this.requestId = response.headers.get("X-Request-Id") ?? "";
  }
}

function isProblem(value: unknown): value is Problem {
  if (typeof value !== "object" || value === null) return false;
  const v = value as Record<string, unknown>;
  return typeof v["code"] === "string" && typeof v["title"] === "string" && typeof v["status"] === "number";
}

/** The data of a result from the generated client, or a thrown ApiProblemError or ApiResponseError. For TanStack Query's queryFn. */
export function unwrap<D, E>(result: { data?: D; error?: E; response: Response }): D {
  if (result.error !== undefined) {
    if (isProblem(result.error)) {
      const problem = result.error;
      throw new ApiProblemError({ ...problem, request_id: problem.request_id ?? "" }, result.response);
    }
    throw new ApiResponseError(result.response);
  }
  return result.data as D;
}
