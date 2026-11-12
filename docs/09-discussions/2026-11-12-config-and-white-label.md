# Rename any time, white label and theme in config

Date: 12 November 2026.

**Founder direction:** one config to change the name everywhere; the whole system config-driven; themes in config; future-proof, maintainable, scalable.

**Discussion**
- What one file can change: names, logo, colours, fonts, support details, template text, legal page values.
- What it cannot: WhatsApp display name and templates, SMS sender and DLT templates, app store listing, mobile package IDs, domain, trademark (runbook RB-11).
- Config versus data versus code: brand and theme are config; a society's own data is data; ledger, permissions, tenancy and security stay code.
- White label in three levels: product brand (wave 1), society branding (wave 1), partner white label (designed now, built in wave 2 or 3).
- Audit found plans hard-coded in the database and feature flags missing (GEN-14); both fixed.
- The validator found the placeholder colour failing WCAG contrast (2.56:1); fixed.

**Landed in:** ADR-0005, `04-specs/config/` (spec, starter files, schemas, validator, brand lint), runbook RB-11, tickets W1-S0-06 and W1-S6-07.
