# Admin: members, approvals, messages, privacy, plan, profile

## A-12 Members and roles

- **Who:** view `plt.member.read`; manage `plt.role.manage`. **Route:** `/a/:societyId/settings/members`.
- **API:** `get_members`, `get_roles`, `post_roles`, `patch_roles_role_id`, `post_members_membership_id_roles`, `post_role_assignments_assignment_id_end`, `post_role_assignments_assignment_id_activate`, `post_invitations`, `get_recovery_requests`, `post_recovery_requests`, `post_recovery_requests_request_id_approve`, `post_recovery_requests_request_id_cancel`.
- **Members tab:** name, phone, units, roles with dates and status (`pending_mfa`, `pending_activation`, `active`, `ended`); actions: assign role (with optional end date for delegation), confirm activation ("I have spoken to this person and they enrolled their authenticator"; not for your own role), end role, invite.
- **Recovery tab** (holders of `plt.recovery.approve`): open a request for a member (second-factor reset, or roles to a new account after a lost number) with reason and evidence; see the risk (low: authenticator reset; high: roles to a new account), the approvals needed, and for high risk the member attestations needed and received; approve; cooling-off countdown; cancel or object. The subject and every privileged member are notified at each step; for high risk with one or no other officer, every member gets a notice (ADR-0009 section 4).
- **Block representatives tab** (shown when `res.block_admin` is on; holders of `plt.role.manage`): per block, the people who represent it (maximum 3 by default); assign a member to one or more blocks (`post_members_membership_id_roles` with `block_ids`, or `post_role_assignments_assignment_id_blocks` to add or end blocks), end an assignment, see the history. The person must enrol an authenticator and a different role manager confirms them, as for other privileged roles; the screen says "Cannot manage money, settings or other blocks" next to the role. Assigning needs step-up.
- **Roles tab:** system and custom roles with capability checklists grouped by module; money capabilities marked; custom role creation. A custom **block role** offers only the allowlisted capabilities with scope block (the others are not shown; the server refuses them with `plt.block.role_ceiling`).
- **Rules:** a block role is always assigned with at least one block; the representative cannot assign or confirm their own role; cannot remove the last person holding `plt.role.manage` (`plt.member.last_admin`); role changes revoke the member's sessions so new permissions apply immediately; step-up required; assigning, activating or ending a role that requires a second factor notifies every holder of `plt.role.manage`; the money mark on capabilities shows `(M)`, and roles show "Second factor required" when derived.

## A-13 Audit log

- **Who:** `plt.audit.read`. **Route:** `/a/:societyId/settings/audit`. **API:** `get_audit_events`.
- **Columns:** time, actor (and role used), action, object (link), reason, via support session flag. Expand row for before and after values.
- **Filters:** actor, action, object type, date range. Export CSV.

## A-44 Approvals inbox

- **Who:** any signed-in admin. **Route:** `/a/:societyId/approvals`. **API:** `get_approvals_pending`.
- **Content:** everything waiting for this user: support access requests (for role managers; approve or decline), billing runs, expenses, adjustments, manual journals, refunds, payment reversals, opening balances, notices, cash payments above limit. Each row: type, title, amount, requested by, requested on, link.
- **Rules:** items the user created appear in a separate "Waiting on others" tab, never in "Needs my approval". Collection coordination activations appear here for holders of `fin.block_collection.manage` other than the requester (approve or decline).

## A-45 Messages log and usage

- **Who:** `plt.message_log.read`. **Route:** `/a/:societyId/settings/messages`. **API:** `get_messages`, `get_messaging_usage`.
- **Content:** monthly usage (messages, cost, budget, by channel); log of messages with template, recipient (masked), deliveries and status, error; filter by status (failed) and template.

## A-46 Privacy requests and consents

- **Who:** `plt.privacy.manage`. **Route:** `/a/:societyId/settings/privacy`.
- **API:** `get_data_requests`, `post_data_requests_request_id_complete`, `post_data_requests_request_id_refuse`, `post_exports`.
- **Content:** requests with kind, requester, received, due date (red when near), status; complete or refuse with outcome text. Legal retention note for financial records shown on erasure requests. Society data export button (full export, emailed link when ready).

## A-49 Features

- **Who:** `plt.features.manage` (default: president, secretary); everyone with `plt.society.read` can view. **Route:** `/a/:societyId/settings/features`. **API:** `get_entitlements`, `patch_features_feature_key`, `post_addons`, `post_feature_requests`.
- **Content:** three groups. "On for your community" (feature, short description, source in plain words: "in your plan", "added by the platform", "your committee turned this on", trial end date if any); "Available as add-ons" (price per unit per month, "Start 30-day free trial"); "Coming soon" (wave, "Request this"). Features blocked by another show "Needs: Billing". Scheduled changes show "Turns off on 1 December (end of billing period)".
- **Actions:** switch self-service features: first the impact preview (`post_features_feature_key_preview`: what else changes, how many people used it this month, effective date for money features), then a short reason and confirmation (step-up code for money features); start a trial; request a feature. Every action is audited and the other admins are notified.
- **Block features:** `res.block_admin` ("Block administration") shows "Add blocks first" until the society has a block. `fin.block_collection` ("Collection coordination by block representatives") shows "Needs two officers, including the treasurer" and opens **A-05 > Collection coordination** instead of switching directly (`fin.block_collection.use_activation`).
- **Rules:** cannot switch anything not marked self-service; cannot go beyond what the platform and plan allow; switching off hides, never deletes (`../../platform/feature-control.md` section 3).

## A-47 Plan and platform invoices

- **Who:** `plt.subscription.manage`. **Route:** `/a/:societyId/settings/plan`. **API:** `get_subscription`, `get_platform_invoices`.
- **Content:** plan, price per unit, minimum, billable units, status (trial days left, grace), active add-ons and trials with their prices and end dates (link to A-49), invoices list with PDF and pay link.

## A-48 My profile and security

- **Route:** `/a/profile` (also resident). **API:** `get_me`, `patch_me`, `get_me_sessions`, `delete_me_sessions_session_id`, `post_me_mfa_enroll`, `post_me_mfa_confirm`, `post_me_mfa_recovery_codes`.
- **Content:** name, phone (change with code; members who require a second factor also give an authenticator code), email, language; second factor enrolment (authenticator app, 10 recovery codes shown once, regenerate with step-up) for every member whose roles require it (ADR-0009 section 1); sessions and devices with sign-out.
