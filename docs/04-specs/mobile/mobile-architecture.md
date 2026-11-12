# Mobile architecture

Status: Draft. Applies to both apps (ADR-0004). Engineering background: `docs/03-engineering/41-frontend-web-mobile.md`.

## 1. Stack

| Concern | Choice | Notes |
| --- | --- | --- |
| Framework | React Native with Expo (latest SDK at wave start), TypeScript strict | Custom development builds through EAS; Expo Go is not used |
| Navigation | Expo Router (file-based) | Deep links map to routes automatically |
| Server data | TanStack Query with persisted cache (resident: read-only cache of last data) | Same query keys as web |
| Forms | React Hook Form with Zod | Same schemas as web where possible |
| API client | `packages/api-client` generated from OpenAPI | No hand-written calls |
| Secure storage | `expo-secure-store` (Keychain and Keystore) | Refresh token, device id, guard shift data key |
| Local database | `expo-sqlite` with encryption (SQLCipher-enabled build, or field encryption with a key from secure storage) | Guard app only (offline); resident app uses query cache |
| Push | `expo-notifications` with FCM (Android) and APNs (iOS) | Notification categories with action buttons |
| Camera and QR | `expo-camera` barcode scanning | Guard scan must decode in under 1 second |
| Biometrics | `expo-local-authentication` | Optional app lock for residents |
| Payments | The gateway's React Native SDK (UPI intent so residents choose PhonePe, Google Pay, Paytm and others), with an in-app browser fallback to the web checkout | Native module: needs the development build and a config plugin |
| OTA updates | EAS Update with `runtimeVersion` policy `appVersion` | JavaScript and assets only |
| Errors | Sentry React Native | Personal data scrubbing on |
| i18n | `packages/i18n`, device language as default, user choice saved to profile | Kannada first-class |
| Styling | Tokens from `packages/ui` mapped to a React Native theme | Same colours, type scale and spacing as web |

## 2. Project layout

```text
mobile/
  resident/
    app/                (auth)/  (tabs)/home  (tabs)/pay  (tabs)/visitors  (tabs)/helpdesk  (tabs)/more
                        approval/[requestId]  invoice/[id]  ticket/[id]  notice/[id]  pass/[id]
    features/           dues, payments, visitors, helpdesk, notices, bookings, profile
    app.config.ts       ids, permissions text, notification categories, deep link domains
  guard/
    app/                (setup)/register-device  (shift)/start  (gate)/home  scan  walk-in  pending
                        deliveries  staff  inside  incident  handover  patrol  sync  settings
    offline/            schema.ts  repository.ts  sync-engine.ts  conflict-rules.ts
    app.config.ts
packages/
  mobile-core/          auth-session.ts  secure-store.ts  push.ts  deep-links.ts  app-config.ts
                        telemetry.ts  network-status.ts  idempotency.ts
```

## 3. Authentication on mobile

**Resident app:** phone and one-time code (as web). Android can read the code automatically with the SMS User Consent API through a small native module (optional in the first release). The refresh token is stored in secure storage and the access token only in memory. Biometric app lock is optional (resident sets it in More). Step-up for money commands works as on web.

**Guard app:** guards often do not have personal smartphones and gate phones are shared. So:

1. **Device registration:** an admin opens "Gate devices" on the admin web, which shows a one-time QR code; the guard phone scans it and receives a device credential bound to one society and one gate (stored in secure storage). The device can be revoked and wiped from the admin web.
2. **Shift sign-in:** each guard has a 4 to 6 digit PIN set by the supervisor. The guard picks their name and enters the PIN; the device credential plus the PIN start a shift session. Five wrong PINs lock that guard for 15 minutes.
3. **Supervisor override:** some actions (admitting a watchlisted person, deleting an entry) require the supervisor PIN.
4. **Shift end:** automatic sign-out at shift end time, with a handover prompt.

## 4. Push notifications

| Rule | Detail |
| --- | --- |
| Registration | After sign-in, request permission with a clear reason screen first; send the token to `POST /v1/me/devices` with platform, app version and language |
| Payload | Contains an event id, type and deep link only. **No amounts, names of visitors or financial details on the lock screen.** The app fetches details after opening |
| Visitor approval | Category `visitor_request` with actions Approve and Deny. Android: high-priority channel "Visitors at gate" with sound; iOS: time-sensitive interruption level. Action buttons call the API from the background task with the stored session; if that fails, opening the notification shows RA-13 |
| Fallback | If not answered in 20 seconds (society setting), the server sends WhatsApp, then (wave 3) a phone call (BRD GATE-03) |
| Channels (Android) | Visitors at gate (high), Payments and bills (default), Notices (default), Helpdesk (low), Emergency (high, bypasses do-not-disturb where allowed, used only for SOS and emergency notices) |
| Token hygiene | Tokens refreshed on app start; removed on sign-out; server drops tokens that FCM or APNs report invalid |

## 5. Deep links

