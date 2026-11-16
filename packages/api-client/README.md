# @platform/api-client

The only way web and mobile call the API (ADR-0003, Eng 41). Types are generated from `docs/04-specs/api/openapi.yaml`; never hand-write a request or response type.

```
make gen-client            # regenerates this package and packages/api-mocks; commit the result
pnpm --filter @platform/api-client run generate [--contract FILE] [--out DIR]
```

CI regenerates both packages and fails if the committed files differ (job `gen-client`), so a contract change without regeneration cannot merge.

## What is here

| Path | What |
| --- | --- |
| `generated/schema.ts` | Types for every path and schema (`openapi-typescript`). Generated, committed. |
| `generated/operations.ts` | One row per operation with the `x-` extensions the types do not carry: capability, scope, step-up, feature, feature mode, requirements, and whether an `Idempotency-Key` is required. Generated, committed. |
| `src/client.ts` | `createApiClient({ baseUrl })` on top of `openapi-fetch`. |
| `src/problem.ts` | `unwrap()` and the two error classes. |
| `src/idempotency.ts`, `src/money.ts` | `newIdempotencyKey()`, `isPaise()`. |

## Rules the client follows

- **Money is an integer number of paise** (ADR-0001). The contract's `int64` fields are TypeScript `number`: JSON has no bigint, and a safe integer reaches 9,007,199,254,740,991 paise (about Rs 90 trillion). No floats, no `parseFloat`. `isPaise()` is the guard used by tests; the client does not check responses at run time (a value above 2^53 would be rounded by `JSON.parse` first), which is acceptable for paise.
- **Idempotency-Key.** The 85 operations that need one require it by type: a call without it does not compile. The client never adds a key behind your back; make one with `newIdempotencyKey()` when the form opens, so a double tap or a retry reuses it (Eng 41). It uses `crypto.randomUUID()` and falls back to `crypto.getRandomValues()` where that is missing (plain-HTTP pages, older WebViews); with neither it throws, because a weak key would make two commands look alike. Hermes (mobile, waves 2 and 3) needs a crypto polyfill.
- **Errors are RFC 9457 problem details.** `unwrap(await client.GET(...))` returns the data, or throws `ApiProblemError` (`code`, `title`, `status` (the HTTP status of the response, not the number in the body), `detail`, `requestId`, `errors[]`, and `featureKey` and `reason` for `plt.feature_not_enabled`). Anything that is not a problem document (a proxy page) throws `ApiResponseError`; no error code is invented for it. Translate the message from `code`.
- **Pagination** is the contract's: `cursor` and `limit` query parameters and `{ items, next_cursor }` responses. There is no wrapper yet.
- **`x-feature`, `x-scope`, `x-step-up`** are read from `operations`. The server enforces them; the client only knows about them.
- **The base URL is explicit.** Where the web app finds the API is decided with its first screen.

## Two things learned in the W1-S0-04 spike

1. **`openapi-fetch` keeps the `fetch` that existed when the client was created.** A mock server that patches `fetch` later (MSW does, on `server.listen()`) would then be bypassed and the real network used. `createApiClient` therefore passes `(request) => globalThis.fetch(request)`, which looks `fetch` up on every call. A test fails without it.
2. **Peer warning, accepted.** `openapi-typescript` 7.13.0 declares `typescript ^5.x` and this repo uses TypeScript 6.0.3. `pnpm install` prints an unmet-peer warning and succeeds. Generation and type checking were verified with TypeScript 6.0.3. No override and no second TypeScript.

## Dependencies and why

| Package | Kind | Reason |
| --- | --- | --- |
| `openapi-fetch` 0.17.0 | runtime | Typed fetch client for the generated types (phase 0 step 7). |
| `openapi-typescript` 7.13.0 | dev | Generates `schema.ts` from the contract. |
| `yaml` 2.9.1 | dev | Reads the contract for `operations.ts` (and in the mock generator). |
