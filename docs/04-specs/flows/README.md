# Flows and diagrams

Status: Draft. 58 diagrams in Mermaid (renders on GitHub and in VS Code with a Mermaid extension). Rendered SVG images are in `rendered/`, named by diagram id. Regenerate after any edit with `python docs/04-specs/flows/render_diagrams.py`; a failed render means a syntax error.

Rule: diagrams illustrate the specs. When a flow and a spec disagree, the spec wins and the diagram must be fixed in the same pull request. When a spec changes, update its diagrams.

| File | Diagrams | What you see |
| --- | --- | --- |
| `01-ecosystem-and-lifecycles.md` | D-01 to D-04 | Who uses what; society, resident and money lifecycles |
| `02-user-journey-maps.md` | D-10 to D-18 | Journeys for secretary, treasurer, resident (pay, complaint), secretary (notice and poll), auditor, resident and guard at the gate, guard shift, home buyer |
| `03-user-flows-admin.md` | D-20 to D-39 | Admin task flows: sign-in, setup, import, opening balances, billing run, claims, reconciliation, offline payments, expenses, credit notes, late fees and reminders, notices, tickets, period close, Open Books, roles, support access, privacy requests |
| `04-user-flows-resident-and-public.md` | D-40 to D-45 | Joining, paying from WhatsApp, reporting a payment, complaints, polls, Open Books |
| `05-user-flows-gate-and-mobile.md` | D-50 to D-56 | Passes, walk-ins, deliveries, gate devices and shifts, offline guard, SOS, Construction Tracker to society |
| `06-system-sequences.md` | D-60 to D-67 | Inside the system: sign-in and step-up, gateway payment and webhook, billing publish, statement import, notification fallback, lock-screen approval, offline sync |
| `07-navigation-maps.md` | D-70 to D-73 | Navigation of admin web, resident web, resident app, guard app |

## Suggested reading order to see the app end to end

1. D-01 (ecosystem), D-04 (money lifecycle).
2. D-10 (setting up a society), then D-21, D-22, D-23, D-24.
3. D-11 (treasurer's month), then D-25 to D-30.
4. D-12 and D-13 (resident), then D-41 to D-43.
5. D-70 and D-71 (navigation).
6. Waves 2 and 3: D-16, D-17, D-50 to D-56, D-72, D-73.
