# User flows: admin web (wave 1)

Status: Draft. Screen-level task flows for the admin dashboard. Rectangles are screens or steps, diamonds are decisions, rounded boxes are system actions. Screen IDs and posting rule IDs link each step to its spec. If a flow and a spec disagree, the spec wins and the flow must be corrected.

## D-20 Sign in and routing (A-01, A-48, A-04, R-02)

```mermaid
flowchart TD
  A[A-01 Enter phone number] --> B[Choose SMS or WhatsApp, send code]
  B --> C{Code correct within 5 minutes?}
  C -- no, under 5 tries --> B2[Show error, allow retry or resend after timer] --> C
  C -- 5 wrong tries --> L[Locked: wait message]
  C -- yes --> D{Any role needs a second factor?}
  D -- "yes, enrolled" --> V[Step 3: authenticator or recovery code]
  V -- "wrong, under limits" --> V
  V -- "too many failures" --> VL[Second factor locked; recovery by officers or platform]
  V -- correct --> F
  D -- "yes, not enrolled" --> E[A-48 Enrol authenticator app in the pending session]
  E --> EP[Privileged roles wait for an officer to confirm activation in A-12] --> F
  D -- no --> F{How many societies?}
  F -- none --> G{Create or join?}
  G -- create --> H[A-04 Setup wizard]
  G -- join --> I[R-02 Join a society]
  F -- one --> J{Has an admin role?}
  F -- several --> K[Choose society] --> J
  J -- yes --> M[A-03 Admin home, with link to resident view]
  J -- no --> N[R-03 Resident home]
```

## D-21 Society setup wizard (A-04)

```mermaid
flowchart TD
  S1[Step 1 Society details] --> S2{Step 2 Units}
  S2 -- add by hand --> S2a[Blocks and units grid]
  S2 -- import --> S2b[Import template, dry run]
  S2b --> S2c{Errors?}
  S2c -- yes --> S2d[Fix file, upload again] --> S2b
  S2c -- no --> S2e[Commit]
  S2a & S2e --> S3[Step 3 Residents: import or skip]
  S3 --> S4[Step 4 Bank account and gateway status]
  S4 --> S5[Step 5 Invite committee with roles]
  S5 --> S5c{At least two people can approve money?}
  S5c -- no --> S5w[Blocked with message: invite another approver] --> S5
  S5c -- yes --> S6[Step 6 Billing template, rates, due days, late fee, live preview]
  S6 --> S7{Step 7 Opening balances}
  S7 -- import or enter --> S7a[A-15 Opening balances]
  S7 -- start from zero --> S8
  S7a --> S8[Step 8 Done: checklist summary]
  S8 --> S9[Create first billing run A-18]
  S8 --> S10[Send welcome message A-38]
```

Every step saves on Continue; leaving and returning resumes at the same step.

## D-22 Import with dry run (A-10)

```mermaid
flowchart TD
  A[Choose kind: units, residents, opening balances, vendors, vehicles] --> B[Download template]
  B --> C[Upload CSV or XLSX, max 5 MB and 10,000 rows]
  C --> D([File scanned and stored])
  D --> E([Dry run validates every row])
  E --> F{Errors?}
  F -- yes --> G[Error table by row, column, value, reason; download report]
  G --> C
  F -- no --> H[Commit]
  H --> I([All rows created in one transaction, audit event written])
  I --> J[Import history shows who and when]
```

## D-23 Opening balances (A-15, posting rule P-20)

```mermaid
flowchart TD
  A[Set as-of date: day before go-live] --> B[Enter or import: unit dues, advances, bank and cash, funds, vendor payables, other]
  B --> C[Validate]
  C --> D([Totals and balancing figure to General fund computed, warnings shown])
  D --> E{Looks right?}
  E -- no --> B
  E -- yes --> F[Officer 1 confirms]
  F --> G[Waiting for a second officer]
  G --> H{Officer 2 confirms, different person?}
  H -- same person --> X[Rejected: needs second officer]
  H -- yes --> I([Posts P-20, moves balance of 3901 to 3101, batch locked])
  I --> J[Later corrections only by manual journal A-33]
```

## D-24 Billing run from draft to published (A-18, A-19, state machine 1)

