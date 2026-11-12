# Online documents synced with the repository (12 November 2026)

The founder asked to update the online documents as well. The repository `docs/` folder stays the master copy (ADR-0001); the online copies were brought in line once so they do not mislead readers.

- **Combined BRD and PRD (online):** snapshot notice rewritten; requirement rows added or changed: GEN-14, GEN-21, GEN-22, PLT-16 (now P0, W1), PLT-18 to PLT-23, RES-17 to RES-19, FIN-37 to FIN-39, HLP-23, FAC-19; PLT user stories, business rules and key screens; unit economics paragraph after 5.3; new section 49 summarising ADR-0005 to ADR-0007, feature control, villas, direct UPI, spend plan, roles, D-9 to D-11 and OQ-18 to OQ-20.
- **Early PRD draft (online):** marked as superseded, with a link to the combined document.
- **Architecture review (online):** sync notice and an addendum covering config, feature control and API enforcement, direct UPI, villas, roles and cost posture.
- **Flows viewer:** unchanged (it shows flows, not requirements).

If the online and repository versions ever disagree, the repository wins.

## Docs site and mirrors (same day)

To avoid losing documentation, `docs/` was confirmed as the single source of truth (it is also what gstack and Claude Code read). The online documents were exported into `docs/10-online-documents/` as read-only mirrors, with the four embedded diagrams restored as SVG. A MkDocs site (`mkdocs.yml`, `tools/docs-site/`) generates navigation and search from `docs/`, and `tools/docs-site/check_docs.py` proves nothing is missing. Hosting is open decision D-12; the site must stay private.
