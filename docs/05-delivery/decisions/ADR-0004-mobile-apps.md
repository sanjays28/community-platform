# ADR-0004: Mobile apps: two Expo apps, one shared core, Android first

Status: Accepted (founder to confirm)
Date: 2026-11-12
Resolves: decision D-8 and ADR queue item 12 in `docs/02-business/35-open-questions-decisions.md` and `31-architecture-v2-changes.md`.

## Context

Wave 1 serves residents through the web app (installable PWA) and WhatsApp pay links. That covers money, notices and complaints well, and it suits the first market (RGHCL affordable housing in Bengaluru), where residents mostly use budget Android phones and WhatsApp. Gate features (wave 2 visitor lite, wave 3 full gate) need things a PWA cannot do reliably: instant push with action buttons, background behaviour, camera scanning at speed, and offline storage on the guard's phone.

## Options

| Option | Pros | Cons |
| --- | --- | --- |
| A. One app with a role switch (resident and guard) | One store listing | Guards' shared devices would carry resident features and data; permissions and store review harder; app heavier for guards |
| B. Two apps in one monorepo sharing code | Each app small and focused; guard app can be locked down (kiosk-like, offline); shared code keeps cost low | Two store listings to maintain |
| C. Native Kotlin and Swift | Best performance | Two more languages for a solo frontend founder; slow |
| D. Flutter | Good performance | Second language and ecosystem; cannot share the TypeScript client and UI logic with the web |

## Decision

1. **Option B.** Two Expo (React Native, TypeScript) apps in the monorepo: `mobile/resident` and `mobile/guard`. Shared code lives in packages: `api-client`, `i18n`, `ui` tokens, and a new `packages/mobile-core` (auth, secure storage, push registration, deep links, offline helpers, telemetry).
2. **Timing.** Wave 1: no native app (PWA and WhatsApp). Wave 2: resident app (passes, approvals, push, pay, helpdesk, notices, bookings) and a **guard lite** flow on the web for a shared gate phone. Wave 3: full guard app with offline mode, plus SOS, staff and patrol in both apps.
3. **Android first.** Each release goes to Google Play first; the iOS build follows from the same code once Android is stable in pilots. Both platforms are supported from the start in code; only store submission order differs.
4. **Custom development builds, not Expo Go.** Payment SDKs, encrypted SQLite and some notification features need native modules, so every developer and CI build uses EAS development builds.

## Consequences

- Web pages and mobile screens share API types and business-facing logic; screens are written twice (web and native) but from the same specs.
- The guard app can enforce device binding, shift PINs and remote wipe without affecting residents.
- Two store listings, two privacy declarations and two release trains to run; the release checklist covers both.
