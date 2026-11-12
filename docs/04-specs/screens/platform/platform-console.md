# Platform console (platform staff)

Audience: the founder and future support staff. Access requires a platform role (`support`, `finance` or `admin`, capability matrix "Platform staff roles") and a second factor. Every action is audited, and society admins can see support sessions in their audit log (A-13).

## S-01 Society search

- **Route:** `/platform/societies`. **API:** `get_platform_societies`.
- **Content:** search by name, city, phone of an admin; columns: name, city, status, units, plan, created on, health signals (last billing run, failed messages this week).
- **Rule:** search results show only directory information; opening a society requires S-02.

## S-02 Support session

- **API:** `post_platform_support_grants`.
- **Flow:** choose society, enter reason (required, free text) and duration (15 to 60 minutes). This creates a **request**; the society's admins (holders of `plt.role.manage`) get a notification and an approval card in A-44 with Approve or Decline. Access starts only after approval. During the session the staff member sees the admin app in read-only mode with a red banner and the remaining time. Finance capabilities are never granted (`../../permissions/capability-matrix.md`).
- **Emergency access without prior consent** is not offered in wave 1.

## S-03 Request trace

- **Route:** `/platform/trace`. **API:** `get_platform_requests_request_id_trace`.
- **Input:** a request id from a user's error "Details".
- **Output:** the API request (route, status, duration, user and society ids), related jobs and their attempts, outbox events, messages and deliveries, Sentry link. Personal data shown masked.

## S-04 Platform features (owner)

- **Who:** platform `admin`; `support` sees it read-only. **Route:** `/platform/features`. **API:** `get_platform_features`, `put_platform_features_feature_key`.
- **Content:** catalogue table: feature, module, wave, platform state (on, off, rollout), societies with it on, societies using it in the last 30 days, last change and reason.
- **Actions:** switch a feature for the whole platform: on, off (kill switch), or rollout to an early-access list (pick societies); every switch first shows the impact preview (`post_platform_features_feature_key_preview`: dependent features, communities and people affected), then reason and step-up code. The kill switch takes effect on every server within 2 seconds (feature-control section 10.1). A red "Kill switch" button for features under incident, with a confirmation stating how many societies are affected.
- **Rule:** core is not listed and cannot be switched (ADR-0007).

## S-05 Community features (owner)

- **Who:** platform `admin`; `support` read-only. **Route:** `/platform/societies/:id/features`. **API:** `get_platform_societies_society_id_entitlements`, `put_platform_societies_society_id_features_feature_key`, `delete_platform_societies_society_id_features_feature_key`, `post_platform_societies_society_id_addons`, `post_platform_societies_society_id_addons_addon_id_end`, `put_platform_societies_society_id_community_type`, `post_platform_features_feature_key_bulk`.
- **Content:** community type, plan, add-ons and trials (with end dates), and every feature with its state and source (platform off, rollout, plan, add-on, trial, community type default, default, owner override, committee choice) and any dependency block; change history.
- **Actions:** every change first shows the impact preview (`post_platform_societies_society_id_features_feature_key_preview`; bulk: `post_platform_features_feature_key_bulk_preview`). Override a feature (on or off) with reason, start date and optional end date; remove an override; add or end an add-on or trial (extend a trial by ending and re-adding); change community type with "keep current switches" or "re-apply defaults". **Bulk mode:** from S-01 results, select societies and apply one switch to all (result shows applied and skipped with reasons).
- **Rules:** step-up code for every change; reason required; the society's admins are notified in plain words; money features switching off are scheduled to the next billing period.

## S-06 Community types (owner)

- **Who:** platform `admin` and `support`. **Route:** `/platform/presets`. **API:** `get_platform_presets`.
- **Content:** each community type from `presets.json`: description, unit types, default billing basis, features on and off by default, number of societies. Read-only: presets change by pull request to config.

## S-07 Requests and trials (owner)

- **Who:** platform `admin`. **Route:** `/platform/requests`. **API:** `get_platform_feature_requests`.
- **Content:** feature requests from committees (society, feature, note, date, status) and trials ending in the next 7 days; set status (contacted, granted, declined); "Grant" opens S-05 for that society.

