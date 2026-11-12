# Admin: residents and units

## A-06 Blocks and units list

- **Who:** `res.unit.read`; create and edit `res.unit.manage`. **Route:** `/a/:societyId/residents/units`.
- **API:** `get_blocks`, `post_blocks`, `patch_blocks_block_id`, `get_units`, `post_units`.

**Layout:** block filter chips (All, Tower A, Tower B...; "Phase 1, Phase 2" for layouts), search (unit number or owner name), filters (occupancy, has outstanding; unit type and built status for villa and plotted layouts). Columns adapt to unit type: plot area and built status for villas and plots. Actions: "Add unit", "Add block", "Import" (A-10).

**Table columns:** Unit no, Block, Floor, BHK, Carpet area, Occupancy (badge), Owner, Billing contact, Outstanding (Money, red if overdue), Actions (open).

**Rules:** sorting by unit number uses natural order (A-2 before A-10). Footer shows unit count and outstanding total from the API.

**Acceptance:** 3,000 units list paginates smoothly; search "A-10" finds A-101 to A-109 and A-10; outstanding total equals the dashboard figure.

## A-07 Unit detail

- **Route:** `/a/:societyId/residents/units/:unitId`.
- **API:** `get_units_unit_id`, `patch_units_unit_id`, `post_units_unit_id_archive`, `get_units_unit_id_memberships`, `post_units_unit_id_memberships`, `post_unit_memberships_membership_id_end`, `get_units_unit_id_vehicles`, `post_units_unit_id_vehicles`, `post_vehicles_vehicle_id_remove`, `get_units_unit_id_statement`, `get_tickets` (`unit_id`), `get_payment_claims` (`unit_id`).

**Header:** unit number, block, occupancy badge, outstanding (Money), advance (Money), buttons: "Record payment" (A-24 prefilled), "Raise ticket", "Edit".

**Tabs:**

| Tab | Content | Actions |
| --- | --- | --- |
| Overview | Attributes (floor, BHK, areas, parking count), billing contact | Edit attributes (form, `version`) |
| People | Current and past owners, tenants, occupants with dates, billing contact marker | Add person (search existing or create), end membership (date, reason), change billing contact (ends old, starts new) |
| Statement | Unit statement table (date, kind, reference, debit, credit, balance), date range, download PDF | Links to invoice, payment, credit note |
| Vehicles | Plate, kind, sticker | Add, remove |
| Tickets and claims | Recent tickets and payment claims of this unit | Open |

**Rules:** editing area shows a warning: "Area changes apply from the next billing run. Issued bills do not change." Archive is blocked when dues are open (`res.unit.has_open_dues`) unless the president overrides with a reason.

**Acceptance:** statement closing balance equals outstanding minus advance; ending an owner's membership and adding a new owner on the same date passes the overlap rule; a backdated overlap shows `res.membership.overlap`.

## A-08 People list

- **Route:** `/a/:societyId/residents/people`. **API:** `get_people`, `post_people`.
- **Columns:** Name, Phone (masked except last 4 for roles without `res.resident.manage`), Units and relation, Has login, Language, Directory visibility.
- **Filters:** kind (owner, tenant, occupant), has login, unit.

## A-09 Person profile

- **API:** `get_people_person_id`, `patch_people_person_id`, `post_invitations`.
- **Content:** contact details, language, channel preferences, quiet hours, directory visibility, units, login status with "Invite to app" (sends invitation by WhatsApp or SMS).
- **Rules:** changing a phone number of a person with a login requires the person to confirm via code (RES-16), unless done by the person themselves.

## A-10 Import centre

- **Who:** `plt.import.run`. **Route:** `/a/:societyId/residents/imports`.
- **API:** `get_import_templates_kind`, `post_files`, `post_files_file_id_complete`, `post_imports`, `get_imports_import_id`, `post_imports_import_id_commit`.

**Flow:**

1. Choose kind: units, residents, opening balances, vendors, vehicles. Download template (columns in `../../data/import-templates.md`).
2. Upload CSV or XLSX (max 5 MB, 10,000 rows).
3. Dry run starts automatically. Progress, then summary: rows read, rows valid, errors.
4. Errors table: row, column, value, problem (translated), with "Download error report".
5. "Commit" enabled only with zero errors. Commit is all-or-nothing.
6. History list of past imports with who and when.

**Acceptance:** a file with 3 bad phone numbers shows exactly those 3 rows; committing a clean 500-row file creates 500 records and one audit event per batch; re-uploading the same units file reports duplicates instead of creating twins.

## A-11 Join requests and invitations

- **Who:** `plt.member.approve`, `plt.member.invite`. **Route:** `/a/:societyId/residents/join-requests`.
- **Invitation rule:** the role list offers resident roles to every inviter; other roles appear only for holders of `plt.role.manage` (`perm.role_above_inviter` otherwise; capability matrix rule 7). An invitation to a role that requires a second factor arrives as `pending_mfa` and needs activation in A-12.
- **API:** `get_join_requests`, `post_join_requests_request_id_approve`, `post_join_requests_request_id_reject`, `get_invitations`, `post_invitations`.
- **Tabs:** Pending requests (name, phone, unit claimed, relation, proof file, requested on, approve or reject with reason), Invitations (phone, role, unit, sent, expires, accepted).
- **Rules:** approving links the user to the existing person record if the phone matches, otherwise creates one; a claim of "owner" on a unit that already has a primary owner asks the approver whether to add as co-owner or replace (replace ends the old membership).
- **Acceptance:** approval triggers a welcome message to the user; rejection sends the reason; requests older than 30 days show as expired.
