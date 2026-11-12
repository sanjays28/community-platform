# System sequence diagrams

Status: Draft, needs specialist backend review. These show what happens inside the system for the flows where a mistake costs money, trust or privacy. Conventions: `docs/03-engineering/39-backend-conventions.md`, ADR-0001. "Txn" means one database transaction.

## D-60 Sign in with a one-time code and a second factor, and step-up for a money command

```mermaid
sequenceDiagram
  autonumber
  actor U as User
  participant W as Web app
  participant A as API
  participant DB as Database
  participant Q as Job queue
  participant S as SMS or WhatsApp provider
  U->>W: Enter phone, tap Send code
  W->>A: POST /auth/otp/request
  A->>DB: Check rate limits, store hashed code, expiry 5 minutes
  A->>Q: Enqueue send-code job
  A-->>W: 200 challenge id
  Q->>S: Send code
  S-->>U: Code arrives
  U->>W: Enter code
  W->>A: POST /auth/otp/verify
  A->>DB: Compare hash, count attempts, mark used
  A->>DB: Create session, store refresh token hash
  alt any role needs a second factor (ADR-0009)
    A-->>W: Set cookies, /me with session_state mfa_pending
    U->>W: Enter authenticator code (or a recovery code)
    W->>A: POST /auth/mfa/verify
    A->>DB: Check TOTP step not reused, count failures, session becomes active, record mfa_at
    A-->>W: /me with session_state active
  else resident only
    A-->>W: Set access and refresh cookies, return /me (active)
  end
  Note over U,A: Later, a money command
  U->>W: Approve billing run
  W->>A: POST .../approve with Idempotency-Key
  A-->>W: 403 auth.step_up_required
  W->>A: POST /auth/step-up/request (method totp, no code is sent), then /auth/step-up/verify with the authenticator code
  A->>DB: Record step_up_at on the session
  W->>A: Retry POST .../approve with the same Idempotency-Key
  A-->>W: 200 approved
```

## D-61 Payment through the gateway, webhook and receipt

```mermaid
sequenceDiagram
  autonumber
  actor R as Resident
  participant P as Pay page
  participant A as API
  participant DB as Database
  participant G as Payment gateway
  participant Q as Job queue
  participant M as Messaging
  R->>P: Open pay link
  P->>A: GET /pay/{token}
  A->>DB: Check token, read open invoices
  A-->>P: Dues, total
  R->>P: Tap Pay
  P->>A: POST /pay/{token}/order
  A->>DB: Amount computed by server from invoices
  A->>G: Create order for the society's merchant account
  G-->>A: Order id
  A-->>P: Checkout details
  R->>G: Pays in UPI app
  G-->>P: Redirect to result page
  P->>A: Poll order status
  G->>A: Webhook (signed)
  A->>DB: Store raw inbound event, signature not yet verified (size and rate limited)
  A-->>G: 200 quickly
  A->>Q: Enqueue verify-and-process job
  Q->>DB: Resolve merchant or order with the xt lookup, read that society's secret (payment worker only)
  Q->>Q: Verify signature, mark the event valid, unique provider event id among valid events
  Q->>G: Fetch payment with the society's credentials, confirm merchant, order, amount and status
  Q->>DB: Txn: evidence (unique source and reference), verification, payment P-10, allocation P-14, receipt, outbox event
  Q->>M: Send receipt message
  P->>A: Poll order status
  A-->>P: Verified
  Note over G,A: A duplicate webhook hits the unique event id and changes nothing
  Note over A,G: If no webhook arrives, a scheduled poll of open orders repairs it
  G-->>A: Settlement report later
  A->>DB: Txn: P-16 clears gateway clearing account, records fee
```

## D-62 Publishing a billing run

```mermaid
sequenceDiagram
  autonumber
  actor T as Approver
  participant W as Admin web
  participant A as API
  participant DB as Database
  participant Q as Job queue
  participant M as Messaging
  T->>W: Publish
  W->>A: POST /billing-runs/{id}/publish with Idempotency-Key
  A->>DB: Check status approved, period open, capability
  A->>DB: Status publishing, enqueue publish job
  A-->>W: 202 accepted
  Q->>DB: Begin Txn, lock the run and the number sequence
  loop each unit with a non-zero total
    Q->>DB: Next invoice number, invoice and lines, journal entry P-01
    Q->>DB: Apply unit advance if any, P-15
  end
  Q->>DB: Outbox events, status published, commit
  Note over Q,DB: The balance trigger checks every entry at commit. Any error rolls back everything and the run stays approved
  Q->>Q: Outbox dispatcher creates PDF and message jobs
  Q->>M: Bill messages with pay links
  W->>A: Poll run status
  A-->>W: Published, counts
```

## D-63 Bank statement import and matching

