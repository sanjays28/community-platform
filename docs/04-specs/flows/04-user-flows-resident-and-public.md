# User flows: resident web and public pages (wave 1)

Status: Draft. Same notation as `03-user-flows-admin.md`.

## D-40 Joining a society (R-02, P-02, A-11, state machine 13)

```mermaid
flowchart TD
  A{How does the resident arrive?} -- invite link --> B[P-02 Invite page: society, unit, role]
  A -- society code --> C[R-02 Enter code, unit, relation, name, optional proof]
  B --> D[Sign in with the invited phone number]
  D --> E{Invite valid and not expired?}
  E -- no --> E1[Expired: ask committee for a new invite]
  E -- yes --> F([Joined directly, no approval needed])
  C --> G[Sign in] --> H([Join request pending])
  H --> I{Committee decision in A-11}
  I -- approve --> J{Claims owner on a unit that already has a primary owner?}
  J -- yes --> K[Approver chooses: add as co-owner, or replace and end old membership] --> L
  J -- no --> L([Membership created, welcome message])
  I -- reject --> M([Rejection message with reason])
  H -- 30 days, no decision --> N([Request expires])
  F & L --> O[R-03 Resident home]
```

## D-41 Paying from a WhatsApp link (P-03, P-04)

```mermaid
flowchart TD
  A[Bill or reminder on WhatsApp] --> B[Tap pay link]
  B --> C{Link valid?}
  C -- expired or used --> C1[Expired message with committee contact]
  C -- valid --> D[P-03: society, flat, first name, open invoices, total]
  D --> E[Tap Pay]
  E --> F([Server creates gateway order for the amount it computes])
  F --> G[Gateway checkout: choose UPI app, card or net banking]
  G --> H{Result}
  H -- failed or cancelled --> I[P-04: payment failed, no money taken, try again] --> D
  H -- success --> J[P-04: payment received, receipt will arrive shortly]
  J --> K([Page polls up to 60 seconds; webhook verifies payment])
  K --> L([Receipt on WhatsApp; invoice updated])
  K -- not verified yet --> M[We are still checking: shows gateway reference]
```

## D-42 Reporting a payment made outside the app (R-06, R-07, state machine 3)

```mermaid
flowchart TD
  A[Resident paid by bank transfer, cash or cheque] --> B[R-06 Report a payment: unit, amount, date, method, reference, screenshot, bills]
  B --> C{Same reference already reported or verified?}
  C -- yes --> C1[Friendly message: already recorded]
  C -- no --> D([Claim saved: awaiting verification; reminders paused for the unit])
  D --> E[R-07 shows: Awaiting verification]
  D --> F{Treasurer action in A-23}
  F -- verified --> G([Status Verified, then Applied to bill or Held as advance; receipt sent])
  F -- rejected --> H([Status Rejected with reason; reminders resume])
  E --> I{Resident withdraws?}
  I -- yes --> J([Claim withdrawn])
```

## D-43 Raising and closing a complaint (R-09, R-10, R-11)

```mermaid
flowchart TD
  A[R-10 Choose category] --> B[My flat or common area, title, description, up to 3 photos]
  B --> C([Ticket number given; assignee notified])
  C --> D[R-11 Timeline: assigned, in progress, comments]
  D --> E([Resolved: resident asked, is it fixed?])
  E --> F{Answer}
  F -- yes --> G[Rate 1 to 5] --> H([Closed])
  F -- no, within 7 days --> I([Reopened, back to the manager])
  F -- no answer in 3 days --> H
  H --> H2{Problem back within 7 days of resolution?}
  H2 -- yes --> I
  F -- "no, after 7 days" --> J[Raise a new ticket]
```

## D-44 Voting in a poll (R-12, A-40)

```mermaid
flowchart TD
  A[Poll opens: notice and message sent] --> B[R-12 Open poll]
  B --> C{Eligible? for example owners only}
  C -- no --> C1[Shown but voting disabled with reason]
  C -- yes --> D{Holds more than one unit?}
  D -- yes --> E[Choose which unit votes] --> F
  D -- no --> F[Choose option or options]
  F --> G{This unit already voted?}
  G -- yes --> G1[Already voted message]
  G -- no --> H([Vote saved; cannot change after close])
  H --> I{Results visibility}
  I -- live --> J[See results now]
  I -- after close --> K[See results when the poll closes]
  I -- committee only --> L[Results visible to committee only]
```

## D-45 Viewing Open Books (R-15)

```mermaid
flowchart TD
  A[More, then Open Books] --> B{Society enabled Open Books?}
  B -- no --> B1[Menu item hidden]
  B -- yes --> C[Choose month]
  C --> D[Income and expenses by head, fund balances]
  D --> E{Detail level}
  E -- full with bills --> F[Each expense: vendor, approvers, bill image]
  E -- by head or summary --> G[Totals only]
```
