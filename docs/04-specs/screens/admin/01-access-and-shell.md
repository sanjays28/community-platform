# Admin: access, shell and home

## A-01 Sign in

- **Purpose:** sign in with a phone number and a one-time code. Shared with residents (P-01); after sign-in the user lands on the admin or resident app depending on roles.
- **Who:** anyone. **Route:** `/login`.
- **API:** `post_auth_otp_request`, `post_auth_otp_verify`, `get_me`.

**Layout:** centred card with logo, language switcher (English, Kannada at launch), phone field with fixed `+91`, "Send code" button. Step 2: six-digit code boxes, "Verify", "Resend in 30 s", "Change number", channel choice (SMS or WhatsApp). Step 3 (only when `/me` returns `session_state: mfa_pending`): "Enter the code from your authenticator app", six-digit boxes, "Use a recovery code instead" link, "Lost your authenticator?" help that explains who can approve a reset (ADR-0009 section 4).

**Rules:**

- Phone: 10 digits starting 6 to 9; stored as E.164.
- Resend disabled until `resend_after_seconds`; after 5 failed codes show `auth.otp_rate_limited` message with the wait time.
- After verify: if the user holds roles in one society, go to its home; if several, show the society chooser; if none, go to "Join a society" (R-02) or "Create a society" (A-04).
- Users who hold both an admin role and a resident role land on the admin home, with a "Resident view" link in the profile menu.
- Users whose role requires a second factor and who have enrolled must pass step 3 (`post_auth_mfa_verify`) before anything else; 5 wrong codes in 15 minutes end the attempt, 10 in a day lock the second factor (`auth.mfa_locked`) and notify the society's officers.
- Users whose role requires a second factor and who have not enrolled are sent to A-48 to enrol, in the same pending session, within 10 minutes of the phone code. Their privileged roles stay pending until an officer confirms activation (A-12). Until then they see the resident view only, if they have one.

**Acceptance:**

1. A valid code signs in and lands on the correct home within 2 seconds on 4G.
2. Wrong code shows the error under the boxes and keeps the entered number.
3. Signed-in users opening `/login` are redirected home.
4a. A treasurer with an authenticator cannot reach any admin page or API with only the phone code (AT-PLT-17).
4. Works with Kannada selected; all text translated.

## A-02 App shell

- **Purpose:** consistent frame for all admin pages.
- **API:** `get_me`, `get_approvals_pending` (count), global search uses `get_units` (`q`), `get_people` (`q`), `get_invoices` (`q`).

**Layout:**

| Area | Content |
| --- | --- |
| Top bar | Society switcher (name and role), global search (unit no, person name, invoice or receipt number), approvals icon with count (A-44), language, profile menu (profile A-48, sign out) |
| Sidebar | Navigation from `../../design/information-architecture.md` section 2, filtered by capabilities; collapsible groups; active item highlighted |
| Banner slot | Society status banners: trial days left, grace period, suspended (read-only), support session active ("{{brand.short_name}} support is viewing this society until 15:40") |
| Content | Page header, page body |

**Rules:**

- Pages the user cannot access are not shown; a direct URL shows the permission-denied state, not an error.
- Switching society reloads all data and keeps the user on the same page type if they have access there, otherwise Home.
- Global search shows at most 5 results per type with "See all".
- Suspended societies: every create or command button is disabled with a tooltip; exports still work.

**Acceptance:**

1. A treasurer sees Billing, Collections, Expenses and Accounts; a secretary without finance capabilities does not see Billing or Collections.
2. The approvals count matches A-44.
3. Below 1024 px the sidebar becomes a drawer and every page remains usable.

## A-03 Home dashboard

- **Purpose:** in one screen, tell the committee how money, issues and tasks stand, and what needs action today.
- **Who:** `anl.dashboard.read`. **Route:** `/a/:societyId`.
- **API:** `get_dashboard`, `get_setup_checklist` (when incomplete), `get_approvals_pending`.

**Layout (desktop, three columns; phone, single column in this order):**

1. **Needs your attention** (only items the user can act on): pending approvals, payment claims awaiting verification, unidentified credits with oldest age, tickets breaching SLA, failed messages, period ready to close. Each row links to the page.
2. **Money this month:** StatTiles for Billed, Collected, Outstanding (total), Collection rate (percent), Units overdue; a 6-month bar chart of billed versus collected (`collection_trend`).
3. **Helpdesk:** open tickets, overdue, resolved this month.
4. **Alerts:** from `unread_alerts` (for example invariant failure is shown to treasurer and president as critical).
5. **Setup checklist** card at the top while `percent_complete` is below 100.

**Rules:**

- Figures are as of `as_of` (shown, for example "As of 12 Nov, 09:30").
- Collection rate = collected / billed for the current month, in basis points; shown with one decimal.
- Each tile links to the filtered list behind it (for example Units overdue opens A-28).
- Residents never reach this page; they go to R-03.

**Acceptance:**

1. Tile values equal the sums from the linked lists for the same date.
2. With no billing yet, money tiles show the empty state "No bills yet. Create your first billing run" with a link to A-18.
3. Loads in under 3 seconds for a 3,000-unit society (NFR-03).