```mermaid
sequenceDiagram
  autonumber
  actor T as Treasurer
  participant W as Admin web
  participant A as API
  participant S3 as File storage
  participant DB as Database
  participant Q as Job queue
  T->>W: Upload statement
  W->>A: POST /files
  A-->>W: Pre-signed upload URL
  W->>S3: Upload file
  W->>A: POST /statement-imports
  A->>DB: Reject if the file hash was imported before
  A->>Q: Enqueue import job
  A-->>W: 202
  Q->>S3: Read file
  Q->>DB: Lines with dedupe hash, error report for bad rows
  loop each credit line
    Q->>DB: Find candidates, score, store proposals
    alt one high match, auto-verify on (off by default), within the auto-verify and single-officer limits
      Q->>DB: Txn: evidence, verification, payment P-11, allocation P-14, receipt
    else high or medium
      Q->>DB: Status proposed
    else low or none
      Q->>DB: Txn: suspense P-18
    end
  end
  W->>A: GET /statement-lines?status=proposed
  T->>W: Accept a proposal
  W->>A: POST /statement-lines/{id}/accept (step-up)
  alt amount within the single-officer limit
    A->>DB: Txn: evidence, verification, payment, allocation, receipt, optional remembered payer
  else above the limit
    A->>DB: Status pending_confirmation, notify other officers
    W->>A: POST /statement-lines/{id}/confirm by a different officer (step-up)
    A->>DB: Txn: evidence, verification (maker_checker), payment, allocation, receipt
  end
  W->>A: POST /statement-imports/{id}/attest by a different officer, closing balance entered blind (step-up)
  A->>DB: Compare with the file's closing balance and the ledger bank balance, matched or mismatch (alert)
```

## D-64 Sending a notification with fallback

```mermaid
sequenceDiagram
  autonumber
  participant SVC as Module service
  participant DB as Database
  participant N as Notification job
  participant WA as WhatsApp
  participant SM as SMS
  participant E as Email
  SVC->>DB: Business change and outbox event in one Txn
  DB-->>N: Dispatcher picks the event
  N->>DB: Resolve recipients, language, channel order, quiet hours, class T S or C
  alt inside quiet hours and class is not T
    N->>DB: Reschedule for the allowed time
  else send now
    N->>WA: Template message
    WA-->>N: Accepted
    WA-->>N: Delivery webhook: delivered, read or failed
    alt failed or no opt-in
      N->>SM: SMS with the registered template
      alt SMS failed
        N->>E: Email
      end
    end
  end
  N->>DB: Delivery status and cost for each attempt
```

## D-65 Visitor approval from the lock screen (wave 2)

```mermaid
sequenceDiagram
  autonumber
  actor G as Guard
  participant GA as Guard app
  participant A as API
  participant DB as Database
  participant PS as Push service
  participant RA as Resident app
  actor R as Resident
  G->>GA: Walk-in details, Ask resident
  GA->>A: POST /gates/{id}/visitor-requests
  A->>DB: Request waiting, timer starts
  A->>PS: Push to all devices of the flat, with Approve and Deny
  PS-->>RA: Notification, no personal details on the lock screen
  R->>RA: Tap Approve
  RA->>A: POST /visitor-requests/{id}/decide
  A->>DB: First decision wins, later ones get already answered
  A-->>GA: Decision by real-time event
  GA-->>G: Allowed
  alt no answer within the wait time
    A->>A: WhatsApp fallback, then society rule
  end
```

## D-66 Guard offline sync upload (wave 3)

```mermaid
sequenceDiagram
  autonumber
  participant GA as Guard app
  participant L as Phone database
  participant A as API
  participant DB as Database
  GA->>L: Save action with action id and sequence number
  Note over GA,L: Offline: actions wait in the queue
  GA->>A: POST /gate/devices/me/actions, batch in sequence order
  loop each action
    A->>DB: Insert if the action id is new
    alt new and valid
      A-->>GA: accepted, or flagged by a conflict rule
    else action id already stored
      A-->>GA: duplicate
    else invalid
      A-->>GA: rejected with reason
    end
  end
  GA->>L: Remove accepted, duplicate and flagged actions, keep rejected ones
  GA->>A: GET /gate/devices/me/changes?cursor
  A-->>GA: Changed rows, new cursor
  GA->>L: Apply changes
```

## D-67 Representative reminder, checked again when sent (FIN-40)

```mermaid
sequenceDiagram
  participant R as Representative (R-19)
  participant API as API (fin service)
  participant DB as PostgreSQL
  participant W as Worker
  participant M as Messaging
  R->>API: POST collection-reminders (template key, Idempotency-Key)
  API->>API: feature on, capability, active assignment, unit in my blocks
  API->>DB: derive unit status, exclusions, limits
  alt not eligible or over a limit
    API-->>R: 409 unit_not_eligible or 429 reminder_limit
  else eligible
    API->>DB: insert queued reminder, audit event
    API-->>R: 202 Accepted
  end
  W->>DB: take the queued reminder (society context)
  W->>W: assignment, capability, feature, status and limits still hold? quiet hours?
  alt revoked, off, or no longer eligible
    W->>DB: cancel with reason, audit event
  else quiet hours
    W->>DB: keep queued until allowed
  else ok
    W->>DB: insert fin_reminder_log (source block_rep), trigger enforces 7 and 3 day gaps
    W->>M: send approved template to the billing contact
  end
```

