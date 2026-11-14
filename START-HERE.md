# START HERE: where we are and what to do next

Last updated: 12 November 2026. Update the checkboxes as you go; this file is the bookmark for the whole project.

## Where we are

Documentation is complete for planning and wave 1 build: requirements, flows and journeys (58 diagrams), specs, schema, API contract, mobile plans, delivery plan, operations and compliance. **No product code exists yet.** Every spec is Draft until you approve it.

**Reading the documents:** run `mkdocs serve` (see `tools/docs-site/README.md`) for a searchable site over everything in `docs/`, including the archived online documents.

## The next steps, in order

### Step 1: Read and see the product (1 to 2 days)

- [ ] Open `docs/04-specs/flows/README.md` and follow its reading order (the rendered images are in `docs/04-specs/flows/rendered/`).
- [ ] Read `docs/00-index.md` once to know where things are.
- [ ] Read `docs/05-delivery/startup-readiness-gap-analysis.md`.

### Step 2: Outside work (decided: build first, register the business later)

Building does not need a registered business. Every provider has a test mode that needs no business papers:
- Razorpay test mode (test keys right after sign-up) for sprint 10.
- WhatsApp Cloud API test phone number, which sends to up to 5 verified numbers, for sprint 9.
- A fake SMS provider in dev; Amazon SES sandbox (verified addresses only) for email.

What does need a registered business: the pilot with real residents. SMS DLT, WhatsApp business verification, live Razorpay keys and invoices to a paying society all need business documents (incorporation or proprietorship with Udyam and GST, PAN, a current account). Together these take about 6 to 8 weeks, so:

- [ ] **Now (free, 30 minutes):** check that the name "CommunityOS" is free (trademark search, domain, app store names) before it goes into code, templates and the domain. Changing it after DLT and template approval is painful.
- [ ] Find a chartered accountant to review the accounting specs, and a part-time senior backend reviewer.
- [ ] **At sprint 12 (about 8 weeks before the pilot):** register the business, then apply for DLT, WhatsApp verification and live Razorpay keys (backlog ticket W1-S12-06; `docs/07-security-compliance/legal-and-compliance-checklist.md` items 3 to 5).

### How we run the project

Stage gates, the weekly rhythm and the Friday update are in `docs/05-delivery/gstack-operating-model.md` section 9. In your first weekly update, write how many hours a week you can give this project; the sprint dates follow from that number.

### Step 3: Talk to customers (next 2 weeks, in parallel with step 4)

- [ ] 8 to 10 interviews using `docs/05-delivery/customer-interview-guide.md`, starting with your own RGHCL project.
- [ ] Update personas, journey scores and open questions from what you hear.

### Step 4: Approve the first specs

- [ ] ADR-0001 to ADR-0007 (`docs/05-delivery/decisions/`). ADR-0005 (config and brand) and ADR-0007 (feature control) are foundations built in sprints 0, 1 and 6; ADR-0006 (direct UPI) stays Proposed until your society's bank confirms a merchant UPI ID.
- [ ] Design system, information architecture, capability matrix, config spec (`docs/04-specs/config/README.md`), feature control spec (`docs/04-specs/platform/feature-control.md`), platform console screens S-01 to S-07, screen specs for sprints 1 and 2.
- [ ] Change each file's status line to `Approved, Sanjay, <date>` and update `docs/04-specs/README.md`.
- [ ] Optional but recommended: sketch the 8 key screens listed in the gap analysis and show them to 3 committee members (ticket W1-S0-07).

### Step 5: Phase 0 bootstrap

- [ ] Follow `docs/05-delivery/phase-0-bootstrap.md` steps 1 to 8 (repository, gstack, skeleton, CI, dev environment, API client and mocks).

### Step 6: Build wave 1

- [ ] Work ticket by ticket from `docs/05-delivery/backlog/wave-1.md`, using the loop in `docs/05-delivery/gstack-operating-model.md`.
- [ ] Milestone M1 (end of sprint 4): clickable admin dashboard on mock data. Use it for demos and usability tests.

## How to continue with Claude

Start a new message in this project with, for example:

- "Continue from START-HERE step 4: help me review and approve the design system."
- "Continue from START-HERE step 5: build ticket W1-S0-01 (monorepo skeleton)."
- "Interview notes attached: update the personas, journeys and open questions."

Mention the step number and attach or paste anything new (interview notes, decisions). The `docs/` folder in your repository is the master copy; if you changed files, attach the changed ones.
