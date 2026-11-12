# Navigation maps

Status: Draft. Visual version of `../design/information-architecture.md` and `../mobile/`. Page IDs as in `../design/page-inventory.md`.

## D-70 Admin web (wave 1)

```mermaid
flowchart LR
  H[A-03 Home] --- RES[Residents]
  H --- BIL[Billing]
  H --- COL[Collections]
  H --- EXP[Expenses]
  H --- ACC[Accounts]
  H --- CMN[Community]
  H --- HLP[Helpdesk]
  H --- APR[A-44 Approvals]
  H --- SET[Settings]
  RES --- R1[A-06 Units] --- R2[A-07 Unit detail]
  RES --- R3[A-08 People] --- R4[A-09 Person]
  RES --- R5[A-11 Join requests]
  RES --- R6[A-10 Imports]
  BIL --- B1[A-18 Billing runs] --- B2[A-19 Run detail]
  BIL --- B3[A-20 Invoices] --- B4[A-21 Invoice detail]
  BIL --- B5[A-29 Adjustments]
  BIL --- B6[A-17 Policies]
  BIL --- B7[A-16 Charge heads]
  COL --- C1[A-22 Overview]
  COL --- C2[A-23 Claims]
  COL --- C3[A-24 Record payment and cheques]
  COL --- C4[A-25 Reconciliation]
  COL --- C5[A-26 Suspense]
  COL --- C6[A-27 Payments and receipts]
  COL --- C7[A-28 Defaulters]
  EXP --- E1[A-30 Expenses] --- E2[A-31 Expense detail]
  EXP --- E3[A-32 Vendors]
  ACC --- K1[A-33 Journals]
  ACC --- K2[A-34 Ledger]
  ACC --- K3[A-35 Reports]
  ACC --- K4[A-36 Periods]
  ACC --- K5[A-14 Chart of accounts]
  ACC --- K6[A-15 Opening balances]
  ACC --- K7[A-37 Open Books]
  CMN --- M1[A-38 Notices] --- M2[A-39 Delivery report]
  CMN --- M3[A-40 Polls]
  HLP --- T1[A-41 Tickets] --- T2[A-42 Ticket detail]
  HLP --- T3[A-43 Helpdesk settings]
  SET --- S1[A-05 Society settings]
  SET --- S2[A-12 Members and roles]
  SET --- S3[A-45 Messages]
  SET --- S4[A-46 Privacy]
  SET --- S5[A-47 Plan]
  SET --- S6[A-13 Audit log]
```

## D-71 Resident web (wave 1) and public pages

```mermaid
flowchart LR
  subgraph Public
    P1[P-01 Sign in]
    P2[P-02 Join with invite]
    P3[P-03 Pay page] --> P4[P-04 Result]
    P5[P-05 Receipt check]
  end
  P1 --> HOME[R-03 Home]
  P2 --> HOME
  HOME --- PAY[R-04 Dues and pay]
  PAY --- PAY1[R-05 Invoice]
  PAY --- PAY2[R-06 Report payment]
  PAY --- PAY3[R-07 History and receipts]
  HOME --- HD[R-09 My tickets]
  HD --- HD1[R-10 Raise]
  HD --- HD2[R-11 Detail]
  HOME --- NT[R-08 Notices]
  NT --- NT1[R-12 Polls]
  HOME --- MORE[R-13 More]
  MORE --- MO0[R-18 My blocks] --- MO00[R-19 Block dues]
  MORE --- MO1[R-14 Directory]
  MORE --- MO2[R-15 Open Books]
  MORE --- MO3[R-16 Privacy]
  MORE --- MO4[A-48 Profile and security]
```

## D-72 Resident app tabs (wave 2)

```mermaid
flowchart LR
  APP[Resident app] --- T1[Home RA-05]
  APP --- T2[Pay]
  APP --- T3[Visitors]
  APP --- T4[Helpdesk RA-16]
  APP --- T5[More RA-21]
  T2 --- T21[RA-06 Dues and pay] & T22[RA-07 Invoice] & T23[RA-08 Report payment] & T24[RA-09 Receipts]
  T3 --- T31[RA-10 Passes] & T32[RA-11 New pass] & T33[RA-12 Frequent visitors] & T34[RA-14 Entry history] & T35[RA-15 Expected delivery]
  T1 --- T11[RA-13 Visitor approval] & T12[RA-17 Notices and polls] & T13[RA-18 Bookings]
  T5 --- T51[RA-22 Directory] & T52[RA-23 Open Books] & T53[RA-24 Privacy] & T54[RA-19 My staff, wave 3] & T55[RA-20 SOS, wave 3]
```

## D-73 Guard app (wave 3)

```mermaid
flowchart LR
  REG[GA-01 Register device] --> SH[GA-02 Shift start] --> HOME[GA-03 Gate home]
  HOME --- G1[GA-04 Scan pass]
  HOME --- G2[GA-05 Walk-in]
  HOME --- G3[GA-06 Pending]
  HOME --- G4[GA-07 Delivery]
  HOME --- G5[GA-08 Staff and help]
  HOME --- G6[GA-09 Inside now]
  HOME --- G7[GA-10 Vehicles]
  HOME --- G8[GA-12 Patrol]
  HOME --- G9[GA-13 Incident]
  HOME --- G10[GA-15 SOS alerts]
  HOME --- G11[GA-16 Sync status]
  HOME --- G12[GA-17 Settings]
  HOME --> HO[GA-14 Handover] --> SH
  G1 & G2 -.-> W[GA-11 Watchlist alert when matched]
```
