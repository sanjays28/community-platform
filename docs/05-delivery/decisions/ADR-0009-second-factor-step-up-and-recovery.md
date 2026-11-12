# ADR-0009: Second factor, step-up and account recovery

Status: **Accepted** (founder decisions FD-1 and FD-4, 12 November 2026; MFA scope confirmed by the founder as D-16; refresh-token handling and recovery corrected after the targeted review the same day, pending the founder's confirmation in D-17). Related: NFR-10, PLT-01, PLT-04, RES-16; `docs/03-engineering/39-backend-conventions.md` 39.2; `docs/04-specs/permissions/capability-matrix.md`; threat model T3, T4, T25. Background: `docs/09-discussions/2026-11-12-pre-bootstrap-security-audit.md` (SR-01, SR-02, SR-13, SR-22, SR-23, SR-34).

> This ADR is a design. Nothing here is implemented until W1-S5-03 and its acceptance tests pass.

## Context

The documents asked privileged members to enrol an authenticator app, but no sign-in step, step-up, flow or API operation ever checked it. Every check used a code sent to the phone, which a SIM swap defeats. Three documents also gave three different answers to "who needs a second factor": NFR-10, the capability matrix and threat T3. Recovery from a lost authenticator, or from a society with no remaining administrator, was undefined.

## Decision

### 1. Who must use a second factor (resolves the three conflicting definitions)

A member **requires a second factor** if any of their active roles in any society holds a capability with scope `all` or `block` (ADR-0010) that is **not** in the resident baseline:

- `plt.society.read`
- `res.directory.read`
- `fin.open_books.read`
- `com.notice.read`
- `com.poll.read`

Capabilities held only as `O` (own records) never require it. Every block representative requires it (a block role cannot be saved with `requires_mfa` false; decision B2 of ADR-0010). Every platform staff role (`support`, `finance`, `admin`) always requires it.

Effect on the default roles:

| Second factor | Roles |
| --- | --- |
| Required | President, secretary, treasurer, manager, committee member, auditor, platform staff |
| Not required | Resident owner, tenant |

This is the wording of NFR-10 ("committee and platform staff") made precise. It also satisfies FD-1: residents keep phone codes unless their privileges require more.

**Founder decision D-16 (12 November 2026)** confirms this exact list. Authenticator MFA is mandatory for presidents, secretaries, treasurers, managers, committee members, auditors, platform staff, and custom roles holding equivalent privileged capabilities. Ordinary resident owners and tenants continue with phone codes unless additional privileges require MFA.

`plt_role.requires_mfa` is derived by the service from the role's capabilities and is never set by a client. A custom role that gains a non-baseline capability with scope `all` becomes `requires_mfa` automatically.

### 2. Sign-in

1. **First factor:** phone one-time code (SMS or WhatsApp), as today. Where email and password are enabled for committee members and auditors (PLT-01), the password is also only a first factor.
2. **When the user requires a second factor:** the session starts in state `mfa_pending`. In that state the client may call only `POST /auth/mfa/verify`, `POST /auth/logout` and the enrolment operations allowed by item 4.
3. **`POST /auth/mfa/verify`** accepts one of two things:
   - an authenticator code: TOTP, RFC 6238, 6 digits, 30-second step, one step of clock drift, and a code is rejected if its time step was already used;
   - one unused recovery code.

   On success the session becomes `active` and records `mfa_at`.
4. **No enrolment yet:** a user who requires a second factor but has not enrolled must enrol in the same `mfa_pending` session, within 10 minutes of the phone code. Their privileged roles stay `pending_mfa` until they finish (item 5).
5. **Activation of a privileged role** has two steps, because a fresh enrolment proves only control of the phone:
   1. The person enrols.
   2. An existing holder of `plt.role.manage`, other than that person, confirms the activation. The rule says "confirm you have spoken to this person".

   All privileged members receive a notification. One case needs no confirmation: the person who creates the society becomes president at once, because there is nobody to confirm.
6. **Failures:** 5 failed second-factor attempts in 15 minutes lock that session. 10 in a day lock the second factor until recovery (section 4), and all privileged members are notified.

### 3. Step-up

- **Members who require a second factor** step up with an authenticator code. No phone code is sent to them for step-up. `POST /auth/step-up/request` returns a challenge with `method: totp`.
- **Window:** a step-up is valid for 15 minutes on that session (`plt_session.step_up_at`), as today.
- **Exceptions:** these actions always need a code for that action, whatever the window:
  - a full data export;
  - adding or changing a bank account or UPI ID;
  - approving a recovery;
  - regenerating recovery codes;
  - platform-wide switches.
- **Which operations need step-up:** the contract marks them with `x-step-up: true`. That is generated from the list in `capability-matrix.md` ("Multi-factor and step-up"). AT-PLT-05 is generated from it.
- **Members who do not require a second factor** have no capabilities that need step-up.

### 4. Recovery (FD-4; hardened after the targeted review of 12 November 2026)

#### 4.1 Two levels of risk

| Kind | What it does | Worst case if abused |
| --- | --- | --- |
| `mfa_reset` (**low risk**) | Removes the authenticator of a person who keeps their phone and account | Denial of service: the attacker still needs the victim's phone to sign in, and the victim re-enrols |
| `role_transfer` and `admin_restore` (**high risk**) | A different account, with a different phone, receives privileged roles | Account and society takeover |

#### 4.2 Paths

N is the number of active holders of `plt.recovery.approve` (president, secretary, treasurer by default), excluding the subject. Required member attestations are defined in 4.3.

| Situation | Low risk | High risk | Cooling-off |
| --- | --- | --- | --- |
| The person still has a recovery code | Self-service; officers notified | n/a | None |
| N is 2 or more | Two different approving officers (the opener counts as one) | Two different approving officers. Officers holding `plt.role.manage` can already assign roles, so recovery adds no power they lack | Low 24 hours, high 72 hours |
| N is exactly 1 | That officer plus platform identity verification | That officer, plus platform identity verification, plus member attestations | 72 hours |
| N is 0 | Platform identity verification plus evidence | Platform identity verification, plus evidence, plus member attestations | Low 72 hours, high 7 days |
| N is 0 and the society has fewer eligible attesters than required | n/a | **Small-society fallback:** platform identity verification plus two independent documents, one of them issued outside the society (a Registrar record or a bank letter naming the office-bearers) | 7 days |

After a high-risk recovery completes, these are blocked for a period:

- bank or UPI changes, refunds, expense payments and exports;
- for 72 hours when N is 1 or more, 7 days when N is 0, and 14 days under the small-society fallback.

#### 4.3 Member attestations (the control that documents cannot replace)

1. **Who can attest:**
   - a member who holds an owner or co-owner membership of a unit, and was a member at least 30 days before the request;
   - whose phone has not changed in those 30 days;
   - who is not the subject, the requester, or the new account.

   They attest from their own signed-in session ("I know <name> holds the office of <role> in our society").
2. **How many:** one attestation per unit. The number required is 3 or 10% of the units, whichever is greater, capped at 10.
3. **Records:** attestations are append-only (`plt_recovery_attestation`) and audited. After completion, every officer can see who attested.

#### 4.4 Evidence, identity and requests

1. **Documents** (resolutions, minutes, registration papers) support a case but never complete one alone, because they can be forged.
2. **Identity:** a video call with a government identity document. The name must match the society's member records **as they stood at least 30 days before the request** (from the audit history). Records edited in the last 30 days are not trusted for matching.
3. **The society's registered email** may *start* a request. It never counts as evidence or approval. Notices go to every channel on file, not only email.
4. **Request limits:**
   - one open request per subject (database index);
   - requests expire after 7 days;
   - the requester is named and audited;
   - a requester with 2 rejected or expired requests in 30 days cannot open another for 30 days, and officers are alerted.

#### 4.5 Limits on the platform

1. **The platform can verify and approve, but cannot complete a recovery.** A database policy stops `app_platform` from setting `completed` (ADR-0008 section 7). Completion is a job in the society's context. It checks the approvals, the attestations, the elapsed cooling-off, and that nothing was cancelled or objected to.
2. **Every platform action** needs:
   - an authenticator code for that action;
   - a reason;
   - the evidence attached.

   It is written to the society's audit log and to central logs kept 180 days, which the founder cannot delete without break-glass.
3. **A sole platform admin cannot take over a society.** While the founder is the only platform admin, high-risk recoveries still need member attestations (or the small-society fallback with outside documents). Once there are two admins, the second admin's approval is also required.
4. **Monthly review:** all recoveries are reviewed (founder; later the second admin) and listed in the support playbook record.

#### 4.6 Cancellation, objection and notification

1. **Cancellation:** the subject can cancel any request about them; that ends it.
2. **Objection:** a privileged member or an eligible attester can object; that sends the case to platform review. An attacker who is an officer can therefore delay a legitimate recovery, but not end it.
3. **Notifications go out when a request is:**
   - opened;
   - approved (each approval);
   - put into cooling-off;
   - completed.

   They go to the subject on every channel on file and to all privileged members. For high risk with N of 1 or less, a notice also goes to every member.
4. **What a reset does:** it removes the authenticator and the recovery codes, revokes all sessions, and puts privileged roles back to `pending_mfa`. Activation then follows section 2, item 5. When N is 0, the platform confirms the activation, and only after the attestations are complete.
5. **Lost phone number:** changing the number while the person still controls the old one is unchanged (A-48, a code to the new number; members who require a second factor also give an authenticator code). Recovery after **losing** the number stays in wave 2 (RES-16, unchanged). In wave 1 the person signs up with the new number and their roles move to the new account as a `role_transfer` (high risk). A society never becomes permanently unrecoverable: the N = 0 path, or the small-society fallback, always exists.
6. **Last-admin guard:** `plt.member.last_admin` stays.

#### 4.7 Threat model of recovery

| Threat | Attack | Controls | Remaining risk |
| --- | --- | --- | --- |
| Forged society or committee documents | An outsider forges a resolution naming themselves as secretary and asks for `admin_restore` | Documents never suffice (4.4.1); member attestations from owners of different units with membership older than 30 days; identity matched to records as they were 30 days earlier; 7-day cooling-off; notice to every member | Forgery combined with several colluding long-standing owners; made visible to all members |
| Compromised registered email | The attacker controls the society's email and starts a case | Email only starts a case (4.4.3); attestations, identity check and notices on every channel still required | Nuisance requests; rate-limited |
| Malicious recovery requests | Repeated requests to harass an officer or lock their authenticator | One open request per subject; 7-day expiry; requester limit; the subject's cancel ends it; low-risk resets cannot take over | Short denial of service until the subject cancels |
| Colluding officers | Two officers force a reset or move a third officer's roles to an account they control | They could already assign or end roles with `plt.role.manage`, so recovery adds no power; subject notified on every channel and can cancel; audit visible to every officer | Inherent to committee power; listed under residual risks in the threat model |
| Unauthorised platform administrator action | A compromised or rogue platform admin restores an account they control | Platform cannot complete (database policy); high risk needs member attestations; per-action authenticator; society audit and central logs; second admin once one exists | The founder plus colluding owners; visible to every member |
| Society with only one officer | The sole officer loses access, or someone impersonates them | N = 0 path with attestations, or the small-society fallback with outside documents; long cooling-off; longer money freeze | Slower recovery for very small or new societies (by design) |

### 5. Sessions and tokens (clarifies 39.2)

1. **Session check on every request:** the access token carries the session id. Every request checks that session's state (`active`, not revoked, not expired) with one indexed lookup. Capabilities are computed per request, so ending a role takes effect on the next request (AT-PLT-19).
2. **Refresh tokens are accepted exactly once, and a rotated token never yields tokens** (corrected on 12 November 2026; the earlier rule returned the newer pair for a reuse within 10 seconds, which would also have handed it to a thief replaying a stolen token in that window, because the session id cannot tell the device from the thief):
   1. **Clients refresh one at a time.**
      - **Web:** uses the Web Locks API (`navigator.locks`), so only one tab refreshes. Other tabs wait for the lock and then retry, because the browser's cookie jar, shared by all tabs, already holds the new tokens.
      - **Mobile apps:** keep a single refresh in flight.
   2. **The server never returns tokens for a rotated refresh token.** For the **first** reuse within 10 seconds of that token's rotation, it answers 409 `auth.refresh_superseded`, with no tokens and no revocation (a benign race, for example a lost response), and records it.
   3. **Any other reuse revokes the whole family.** That means a reuse after 10 seconds, or a second reuse within them. The server raises a severity 1 alert, and the user is notified on their phone and email.
   4. **Effect:**
      - A thief replaying inside the window gets nothing.
      - If a thief rotated first, the device's next refresh gets 409. Its retry is then a second reuse, which revokes the family and ends the thief's session; the person signs in again.
      - The only gap left is detection: a single replay inside the window is recorded but not revoked, and it yields no access.
   5. **Web cookies:** the refresh token lives in its own cookie (`__Secure-` prefix, `HttpOnly`, `Secure`, `SameSite=Strict`, `Path=/v1/auth/refresh`). It is never readable by scripts and never sent with ordinary API calls.
   6. **Mobile (wave 2):** each refresh is signed with a key held in the device's Keystore or Keychain (proof of possession), so a copied token alone is useless. This is recorded now so the mobile contract includes it (ADR-0004).
3. **Platform console sessions:** their own cookie, scoped to the console host, with a 30-minute idle timeout. A platform role cannot be used from a society session or the reverse.
4. **Storage of secrets:**
   - one-time codes: HMAC-SHA256 with a server key, not a plain hash;
   - authenticator secrets: encrypted with a KMS data key;
   - recovery codes: 10 codes, each stored as a slow hash (Argon2id), single use, and regenerating them needs step-up.
5. **Failed phone codes:** capped per phone number across all challenges (5 failures an hour), in addition to the existing 5 attempts per challenge.

## Consequences

- **Positive:** a SIM swap alone no longer reaches money or residents' data. Step-up stops costing an SMS. Every privileged role passes a human check before activation. Recovery has a defined path for any size of committee.
- **Negative:**
  - two more screens (the second-factor prompt and the recovery request);
  - a slower start for a new treasurer, who needs a confirmation;
  - platform work for N = 0 cases.

  Mitigation: clear copy in A-48 and A-12; a 15-minute target for confirmations in onboarding (support playbook).
- **Not chosen:** step-up only, with phone codes at sign-in (privileged members could still be impersonated to read all residents' data); SMS step-up (no protection against SIM swap); passkeys in wave 1 (uneven support on low-end Android; revisit in wave 2 together with the mobile apps).
- **Out of scope:** guard devices (wave 2) authenticate as registered devices (`docs/04-specs/mobile/guard-offline-sync.md`), not with personal authenticators.
