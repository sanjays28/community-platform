# 23. Module 12: Analytics, reporting and insights (ANL)

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 23. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

**Purpose.** Give every role a clear view of how the society is doing, and give the platform team and operators the evidence to improve. Module reports are defined in each module; this module provides the shared engine, dashboards and cross-module insights.

**Users.** Committee, manager, FM company, builder, auditor, platform team.

## 23.1 Requirements

| ID | Feature | Description | Pri | Wave |
| --- | --- | --- | --- | --- |
| ANL-01 | Role dashboards | Home dashboards for president, treasurer, secretary, manager and resident with the metrics each role needs | P0 | W1 |
| ANL-02 | Report engine | Parameterised reports with filters, grouping, totals, export to PDF, CSV and spreadsheet, and scheduled delivery | P0 | W1 |
| ANL-03 | Report catalogue | The reports in section 28, versioned, each with owner module and permission | P0 | W1 |
| ANL-04 | Society health score | Composite of collection rate, ticket resolution, resident engagement, compliance status and financial health | P1 | W2 |
| ANL-05 | Alerts on metrics | Threshold alerts such as collection below target, SLA breach rate, budget overrun | P1 | W2 |
| ANL-06 | Custom report builder | Choose fields and filters from approved datasets to build and save reports | P2 | W3 |
| ANL-07 | Portfolio analytics | Cross-society view for FM companies and builders with benchmarks and drill-down | P1 | W3 |
| ANL-08 | Benchmarking | Anonymous comparison with similar societies on cost per unit, collection rate and complaint resolution | P2 | W4 |
| ANL-09 | Predictive insights | Defaulter risk, likely maintenance failures, energy anomalies; always explained and advisory | P2 | W4 |
| ANL-10 | Natural-language questions | Ask a question about the society's data and get an answer with the source report, within the asker's permissions | P2 | W4 |
| ANL-11 | Data export and warehouse | Scheduled export to the customer's own storage or BI tool | P2 | W4 |
| ANL-12 | Product analytics | Feature usage, funnels, retention and onboarding drop-off for the platform team | P0 | W1 |
| ANL-13 | Operations analytics | Support volume, message volume and cost, gateway success rate, job failures | P1 | W2 |
| ANL-14 | Annual report | Auto-compiled yearly report for general body meetings: finances, activity, issues, achievements | P2 | W3 |

## 23.2 User stories

| Story | Acceptance criteria |
| --- | --- |
| As a president I see on one screen whether collection, complaints and compliance are on track so that I know where to act | The dashboard loads in under 3 seconds and each tile opens the underlying report |
| As an FM company owner I can compare my fifteen societies so that I can find the ones in trouble | Portfolio view ranks societies by chosen metric and flags outliers with the reason |
| As a treasurer I can schedule the monthly collection report to go to the committee so that I do not send it by hand | The report is generated on the chosen day, delivered by email and WhatsApp and stored in the document library |

## 23.3 Business rules

- Dashboards and reports follow the same permissions as the underlying data; a person never sees a figure they could not open as a record.
- Benchmarks use only anonymised, aggregated data from societies that opt in, with a minimum cohort size to prevent identification.
- A block summary shows operational figures only (tickets, response times, notice reach, occupancy) for the blocks of the viewer; counts under 5 show as fewer than 5; collection tiles appear only with the collection read capability (PLT-24, FIN-40).
- Predictive outputs are labelled advisory, show the inputs they used and never trigger penalties or access changes automatically.
- Natural-language answers cite the report or records used and refuse questions outside the asker's permissions.

## 23.4 Key screens

Role dashboards, report library, report viewer, scheduler, portfolio dashboard, benchmark view, alert rules, health score breakdown.

## 23.5 Entities and technical notes

Entities: Dashboard, Widget, ReportDefinition, ReportRun, ReportSchedule, Metric, MetricSnapshot, AlertRule, BenchmarkCohort. Heavy reports read from replicas or pre-aggregated tables so that they do not slow the transaction path; the first waves use database views and materialised summaries, with a warehouse only when volume demands it.
