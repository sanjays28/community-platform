// W1-S0-04 proof (phase 0 step 7): the web app can call a mocked GET /v1/me through the generated client and render the result.
// A test-only component: no screen, no route, no layout change, no service worker and no mock switch in the app.
import { createApiClient, unwrap } from "@platform/api-client";
import { featureOff, http } from "@platform/api-mocks";
import { STRICT, createMockServer } from "@platform/api-mocks/node";
import { QueryClient, QueryClientProvider, useQuery } from "@tanstack/react-query";
import { cleanup, render, screen } from "@testing-library/react";
import { afterAll, afterEach, beforeAll, describe, expect, it } from "vitest";

const server = createMockServer();
const client = createApiClient({ baseUrl: "http://localhost:8000" });

beforeAll(() => server.listen(STRICT));
afterEach(() => {
  server.resetHandlers();
  cleanup();
});
afterAll(() => server.close());

function WhoAmI() {
  const me = useQuery({ queryKey: ["me"], queryFn: async () => unwrap(await client.GET("/v1/me")) });
  if (me.isPending) return <p>loading</p>;
  if (me.isError) return <p>error {(me.error as { code?: string }).code}</p>;
  return (
    <p>
      {me.data.display_name} / {me.data.memberships[0]?.society_name}
    </p>
  );
}

function renderWithQuery() {
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={queryClient}>
      <WhoAmI />
    </QueryClientProvider>,
  );
}

describe("W1-S0-04 web app against the mocked API", () => {
  it("W1-S0-04 the web app calls the mocked GET /v1/me and renders the result", async () => {
    renderWithQuery();
    expect(screen.getByText("loading")).toBeTruthy();
    expect(await screen.findByText("Demo Resident / Demo Residency")).toBeTruthy();
  });

  it("W1-S0-04 an RFC 9457 error from the API reaches the component with its code", async () => {
    server.use(http.get("*/v1/me", () => featureOff("fin.reports")));
    renderWithQuery();
    expect(await screen.findByText("error plt.feature_not_enabled")).toBeTruthy();
  });
});