```mermaid
flowchart TD
  A[A-18 New billing run: policy version, period, issue date] --> B([Compute job: snapshot units, apply policy])
  B --> C{Job ok?}
  C -- failed --> C1[Show error, reset to draft] --> A
  C -- ok --> D[Preview: amounts per unit and head, Explain, changes from last period]
  D --> E{Treasurer happy?}
  E -- no --> E1[Edit policy in A-17, recompute] --> B
  E -- yes --> F[Submit for approval]
  F --> F1{Policy changed after preview?}
  F1 -- yes --> E1
  F1 -- no --> G[Pending approval: approvers notified]
  G --> H{Approver is not the creator?}
  H -- creator --> H1[Approve button hidden: waiting for another officer]
  H -- other officer --> I{Approve or reject}
  I -- reject with reason --> D
  I -- approve --> J[Step-up code] --> K[Approved]
  K --> L[Publish: confirmation states count, total, numbering, messages]
  L --> M([Publish job: invoices numbered, P-01 posted, advances applied P-15, in one transaction])
  M --> N[Published]
  N --> O([Bill messages and PDFs sent by background jobs])
  N --> P{Mistake found later?}
  P -- yes --> Q[New run that supersedes: old invoices credited, new issued]
```

## D-25 Payment claim verification (A-23, state machine 3)

```mermaid
flowchart TD
  A[Claims queue: awaiting verification] --> B[Open claim: proof image, open invoices, suggested bank lines]
  B --> C{Matching bank line found?}
  C -- yes --> D[Verify with that line] --> S[Step-up code]
  C -- not yet imported --> E{Wait for statement?}
  E -- wait --> A
  E -- verify now --> F[Choose bank account and received date]
  F --> G{Cash above the society's limit?}
  G -- yes --> H[Sent to a second officer] --> S
  G -- no --> S
  C -- claim is wrong --> R[Reject with reason]
  S --> V([Payment created P-11 or P-12, allocated P-14, receipt issued])
  V --> W[Resident notified with receipt]
  R --> W2[Resident notified with reason]
```

## D-26 Bank reconciliation (A-25, A-26, reconciliation rules)

```mermaid
flowchart TD
  A[Choose bank account, upload statement] --> B{Same file imported before?}
  B -- yes --> B1[Rejected: duplicate file]
  B -- no --> C{Bank format known?}
  C -- no --> C1[Map columns once, saved] --> D
  C -- yes --> D([Rows parsed; invalid rows listed in an error report])
  D --> E([For each credit: find candidates and score them])
  E --> F{Decision}
  F -- "one high match, auto-verify on (off by default), within both limits" --> G([Verified automatically: P-11, P-14, receipt])
  F -- "high or medium, or close candidates" --> H[Review queue with reasons and points]
  F -- "low or none" --> I([Unidentified credit: P-18 suspense])
  E -- debit lines --> J[Listed for treasurer, never auto-posted]
  H --> K{Treasurer decides}
  K -- accept --> Q{Amount above the single-officer limit?}
  K -- other unit --> Q
  Q -- no --> L([P-11, P-14, receipt; optional remember payer])
  Q -- yes --> R[Pending confirmation by a second officer] --> R2{Second officer}
  R2 -- confirm --> L
  R2 -- decline with reason --> H
  D --> T[Attestation due: a different officer enters the bank's closing balance blind]
  T --> T2{Matches our closing balance?}
  T2 -- yes --> T3([Statement attested])
  T2 -- no --> T4([Mismatch: all officers alerted; period close blocked; review])
  K -- suspense --> I
  K -- ignore with reason --> M[Ignored]
  I --> N[A-26 Suspense list with age]
  N --> O[Identify unit] --> P([P-19 then P-14, receipt])
  G --> Q[Auto-matched today list for review]
```

## D-27 Offline payments and cheques (A-24)

```mermaid
flowchart TD
  A[Record payment: unit, amount, date, method] --> B{Method}
  B -- cash --> C{Above cash limit?}
  C -- yes --> C1[Second officer approves] --> D
  C -- no --> D([P-12 cash, P-14 allocation, receipt])
  B -- "NEFT, IMPS, UPI direct" --> E[Choose bank account] --> F([P-11 bank, P-14 allocation, receipt])
  B -- cheque --> G[Cheque received: no posting]
  G --> H[Deposit]
  H --> I{Bank result}
  I -- cleared --> J([P-13, P-14 allocation, receipt])
  I -- bounced --> K[Marked bounced, no posting needed]
  J --> L{Bounced after clearing?}
  L -- yes --> M([Reverse allocation and payment P-90, receipt voided, optional bounce charge P-03])
```

## D-28 Expense from bill to payment (A-30, A-31, state machine 7)

