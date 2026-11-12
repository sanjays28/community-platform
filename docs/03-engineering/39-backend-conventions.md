# 39. Backend conventions

> **Updated by ADR-0008 and ADR-0009 (12 November 2026):** database roles, grants and cross-tenant access paths (39.4) and second factor, step-up and sessions (39.2) follow those ADRs; where this section is shorter, the ADR wins.

> **Updated by ADR-0001:** the error object in 39.1 is replaced by RFC 9457 problem details (`docs/04-specs/api/error-codes.md`); command paths use `/approve` style. The worked example's pattern (router, service, repository, tests) stays the reference.

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 39. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

Every endpoint, service and job follows these rules. When an AI assistant writes backend code, give it this section.

## 39.1 API design

| Rule | Detail |
| --- | --- |
| Base path | `/v1/...`; society data always under `/v1/societies/{society_id}/...` |
| Format | JSON, field names in snake\_case |
| Money | Integer paise in fields ending `_paise` (for example `amount_paise: 150000` is Rs 1,500). Never floats. Clients format for display |
| Time | ISO 8601 in UTC (`2026-11-12T04:30:00Z`); dates without time as `YYYY-MM-DD` |
| IDs | UUID version 7 (time-ordered) as strings |
| Lists | Cursor pagination: `?limit=50&cursor=<opaque>`; response has `items` and `next_cursor`. Default 50, maximum 200 |
| Filters and sort | Explicit query parameters (`status=open&sort=-created_at`); no free-form query language |
| Create and act | `POST` for create and for actions with a verb path (`POST .../demand-runs/{id}/approve`) |
| Update | `PATCH` with only changed fields; include `version` for optimistic locking on editable records |
| Delete | Archive, not delete (`POST .../archive`), unless the privacy workflow requires erasure |
| Versioning | Inside v1, changes are additive only (new optional fields, new endpoints). Removing or renaming a field requires v2 and a deprecation period |
| Documentation | FastAPI generates OpenAPI; every endpoint has a summary, description, examples and the requirement IDs it serves |
| Input models | Pydantic request models forbid unknown fields (`extra='forbid'`), so a client cannot set fields it should not (mass assignment). Request bodies are capped (1 MB JSON; files go through upload slots) |
| Contract markers | Every operation carries `x-capability`, `x-scope`, `x-feature` and, where needed, `x-step-up` (`generate_api_spec.py`); the router enforces all of them in the order of `feature-control.md` section 9 |

**Error format.** Every error, from any module, has this shape:

```json
{
  "error": {
    "code": "fin.demand_run.already_published",
    "message": "This billing run is already published.",
    "details": {"demand_run_id": "0193..."},
    "request_id": "req_7f3a..."
  }
}
```

| HTTP status | Use for |
| --- | --- |
| 200 / 201 | Success (201 when something was created) |
| 400 | Malformed input the schema could not catch |
| 401 | Not signed in or token expired |
| 403 | Signed in but lacks the capability, or the record is inside this society but outside the caller's scope (`perm.not_own_record`) |
| 404 | Not found, including records in another society (never reveal that they exist). Rule: inside a society 403, across societies 404 |
| 409 | Conflict: version mismatch, duplicate, wrong state (for example approving a run twice) |
| 422 | Validation failure, with field-level details |
| 429 | Rate limited |
| 500 | Unexpected error; logged with the request id; never shows internals |

## 39.2 Authentication

- **Sign-in:** phone number and one-time code by SMS or WhatsApp; email and password optional for committee and auditors. Codes are 6 digits, valid 5 minutes, 5 attempts per code, at most 5 failed attempts per phone number per hour across codes, rate-limited per number and per IP. Codes are stored as HMAC-SHA256 with a server key.
- **Second factor (ADR-0009):** members whose roles require it (any capability with scope `Y` or `K` outside the resident baseline; every block representative, decision B2) and all platform staff verify an authenticator code (TOTP) after the first factor. Until then the session is `mfa_pending` and may only call `/auth/mfa/verify`, enrolment and logout. Recovery codes (10, single use, slow hash) are the fallback.
- **Tokens:** a short-lived access token (JWT, 15 minutes) carrying the session id, and a long-lived refresh token (random, stored hashed, 30 days, rotated on every use). A rotated token never yields tokens: the first reuse within 10 seconds of its rotation gets 409 `auth.refresh_superseded` with no tokens and no revocation; any other reuse revokes the whole family (ADR-0009 section 5). Clients refresh one at a time (Web Locks API on the web). The refresh cookie is separate: `__Secure-`, `HttpOnly`, `SameSite=Strict`, `Path=/v1/auth/refresh`.
- **Every request checks the session row** (state `active`, not revoked, not expired) with one indexed lookup. Capabilities are computed per request, so ending a role or revoking a session takes effect on the next request.
- **Web:** tokens in secure, httpOnly, SameSite=Lax cookies on the API's host, with web and API on one registrable domain (engineering 41.2); CSRF double-submit token on state-changing requests. The platform console has its own cookie and a 30-minute idle timeout.
- **Mobile:** tokens in the device's secure storage (Keychain or Keystore), with an optional biometric unlock.
- **Step-up:** operations marked `x-step-up` need a fresh step-up: `window` = within 15 minutes on this session, `per_action` = a code for this action. Members who require a second factor step up with the authenticator; no phone code is sent to them.
- **Devices:** each session records device and last use; users can sign out any of their devices. Guard devices (wave 2) are registered to a gate and can be wiped remotely.

