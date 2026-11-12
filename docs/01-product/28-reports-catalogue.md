# 28. Reports catalogue

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 28. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

All reports are produced by the report engine (ANL-02), respect role permissions, and export to PDF and CSV. **Pri** is the priority of the report; **Wave** is when it ships with its module.

| Report | Module | Main audience | Key filters | Pri | Wave |
| --- | --- | --- | --- | --- | --- |
| Unit and resident list | RES | Committee, manager | Tower, status, owner or tenant | P0 | W1 |
| Tenant agreement expiry | RES | Manager | Date range | P1 | W2 |
| Vehicle and parking allocation | RES | Manager, guard | Tower, slot type | P1 | W2 |
| Demand register | FIN | Treasurer | Cycle, head, tower | P0 | W1 |
| Collection register | FIN | Treasurer, committee | Date, mode, head | P0 | W1 |
| Aging and defaulters | FIN | Treasurer, committee | Bucket, tower | P0 | W1 |
| Receipts and payments | FIN | Treasurer, auditor | Period | P0 | W1 |
| Income and expenditure | FIN | Committee, auditor | Period, comparison | P0 | W1 |
| Balance sheet and trial balance | FIN | Treasurer, auditor | As-of date | P0 | W1 |
| Ledger and day book | FIN | Treasurer, auditor | Account, date | P0 | W1 |
| Bank reconciliation | FIN | Treasurer, auditor | Account, period | P0 | W1 |
| Fund statement | FIN | Committee | Fund, period | P0 | W1 |
| Vendor ledger and payables | FIN | Treasurer | Vendor, status | P1 | W2 |
| Budget versus actual | FIN | Committee | Head, period | P1 | W2 |
| TDS and GST summaries | FIN | Treasurer, accountant | Period, section | P1 | W2 |
| Utility consumption and billing | FIN, IOT | Treasurer, manager | Unit, period | P1 | W3 |
| Entry log and visitor history | GATE | Committee, manager | Date, unit, gate | P0 | W2 |
| Delivery and vehicle log | GATE | Manager | Date, gate | P1 | W2 |
| Staff and domestic help attendance | GATE, STF | Manager | Date, role | P1 | W3 |
| Patrol and incident register | GATE | Supervisor, committee | Date, severity | P1 | W3 |
| Guard performance | GATE | Supervisor, agency | Guard, period | P2 | W3 |
| Notice reach and read rate | COM | Secretary | Notice, audience | P1 | W2 |
| Poll and survey results | COM, GOV | Committee | Poll | P1 | W2 |
| Moderation log | COM | Committee | Period | P2 | W3 |
| Ticket summary and SLA compliance | HLP | Manager, committee | Category, period | P0 | W2 |
| Vendor performance | HLP | Committee | Vendor, period | P1 | W2 |
| Asset and warranty expiry | HLP | Manager | Asset type, date | P1 | W3 |
| Complaints and fines | HLP | Committee | Period | P1 | W3 |
| Amenity utilisation and income | FAC | Manager, treasurer | Amenity, period | P1 | W2 |
| Attendance and overtime | STF | Manager | Staff, period | P1 | W3 |
| Payroll register | STF | Treasurer | Month | P1 | W3 |
| Agency headcount reconciliation | STF | Manager | Agency, month | P2 | W3 |
| Meeting attendance and resolutions | GOV | Secretary | Period | P1 | W2 |
| Compliance status and document expiry | GOV | Committee | Category, date | P1 | W3 |
| Election results | GOV | Committee | Election | P2 | W3 |
| Device uptime and alert response | IOT | Manager | Device type, period | P1 | W3 |
| Consumption anomalies | IOT | Manager | Unit, period | P1 | W3 |
| Marketplace orders and commission | MKT | Platform, committee | Category, period | P2 | W4 |
| Society revenue share | MKT, FIN | Treasurer | Period | P2 | W4 |
| Society health score | ANL | Committee, platform | Society | P1 | W2 |
| Portfolio comparison | ANL | FM company, builder | Metric | P1 | W3 |
| Annual report | ANL | Committee | Year | P2 | W3 |
| Audit log extract | PLT | Admin, auditor | User, action, date | P0 | W1 |
| Message volume and cost | INT, ANL | Platform | Society, type | P1 | W2 |

## 28.1 Report standards

- Every financial report shows the date and time of generation, the period, the basis (accrual or cash) and the reporting entity.
- Every figure in a financial report links to its supporting entries, so an auditor can drill down.
- Reports that must match each other (for example the aging total and the receivable account balance) have automated reconciliation checks that run before release.