```mermaid
flowchart TD
  A[New expense: vendor, bill no, date, lines, TDS] --> B{Paid from a fund?}
  B -- yes --> B1[Fund account and resolution reference both required] --> C
  B -- no --> C[Attach bill]
  C --> D[Submit]
  D --> D1{Bill attached?}
  D1 -- no --> D2[Blocked: bill required] --> C
  D1 -- yes --> E[Pending approval: band decides levels and roles]
  E --> F{Approver is not the creator?}
  F -- creator --> F1[Cannot approve]
  F -- other --> G{Approve or reject}
  G -- reject --> R[Rejected with reason]
  G -- approve --> S[Step-up code] --> H{All levels approved?}
  H -- no --> E
  H -- yes --> I([Approved: P-30 posted])
  I --> J[Record payment: amount, date, method, account]
  J --> K([P-31 posted])
  K --> L{Fully paid?}
  L -- no --> J
  L -- yes --> M[Paid]
```

## D-29 Credit note, waiver or one-off charge (A-29, A-21)

```mermaid
flowchart TD
  A{What is needed?} -- reduce a bill --> B[Credit note or waiver: choose invoice and lines]
  A -- extra charge --> O[One-off invoice: unit, head, amount, dates] --> O1([P-03 posted, invoice issued])
  B --> C{Amount within line outstanding?}
  C -- no --> C1[Blocked: exceeds line] --> B
  C -- yes --> D[Reason code, reason, attachment, submit]
  D --> E{Approver is not the creator?}
  E -- other officer --> F[Step-up, approve]
  E -- creator --> E1[Waits for another officer]
  F --> G([CN number issued, P-04 or P-05 posted, invoice outstanding updated])
```

## D-30 Late fees and reminders: daily automation (calculation rules 7 and 8)

```mermaid
flowchart TD
  A([02:00 daily job, society time]) --> B[Each issued regular invoice with outstanding principal above the minimum]
  B --> C{Disputed or on a payment plan?}
  C -- yes --> Z[Skip]
  C -- no --> D{Charge date reached and not yet charged?}
  D -- no --> Z
  D -- yes --> E{Payment dated on or before the charge date?}
  E -- yes --> Z
  E -- no --> F([Fee by rule, capped per invoice])
  F --> G([Late fee invoice, P-02, message late_fee_charged])
  A --> H[Reminder buckets: 3 days before, due day, 7, 15, 30 days after]
  H --> I{Outstanding at least Rs 100, no pending claim, not disputed?}
  I -- no --> Z
  I -- yes --> J{Inside quiet hours?}
  J -- yes --> K([Queued until allowed time])
  J -- no --> L([Reminder sent with pay link, logged])
  K --> L
```

## D-31 Notice from draft to delivery report (A-38, A-39)

```mermaid
flowchart TD
  A[Compose: template, title, body, category, audience, translations, options] --> B[Recipient count shown]
  B --> C{Emergency?}
  C -- yes --> C1{Has emergency permission?}
  C1 -- no --> C2[Not allowed]
  C1 -- yes --> C3[Extra confirmation] --> G
  C -- no --> D{Society requires notice approval?}
  D -- yes --> E[Submit] --> F{Approved?}
  F -- no --> A
  F -- yes --> G
  D -- no --> G{Send now or schedule?}
  G -- schedule --> H([Sends at scheduled time]) --> I
  G -- now --> I([Each recipient: first preferred channel, fallback on failure])
  I --> J[A-39 Delivery report: sent, delivered, read, failed, acknowledged]
  J --> K[Resend failed by SMS]
  J --> L([Acknowledgement reminders when required])
```

Emergency notices skip the approval step and ignore quiet hours; they are audited (screen spec A-38).

## D-32 Ticket handling by the manager (A-41, A-42, state machine 16)

```mermaid
flowchart TD
  A[New ticket arrives: SLA timers start] --> B{Safety category?}
  B -- yes --> B1([Urgent message to on-duty team]) --> C
  B -- no --> C[Assign]
  C --> D[Start work]
  D --> E{Waiting on something?}
  E -- yes --> E1[Wait with reason: SLA paused] --> E2[Resume] --> D
  E -- no --> F[Resolve with resolution note]
  F --> G([Resident asked: fixed?])
  G --> H{Resident answer}
  H -- confirms --> I[Closed, rated]
  H -- no answer in 3 days --> I
  H -- reopens within 7 days --> C
  I -- resident reopens within 7 days of resolution --> C
  A --> J([SLA breach: manager notified once])
```

## D-33 Month and year close (A-36, state machine 10)

```mermaid
flowchart TD
  A[Choose month] --> B{Blockers?}
  B -- "invariant failure, old suspense items, 3901 not zero, drafts dated in month" --> C[Fix each blocker] --> B
  B -- none --> D[Soft close: only close permission holders may post, with reason]
  D --> E[Close: confirmation lists consequences]
  E --> F([Closed: no posting dated in this month])
  F --> G{Last month of the financial year?}
  G -- yes --> H([Year-end entry P-21: surplus or deficit to General fund, shown before confirming])
  F --> I{Need to reopen?}
  I -- yes --> J[Reason and step-up by reopen permission holder] --> D
```

