# 42. Infrastructure, environments and scaling

> Source: CommunityOS BRD and PRD (online master, Nov 2026), section 42. If this file conflicts with docs/04-specs, the spec wins (see docs/05-delivery/decisions/ADR-0001).

## 42.1 Environments

| Environment | Purpose | Data | Who deploys |
| --- | --- | --- | --- |
| Local | Each developer's machine with Docker Compose (Postgres, Redis, mail and SMS catchers, object-storage emulator) | Seed data from scripts | Developer |
| Dev | Shared integration of the main branch | Synthetic data | CI on every merge |
| Staging | Production copy for final checks and load tests | Synthetic or anonymised data only, never real resident data | CI on release tag, after approval |
| Production | Live societies | Real data, India region | CI on release tag, after staging sign-off |

Staging and production run in separate AWS accounts so a mistake in one cannot touch the other.

## 42.2 Production architecture on AWS (Mumbai, ap-south-1)

| Component | Service | Notes |
| --- | --- | --- |
| Web app | Vercel (India edge) or AWS (CloudFront with containers) | Choose one in wave 1; both serve Next.js. Keep all data calls to the API in India |
| API | Containers on ECS Fargate behind an Application Load Balancer | Stateless; scale by adding tasks; at least 2 tasks in different zones |
| Workers | Separate ECS service running job and outbox consumers | Scaled on queue depth |
| Database | Amazon RDS for PostgreSQL, Multi-AZ | Automatic failover; RDS Proxy for connection pooling; read replica from wave 2 |
| Redis | Amazon ElastiCache, Multi-AZ (wave 2) | Pub/sub, rate limits, short-lived codes; never the only copy of data. Feature switch broadcasts move here from PostgreSQL `LISTEN`/`NOTIFY` in wave 2, keeping PostgreSQL as fallback (feature-control section 10.1) |
| Files | S3 with private buckets, signed URLs, lifecycle rules; CloudFront for public assets | Virus scan on upload; images resized |
| Secrets | AWS Secrets Manager | Rotated; never in code or environment files in the repo |
| Email and SMS | Providers behind interfaces (section 24) |  |
| DNS and TLS | Route 53, AWS Certificate Manager | TLS 1.2 or later everywhere |
| Backups | RDS point-in-time recovery (at least 14 days), daily snapshot copied to the Hyderabad region (ap-south-2) | Restore tested monthly (NFR-09) |

## 42.3 Sizing method

Capacity is planned with simple formulas, then confirmed by load tests. All inputs are assumptions until measured.

```text
peak requests per second = peak active users x requests per user per minute / 60 x spike factor
API tasks needed         = peak requests per second / measured requests per second per task, plus 50% headroom
database connections     = API tasks x pool size per task (kept under the RDS Proxy limit)
```

**Worked example at the design point (400,000 units, section 30):**

| Input | Assumption | Result |
| --- | --- | --- |
| App users | 2.5 per unit | 1,000,000 users |
| Peak hour (billing day evening) | 10% of users active | 100,000 users in the hour |
| Requests per active user | 20 in a 5-minute session | 2,000,000 requests in the hour, about 560 per second on average |
| Spike factor within the hour | 3 | about 1,700 requests per second at the top |
| One API task (async FastAPI, database-bound) | 150 requests per second, to be measured | about 12 tasks, 18 with headroom |
| Gate entries | 20 per unit per month | 8 million a month, peak about 10 writes per second; small for PostgreSQL |

The conclusion: at the design point the load is moderate for PostgreSQL and stateless containers. The real risks are slow queries, missing indexes and too many database connections, which section 40.7 and the load tests address, not raw machine size.

## 42.4 Scaling stages

| Stage | Size (assumed) | Setup | Trigger to move on |
| --- | --- | --- | --- |
| 1 Pilot | Up to 50 societies, about 10,000 users | 2 API tasks, 1 worker, RDS Multi-AZ small instance, no Redis | Paying customers beyond pilot, or CPU above 60% at peak |
| 2 Growth | Up to 1,000 societies, about 250,000 users | Autoscaling 2 to 8 API tasks, 2 to 4 workers, larger RDS, read replica for reports, Redis, CloudFront | Database CPU above 60% at peak or replica lag hurting reports |
| 3 Scale | Up to 5,000 societies, about 1,000,000 users | Gate and IoT ingestion split into their own services (same code base, separate deployment), several read replicas, partitioned large tables, dedicated reporting database | Single primary database nearing its limits after tuning |
| 4 Large | Beyond the design point | Shard by society (each society lives wholly in one database cluster; a directory maps society to cluster), or distributed PostgreSQL (Citus) | Only when measured; most products never need it |

Because every table carries `society_id` and every request runs in one society's context (section 39.4), sharding later is a routing change, not a rewrite. This is the main reason for the tenancy rules.

## 42.5 Load and resilience testing

- Tool: k6 or Locust, scripts kept in the repository.
- Scenarios: billing-day evening (payments and receipts), morning gate rush, monthly billing run for 2,000 societies, notice blast to 100,000 residents, report generation.
- Data: staging seeded to the design point with synthetic societies.
- Pass criteria: the latency and error targets in section 30 at 1.5 times the expected peak.
- Before each wave release: one load test and one failure drill (database failover, worker crash, messaging provider down).

## 42.6 Deployment

1. A pull request merges to `main` after review and green CI.
2. CI builds container images, runs migrations against dev, deploys to dev, and runs smoke tests.
3. A release tag deploys to staging; end-to-end and load tests run; a person approves.
4. Production deploy: migrations (expand phase only) run first, then a rolling update of API and worker tasks; health checks gate each step; automatic rollback on failed health checks.
5. Mobile: EAS Build for store releases, EAS Update for JavaScript-only fixes, staged rollout (10%, 50%, 100%).
6. Feature flags turn new features on per society (GEN-14), so code can ship before it is switched on. Every server and worker listens for feature switch changes (`feature_changed`) and clears its cache at once; the platform kill switch reaches every server within 2 seconds (PLT-23).

## 42.7 Cost control

- Measure cost per society per month (infrastructure, messaging, storage) from wave 1 and compare with the unit economics in section 5.
- Autoscale down at night; use savings plans or reserved instances only after usage is stable.
- Storage lifecycle rules move old files to cheaper tiers and delete expired visitor photos.
- Message budgets per society (section 27.1) are the largest controllable cost.
