# ADR-0003: Contract-first API and frontend-first delivery

Status: Accepted (founder to confirm)
Date: 2026-11-12

## Context

The founder is a frontend developer and the only engineer; backend, database and infrastructure code is written with AI assistance. The first goal is a working admin dashboard that can be demonstrated to societies (starting with RGHCL projects in Bengaluru).

## Decision

1. **The API contract is written first.** `docs/04-specs/api/openapi.yaml` defines every wave 1 endpoint, request, response and error before implementation. It is generated from `docs/04-specs/api/endpoint-catalogue.md` intent and kept in sync by review.
2. **The web app is built against mocks first.** Mock Service Worker (MSW) handlers are generated from the OpenAPI file, with realistic seed data from `docs/04-specs/data/seed-and-demo-data.md`. The admin dashboard becomes clickable and demonstrable before the backend exists.
3. **The backend then implements the same contract**, module by module, test first. A contract test in CI fails if the FastAPI-generated OpenAPI differs from the approved file in a breaking way.
4. **Screens switch from mock to real API one at a time** behind a per-feature setting, so the demo keeps working throughout.

## Consequences

- Early demos are possible within the first weeks of building.
- Any change to the contract is a reviewed change to `openapi.yaml`, not an accident in backend code.
- Mock data must look real (Indian names, Rs amounts, Kannada and English) so demos are credible, but must never contain real resident data.
- The backend may add endpoints, but may not change approved ones inside v1 without an ADR.
