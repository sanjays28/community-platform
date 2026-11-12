# Ecosystem and lifecycles

Status: Draft. Big-picture diagrams: who uses what, and how a society, a resident and a rupee move through CommunityOS. Rendered images: `rendered/`. Source of truth for details: the specs linked under each diagram.

## D-01 Ecosystem: people, apps and outside services

```mermaid
flowchart LR
  subgraph People
    RES[Residents: owners, tenants, family]
    COM[Committee: president, secretary, treasurer]
    MGR[Manager and staff]
    AUD[Auditor]
    GRD[Guards - wave 2 and 3]
    SUP[CommunityOS support]
  end
  subgraph Apps["CommunityOS apps"]
    RWEB[Resident web app - wave 1]
    RAPP[Resident mobile app - wave 2]
    ADM[Admin web dashboard - wave 1]
    GAPP[Guard lite web - wave 2, guard app - wave 3]
    PUB[Public pages: pay link, join, receipt check]
    CON[Platform console]
  end
  API[(CommunityOS API and database)]
  subgraph Outside["Outside services"]
    WA[WhatsApp]
    SMS[SMS and email]
    PG[Payment gateway]
    BANK[Society bank account]
  end
  RES --> RWEB & RAPP & PUB
  COM --> ADM
  MGR --> ADM
  AUD --> ADM
  GRD --> GAPP
  SUP --> CON
  RWEB & RAPP & ADM & GAPP & PUB & CON --> API
  API --> WA & SMS
  PUB --> PG
  RAPP --> PG
  PG -- settles money directly --> BANK
  PG -- signed webhook --> API
  BANK -- statement file uploaded by treasurer --> ADM
```

Key point: money goes from the resident through the gateway straight to the **society's** bank account. CommunityOS only records and verifies it (ADR-0002, posting rules).

## D-02 Society lifecycle (CommunityOS as the vendor)

```mermaid
flowchart LR
  A[Discover: demo or referral] --> B[Trial starts: society created]
  B --> C[Setup wizard: units, residents, bank, committee, billing]
  C --> D[Opening balances confirmed]
  D --> E[First billing run published]
  E --> F[Monthly cycle: bill, collect, reconcile, report]
  F --> G{Trial ends}
  G -- chooses plan --> H[Active: pays CommunityOS per unit]
  G -- does not pay --> I[Grace 15 days]
  I -- pays --> H
  I -- still unpaid --> J[Suspended: read only, export allowed]
  J -- pays --> H
  J -- leaves --> K[Closed: data export, retention timer]
  H --> F
  H --> L[Expand: more modules, mobile app, gate]
```

Specs: `../state-machines.md` section 14, `../screens/admin/02-society-setup.md`, `docs/02-business/33-go-to-market.md`.

## D-03 Resident lifecycle

```mermaid
flowchart LR
  A[Invited by committee or uses society code] --> B[Signs in with phone and code]
  B --> C{Invite or join request}
  C -- invite --> E[Member of the society]
  C -- join request --> D[Committee approves or rejects]
  D -- approved --> E
  D -- rejected --> X[Told the reason]
  E --> F[Receives bills, notices, reminders on WhatsApp]
  F --> G[Pays by link or reports a payment]
  G --> H[Gets receipt after verification]
  E --> I[Raises tickets, votes in polls, reads Open Books]
  E --> J{Life change}
  J -- tenant moves in --> K[Billing contact changed by committee]
  J -- sells or moves out --> L[Membership ended after dues clearance]
  L --> M[History kept as required, personal data minimised later]
```

Specs: `../screens/resident/resident-web.md`, `../screens/admin/03-residents.md`, `docs/07-security-compliance/privacy-dpdp.md`.

## D-04 Money lifecycle: from bill to books

```mermaid
flowchart TB
  P[Billing policy and rates] --> R[Billing run computed and previewed]
  R --> AP[Approved by a second officer]
  AP --> INV[Invoices issued: ledger P-01]
  INV --> MSG[Bill message with pay link]
  MSG --> PAY{How the resident pays}
  PAY -- pay link --> GW[Gateway webhook: verified automatically, P-10]
  PAY -- bank transfer --> ST[Bank statement imported and matched, P-11]
  PAY -- cash or cheque --> OFF[Recorded by treasurer, P-12 or P-13]
  PAY -- says already paid --> CL[Payment claim: awaiting verification]
  CL --> ST
  CL --> OFF
  GW & ST & OFF --> ALLOC[Allocated to oldest dues, P-14]
  ALLOC --> RCP[Receipt sent]
  ALLOC --> ADV[Extra amount kept as advance]
  INV --> LATE{Unpaid after due date plus grace}
  LATE -- yes --> LF[Late fee invoice, P-02, and reminders]
  RCP & LF --> BOOKS[Ledger, reports, Open Books, period close]
```

Specs: `../accounting/posting-rules.md`, `../accounting/calculation-rules.md`, `../accounting/reconciliation-rules.md`.
