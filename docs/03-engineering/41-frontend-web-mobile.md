# 41. Web and mobile frontend

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 41. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

## 41.1 Shared rules for every client

| Rule | Detail |
| --- | --- |
| One source of API truth | The backend's OpenAPI file generates `packages/api-client`. Run `make gen-client` after any backend change; CI fails if the generated client is out of date. Never hand-write request or response types |
| Server state | TanStack Query for all API data: query keys include `societyId`; mutations invalidate the matching keys; retries only for safe reads |
| Local state | React state or a small store (Zustand) for UI-only state; never copy server data into a global store |
| Forms | React Hook Form with Zod schemas; show server validation errors (422 details) against the right field |
| Money and dates | Formatting helpers only (`formatPaise(150000)` gives Rs 1,500.00 with Indian grouping; dates in the society's time zone). No `parseFloat` on money |
| Idempotency | Every payment, approval and message-sending mutation sends an `Idempotency-Key` generated when the form opens, so double taps are safe |
| Errors | Map `error.code` to a translated message; show the `request_id` in a "details" toggle for support |
| Permissions | Read the user's capabilities from `/v1/me` per society to hide actions; the server still enforces them |
| Translations | All text from `packages/i18n` catalogues; keys `module.screen.label`; English is the fallback; no hard-coded strings (lint rule) |
| Brand and theme | Product name, logo, domains and support details from `packages/config` (`brand`); colours, fonts, spacing and radius only through tokens generated from `config/platform/theme.json`. Brand names and raw colour values in code fail CI (`brand_lint.py`). See ADR-0005 |
| Accessibility | Labels on every input, focus states, minimum touch target 44 by 44 points, contrast checked in CI with axe |
| Low-end devices | Keep JavaScript bundles small, lazy-load heavy screens (reports, charts), images resized by the backend |

## 41.2 Web app (Next.js)

- **Two experiences, one app:** admin (committee, manager, auditor) and resident, under separate route groups with their own layouts and navigation.
- **Block representatives use the resident experience (decision B7):** a "My blocks" area (R-18 and, when collection coordination is on, R-19) inside the resident route group, shown only when `/v1/me` lists `block_scopes`. There is no reduced admin shell. Block dues pages set `Cache-Control: no-store`, show a watermark with the representative's name, and offer no export, print layout or copy-list control.
- **Rendering:** server components for first load of lists and dashboards; client components for interactive tables, forms and live updates.
- **Auth:** httpOnly cookies set by the backend; middleware redirects signed-out users; the society id in the URL is checked against `/v1/me`. The middleware and hidden buttons are for convenience only; the API is the only security boundary (middleware bypass bugs have happened in Next.js).
- **Sessions and cookies:** web and API are served from one registrable domain (for example `app.` and `api.` of the same domain from `config/platform/brand.json`), so `SameSite=Lax` cookies and the CSRF double-submit token work. The platform console runs on its own host with its own cookie. After sign-in, redirect only to relative paths inside the app.
- **Token refresh:** one refresh at a time across tabs through the Web Locks API (`navigator.locks.request('auth-refresh', ...)`). Waiting tabs retry their request after the lock is released, because the cookie jar already has the new tokens. On 409 `auth.refresh_superseded`, retry the original request once, and only refresh again if that fails; never loop (ADR-0009 section 5).
- **Second factor (ADR-0009):** when `/v1/me` reports `session_state: mfa_pending`, show only the second-factor screen (A-01 step 3) or enrolment (A-48). Step-up dialogs ask for the authenticator code for members who require it.
- **Sensitive data in the browser:** authenticated API responses and pages showing personal or financial data send `Cache-Control: no-store`; nothing personal goes into `localStorage`; downloads open from short-lived links with `Content-Disposition: attachment`.
- **Tables:** one shared data-table component (sorting, filters, column choice, CSV export through the backend) so every list behaves the same.
- **Payment pages:** the resident pay page must work without sign-in from a WhatsApp link carrying a short-lived signed token, load fast on 3G, and hand off to the gateway's hosted checkout. The page never sees card data.
- **Testing:** component tests with Vitest and Testing Library; journey tests with Playwright (section 26 journeys).

## 41.3 Resident mobile app (Expo)

- Tabs: Home (dues, notices, alerts), Pay, Visitors, Helpdesk, More (bookings, directory, documents, settings).
- Push notifications registered on sign-in; tokens sent to `/v1/me/devices`; tapping a notification deep-links to the right screen.
- Visitor approval works from the notification itself (approve or deny actions) without opening the app where the OS allows.
- Releases through EAS Build to the Play Store and App Store; over-the-air updates (EAS Update) for JavaScript-only fixes, with a minimum supported version check forcing an update when an API change requires it.

## 41.4 Guard app (Expo, offline-first)

The guard app must keep the gate working without internet (GATE-19, NFR-02).

| Part | Design |
| --- | --- |
| Local database | SQLite on the device: residents and units (names, unit numbers only), active passes, standing permissions, watchlist, today's expected deliveries |
| Sync down | Full snapshot on shift start, then changes every 30 seconds when online (`GET .../gate/sync?since=<cursor>`) |
| Actions offline | Entry, exit, walk-in log, delivery log, pass scan against local data; each action gets a client-generated id and timestamp |
| Sync up | A queue sends actions in order with their client ids; the server treats the client id as an idempotency key, so retries never duplicate |
| Conflicts | Server wins on reference data (a pass cancelled online beats the local copy); guard actions are never discarded, but entries made with a pass later found cancelled are flagged for the supervisor |
| Status | A clear banner: online, offline with N unsent entries, or sync error |
| Security | Device registered to one gate; data encrypted at rest; remote wipe; auto sign-out at shift end |
| Usability | Large buttons, one-hand use, local-language labels, voice prompts for low-literacy guards, works on 2 GB Android phones |

## 41.5 Real-time updates

- Wave 1: polling every 15 to 30 seconds on screens that need freshness.
- Wave 2 onward: a WebSocket endpoint backed by Redis pub/sub sends small events (`gate.request.created`, `gate.request.decided`, `ticket.updated`); clients then refetch through the normal API. Events never carry personal data.
- Push notifications remain the main channel for residents, because sockets close when the app is in the background.

## 41.6 Design system

- Tokens (colours, spacing, type scale, radius) live in `packages/ui` and feed both Tailwind (web) and the mobile theme, so screens look consistent.
- A component catalogue (Storybook for web) documents each component with its states; AI assistants are told to reuse catalogue components rather than create new ones.
- Every screen has loading, empty, error and permission-denied states designed up front.