- Domains: `brand.domains.app` from `config/platform/brand.json` (Android App Links and iOS Universal Links), plus `brand.mobile.deep_link_scheme` as fallback. Both are read by `app.config.ts` at build time (ADR-0005). Choose a scheme that does not contain the product name, so a rename never breaks old links.
- App name, icon, splash and colours come from `packages/config` at build time; changing them needs a new store build, not an over-the-air update.
- Pay links from WhatsApp (`/p/:token`) open the app if installed, otherwise the web pay page (P-03).
- Every push notification and WhatsApp message link maps to one screen; unknown links open Home.

## 6. Payments in the resident app

1. The app requests an order from `post_payment_orders` (the server sets the amount).
2. The gateway SDK opens; on Android, UPI intent lists the installed UPI apps.
3. On return, the app shows "Payment received, awaiting confirmation" and polls the order until the webhook verifies it (same honesty rule as P-04: never "paid" from the client callback alone).
4. If the SDK fails to load, fall back to the web checkout in an in-app browser.

## 7. Offline behaviour

- **Resident app:** shows cached Home, dues, invoices, receipts and notices with an "As of" time when offline. Writes (report a payment, raise a ticket, create a pass) are queued with an idempotency key and sent when back online; the user sees "Will send when online". Payments require being online.
- **Guard app:** full offline operation for gate entries (`guard-offline-sync.md`).

## 8. Performance and size budgets

| Budget | Resident app | Guard app |
| --- | --- | --- |
| Download size (Android) | Under 30 MB | Under 25 MB |
| Cold start to usable on a 2 GB Android phone | Under 3 seconds | Under 2.5 seconds |
| Visitor approval: notification tap to decision sent | Under 2 seconds on 4G | Not applicable |
| QR scan to result | Not applicable | Under 1 second, works in low light with the torch |
| Memory | Under 200 MB | Under 150 MB |
| Battery | No background location; no polling when in background | Sync every 30 seconds only while the app is in the foreground on a charging gate phone; otherwise every 2 minutes |

## 9. Permissions and their explanations (shown before the system prompt)

| Permission | App | Why (text shown) |
| --- | --- | --- |
| Notifications | Both | "To tell you when a visitor is at the gate and when bills or receipts arrive." |
| Camera | Both | Resident: "To photograph payment proof and complaints." Guard: "To scan visitor passes and take visitor photos." |
| Photos | Resident | "To attach a screenshot of your payment or a complaint photo." |
| NFC | Guard | "To scan patrol checkpoints." (wave 3) |
| Contacts | Neither | Not requested. Sharing a pass uses the system share sheet |
| Location | Neither | Not requested |

## 10. Security

- Certificate validation is standard (no custom trust); no secrets in the app bundle; API keys for providers stay on the server.
- Root or jailbreak detection: warn only on the resident app; the guard app refuses to register on rooted devices.
- Screens showing payment details and Open Books bills disable screenshots on Android (`FLAG_SECURE`) where the society enables it.
- Local data: guard database encrypted; resident cache cleared on sign-out.
- Logs: no personal data; Sentry scrubbing.

## 11. Testing

| Layer | Tool | Scope |
| --- | --- | --- |
| Unit and component | Jest and React Native Testing Library | Features, hooks, offline repository, conflict rules |
| Contract | Generated client type checks; MSW for React Native in tests | API usage matches OpenAPI |
| End-to-end | Maestro flows on Android emulator in CI; iOS simulator before store submissions | Sign-in, pay (sandbox), report payment, create and share pass, approve from notification (simulated), guard scan and walk-in, offline then sync |
| Device lab | At least: one 2 GB Android Go phone, one Redmi or Realme budget phone, one Samsung Galaxy A-series, one older iPhone supported by the Expo SDK | Performance budgets and Kannada rendering |

## 12. Release and store

| Item | Rule |
| --- | --- |
| Builds | EAS Build profiles: `development`, `preview` (internal testers), `production` |
| Versioning | Semantic version shown to users; `runtimeVersion` follows the app version so over-the-air updates only reach compatible binaries |
| Over-the-air updates | JavaScript-only fixes and copy changes. Never for changes that need new native modules or new permissions; never skip review: every update goes through the same pull request and checks |
| Minimum version | App calls `GET /v1/app-config` at start: `min_supported_version`, `latest_version`, `maintenance` flag. Below minimum shows the force-update screen (RA-25) |
| Rollout | Google Play internal testing, then closed testing with pilot societies, then staged production rollout (10%, 50%, 100%) with crash-free sessions of at least 99.5% before each step |
| Store declarations | Google Play Data safety form and Apple privacy labels prepared from `docs/07-security-compliance/privacy-dpdp.md`; account deletion path documented (store requirement); demo account and notes for Apple review |
| Signing | EAS-managed credentials; the founder holds recovery access; keystore backup stored securely outside the repo |
| Store listing | English and Kannada screenshots and description; support URL; privacy policy URL |