## 39.3 Authorisation

- Permissions are **capabilities** named `module.object.action` (section 38.5). Roles (section 10) are bundles of capabilities, stored as data so societies can customise them.
- Every endpoint declares its capability with a dependency: `Depends(require('fin.demand_run.approve'))`.
- Record-level rules sit in the service: a resident may read only their own unit's demands; maker-checker means the approver cannot be the creator.
- **Three record scopes (PLT-24).** A capability is held with scope `all`, `block` or `own` (matrix marks **Y**, **K**, **O**). The effective scope is the **union** across the person's active roles: any `all` gives everything; otherwise the listed blocks plus the person's own records. Block scope never widens to the society and one block never implies another. `core/permissions` applies one central scope filter that repositories call; a unit counts as in a block by its **current** `block_id`, and units without a block are outside every block scope. Block assignments and blocks are read on every request, so removal takes effect on the next request; jobs started by a representative re-check at run time.
- **Block role ceiling.** A role of kind `block` may hold only capabilities flagged `block_scopable` (a fixed allowlist: no money, no administration, and of the finance capabilities only `fin.block_collection.read`, `.follow_up` and `.remind`), always with scope `block`. The service refuses anything else and the database trigger `plt_role_ceiling` refuses it again, so a code bug cannot create a representative with finance or admin powers.
- **Projections, not raw data.** Collection data for representatives comes only from dedicated services that return a fixed projection (unit, first name, derived status, days overdue, earlier-dues flag, last reminder and follow-up dates). A contract test fails if a projection schema gains a field outside its allowlist. They never call the invoice, payment, claim or receipt services' response models.
- Permission checks happen on the server only. The frontend hides buttons for convenience, never for security.

## 39.4 Tenancy (society isolation)

1. A request to `/v1/societies/{society_id}/...` passes through a dependency that confirms the user holds a role in that society.
2. The same dependency opens the database transaction and runs `SET LOCAL app.society_id = '<id>'` and `SET LOCAL app.user_id = '<id>'` (or `set_config(..., true)`). Session-level `SET` and `set_config(..., false)` are banned: a lint rule fails CI, and AT-PLT-25 proves every pooled transaction starts with an empty context.
3. Every society-owned table has a row-level security policy keyed on `app.society_id` (section 40.3). The application connects with database roles that **cannot bypass** row-level security and own nothing: `app_user` (society and public routes), `app_auth` (`core/auth` only), `app_platform` (platform routes), `app_worker` (jobs) (ADR-0008).
4. Platform tables (plans, providers) live in a separate schema the application role can read but societies cannot query through society endpoints.
5. Cross-society views (FM company and builder consoles) call a separate service that loops over the societies the user is granted, setting the context for each, rather than switching security off.
6. Background jobs carry `society_id` in their row and set the same context before touching data, in a fresh transaction per society; the handler asserts that every row it reads or writes belongs to that society (AT-PLT-26).
7. The only other ways across societies are the closed list in ADR-0008 section 4.1: role-targeted policies on the job queue, outbox and society list, and lookup functions in schema `xt` (pay token, provider order, merchant account, invitation) that return a `society_id` and nothing else. A new cross-tenant need changes ADR-0008 first.

## 39.5 Transactions and idempotency

- One service call equals one database transaction. Routers never commit.
- Anything that moves money, sends messages, exports data or changes recovery state requires an `Idempotency-Key` header (a UUID from the client; marked **I** in the endpoint catalogue). The key is scoped to society, user and operation, and the request is hashed: the first result is stored for 24 hours; a repeat with the same key and body returns the same result without doing the work again; the same key with a different body is refused (`common.idempotency_key_reuse`).
- Editable records carry a `version` integer. An update with an old version gets 409, so two committee members cannot overwrite each other.
- Long work (billing 2,000 units, imports, reports) runs as a job: the endpoint creates the job and returns `202 Accepted` with a job id the client polls or subscribes to.