## D-34 Turning on Open Books (A-37, R-15)

```mermaid
flowchart TD
  A[General body passes a resolution] --> B[A-37 Enter resolution reference]
  B --> C[Choose detail level, vendor names, approver names]
  C --> D[Preview exactly what residents will see]
  D --> E[Save: audited]
  E --> F[Offered: notice draft to inform residents]
  E --> G[Residents see R-15 Open Books]
```

## D-35 Changing someone's role (A-12)

```mermaid
flowchart TD
  A[Members and roles] --> B[Choose member]
  B --> C{Assign or end a role}
  C -- assign --> D[Pick role, optional end date for delegation]
  C -- end --> E{Last person who can manage roles?}
  E -- yes --> E1[Blocked]
  E -- no --> F
  D --> F[Step-up code]
  F --> G([Saved and audited; member's sessions revoked so new permissions apply])
```

## D-36 Support access to a society (S-01, S-02, A-12)

```mermaid
flowchart TD
  A[Support finds society in S-01] --> B[Requests access: reason and 15 to 60 minutes]
  B --> C([Society admins notified with Approve or Decline])
  C --> D{Admin decision}
  D -- decline --> E[No access]
  D -- approve --> F([Time-boxed read-only session starts, no finance permissions])
  F --> G[Red banner in the society's app: support is viewing until time]
  F --> H([Every view audited, visible in A-13])
  F --> I([Session ends automatically at time])
```

## D-37 Privacy request (R-16, A-46)

```mermaid
flowchart TD
  A[Resident raises access, correction, erasure or grievance request] --> B([Due date set and tracked])
  B --> C[A-46 Privacy manager reviews]
  C --> D{Kind}
  D -- access --> E([Export of the person's data prepared]) --> K
  D -- correction --> F[Correct records] --> K
  D -- erasure --> G{Data under legal retention, for example financial records?}
  G -- yes --> H[Erase what is allowed, keep the rest, explain why] --> K
  G -- no --> I[Erase or minimise] --> K
  D -- grievance --> J[Respond] --> K
  K[Complete with outcome, or refuse with reason] --> L[Resident notified]
```

## D-38 Appointing a block representative (A-12, PLT-24)

```mermaid
flowchart TD
  A[Role manager opens A-12 Block representatives tab] --> B{Block administration on?}
  B -- no --> B1([Add blocks first, then switch on in A-49])
  B -- yes --> C[Choose member and one or more blocks]
  C --> D{Block already has the maximum representatives?}
  D -- yes --> D1([Refused: plt.block.max_representatives])
  D -- no --> E[Step-up with authenticator, assignment created pending_mfa]
  E --> F[Member is told, enrols an authenticator]
  F --> G[Assignment pending_activation, all role managers notified]
  G --> H{A different role manager confirms}
  H -- the representative or the assigner alone --> H1([Refused: perm.same_officer])
  H -- confirms --> I([Active: reach is the assigned blocks only, read on every request])
  I --> J[Later: add or end a block, or end the assignment]
  J --> K([Next request already refused for the ended block])
```

## D-39 Turning on collection coordination and following up dues (A-05, R-19, A-28)

```mermaid
flowchart TD
  A[Officer with fin.block_collection.manage opens A-05 Collection coordination] --> B[Choose read, follow-up, remind and limits]
  B --> C[Request activation with step-up, all officers notified]
  C --> D{Second officer approves}
  D -- same person --> D1([Refused])
  D -- pair without the treasurer --> D2([Refused until the holder of fin.account.manage approves])
  D -- approved --> E([fin.block_collection on; representatives see R-19])
  E --> F[Representative opens R-19 Block dues: statuses only, no amounts]
  F --> G{Unit status}
  G -- paid, on hold, under verification --> G1([No reminder offered])
  G -- pending, overdue, partially paid --> H[Send approved reminder, or log a follow-up]
  H --> I{Limits and quiet hours}
  I -- limit reached --> I1([Refused: reminder_limit])
  I -- quiet hours --> I2[Queued until allowed] --> J
  I -- ok --> J([Reminder logged as block_rep, sent to the billing contact])
  H --> K{Follow-up outcome}
  K -- says paid --> K1[Resident gets the report-a-payment link, status stays unpaid]
  K -- disputes the charge --> K2[Escalation created at once]
  K -- promised, not reachable --> K3([Logged, no status change])
  F --> L[Escalate with a reason] --> M[A-28 tab: Escalated by block representatives]
  K2 --> M
  M --> N[Treasurer records resolution; representative sees the label only]
  K1 --> O[Treasurer verifies a payment in the normal way] --> P([Status changes on the next load])
```

