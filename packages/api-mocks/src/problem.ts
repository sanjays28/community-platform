// Mock error responses, RFC 9457 (docs/04-specs/api/error-codes.md). Use them with server.use(...) to test an error state.
import { HttpResponse } from "msw";

export interface MockProblemInit {
  status: number;
  /** Stable machine code, module.object.reason. */
  code: string;
  title?: string;
  detail?: string;
  errors?: Array<{ field: string; code: string; message: string }>;
  requestId?: string;
  /** Extra members, for example feature_key and reason. */
  extra?: Record<string, unknown>;
}

export function mockProblem(init: MockProblemInit): Response {
  const requestId = init.requestId ?? "req_mock_0001";
  const body = {
    type: `/errors/${init.code}`, // always the relative form (ADR-0005)
    title: init.title ?? "Mock error",
    status: init.status,
    ...(init.detail === undefined ? {} : { detail: init.detail }),
    code: init.code,
    request_id: requestId,
    errors: init.errors ?? [],
    ...init.extra,
  };
  return HttpResponse.json(body, { status: init.status, headers: { "Content-Type": "application/problem+json", "X-Request-Id": requestId } });
}

/** The feature is switched off for this society (plt.feature_not_enabled, 403). */
export function featureOff(featureKey: string, reason = "not_in_plan"): Response {
  return mockProblem({ status: 403, code: "plt.feature_not_enabled", title: "Not available", extra: { feature_key: featureKey, reason } });
}

/** A money command needs a fresh second-factor code (auth.step_up_required, 403). */
export function stepUpRequired(): Response {
  return mockProblem({ status: 403, code: "auth.step_up_required", title: "Confirm with a fresh code" });
}
