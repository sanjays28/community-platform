# Delivery rhythm

Status: Living document, 14 November 2026. How work moves from the backlog to Done. Details of each step are in `gstack-operating-model.md` and `definition-of-ready-and-done.md`.

## 1. Where the plan lives

The master is `docs/05-delivery/backlog/wave-1.md`. The GitHub project "CommunityOS Wave 1" and issues #3 to #116 are a mirror for tracking. Ticket order in the file maps to issue order. To change a ticket, change the file first, then update the issue.

## 2. One ticket at a time

1. Plan the ticket.
2. The founder approves the plan.
3. Write the tests first.
4. Build on a branch.
5. Run `/review`. Run `/cso --diff` when the change is sensitive or adds dependencies.
6. CI passes.
7. The founder reviews.
8. Open a pull request whose description contains "Closes #N".
9. Merge. The card moves to Done.

## 3. Specs are approved just in time

Specs are approved for the next sprint only, not all at once. Before a sprint starts, the founder approves the specs that sprint needs.

## 4. Sprint length

Sprint length is an assumption: two weeks. Measure real speed over the first two or three sprints. Milestone dates are set only after that.

## 5. Weekly review

A 30-minute founder review every week: what was merged, what is blocked, what is next, and any decision waiting for the founder.
