# Admin: society setup and settings

## A-04 Society setup wizard

- **Purpose:** take a new society from nothing to its first published bill in one sitting (PLT-08 target: 100 units in 60 minutes of focused work).
- **Who:** the person who created the society (president role) and anyone with `plt.society.update`. **Route:** `/a/:societyId/setup`, or `/start` before a society exists.
- **API:** `post_societies`, `patch_societies_society_id`, `get_setup_checklist`, `post_blocks`, `post_files`, `post_files_file_id_complete`, `post_imports`, `get_imports_import_id`, `post_imports_import_id_commit`, `post_bank_accounts`, `post_invitations`, `post_billing_policies`, `post_billing_policies_policy_id_versions`, `put_settings`.

**Steps (left rail shows progress; each step saves on "Continue"; user can leave and resume):**

| Step | Content | Fields and rules |
| --- | --- | --- |
| 1 Society details | Name, **community type** ("What kind of community is this?": apartment society, villa or gated layout, plotted layout, mixed township, under-construction project, government housing; from `presets.json`, with a one-line description each), legal form, registration number (optional if `not_formed`), address, pincode, GSTIN (optional), PAN (optional), plan | Name 3 to 120 characters; pincode 6 digits; GSTIN format check if given |
| 2 Towers and units | Labels follow the community type ("Towers and flats", "Phases and plots", or both for a mixed township). Either add blocks and units manually (grid for flats: unit number, floor, BHK, carpet area, super built-up area, occupancy; grid for villas and plots: plot number, plot area, built status (vacant plot, under construction, built), occupancy) or import from the template (A-10 flow inline) | Unit numbers unique; areas positive with up to 2 decimals; import dry run must show zero errors before commit |
| 3 Residents | Import owners and tenants (template) or skip and invite later | Phone numbers validated; one billing contact per unit (default owner) |
| 4 Bank and payments | Society bank account (bank, account number, IFSC, UPI ID with payee name and merchant or personal, for direct UPI); payment gateway optional and off by default (connect later allowed) | Account number shown masked after save; IFSC 11 characters |
| 5 Committee | Invite treasurer, secretary and other committee members by phone with role | At least two people able to approve money before step 7 (maker-checker) |
| 6 Billing setup | Choose template (flat rate, per sq ft, by BHK, mixed), enter rates and sinking fund, due days, late fee rule; live preview of 5 sample units and the total | Uses `post_policy_versions_version_id_simulate` for preview |
| 7 Opening balances | Import unit dues and advances, bank balance, fund balances, or "start from zero" | Hands over to A-15 |
| 8 Done | Checklist summary; buttons "Create first billing run" (A-18) and "Send welcome message to residents" (A-38 with template) | |

**Acceptance:**

1. A tester with the 200-unit demo spreadsheet reaches step 8 in under 60 minutes.
2. Leaving at any step and returning resumes at the same step with data kept.
3. Step 5 blocks "Continue" with a clear message if fewer than two money approvers exist.
4. Every created record appears in the audit log (A-13).

## A-05 Society profile and settings

- **Who:** view `plt.society.read`; edit `plt.settings.manage` (settings) and `plt.society.update` (profile). **Route:** `/a/:societyId/settings`.
- **API:** `get_societies_society_id`, `patch_societies_society_id`, `get_settings`, `put_settings`.

**Tabs and fields:**

| Tab | Fields | Notes |
| --- | --- | --- |
| Profile | Name, legal form, registration number, GSTIN, PAN, address, default language, logo (wave 2) | |
| Billing | Due days (1 to 60), invoice rounding (paisa or rupee), settlement order (drag to reorder: late fee, arrears, maintenance, funds, other) | Changing settlement order affects only future allocations; show that note |
| Late fees | Mode (none, flat once, flat monthly, percent monthly), grace days, flat amount, rate (percent with up to two decimals, stored as basis points), maximum per invoice, minimum outstanding | Live example: "A Rs 5,000 bill unpaid 40 days after due date will get Rs 100 on 30 Nov and Rs 100 on 30 Dec" computed client-side from the rules in `../../accounting/calculation-rules.md` section 7 for display only |
| Reminders | On or off, buckets (checkboxes), channels order, minimum outstanding | |
| Approvals | Expense approval bands (up to Rs X needs N approvals from roles); notice approval required; cash payment maker-checker limit | Bands must be increasing and end with "above" |
| Reconciliation | Auto-verify on or off; auto-verify limit; single-officer limit for statement matches; attestation days | Auto-verify off by default (limit Rs 10,000 when on); single-officer limit Rs 25,000; attestation within 7 days (reconciliation-rules.md section 8). Changing these needs step-up and notifies all officers |
| Helpdesk | Reopen window days, auto-close days | |
| Block administration (when `res.block_admin` is on) | Block label (block, tower, wing, lane, sector), allow representatives to publish non-emergency block notices directly (default off), maximum representatives per block (default 3) | Values are in `block_admin` of the settings; changing them needs step-up like other settings |
| Collection coordination (when `fin.module` is on; `fin.block_collection.manage`) | State (off or on), which of read, follow-up and remind are allowed, limits (per unit gap days, per period maximum, per representative daily maximum, gap from an automatic reminder), pending activation, reported reminders | Uses `get_block_collection_settings`, `put_block_collection_settings` (switch off, remove capabilities, tighten limits: one officer), `post_block_collection_activation` and its approve and cancel operations (switch on or widen: two different officers, including the treasurer, each with step-up). Limits looser than 7 days, 2 per period, 30 a day, 3 days are refused (`fin.block_collection.limit_too_loose`). The plain-language privacy line shown to residents is previewed here. |
| Communication | Quiet hours, languages offered to residents | |

**Rules:** each tab saves separately with `version`; on `common.stale_version` reload that tab only. Changes are audited with before and after values.

**Acceptance:**

1. A secretary without `plt.settings.manage` sees settings read-only.
2. The late fee example text changes immediately as rules change and matches `../../accounting/calculation-rules.md` example 7.1 for the same inputs.
3. Invalid approval bands show inline errors and do not save.