## 39.6 Events, outbox and jobs

- When a service changes state that other modules care about, it writes an event row to the `outbox` table **in the same transaction** (for example `fin.payment.verified`).
- A dispatcher reads the outbox and runs the subscribed handlers as jobs. Handlers must be idempotent, because a job can run more than once.
- Jobs retry with exponential back-off (for example 30 seconds, 2, 10, 30 minutes, then hourly up to 24 hours) and then move to a dead-letter list shown in the support console.
- External calls (messages, gateway, bank) are always made from jobs, never inside a web request's transaction.

## 39.7 Worked example: approve a billing run (FIN-04)

**Schema** (`modules/fin/schemas.py`):

```python
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class DemandRunApproveIn(BaseModel):
    version: int                      # optimistic lock

class DemandRunOut(BaseModel):
    id: UUID
    status: str                       # draft | pending_approval | approved | published
    unit_count: int
    total_paise: int
    approved_by: UUID | None
    approved_at: datetime | None
    version: int
```

**Router** (`modules/fin/router.py`): thin, no rules.

```python
from uuid import UUID
from fastapi import APIRouter, Depends, Header
from app.core.permissions import require
from app.core.tenancy import SocietyContext, society_context
from . import service
from .schemas import DemandRunApproveIn, DemandRunOut

router = APIRouter(prefix='/v1/societies/{society_id}/demand-runs', tags=['fin'])

@router.post('/{run_id}/approve', response_model=DemandRunOut,
             summary='Approve a billing run (FIN-04)')
async def approve_run(
    run_id: UUID,
    body: DemandRunApproveIn,
    ctx: SocietyContext = Depends(society_context),
    _=Depends(require('fin.demand_run.approve')),
    idempotency_key: str = Header(alias='Idempotency-Key'),
):
    return await service.approve_run(ctx, run_id, body.version, idempotency_key)
```

**Service** (`modules/fin/service.py`): rules, transaction, audit, event.

```python
from app.core.errors import Conflict, Forbidden, NotFound
from app.core.audit import audit
from app.core.outbox import publish
from app.core.idempotency import once
from . import repository as repo

async def approve_run(ctx, run_id, version, idempotency_key):
    async with ctx.transaction() as tx:              # sets SET LOCAL app.society_id
        async with once(tx, idempotency_key, 'fin.approve_run') as cached:
            if cached:
                return cached
            run = await repo.get_run_for_update(tx, run_id)   # SELECT ... FOR UPDATE
            if run is None:
                raise NotFound('fin.demand_run.not_found')
            if run.version != version:
                raise Conflict('fin.demand_run.stale_version')
            if run.status != 'pending_approval':
                raise Conflict('fin.demand_run.wrong_status', status=run.status)
            if run.created_by == ctx.user_id:          # maker-checker rule
                raise Forbidden('fin.demand_run.self_approval')
            run = await repo.mark_approved(tx, run, ctx.user_id)
            await audit(tx, ctx, 'fin.demand_run.approved', run_id, before='pending_approval', after='approved')
            await publish(tx, 'fin.demand_run.approved', {'run_id': str(run_id)})
            return run
```

**Test** (`modules/fin/tests/test_service.py`): named after the requirement and rule.

```python
async def test_fin_04_creator_cannot_approve_own_run(society, treasurer):
    run = await make_pending_run(society, created_by=treasurer)
    with pytest.raises(Forbidden):
        await service.approve_run(ctx_for(treasurer, society), run.id, run.version, new_key())

async def test_fin_04_approval_is_idempotent(society, president, treasurer):
    run = await make_pending_run(society, created_by=treasurer)
    key = new_key()
    first = await service.approve_run(ctx_for(president, society), run.id, run.version, key)
    second = await service.approve_run(ctx_for(president, society), run.id, run.version, key)
    assert first.id == second.id and await count_audit('fin.demand_run.approved') == 1
```

## 39.8 Limits, timeouts and logging

- Rate limits per user and per IP on sign-in, search and message-sending endpoints (Redis-backed from wave 2; database-backed before that).
- Request timeout 15 seconds; database statement timeout 5 seconds for web requests, longer for named jobs.
- Logs are structured JSON with `request_id`, `society_id`, `user_id`, module, route, status and duration. Phone numbers, names, documents, tokens and amounts linked to people are never logged in clear text.
