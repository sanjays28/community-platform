# @platform/api-mocks

Mock Service Worker handlers for every operation of the API contract (ADR-0003: the web app is built against mocks first). **Test and demo only: never shipped.**

```
make gen-client            # regenerates this package and packages/api-client; commit the result
pnpm --filter @platform/api-mocks run generate [--contract FILE] [--out DIR]
```

CI regenerates both packages and fails if the committed files differ (job `gen-client`).

## How it works

- `scripts/generate.ts` reads the contract and writes `generated/operations.ts` (one row per operation: path in msw syntax, the first 2xx status, the response schema) and `generated/schemas.json` (the component schemas).
- `src/handlers.ts` turns each row into one `http.<method>("*<path>")` handler. The host is a wildcard, so any base URL works. A literal path is tried before a parameter path.
- `src/example.ts` builds the default body from the schema, with no randomness: first enum value, integers at their minimum, fixed dates and UUID, one array element, cycles cut after two repeats. The contract has no examples, so this is placeholder data; realistic data comes from the S0-05 fixtures.
- A list returns one page: `items` and `next_cursor: null`.
- The generator refuses what it cannot mock instead of skipping it: a `trace` operation (msw has no TRACE handler), a duplicate `operationId` and an operation without a 2xx response. The example builder does not handle `allOf` or `additionalProperties` maps (the contract has none; the test that validates every default response against its schema will catch the first one that appears).
- `GET /v1/me` is the one hand-written response (`src/overrides/me.ts`). Every value is fictitious: `Demo Resident`, `+910000000001`, `demo.resident@example.invalid`, `Demo Residency`.
- Mocks are **stateless**: a write does not change a later read. In-memory state for demos comes with the screen tickets (seed-and-demo-data.md section 5).

## Demo data

`make seed-demo` generates the Sunrise Residency fixtures in `fixtures/` (deterministic, fictitious, validated against the contract). See `fixtures/README.md` for what is in them and every demo choice. `createHandlers({}, { dataset: loadFixtures() })` (`loadFixtures` is in `@platform/api-mocks/node`) serves them for reads: lists with `limit` (default 50, at most 200) and `cursor` paging, a few exact-match filters, details by id, `GET /v1/me`, settings, dashboard and finance summary. A society id other than the demo society is `404 common.not_found`. Writes stay placeholders and change nothing. Not served from fixtures yet (placeholder data remains): reports, the account ledger, the unit statement, run results and diffs, reminders, block collection, audit events and messaging. Without a dataset the handlers behave as described above.

## Use in a test

```ts
import { createApiClient, unwrap } from "@platform/api-client";
import { featureOff, http } from "@platform/api-mocks";
import { STRICT, createMockServer } from "@platform/api-mocks/node";

const server = createMockServer();
beforeAll(() => server.listen(STRICT));
afterEach(() => server.resetHandlers());
afterAll(() => server.close());

server.use(http.get("*/v1/me", () => featureOff("fin.reports"))); // an error state
```

`mockProblem`, `featureOff` and `stepUpRequired` return RFC 9457 responses (relative `type`, `request_id` in the body and in `X-Request-Id`). The mock does **not** enforce a missing `Idempotency-Key`: the server's answer for that case is not in the specs yet.

## Two things learned in the W1-S0-04 spike

1. **msw 3 renamed an option.** `server.listen({ onUnhandledRequest })` of msw 2 is `onUnhandledFrame` in msw 3 (`"bypass"`, `"warn"` or `"error"`); the old name is a type error. `STRICT` is `{ onUnhandledFrame: "error" }`, so a request without a handler fails instead of reaching the network. A test checks it.
2. **The client must look `fetch` up on every call**, because msw patches `fetch` when the server starts. `@platform/api-client` does; see its README.

## No service worker, no mock switch

There is no `mockServiceWorker.js` and no mock-mode switch in the web app. Both wait for the first screen ticket. CI fails if a `mockServiceWorker` file appears under any `public` folder, if app code under `web/` or `mobile/` imports the mocks or `msw`, or if either is a non-dev dependency of an app (`tools/ci/check_no_mock_service_worker.py`).

## Dependencies and why

| Package | Kind | Reason |
| --- | --- | --- |
| `msw` 3.0.4 | runtime | The mock server (ADR-0003). Pinned exactly; 3.0.5 and 3.0.6 were under 7 days old. |
| `yaml` 2.9.1 | dev | Reads the contract in the generator. |
| `ajv`, `ajv-formats` | dev | Tests validate every default response against its schema. Same versions as `@platform/config`; no new package in the lockfile. |
