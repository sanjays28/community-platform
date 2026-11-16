# Fixtures

Empty on purpose. W1-S0-05 (demo data generator) exports the Sunrise Residency fixtures here, and a later ticket lets the mock handlers
serve them and keep an in-memory copy for writes (docs/04-specs/data/seed-and-demo-data.md section 35). Until then the handlers answer
with deterministic placeholder data built from the contract, and `GET /v1/me` is the one hand-written response (fictitious data only).
