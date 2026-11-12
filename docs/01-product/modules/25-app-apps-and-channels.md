# 25. Apps and channels (APP)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 25. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

The modules reach people through seven channels. Each channel has a clear job, so that no feature has to be built five times.

## 25.1 Channel overview

| Channel | Who uses it | Role in the product | Technology direction | Wave |
| --- | --- | --- | --- | --- |
| Admin web app | Committee, treasurer, manager, auditor, FM company, platform support | Full-featured work surface: billing, ledger, reports, configuration | Responsive web (Next.js and TypeScript) | W1 |
| Resident web and PWA | Residents | Pay, view dues, raise tickets, read notices without installing anything | Installable web app | W1 |
| WhatsApp | Residents, absentee owners, vendors | Reach, reminders, payment links, simple actions and replies | Business provider behind an interface | W1 |
| Resident native app | Residents | Real-time gate approvals, SOS, biometric login, push, amenity booking | React Native with Expo | W2 to W3 |
| Guard app | Guards, supervisors | Fast entry logging, QR scan, offline mode, patrol, handover | React Native with Expo, offline store | W3 |
| Staff and vendor view | Technicians, housekeeping, vendors | Tasks, proof of work, attendance | Lightweight web or app view | W3 |
| Gate tablet | Gate cabin | Display of approvals, notices and alerts; optional video call | Kiosk mode web or native | W4 |

## 25.2 Channel principles

- **Web first for money and configuration, native for gate and alerts.** Payment, billing and reports are best on a large screen; real-time approvals and SOS need native push and reliability.
- **WhatsApp as a reach layer, not a system of record.** Every action begun in WhatsApp lands in the same workflow as the app, and every message is logged.
- **One API, many clients.** All channels use the same versioned API; no channel has private business rules.
- **Offline where it matters.** Guard and staff apps queue work offline. Resident apps cache read-only data.
- **Low-end devices matter.** Apps must run on budget Android phones with limited storage and slow networks.

## 25.3 Channel requirements

| ID | Requirement | Channel | Pri | Wave |
| --- | --- | --- | --- | --- |
| APP-01 | Mobile-first responsive layouts; admin screens usable on a phone for approvals | Web | P0 | W1 |
| APP-02 | Installable PWA with home-screen prompt, push where supported | Resident PWA | P1 | W1 |
| APP-03 | WhatsApp conversational flows: pay dues, check balance, raise ticket, approve visitor, with menu fallbacks | WhatsApp | P1 | W1 to W2 |
| APP-04 | Native resident app with biometric lock, push, deep links and in-app update prompt | Native | P0 for gate | W3 |
| APP-05 | Guard app with large touch targets, one-hand use, high-contrast mode, local-language labels | Guard | P0 | W3 |
| APP-06 | Guard app local store with sync queue, conflict rules and clear sync status | Guard | P0 | W3 |
| APP-07 | Account switching between societies and roles | All | P1 | W2 |
| APP-08 | App-store listings, release channels and crash reporting | Native | P0 | W3 |
| APP-09 | White-label builds for builder and FM partners | Native | P2 | W4 |
| APP-10 | Accessibility: dynamic text, screen-reader labels, contrast, voice notes for low-literacy users | All | P1 | W2 |
| APP-11 | Kiosk and tablet mode for gate and clubhouse | Tablet | P2 | W4 |
| APP-12 | Smart-TV or lobby display for notices | Display | P2 | W4 |

## 25.4 Channel decisions

The move from PWA-first to native for gate features is described in section 31. The choice between a single React Native codebase and separate resident and guard apps is an open question (section 35): sharing code lowers cost, while separate apps simplify permissions and store listings.
