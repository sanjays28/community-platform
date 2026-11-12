"""
Generates docs/04-specs/api/openapi.yaml and docs/04-specs/api/endpoint-catalogue.md
from the single definition below, so the two can never disagree.

Run:  python docs/04-specs/api/generate_api_spec.py
Edit this file (not the outputs) to change the wave 1 contract, then regenerate and commit all three.
Requires: pyyaml
"""
import os
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------------------
# Field mini-language
#   "name:type"        required field
#   "name?:type"       optional or nullable field
#   types: uuid str int paise bool date datetime obj  enum(a|b|c)  [type]  @Schema
# ---------------------------------------------------------------------------

S = {}  # schema name -> list of field specs


def schema(name, *fields):
    S[name] = list(fields)


STD = ["id:uuid", "version:int", "created_at:datetime"]

# Platform and identity
schema("OtpRequest", "phone_e164:str", "channel:enum(sms|whatsapp)", "purpose:enum(sign_in|step_up|phone_change)")
schema("OtpChallenge", "challenge_id:uuid", "expires_at:datetime", "resend_after_seconds:int", "method?:enum(sms|whatsapp|totp)")  # totp: step-up for members who require a second factor (ADR-0009); no code is sent
schema("OtpVerify", "challenge_id:uuid", "code:str")
schema("SocietyMembership", "society_id:uuid", "society_name:str", "role_keys:[str]", "capabilities:[str]", "unit_ids:[uuid]", "requires_mfa:bool", "block_scopes?:[@BlockScope]")
schema("BlockScope", "capability:str", "block_ids:[uuid]")  # PLT-24: for each capability held with scope block, the person's current blocks (computed per request)
schema("Me", "user_id:uuid", "display_name:str", "phone_e164:str", "email?:str", "preferred_language:str", "memberships:[@SocietyMembership]", "mfa_enrolled:bool", "platform_roles:[str]", "session_state:enum(mfa_pending|active)")
schema("MeUpdate", "display_name?:str", "preferred_language?:enum(en|kn|hi|ta|te|ml|mr|bn)", "email?:str")
schema("MfaEnrollStart", "otpauth_uri:str", "secret_display:str", "expires_at:datetime")
schema("MfaEnrollConfirm", "code:str")
schema("MfaEnrolled", "enrolled:bool", "recovery_codes:[str]")
schema("MfaVerify", "code?:str", "recovery_code?:str")  # exactly one (ADR-0009 section 2)
schema("MfaRecoveryCodes", "recovery_codes:[str]", "generated_at:datetime")
schema("Session", "id:uuid", "device_label?:str", "user_agent?:str", "ip?:str", "created_at:datetime", "last_used_at:datetime", "current:bool")
schema("SocietyCreate", "name:str", "legal_form:enum(cooperative|apartment_owners|rwa|company|not_formed|other)", "address_line:str", "city:str", "pincode:str", "state_code:str", "registration_no?:str", "gstin?:str", "plan:str", "community_type?:str")
schema("Society", *STD, "name:str", "legal_form:str", "registration_no?:str", "gstin?:str", "pan?:str", "address_line:str", "city:str", "state_code:str", "pincode:str", "timezone:str", "fy_start_month:int", "default_language:str", "community_type:str", "status:enum(trial|active|grace|suspended|closed)")
schema("SocietyUpdate", "version:int", "name?:str", "registration_no?:str", "gstin?:str", "pan?:str", "address_line?:str", "pincode?:str", "default_language?:str")
schema("SocietySettings", "version:int", "due_days:int", "invoice_rounding:enum(paisa|rupee)", "late_fee:@LateFeeSettings", "reminders:@ReminderSettings",
       "settlement_order:[str]", "auto_verify_enabled:bool", "auto_verify_limit_paise:paise", "cash_maker_checker_limit_paise:paise",
       "statement_single_officer_limit_paise?:paise", "statement_attestation_days?:int",
       "expense_approval_bands:[@ApprovalBand]", "notice_requires_approval:bool", "quiet_hours:@QuietHours", "languages:[str]", "ticket_reopen_days:int", "ticket_auto_close_days:int",
       "block_admin?:@BlockAdminSettings")
schema("BlockAdminSettings", "block_label:enum(block|tower|wing|lane|sector)", "direct_publish_block_notices:bool", "max_representatives_per_block:int")  # PLT-24; collection coordination has its own settings resource
schema("LateFeeSettings", "mode:enum(none|flat_once|flat_monthly|percent_monthly)", "grace_days:int", "flat_paise?:paise", "rate_bp?:int", "max_per_invoice_paise?:paise", "min_outstanding_paise:paise")
schema("ReminderSettings", "enabled:bool", "buckets:[str]", "min_outstanding_paise:paise", "channels:[str]")
schema("ApprovalBand", "up_to_paise?:paise", "levels:int", "approver_role_keys:[str]")
schema("QuietHours", "from:str", "to:str")
schema("SetupChecklist", "items:[@ChecklistItem]", "percent_complete:int")
schema("ChecklistItem", "key:str", "label_key:str", "done:bool", "link:str")
schema("AdminDashboard", "as_of:datetime", "billed_this_month_paise:paise", "collected_this_month_paise:paise", "outstanding_total_paise:paise",
       "collection_rate_bp:int", "units_overdue:int", "suspense_count:int", "suspense_oldest_days?:int", "pending_claims:int",
       "pending_approvals:int", "open_tickets:int", "tickets_sla_breached:int", "unread_alerts:[@Alert]", "collection_trend:[@TrendPoint]")
schema("Alert", "code:str", "severity:enum(info|warning|critical)", "message_key:str", "link?:str")
schema("TrendPoint", "period:str", "billed_paise:paise", "collected_paise:paise")
schema("Block", *STD, "name:str", "floors?:int", "sort_order:int")
schema("BlockCreate", "name:str", "floors?:int", "sort_order?:int")
schema("BlockUpdate", "version:int", "name?:str", "floors?:int", "sort_order?:int")
schema("Unit", *STD, "block_id?:uuid", "block_name?:str", "unit_no:str", "floor?:int", "unit_type:enum(flat|villa|plot|shop|office|other)", "bhk?:int",
       "carpet_area_sqft?:str", "super_built_up_sqft?:str", "plot_area_sqft?:str", "built_status?:enum(vacant_plot|under_construction|built)", "occupancy:enum(occupied|vacant|rented|renovation)", "parking_count:int",
       "owner_name?:str", "billing_contact_name?:str", "outstanding_paise:paise", "archived_at?:datetime")
schema("UnitCreate", "block_id?:uuid", "unit_no:str", "floor?:int", "unit_type:enum(flat|villa|plot|shop|office|other)", "bhk?:int", "carpet_area_sqft?:str", "super_built_up_sqft?:str", "plot_area_sqft?:str", "built_status?:enum(vacant_plot|under_construction|built)", "occupancy:enum(occupied|vacant|rented|renovation)", "parking_count?:int")
schema("UnitUpdate", "version:int", "block_id?:uuid", "unit_no?:str", "floor?:int", "bhk?:int", "carpet_area_sqft?:str", "super_built_up_sqft?:str", "plot_area_sqft?:str", "built_status?:enum(vacant_plot|under_construction|built)", "occupancy?:enum(occupied|vacant|rented|renovation)", "parking_count?:int")
schema("Person", *STD, "full_name:str", "phone_e164?:str", "email?:str", "preferred_language:str", "directory_visibility:enum(all|committee|block_rep|hidden)", "has_login:bool", "units:[@PersonUnit]")
schema("PersonUnit", "unit_id:uuid", "unit_no:str", "kind:enum(owner|co_owner|tenant|occupant)", "is_billing_contact:bool")
schema("PersonCreate", "full_name:str", "phone_e164?:str", "email?:str", "preferred_language?:str", "directory_visibility?:enum(all|committee|block_rep|hidden)")
schema("PersonUpdate", "version:int", "full_name?:str", "phone_e164?:str", "email?:str", "preferred_language?:str", "directory_visibility?:enum(all|committee|block_rep|hidden)")
schema("UnitMembership", *STD, "unit_id:uuid", "person_id:uuid", "person_name:str", "kind:enum(owner|co_owner|tenant|occupant)", "is_primary_owner:bool", "is_billing_contact:bool", "valid_from:date", "valid_to?:date")
schema("UnitMembershipCreate", "person_id:uuid", "kind:enum(owner|co_owner|tenant|occupant)", "is_primary_owner:bool", "is_billing_contact:bool", "valid_from:date")
schema("EndMembership", "version:int", "valid_to:date", "reason:str")
schema("Vehicle", *STD, "unit_id:uuid", "plate_no:str", "kind:enum(car|two_wheeler|other)", "sticker_no?:str", "status:enum(active|removed)")
schema("VehicleCreate", "plate_no:str", "kind:enum(car|two_wheeler|other)", "sticker_no?:str")
schema("FileUploadRequest", "purpose:str", "content_type:str", "size_bytes:int", "filename:str")
schema("FileUploadSlot", "file_id:uuid", "upload_url:str", "upload_headers:obj", "expires_at:datetime")
schema("FileInfo", "id:uuid", "status:enum(pending|scanning|ready|rejected)", "content_type:str", "size_bytes:int", "download_url?:str")
schema("ImportCreate", "kind:enum(units|residents|opening_balances|vendors|vehicles)", "file_id:uuid", "dry_run:bool")
schema("ImportJob", "id:uuid", "kind:str", "status:enum(uploaded|validating|validated|failed|committing|completed)", "dry_run:bool", "row_count?:int", "error_count?:int", "errors:[@ImportError]", "error_report_file_id?:uuid", "created_at:datetime")
schema("ImportError", "row:int", "column?:str", "code:str", "message_key:str", "value?:str")
schema("Invitation", "id:uuid", "phone_e164:str", "role_key:str", "unit_id?:uuid", "expires_at:datetime", "accepted_at?:datetime")
schema("InvitationCreate", "phone_e164:str", "role_key:str", "unit_id?:uuid", "person_name?:str")
schema("JoinCreate", "invite_token?:str", "society_code?:str", "unit_no:str", "claimed_kind:enum(owner|co_owner|tenant|occupant)", "full_name:str", "proof_file_id?:uuid")
schema("JoinRequest", "id:uuid", "user_name:str", "phone_e164:str", "unit_id:uuid", "unit_no:str", "claimed_kind:str", "proof_file_id?:uuid", "status:enum(pending|approved|rejected|expired)", "created_at:datetime")
schema("Decision", "version?:int", "reason?:str")
schema("Role", "id:uuid", "key:str", "name:str", "is_system:bool", "requires_mfa:bool", "capabilities:[str]", "version:int", "kind?:enum(society|block)")
schema("RoleCreate", "key:str", "name:str", "capabilities:[str]", "kind?:enum(society|block)")
schema("RoleUpdate", "version:int", "name?:str", "capabilities?:[str]")
schema("Member", "membership_id:uuid", "user_id:uuid", "display_name:str", "phone_e164:str", "roles:[@RoleAssignment]", "units:[str]", "status:str")
schema("RoleAssignment", "id:uuid", "role_id:uuid", "role_key:str", "valid_from:date", "valid_to?:date", "delegated_by?:uuid", "status:enum(pending_mfa|pending_activation|active|ended)", "block_ids?:[uuid]")
schema("RecoveryRequestCreate", "kind:enum(mfa_reset|role_transfer)", "subject_membership_id:uuid", "new_user_phone_e164?:str", "reason:str", "evidence_file_ids?:[uuid]")
schema("PlatformRecoveryCaseCreate", "society_id:uuid", "kind:enum(mfa_reset|admin_restore|role_transfer)", "subject_user_id:uuid", "new_user_id?:uuid", "reason:str", "evidence_file_ids:[uuid]")
schema("RecoveryRequest", "id:uuid", "society_id:uuid", "kind:enum(mfa_reset|admin_restore|role_transfer)", "subject_name:str", "new_user_name?:str", "path:enum(two_officers|officer_and_platform|platform)", "status:enum(open|cooling_off|completed|cancelled|escalated|rejected|expired)", "approvals:[@ApprovalRecord]", "approvals_needed:int", "risk:enum(low|high)", "attestations_required:int", "attestations_count:int", "platform_verified:bool", "expires_at:datetime", "cooling_off_ends_at?:datetime", "requested_by_name:str", "created_at:datetime", "version:int")
schema("RoleAssign", "role_id:uuid", "valid_from?:date", "valid_to?:date", "block_ids?:[uuid]")  # block_ids required for a block role, refused for a society role
schema("RoleAssignBlocks", "add_block_ids?:[uuid]", "end_block_ids?:[uuid]")
schema("AuditEvent", "id:int", "occurred_at:datetime", "actor_name?:str", "actor_role_key?:str", "action:str", "object_type:str", "object_id?:uuid", "reason?:str", "before?:obj", "after?:obj", "via_support:bool", "request_id?:str")
schema("Entitlements", "plan:str", "community_type:str", "modules:[str]", "features:[@EntitlementFeature]", "addons:[@Addon]", "limits:obj")
schema("EntitlementFeature", "key:str", "module:str", "enabled:bool", "source:enum(core|platform_off|rollout|plan|addon|trial|preset|default|owner_override|committee)", "blocked_by?:str", "self_service:bool", "scheduled_change?:@ScheduledChange", "expires_on?:date")
schema("ScheduledChange", "enabled:bool", "effective_from:datetime")
schema("Addon", "id:uuid", "feature_key:str", "status:enum(trial|active|ended|cancelled)", "price_per_unit_paise:paise", "trial_ends_on?:date", "started_on:date")
schema("CommitteeFeatureSwitch", "enabled:bool", "reason:str", "preview_token:str")
schema("FeaturePreviewRequest", "enabled:bool", "effective_from?:datetime", "society_ids?:[uuid]")
schema("FeatureImpact", "preview_token:str", "feature_key:str", "enabled:bool", "changes:[@FeatureImpactChange]", "communities_affected:int", "active_users_30d:int", "effective_from:datetime", "blocked:[@FeatureImpactBlock]", "expires_at:datetime")
schema("FeatureImpactChange", "feature_key:str", "from_enabled:bool", "to_enabled:bool", "reason:str")
schema("FeatureImpactBlock", "feature_key:str", "reason:enum(core|not_self_service|beyond_plan|platform_off)")
schema("FeatureRequestCreate", "feature_key:str", "note?:str")
schema("FeatureRequest", "id:uuid", "society_id:uuid", "society_name?:str", "feature_key:str", "note?:str", "status:enum(open|contacted|granted|declined)", "created_at:datetime")
schema("PlatformFeature", "key:str", "module:str", "wave:str", "state:enum(on|off|rollout)", "rollout_society_ids:[uuid]", "societies_enabled:int", "societies_using_30d:int", "reason?:str", "updated_at?:datetime")
schema("PlatformFeatureUpdate", "state:enum(on|off|rollout)", "rollout_society_ids?:[uuid]", "reason:str", "preview_token:str")
schema("SocietyFeatureOverride", "enabled:bool", "reason:str", "effective_from?:datetime", "expires_on?:date", "preview_token:str")
schema("BulkFeatureChange", "society_ids:[uuid]", "enabled:bool", "reason:str", "effective_from?:datetime", "expires_on?:date", "preview_token:str")
schema("BulkResult", "requested:int", "applied:int", "skipped:[@BulkSkip]")
schema("BulkSkip", "society_id:uuid", "reason:str")
schema("CommunityTypeChange", "community_type:str", "reapply_defaults:bool", "reason:str")
schema("AddonCreate", "feature_key:str", "trial:bool", "price_per_unit_paise?:paise")
schema("Preset", "code:str", "label:str", "description:str", "unit_types:[str]", "default_billing_basis:str", "features_on:[str]", "features_off:[str]", "societies:int")
schema("Subscription", "plan:str", "status:str", "price_per_unit_paise:paise", "minimum_paise:paise", "billable_units:int", "trial_ends_on?:date", "current_period_end?:date")
schema("PlatformInvoice", "id:uuid", "number:str", "period_start:date", "period_end:date", "amount_paise:paise", "gst_paise:paise", "status:str", "due_date:date")
schema("DataRequestCreate", "kind:enum(access|correction|erasure|grievance)", "details:str")
schema("DataRequest", "id:uuid", "kind:str", "details:str", "status:enum(received|in_review|completed|refused)", "due_on:date", "outcome?:str", "created_at:datetime", "requester_name:str")
schema("Consent", "purpose:str", "granted:bool", "policy_version:str", "recorded_at:datetime")
schema("ConsentUpdate", "purpose:str", "granted:bool", "policy_version:str")
schema("DirectoryEntry", "unit_no:str", "names:[str]", "phone_e164?:str")

# Finance
schema("Account", *STD, "code:str", "name:str", "type:enum(asset|liability|fund|income|expense)", "is_system:bool", "is_active:bool", "balance_paise:paise")
schema("AccountCreate", "code:str", "name:str", "type:enum(asset|liability|fund|income|expense)", "parent_id?:uuid")
schema("AccountUpdate", "version:int", "name?:str", "is_active?:bool")
schema("BankAccount", "id:uuid", "account_id:uuid", "bank_name:str", "account_no_last4:str", "ifsc?:str", "upi_vpa?:str", "upi_payee_name?:str", "upi_vpa_kind?:enum(merchant|personal)", "upi_confirmation:enum(statement|bank_api)", "is_default:bool")
schema("BankAccountCreate", "bank_name:str", "account_no:str", "ifsc?:str", "upi_vpa?:str", "upi_payee_name?:str", "upi_vpa_kind?:enum(merchant|personal)", "is_default:bool")
schema("OpeningLine", "category:enum(unit_dues|unit_advance|bank|cash|fund|vendor_payable|other)", "account_code?:str", "unit_no?:str", "vendor_name?:str", "amount_paise:paise", "note?:str")
schema("OpeningBatch", *STD, "as_of_date:date", "lines:[@OpeningLine]", "balancing_paise?:int", "status:enum(draft|validated|confirmed|locked)", "warnings:[str]", "confirmed_by:[str]")
schema("OpeningBatchCreate", "as_of_date:date", "lines?:[@OpeningLine]", "import_file_id?:uuid")
schema("OpeningBatchUpdate", "version:int", "as_of_date?:date", "lines?:[@OpeningLine]")
schema("ChargeHead", *STD, "code:str", "name:str", "account_id:uuid", "account_code:str", "kind:enum(income|fund)", "settlement_rank:int", "tax_rate_bp:int", "is_active:bool")
schema("ChargeHeadCreate", "code:str", "name:str", "account_id:uuid", "kind:enum(income|fund)", "settlement_rank?:int", "tax_rate_bp?:int")
schema("ChargeHeadUpdate", "version:int", "name?:str", "account_id?:uuid", "settlement_rank?:int", "tax_rate_bp?:int", "is_active?:bool")
schema("PolicyComponent", "charge_head_id:uuid", "kind:enum(per_unit_rate|pool)", "rate?:int", "pool_paise?:paise",
       "basis:enum(flat|carpet_area|super_built_up_area|plot_area|bhk_table|manual_weight)", "bhk_table?:obj", "manual_weights?:obj",
       "eligibility?:obj", "multipliers?:[@Multiplier]", "min_paise?:paise", "max_paise?:paise", "rounding:enum(paisa|rupee)", "label:str")
schema("Multiplier", "condition:obj", "factor_bp:int", "label:str")
schema("BillingPolicy", "id:uuid", "name:str", "frequency:enum(monthly|quarterly|half_yearly|yearly)", "is_active:bool", "latest_version?:@PolicyVersion")
schema("BillingPolicyCreate", "name:str", "frequency:enum(monthly|quarterly|half_yearly|yearly)", "template?:enum(flat_rate|per_sqft|by_bhk|share_equal|share_by_area|mixed)")
schema("PolicyVersion", "id:uuid", "policy_id:uuid", "version_no:int", "effective_from:date", "components:[@PolicyComponent]", "frozen_at?:datetime", "created_at:datetime")
schema("PolicyVersionCreate", "effective_from:date", "components:[@PolicyComponent]")
schema("SimulateRequest", "period_start:date", "compare_with_version_id?:uuid", "override_components?:[@PolicyComponent]")
schema("SimulationRow", "unit_id:uuid", "unit_no:str", "current_paise:paise", "proposed_paise?:paise", "difference_paise?:int", "difference_bp?:int")
schema("SimulationResult", "rows:[@SimulationRow]", "total_current_paise:paise", "total_proposed_paise?:paise")
schema("BillingRun", *STD, "policy_version_id:uuid", "period_start:date", "period_end:date", "issue_date?:date", "due_date?:date",
       "status:enum(draft|computing|failed|preview|pending_approval|approved|publishing|published|superseded|cancelled)",
       "unit_count?:int", "total_paise?:paise", "created_by_name:str", "approved_by_name?:str", "approved_at?:datetime", "published_at?:datetime", "supersedes_run_id?:uuid", "failure_reason?:str")
schema("BillingRunCreate", "policy_version_id:uuid", "period_start:date", "period_end:date", "issue_date:date", "supersedes_run_id?:uuid")
schema("RunResultRow", "unit_id:uuid", "unit_no:str", "billing_party_name?:str", "lines:[@RunResultLine]", "total_paise:paise")
schema("RunResultLine", "charge_head_code:str", "label:str", "amount_paise:paise", "explanation:str")
schema("RunDiffRow", "unit_id:uuid", "unit_no:str", "previous_paise?:paise", "current_paise:paise", "difference_paise:int", "reasons:[str]")
schema("Invoice", "id:uuid", "number:str", "kind:enum(regular|late_fee|one_off)", "unit_id:uuid", "unit_no:str", "billing_party_name?:str",
       "period_start?:date", "period_end?:date", "issue_date:date", "due_date:date", "total_paise:paise", "outstanding_paise:paise",
       "status:enum(issued|partly_paid|paid|cancelled)", "disputed:bool", "lines:[@InvoiceLine]", "pdf_file_id?:uuid", "run_id?:uuid")
schema("InvoiceLine", "id:uuid", "charge_head_code:str", "description:str", "amount_paise:paise", "tax_paise:paise", "outstanding_paise:paise", "explanation?:str")
schema("OneOffInvoiceCreate", "unit_id:uuid", "charge_head_id:uuid", "amount_paise:paise", "description:str", "issue_date:date", "due_date:date")
schema("AdjustmentLineIn", "invoice_line_id:uuid", "amount_paise:paise")
schema("Adjustment", *STD, "kind:enum(credit_note|debit_adjustment|waiver)", "number?:str", "invoice_id:uuid", "invoice_number:str", "reason_code:str", "reason:str",
       "total_paise:paise", "lines:[@AdjustmentLineIn]", "status:enum(draft|pending_approval|approved|rejected)", "created_by_name:str")
schema("AdjustmentCreate", "kind:enum(credit_note|debit_adjustment|waiver)", "invoice_id:uuid", "reason_code:enum(waiver_committee|billing_error|dispute_settled|duplicate|other)", "reason:str", "lines:[@AdjustmentLineIn]")
schema("Payment", "id:uuid", "unit_id:uuid", "unit_no:str", "amount_paise:paise", "received_on:date", "method:str", "verification_method:str",
       "verified_by_name?:str", "verified_at:datetime", "unallocated_paise:paise", "status:enum(verified|partly_allocated|allocated|reversed)",
       "allocations:[@Allocation]", "receipt_number?:str", "receipt_file_id?:uuid", "claim_id?:uuid")
schema("Allocation", "invoice_id:uuid", "invoice_number:str", "invoice_line_id:uuid", "charge_head_code:str", "amount_paise:paise", "settlement_rule:str")
schema("OfflinePaymentCreate", "unit_id:uuid", "amount_paise:paise", "received_on:date", "method:enum(cash|cheque|neft|imps|upi|other)",
       "reference?:str", "bank_account_id?:uuid", "cheque?:@ChequeIn", "invoice_ids?:[uuid]", "attachment_file_ids?:[uuid]", "note?:str")
schema("ChequeIn", "cheque_no:str", "bank_name?:str", "cheque_date:date")
schema("ManualAllocate", "allocations:[@AllocationIn]")
schema("AllocationIn", "invoice_line_id:uuid", "amount_paise:paise")
schema("Reverse", "reason_code:enum(bounce|refund|chargeback|error)", "reason:str", "bounce_charge_paise?:paise")
schema("PaymentClaim", *STD, "unit_id:uuid", "unit_no:str", "amount_paise:paise", "paid_on:date", "method:str", "reference?:str", "invoice_ids:[uuid]",
       "attachment_file_ids:[uuid]", "status:enum(awaiting_verification|matched|verified|rejected|withdrawn)", "status_label_key:str",
       "matched_statement_line_id?:uuid", "payment_id?:uuid", "reject_reason?:str", "created_by_name:str")
schema("PaymentClaimCreate", "unit_id:uuid", "amount_paise:paise", "paid_on:date", "method:enum(upi|neft|imps|rtgs|cheque|cash|other)", "reference?:str", "invoice_ids?:[uuid]", "attachment_file_ids?:[uuid]")
schema("ClaimVerify", "version:int", "statement_line_id?:uuid", "bank_account_id?:uuid", "received_on?:date")
schema("Cheque", "id:uuid", "unit_id:uuid", "unit_no:str", "cheque_no:str", "bank_name?:str", "amount_paise:paise", "cheque_date:date", "status:enum(received|deposited|cleared|bounced)", "version:int")
schema("PaymentOrderCreate", "unit_id:uuid", "invoice_ids?:[uuid]", "amount_paise?:paise")
schema("PaymentOrder", "id:uuid", "amount_paise:paise", "provider:str", "checkout:obj", "expires_at:datetime")
schema("PublicPayPage", "society_name:str", "unit_no:str", "payer_first_name?:str", "invoices:[@PublicInvoice]", "total_due_paise:paise", "methods:[str]", "language:str", "upi?:@UpiPayInstruction")
schema("UpiPayInstruction", "payee_vpa:str", "payee_name:str", "amount_paise:paise", "reference:str", "note:str", "intent_uri:str", "app_links:[@UpiAppLink]", "expires_at:datetime")
schema("UpiAppLink", "app:enum(gpay|phonepe|paytm|bhim|other)", "uri:str")
schema("PublicUpiReport", "reference:str", "utr:str", "amount_paise:paise", "paid_on:date")
schema("PublicUpiReportResult", "status:enum(awaiting_verification|already_verified)", "message:str")
schema("PublicInvoice", "number:str", "due_date:date", "outstanding_paise:paise")
schema("Receipt", "id:uuid", "number:str", "payment_id:uuid", "unit_no:str", "amount_paise:paise", "issued_at:datetime", "pdf_file_id?:uuid", "voided:bool")
schema("StatementImportCreate", "bank_account_id:uuid", "file_id:uuid", "column_mapping?:obj")
schema("StatementImport", "id:uuid", "bank_account_id:uuid", "status:enum(processing|done|failed)", "line_count?:int", "auto_matched?:int", "proposed?:int", "unmatched?:int", "errors:[@ImportError]", "created_at:datetime",
       "closing_balance_paise?:int", "continuity_ok:bool", "attestation_status:enum(pending|matched|mismatch)", "attestation_due_on:date", "attested_by_name?:str", "attested_at?:datetime", "created_by_name:str")
schema("StatementAttest", "closing_balance_paise:int", "as_of_date:date", "source:enum(netbanking|passbook|bank_issued_statement|branch_letter)")  # entered blind: the attesting officer is not shown our closing balance
schema("StatementLine", "id:uuid", "value_date:date", "narration:str", "direction:enum(credit|debit)", "amount_paise:paise",
       "parsed:obj", "status:enum(unmatched|proposed|pending_confirmation|matched|suspense|identified|ignored)", "best_proposal?:@MatchProposal", "age_days:int",
       "accepted_by_name?:str", "confirmed_by_name?:str")
schema("MatchProposal", "id:uuid", "unit_id?:uuid", "unit_no?:str", "claim_id?:uuid", "score:int", "band:enum(high|medium|low)", "reasons:[@MatchReason]")
schema("MatchReason", "signal:str", "points:int")
schema("AcceptMatch", "proposal_id?:uuid", "unit_id?:uuid", "remember_payer:bool")
schema("MatchRule", "id:uuid", "unit_no:str", "payer_key:str", "is_active:bool", "created_at:datetime")
schema("RefundCreate", "amount_paise:paise", "paid_on:date", "method:enum(neft|upi|cheque|cash)", "reference?:str", "reason:str")
schema("Vendor", *STD, "name:str", "category?:str", "phone_e164?:str", "email?:str", "gstin?:str", "pan?:str", "tds_rate_bp:int", "tds_threshold_paise?:paise", "is_active:bool", "payable_paise:paise")
schema("VendorCreate", "name:str", "category?:str", "phone_e164?:str", "email?:str", "gstin?:str", "pan?:str", "tds_rate_bp?:int", "tds_threshold_paise?:paise", "bank_account_no?:str", "bank_ifsc?:str")
schema("VendorUpdate", "version:int", "name?:str", "category?:str", "phone_e164?:str", "email?:str", "gstin?:str", "pan?:str", "tds_rate_bp?:int", "tds_threshold_paise?:paise", "is_active?:bool")
schema("ExpenseLine", "account_id:uuid", "account_code?:str", "description?:str", "amount_paise:paise")
schema("Expense", *STD, "number?:str", "vendor_id?:uuid", "vendor_name?:str", "bill_no?:str", "bill_date:date", "description:str", "gross_paise:paise",
       "tds_paise:paise", "net_payable_paise:paise", "paid_paise:paise", "lines:[@ExpenseLine]", "fund_account_id?:uuid", "resolution_ref?:str",
       "attachment_file_ids:[uuid]", "status:enum(draft|pending_approval|approved|rejected|partly_paid|paid|cancelled|voided)",
       "approvals:[@ApprovalRecord]", "approval_levels_required:int", "created_by_name:str")
schema("ExpenseCreate", "vendor_id?:uuid", "bill_no?:str", "bill_date:date", "description:str", "lines:[@ExpenseLine]", "tds_paise?:paise", "fund_account_id?:uuid", "resolution_ref?:str", "attachment_file_ids:[uuid]")
schema("ExpenseUpdate", "version:int", "vendor_id?:uuid", "bill_no?:str", "bill_date?:date", "description?:str", "lines?:[@ExpenseLine]", "tds_paise?:paise", "fund_account_id?:uuid", "resolution_ref?:str", "attachment_file_ids?:[uuid]")
schema("ExpensePaymentCreate", "amount_paise:paise", "paid_on:date", "method:enum(neft|upi|cheque|cash|other)", "reference?:str", "from_account_id:uuid")
schema("ApprovalRecord", "level:int", "approver_name:str", "decision:enum(approved|rejected)", "reason?:str", "decided_at:datetime")
schema("PendingApproval", "object_type:enum(support_access|billing_run|expense|adjustment|manual_journal|refund|payment_reversal|opening_batch|notice|cash_payment)", "object_id:uuid", "title:str", "amount_paise?:paise", "requested_by_name:str", "requested_at:datetime", "link:str")
schema("JournalLineIn", "account_id:uuid", "debit_paise?:paise", "credit_paise?:paise", "unit_id?:uuid", "vendor_id?:uuid", "memo?:str")
schema("ManualJournal", *STD, "entry_date:date", "memo:str", "lines:[@JournalLineIn]", "attachment_file_ids:[uuid]", "status:enum(draft|pending_approval|posted|rejected)", "created_by_name:str")
schema("ManualJournalCreate", "entry_date:date", "memo:str", "lines:[@JournalLineIn]", "attachment_file_ids:[uuid]")
schema("JournalEntry", "id:uuid", "entry_date:date", "number?:str", "posting_rule:str", "source_type:str", "source_id?:uuid", "memo:str", "reverses_entry_id?:uuid", "posted_by_name?:str", "posted_at:datetime", "lines:[@JournalLine]")
schema("JournalLine", "account_code:str", "account_name:str", "debit_paise:paise", "credit_paise:paise", "unit_no?:str", "vendor_name?:str", "memo?:str")
schema("LedgerRow", "entry_id:uuid", "entry_date:date", "memo:str", "debit_paise:paise", "credit_paise:paise", "running_balance_paise:int", "source_type:str", "source_id?:uuid")
schema("Period", "id:uuid", "fiscal_year:str", "month:int", "starts_on:date", "ends_on:date", "status:enum(open|soft_closed|closed)", "blockers:[str]")
schema("Report", "report_key:str", "title_key:str", "params:obj", "generated_at:datetime", "columns:[@ReportColumn]", "rows:[obj]", "totals?:obj", "notes:[str]")
schema("ReportColumn", "key:str", "label_key:str", "type:enum(text|paise|int|date|percent_bp)")
schema("FinanceSummary", "billed_paise:paise", "collected_paise:paise", "outstanding_paise:paise", "advance_paise:paise", "suspense_paise:paise", "aging:[@AgingBucket]", "by_mode:obj")
schema("AgingBucket", "bucket:enum(current|d1_30|d31_60|d61_90|d90_plus)", "units:int", "amount_paise:paise")
schema("OpenBooksSettings", "version:int", "enabled:bool", "detail_level:enum(summary|by_head|full_with_bills)", "show_vendor_names:bool", "show_approver_names:bool", "resolution_ref?:str")
schema("OpenBooks", "as_of:datetime", "detail_level:str", "period:str", "income_paise:paise", "expense_paise:paise", "fund_balances:obj", "bank_balance_paise?:paise", "items:[@OpenBooksItem]")
schema("OpenBooksItem", "date:date", "head:str", "description:str", "amount_paise:paise", "direction:enum(in|out)", "vendor_name?:str", "approved_by?:[str]", "bill_file_id?:uuid")
schema("UnitStatement", "unit_id:uuid", "unit_no:str", "opening_paise:int", "rows:[@StatementRow]", "closing_paise:int", "advance_paise:paise")
schema("StatementRow", "date:date", "kind:enum(invoice|payment|credit_note|late_fee|adjustment|refund|reversal)", "reference:str", "debit_paise:paise", "credit_paise:paise", "balance_paise:int")
schema("ReminderSendNow", "unit_ids:[uuid]")
schema("ReminderLog", "unit_no:str", "bucket:str", "outstanding_paise:paise", "sent_on:date", "delivery_status?:str")
schema("ResidentHome", "society_name:str", "units:[@ResidentUnitSummary]", "notices:[@NoticeSummary]", "open_tickets:int", "pending_claims:int", "open_polls:int")
schema("ResidentUnitSummary", "unit_id:uuid", "unit_no:str", "outstanding_paise:paise", "advance_paise:paise", "next_due_date?:date", "overdue:bool")

# Community
schema("Notice", *STD, "title:str", "body_md:str", "category:enum(general|maintenance|finance|event|emergency|meeting)", "audience:obj", "translations:obj",
       "attachment_file_ids:[uuid]", "requires_ack:bool", "is_emergency:bool", "pinned:bool", "scheduled_at?:datetime", "expires_at?:datetime",
       "status:enum(draft|pending_approval|scheduled|sending|sent|archived)", "sent_at?:datetime", "created_by_name:str", "read?:bool", "acknowledged?:bool")
schema("NoticeSummary", "id:uuid", "title:str", "category:str", "sent_at?:datetime", "pinned:bool", "requires_ack:bool", "acknowledged?:bool")
schema("NoticeCreate", "title:str", "body_md:str", "category:enum(general|maintenance|finance|event|emergency|meeting)", "audience:obj", "translations?:obj",
       "attachment_file_ids?:[uuid]", "requires_ack?:bool", "is_emergency?:bool", "pinned?:bool", "scheduled_at?:datetime", "expires_at?:datetime", "template_key?:str")
schema("NoticeUpdate", "version:int", "title?:str", "body_md?:str", "category?:str", "audience?:obj", "translations?:obj", "attachment_file_ids?:[uuid]", "requires_ack?:bool", "pinned?:bool", "scheduled_at?:datetime", "expires_at?:datetime")
schema("DeliveryReport", "notice_id:uuid", "recipients:int", "by_channel:[@ChannelStat]", "read:int", "acknowledged:int", "failed_count:int")
schema("ChannelStat", "channel:str", "sent:int", "delivered:int", "read:int", "failed:int")
schema("FailedRecipient", "person_id:uuid", "person_name:str", "unit_no?:str", "channel:str", "error:str", "failed_at:datetime")
schema("NoticeTemplate", "key:str", "title:str", "body_md:str", "category:str")
schema("Poll", *STD, "question:str", "options:[@PollOption]", "allow_multiple:bool", "anonymous:bool", "eligibility:enum(owners|owners_and_tenants|all_members)",
       "results_visibility:enum(live|after_close|committee_only)", "opens_at:datetime", "closes_at:datetime", "status:enum(draft|open|closed)", "my_vote?:[str]", "eligible_units:int", "votes_cast:int")
schema("PollOption", "id:str", "label:str")
schema("PollCreate", "question:str", "options:[@PollOption]", "allow_multiple:bool", "anonymous:bool", "eligibility:enum(owners|owners_and_tenants|all_members)", "results_visibility:enum(live|after_close|committee_only)", "opens_at:datetime", "closes_at:datetime")
schema("Vote", "unit_id:uuid", "option_ids:[str]")
schema("PollResults", "poll_id:uuid", "eligible_units:int", "votes_cast:int", "options:[@PollOptionResult]")
schema("PollOptionResult", "id:str", "label:str", "votes:int")
schema("MessageLog", "id:uuid", "created_at:datetime", "template_key:str", "category:str", "person_name?:str", "unit_no?:str", "deliveries:[@Delivery]")
schema("Delivery", "channel:str", "provider:str", "status:enum(queued|sent|delivered|read|failed)", "cost_paise?:int", "error?:str", "updated_at:datetime")
schema("MessagingUsage", "month:str", "messages:int", "cost_paise:int", "budget_paise?:int", "by_channel:[@ChannelStat]")

# Helpdesk
schema("TicketCategory", "id:uuid", "name:str", "is_safety:bool", "default_assignee_user_id?:uuid", "sla_first_response_minutes:int", "sla_resolution_minutes:int", "is_active:bool")
schema("TicketCategoryCreate", "name:str", "is_safety:bool", "default_assignee_user_id?:uuid", "sla_first_response_minutes:int", "sla_resolution_minutes:int")
schema("TicketCategoryUpdate", "name?:str", "default_assignee_user_id?:uuid", "sla_first_response_minutes?:int", "sla_resolution_minutes?:int", "is_active?:bool")
schema("Ticket", *STD, "number:str", "category_id:uuid", "category_name:str", "unit_id?:uuid", "unit_no?:str", "block_id?:uuid", "block_name?:str", "location_text?:str", "title:str", "description:str",
       "priority:enum(low|normal|high|urgent)", "status:enum(new|assigned|in_progress|waiting|resolved|closed|reopened|cancelled)",
       "raised_by_name:str", "assignee_user_id?:uuid", "assignee_name?:str", "first_response_due_at?:datetime", "resolution_due_at?:datetime",
       "sla_breached:bool", "resolved_at?:datetime", "rating?:int", "attachment_file_ids:[uuid]", "events?:[@TicketEvent]")
schema("TicketCreate", "category_id:uuid", "unit_id?:uuid", "block_id?:uuid", "location_text?:str", "title:str", "description:str", "priority?:enum(low|normal|high|urgent)", "attachment_file_ids?:[uuid]")
schema("TicketEvent", "id:uuid", "kind:enum(comment|internal_note|status_change|assignment|attachment)", "body?:str", "from_status?:str", "to_status?:str", "attachment_file_ids:[uuid]", "actor_name:str", "created_at:datetime")
schema("TicketComment", "body:str", "internal:bool", "attachment_file_ids?:[uuid]")
schema("TicketAssign", "version:int", "assignee_user_id:uuid")
schema("TicketTransition", "version:int", "note?:str")
schema("TicketRate", "rating:int", "comment?:str")
schema("TicketEscalate", "reason:enum(sla_risk|safety|needs_vendor|dispute|other)", "note?:str")
schema("HelpdeskSummary", "open:int", "overdue:int", "resolved_this_month:int", "avg_resolution_hours?:int", "by_category:[@CategoryStat]")
schema("CategoryStat", "category_name:str", "open:int", "overdue:int")

# Support
schema("SupportSocietyHit", "society_id:uuid", "name:str", "city:str", "status:str", "units:int")
schema("SupportGrantCreate", "society_id:uuid", "reason:str", "minutes:int")
schema("SupportGrant", "id:uuid", "society_id:uuid", "staff_name:str", "reason:str", "minutes:int", "status:enum(requested|active|declined|ended|revoked)", "requested_at:datetime", "starts_at?:datetime", "ends_at?:datetime", "granted_by_name?:str")
schema("RequestTrace", "request_id:str", "steps:[obj]")
schema("AnalyticsEvent", "name:str", "props?:obj", "society_id?:uuid")
schema("Accepted", "job_id?:int", "message_key?:str")

# Block administration and collection coordination (PLT-24, FIN-40). Collection responses are fixed projections: no amounts, transaction ids, dates of payment, evidence, file ids or bank data.
schema("BlockRepresentative", "display_name:str", "block_ids:[uuid]")
schema("SmallCount", "value?:int", "suppressed:bool")  # counts under 5 are suppressed in block summaries
schema("BlockSummary", "block_id:uuid", "block_name:str", "units:int", "occupied_units:int", "open_tickets:@SmallCount", "tickets_overdue:@SmallCount", "notices_last_30_days:@SmallCount", "collection?:@BlockCollectionTiles")
schema("BlockCollectionTiles", "period:str", "units:int", "paid:int", "not_paid:int", "by_status:@CollectionStatusCounts")
schema("CollectionStatusCounts", "overdue:int", "pending:int", "partially_paid:int", "under_verification:int", "on_hold:int")
schema("UnitCollectionStatus", "unit_id:uuid", "unit_no:str", "billing_contact_first_name?:str", "status:enum(paid|partially_paid|pending|overdue|under_verification|on_hold)", "days_overdue?:int", "earlier_dues:bool", "last_reminder_at?:datetime", "last_follow_up_at?:datetime", "can_remind:bool")
schema("BlockCollectionSummary", "block_id:uuid", "block_name:str", "period:str", "units:int", "paid:int", "not_paid:int", "by_status:@CollectionStatusCounts", "rows:[@UnitCollectionStatus]")
schema("CollectionFollowUp", "id:uuid", "unit_id:uuid", "kind:enum(call|visit|message|note|escalation|resolution)", "outcome?:enum(promised_to_pay|says_paid|disputes_charge|not_reachable|other)", "promised_on?:date", "escalation_reason?:enum(not_reachable_repeatedly|refuses|disputes_charge|hardship|other)", "resolution?:enum(resolved|committee_review|on_hold)", "resolves_id?:uuid", "note?:str", "author_name:str", "created_at:datetime")
schema("CollectionFollowUpCreate", "kind:enum(call|visit|message|note|escalation)", "outcome?:enum(promised_to_pay|says_paid|disputes_charge|not_reachable|other)", "promised_on?:date", "escalation_reason?:enum(not_reachable_repeatedly|refuses|disputes_charge|hardship|other)", "note?:str")  # note up to 280 characters; outcome for call, visit, message and note; escalation_reason for escalation
schema("CollectionReminderCreate", "template_key:enum(reminder_due|reminder_overdue)")  # templates only; no free text about dues
schema("CollectionEscalation", "followup_id:uuid", "unit_id:uuid", "unit_no:str", "block_name?:str", "author_name:str", "escalation_reason:enum(not_reachable_repeatedly|refuses|disputes_charge|hardship|other)", "note?:str", "created_at:datetime", "status:enum(open|resolved|committee_review|on_hold)", "resolved_at?:datetime")
schema("EscalationResolve", "resolution:enum(resolved|committee_review|on_hold)", "note?:str")
schema("CollectionLimits", "per_unit_gap_days:int", "per_period_max:int", "per_representative_daily_max:int", "auto_reminder_gap_days:int")  # defaults 7, 2, 30, 3; a society may only be stricter (fin.block_collection.limit_too_loose)
schema("BlockCollectionSettings", "version:int", "enabled:bool", "allowed_capabilities:[str]", "limits:@CollectionLimits", "pending_activation?:@CollectionActivation")
schema("BlockCollectionSettingsUpdate", "version:int", "allowed_capabilities?:[str]", "limits?:@CollectionLimits")  # narrowing only; enabling or widening goes through an activation
schema("CollectionActivationCreate", "allowed_capabilities:[str]", "limits:@CollectionLimits")
schema("CollectionActivation", "id:uuid", "requested_by_name:str", "allowed_capabilities:[str]", "limits:@CollectionLimits", "status:enum(pending|approved|declined|cancelled|expired)", "requested_at:datetime", "expires_at:datetime", "decided_by_name?:str")
schema("ReminderReceived", "id:uuid", "sent_on:date", "channel?:str", "template_key:str", "source:enum(auto|officer|block_rep)", "sender_name?:str", "reported:bool")
schema("ReminderReportCreate", "reason:enum(harassment|wrong_person|already_paid|other)", "note?:str")
schema("ReminderReport", "id:uuid", "reminder_id:uuid", "unit_no:str", "source:str", "sender_name?:str", "reason:str", "note?:str", "status:enum(open|reviewed)", "created_at:datetime")


# ---------------------------------------------------------------------------
# Endpoints: (method, path, summary, capability, requirement ids, request schema, response schema, kind)
#   paths beginning with "S/" are under /v1/societies/{society_id}/
#   kind: "list" wraps response in a cursor page; "one" plain; "none" 204; "accepted" 202
#   capability "public" = no sign-in; "signed_in" = any signed-in user; "webhook" = signature only
# ---------------------------------------------------------------------------
E = []


def ep(module, method, path, summary, cap, reqs, req=None, resp=None, kind="one", money=False, params=None, idem=False):
    E.append(dict(module=module, method=method, path=path, summary=summary, cap=cap, reqs=reqs, req=req, resp=resp, kind=kind, money=money, params=params or [], idem=idem or money))


# Auth and me
ep("Auth", "post", "/auth/otp/request", "Send a one-time code", "public", "PLT-01", "OtpRequest", "OtpChallenge")
ep("Auth", "post", "/auth/otp/verify", "Verify the code and start a session (sets cookies on web; returns tokens to mobile)", "public", "PLT-01", "OtpVerify", "Me")
ep("Auth", "post", "/auth/mfa/verify", "Verify the second factor (authenticator or recovery code) after the phone code; the session becomes active (ADR-0009)", "mfa_pending", "PLT-01, NFR-10", "MfaVerify", "Me")
ep("Auth", "post", "/auth/refresh", "Rotate the refresh token", "public", "PLT-01", None, None, "none")
ep("Auth", "post", "/auth/logout", "End the current session", "signed_in", "PLT-01", None, None, "none")
ep("Auth", "post", "/auth/step-up/request", "Start a step-up before a protected command (authenticator for members who require a second factor; no code is sent to them)", "signed_in", "PLT-01, NFR-10", None, "OtpChallenge")
ep("Auth", "post", "/auth/step-up/verify", "Confirm the step-up code (authenticator code for members who require a second factor)", "signed_in", "PLT-01, NFR-10", "OtpVerify", None, "none")
ep("Me", "get", "/me", "Current user, memberships, roles and capabilities per society", "signed_in", "PLT-04", None, "Me")
ep("Me", "patch", "/me", "Update own profile and language", "signed_in", "GEN-03", "MeUpdate", "Me")
ep("Me", "get", "/me/sessions", "List own sessions and devices", "signed_in", "PLT-01", None, "Session", "list")
ep("Me", "delete", "/me/sessions/{session_id}", "Sign out a device", "signed_in", "PLT-01", None, None, "none")
ep("Me", "post", "/me/mfa/enroll", "Start second-factor enrolment (authenticator app); also accepted in an mfa_pending session within 10 minutes of the phone code", "signed_in", "PLT-01, NFR-10", None, "MfaEnrollStart")
ep("Me", "post", "/me/mfa/confirm", "Confirm enrolment with a code; returns recovery codes once; privileged roles move to pending_activation; also accepted in an mfa_pending session", "signed_in", "PLT-01, NFR-10", "MfaEnrollConfirm", "MfaEnrolled")
ep("Me", "post", "/me/mfa/recovery-codes", "Regenerate recovery codes (old codes stop working; step-up required)", "signed_in", "PLT-01, NFR-10", None, "MfaRecoveryCodes", idem=True)
ep("Me", "get", "/me/home", "Resident home summary for one society", "signed_in", "APP-02", None, "ResidentHome", params=["society_id:query:uuid"])
ep("Me", "get", "/me/consents", "Own consents", "signed_in", "GEN-16", None, "Consent", "list", params=["society_id:query:uuid"])
ep("Me", "post", "/me/consents", "Grant or withdraw a consent", "signed_in", "GEN-16", "ConsentUpdate", "Consent", params=["society_id:query:uuid"])

# Society and setup
ep("Society", "post", "/societies", "Create a society (sign-up; caller becomes president)", "signed_in", "PLT-02, PLT-06", "SocietyCreate", "Society")
ep("Society", "get", "S/", "Get society profile", "plt.society.read", "PLT-02", None, "Society")
ep("Society", "patch", "S/", "Update society profile", "plt.society.update", "PLT-02", "SocietyUpdate", "Society")
ep("Society", "get", "S/settings", "Get society settings", "plt.society.read", "PLT-10", None, "SocietySettings")
ep("Society", "put", "S/settings", "Replace society settings", "plt.settings.manage", "PLT-10, FIN-13, FIN-14", "SocietySettings", "SocietySettings", money=True)
ep("Society", "get", "S/setup-checklist", "Onboarding checklist status", "plt.society.read", "PLT-08", None, "SetupChecklist")
ep("Society", "get", "S/dashboard", "Admin home dashboard", "anl.dashboard.read", "ANL-01, FIN-30", None, "AdminDashboard")
ep("Society", "get", "S/subscription", "Plan and subscription status", "plt.subscription.manage", "PLT-06", None, "Subscription")
ep("Society", "get", "S/entitlements", "Modules, features and limits that apply to this society (plan, config defaults, overrides)", "plt.society.read", "GEN-14", None, "Entitlements")
ep("Society", "post", "S/features/{feature_key}/preview", "Preview the impact of a committee switch before applying it", "plt.features.manage", "PLT-23", "FeaturePreviewRequest", "FeatureImpact")
ep("Society", "patch", "S/features/{feature_key}", "Committee switches a self-service feature on or off (within what the owner and plan allow)", "plt.features.manage", "PLT-21", "CommitteeFeatureSwitch", "Entitlements", money=True)
ep("Society", "post", "S/addons", "Start an add-on or its free trial (self-serve)", "plt.subscription.manage", "PLT-20", "AddonCreate", "Addon", money=True)
ep("Society", "post", "S/feature-requests", "Request a feature or add-on", "plt.features.manage", "PLT-21", "FeatureRequestCreate", "FeatureRequest")
ep("Owner", "get", "/platform/features", "Platform-wide feature states with adoption and usage", "platform.admin", "PLT-16, PLT-18", None, "PlatformFeature", "list")
ep("Owner", "post", "/platform/features/{feature_key}/preview", "Preview the impact of a platform-wide switch (communities and users affected)", "platform.admin", "PLT-23", "FeaturePreviewRequest", "FeatureImpact")
ep("Owner", "put", "/platform/features/{feature_key}", "Switch a feature for the whole platform: on, off (kill switch) or early-access rollout", "platform.admin", "PLT-16, PLT-18", "PlatformFeatureUpdate", "PlatformFeature", money=True)
ep("Owner", "get", "/platform/societies/{society_id}/entitlements", "A community's effective features with sources, add-ons and history", "platform.support", "PLT-18", None, "Entitlements")
ep("Owner", "post", "/platform/societies/{society_id}/features/{feature_key}/preview", "Preview the impact of switching a feature for one community", "platform.admin", "PLT-23", "FeaturePreviewRequest", "FeatureImpact")
ep("Owner", "put", "/platform/societies/{society_id}/features/{feature_key}", "Owner override for one community (reason, start, optional end)", "platform.admin", "PLT-18", "SocietyFeatureOverride", "Entitlements", money=True)
ep("Owner", "delete", "/platform/societies/{society_id}/features/{feature_key}", "Remove an owner override", "platform.admin", "PLT-18", None, None, "none", money=True)
ep("Owner", "post", "/platform/features/{feature_key}/bulk/preview", "Preview the impact of one switch across many communities", "platform.admin", "PLT-23", "FeaturePreviewRequest", "FeatureImpact")
ep("Owner", "post", "/platform/features/{feature_key}/bulk", "Apply one switch to many communities", "platform.admin", "PLT-18", "BulkFeatureChange", "BulkResult", money=True)
ep("Owner", "put", "/platform/societies/{society_id}/community-type", "Change a community's type, optionally re-applying its defaults", "platform.admin", "PLT-19", "CommunityTypeChange", "Entitlements", money=True)
ep("Owner", "post", "/platform/societies/{society_id}/addons", "Add an add-on or trial for a community (owner)", "platform.admin", "PLT-20", "AddonCreate", "Addon", money=True)
ep("Owner", "post", "/platform/societies/{society_id}/addons/{addon_id}/end", "End or extend-and-end an add-on", "platform.admin", "PLT-20", "Decision", "Addon", money=True)
ep("Owner", "get", "/platform/presets", "Community types from config with society counts", "platform.support", "PLT-19", None, "Preset", "list")
ep("Owner", "get", "/platform/feature-requests", "Feature requests and trials ending soon", "platform.admin", "PLT-21", None, "FeatureRequest", "list", params=["status:query:str"])
ep("Society", "get", "S/platform-invoices", "Platform invoices to this society", "plt.subscription.manage", "PLT-07", None, "PlatformInvoice", "list")

# Units, blocks, people
ep("Residents", "get", "S/blocks", "List blocks or towers", "res.unit.read", "PLT-03", None, "Block", "list")
ep("Residents", "post", "S/blocks", "Create a block", "res.unit.manage", "PLT-03", "BlockCreate", "Block")
ep("Residents", "patch", "S/blocks/{block_id}", "Update a block", "res.unit.manage", "PLT-03", "BlockUpdate", "Block")
ep("Residents", "get", "S/blocks/{block_id}/representatives", "Who represents this block (names only; every member can see their own block's representatives)", "res.directory.read", "PLT-24", None, "BlockRepresentative", "list")
ep("Residents", "get", "S/blocks/{block_id}/summary", "Operational summary of a block (counts under 5 suppressed; collection tiles only with fin.block_collection.read)", "anl.block_summary.read", "PLT-24, FIN-40", None, "BlockSummary")
ep("Residents", "get", "S/units", "List units (filters: block_id, occupancy, q, has_outstanding)", "res.unit.read", "RES-01", None, "Unit", "list",
   params=["block_id:query:uuid", "occupancy:query:str", "q:query:str", "has_outstanding:query:bool"])
ep("Residents", "post", "S/units", "Create a unit", "res.unit.manage", "RES-01", "UnitCreate", "Unit")
ep("Residents", "get", "S/units/{unit_id}", "Get a unit", "res.unit.read", "RES-01", None, "Unit")
ep("Residents", "patch", "S/units/{unit_id}", "Update a unit", "res.unit.manage", "RES-01", "UnitUpdate", "Unit")
ep("Residents", "post", "S/units/{unit_id}/archive", "Archive a unit", "res.unit.manage", "RES-14", "Decision", "Unit")
ep("Residents", "get", "S/units/{unit_id}/memberships", "Owners, tenants and occupants over time", "res.resident.read", "RES-02", None, "UnitMembership", "list")
ep("Residents", "post", "S/units/{unit_id}/memberships", "Add an owner, tenant or occupant", "res.resident.manage", "RES-02", "UnitMembershipCreate", "UnitMembership")
ep("Residents", "post", "S/unit-memberships/{membership_id}/end", "End a membership (move-out, sale)", "res.resident.manage", "RES-02", "EndMembership", "UnitMembership")
ep("Residents", "get", "S/units/{unit_id}/statement", "Unit account statement", "fin.invoice.read", "FIN-26", None, "UnitStatement", params=["from:query:date", "to:query:date"])
ep("Residents", "get", "S/units/{unit_id}/vehicles", "Vehicles of a unit", "res.unit.read", "RES-08", None, "Vehicle", "list")
ep("Residents", "post", "S/units/{unit_id}/vehicles", "Register a vehicle", "res.vehicle.manage", "RES-08", "VehicleCreate", "Vehicle")
ep("Residents", "post", "S/vehicles/{vehicle_id}/remove", "Remove a vehicle", "res.vehicle.manage", "RES-08", "Decision", "Vehicle")
ep("Residents", "get", "S/people", "List people (filters: q, kind, unit_id)", "res.resident.read", "RES-02, RES-06", None, "Person", "list", params=["q:query:str", "kind:query:str", "unit_id:query:uuid"])
ep("Residents", "post", "S/people", "Create a person record", "res.resident.manage", "RES-02", "PersonCreate", "Person")
ep("Residents", "get", "S/people/{person_id}", "Get a person", "res.resident.read", "RES-02", None, "Person")
ep("Residents", "patch", "S/people/{person_id}", "Update a person", "res.resident.manage", "RES-02, RES-13", "PersonUpdate", "Person")
ep("Residents", "get", "S/directory", "Resident directory (respects privacy settings)", "res.directory.read", "RES-06", None, "DirectoryEntry", "list", params=["q:query:str"])

# Files and imports
ep("Files", "post", "S/files", "Request an upload slot (pre-signed URL)", "signed_in", "GEN-08", "FileUploadRequest", "FileUploadSlot")
ep("Files", "post", "S/files/{file_id}/complete", "Confirm upload; starts scanning", "signed_in", "GEN-08", None, "FileInfo")
ep("Files", "get", "S/files/{file_id}", "File status and short-lived download URL", "signed_in", "GEN-08", None, "FileInfo")
ep("Imports", "post", "S/imports", "Start an import (dry run or commit)", "plt.import.run", "GEN-07, RES-14, FIN-06", "ImportCreate", "ImportJob")
ep("Imports", "get", "S/imports/{import_id}", "Import status and errors", "plt.import.run", "GEN-07", None, "ImportJob")
ep("Imports", "post", "S/imports/{import_id}/commit", "Commit a validated dry run", "plt.import.run", "GEN-07", None, "ImportJob")
ep("Imports", "get", "S/import-templates/{kind}", "Download the CSV template for an import kind", "plt.import.run", "GEN-07", None, "FileInfo")

# Members, roles, joining
ep("Members", "get", "S/members", "List members and their roles", "plt.member.read", "PLT-04", None, "Member", "list", params=["q:query:str", "role_key:query:str"])
ep("Members", "post", "S/invitations", "Invite a person by phone", "plt.member.invite", "PLT-05", "InvitationCreate", "Invitation")
ep("Members", "get", "S/invitations", "List invitations", "plt.member.invite", "PLT-05", None, "Invitation", "list")
ep("Members", "post", "/join", "Request to join a society with an invite token or society code", "signed_in", "PLT-05", "JoinCreate", "JoinRequest")
ep("Members", "get", "S/join-requests", "List join requests", "plt.member.approve", "PLT-05", None, "JoinRequest", "list", params=["status:query:str"])
ep("Members", "post", "S/join-requests/{request_id}/approve", "Approve a join request", "plt.member.approve", "PLT-05", "Decision", "JoinRequest")
ep("Members", "post", "S/join-requests/{request_id}/reject", "Reject a join request", "plt.member.approve", "PLT-05", "Decision", "JoinRequest")
ep("Members", "get", "S/roles", "List roles with capabilities", "plt.member.read", "PLT-04", None, "Role", "list")
ep("Members", "post", "S/roles", "Create a custom role", "plt.role.manage", "PLT-04", "RoleCreate", "Role", money=True)
ep("Members", "patch", "S/roles/{role_id}", "Update a role", "plt.role.manage", "PLT-04", "RoleUpdate", "Role", money=True)
ep("Members", "post", "S/members/{membership_id}/roles", "Assign a role", "plt.role.manage", "PLT-04", "RoleAssign", "Member", money=True)
ep("Members", "post", "S/role-assignments/{assignment_id}/blocks", "Add or end blocks of a block-role assignment (not by the representative themselves; maximum representatives per block applies)", "plt.role.manage", "PLT-24", "RoleAssignBlocks", "Member", idem=True)
ep("Members", "post", "S/role-assignments/{assignment_id}/end", "End a role assignment", "plt.role.manage", "PLT-04", "Decision", "Member", money=True)
ep("Members", "post", "S/role-assignments/{assignment_id}/activate", "Confirm activation of a privileged role after the person enrolled their authenticator (not by that person; ADR-0009)", "plt.role.manage", "PLT-04, NFR-10", "Decision", "Member", money=True)
ep("Members", "get", "S/recovery-requests", "Account recovery requests (second-factor reset, roles to a new account)", "plt.recovery.approve", "PLT-04, NFR-10", None, "RecoveryRequest", "list", params=["status:query:str"])
ep("Members", "post", "S/recovery-requests", "Open a recovery request for a member (the opener counts as the first approval)", "plt.recovery.approve", "PLT-04, NFR-10", "RecoveryRequestCreate", "RecoveryRequest", idem=True)
ep("Members", "post", "S/recovery-requests/{request_id}/approve", "Approve a recovery request (not the subject; cooling-off starts when approvals are complete)", "plt.recovery.approve", "PLT-04, NFR-10", "Decision", "RecoveryRequest", idem=True)
ep("Members", "get", "S/recovery-requests/{request_id}", "One recovery request (the subject, approving officers and eligible attesters see it; limited fields for attesters)", "signed_in", "PLT-04, NFR-10", None, "RecoveryRequest")
ep("Members", "post", "S/recovery-requests/{request_id}/attest", "Attest a high-risk recovery from your own account (owner of a unit, member for 30 days or more, one per unit; ADR-0009 section 4.3)", "signed_in", "PLT-04, NFR-10", "Decision", "RecoveryRequest", idem=True)
ep("Members", "post", "S/recovery-requests/{request_id}/cancel", "Cancel (the subject: ends the request) or object (a privileged member or eligible attester: escalates to platform review)", "signed_in", "PLT-04, NFR-10", "Decision", "RecoveryRequest")
ep("Members", "get", "S/audit-events", "Audit log (filters: actor, action, object, from, to)", "plt.audit.read", "GEN-06", None, "AuditEvent", "list",
   params=["actor_user_id:query:uuid", "action:query:str", "object_type:query:str", "object_id:query:uuid", "from:query:date", "to:query:date"])

# Privacy
ep("Privacy", "post", "S/data-requests", "Raise an access, correction, erasure or grievance request", "plt.privacy.request", "GEN-16", "DataRequestCreate", "DataRequest")
ep("Privacy", "get", "S/data-requests", "List data requests", "plt.privacy.manage", "GEN-16", None, "DataRequest", "list")
ep("Privacy", "post", "S/data-requests/{request_id}/complete", "Complete a data request", "plt.privacy.manage", "GEN-16", "Decision", "DataRequest")
ep("Privacy", "post", "S/data-requests/{request_id}/refuse", "Refuse a data request with reason", "plt.privacy.manage", "GEN-16", "Decision", "DataRequest")
ep("Privacy", "post", "S/exports", "Export all society data (offboarding or portability); step-up for this action; all role managers are notified; download link lives 15 minutes", "plt.society.update", "GEN-20, PLT-15", None, "Accepted", "accepted", idem=True)

# Finance setup
ep("Finance setup", "get", "S/accounts", "Chart of accounts with balances", "fin.account.read", "FIN-01", None, "Account", "list", params=["type:query:str"])
ep("Finance setup", "post", "S/accounts", "Add an account", "fin.account.manage", "FIN-01", "AccountCreate", "Account", money=True)
ep("Finance setup", "patch", "S/accounts/{account_id}", "Rename or deactivate an account", "fin.account.manage", "FIN-01", "AccountUpdate", "Account", money=True)
ep("Finance setup", "get", "S/accounts/{account_id}/ledger", "Account ledger with running balance", "fin.report.read", "FIN-21", None, "LedgerRow", "list", params=["from:query:date", "to:query:date", "unit_id:query:uuid"])
ep("Finance setup", "get", "S/bank-accounts", "Bank accounts", "fin.account.read", "FIN-34", None, "BankAccount", "list")
ep("Finance setup", "post", "S/bank-accounts", "Add a bank account", "fin.account.manage", "FIN-34", "BankAccountCreate", "BankAccount", money=True)
ep("Finance setup", "get", "S/opening-batches", "Opening balance batches", "fin.opening.manage", "FIN-06", None, "OpeningBatch", "list")
ep("Finance setup", "post", "S/opening-batches", "Create an opening balance batch", "fin.opening.manage", "FIN-06", "OpeningBatchCreate", "OpeningBatch", money=True)
ep("Finance setup", "patch", "S/opening-batches/{batch_id}", "Edit a draft batch", "fin.opening.manage", "FIN-06", "OpeningBatchUpdate", "OpeningBatch", money=True)
ep("Finance setup", "post", "S/opening-batches/{batch_id}/validate", "Validate and compute the balancing figure", "fin.opening.manage", "FIN-06", None, "OpeningBatch", money=True)
ep("Finance setup", "post", "S/opening-batches/{batch_id}/confirm", "Confirm (second officer confirms to post)", "fin.opening.confirm", "FIN-06", "Decision", "OpeningBatch", money=True)
ep("Finance setup", "get", "S/charge-heads", "Charge heads", "fin.invoice.read", "FIN-02", None, "ChargeHead", "list")
ep("Finance setup", "post", "S/charge-heads", "Create a charge head", "fin.charge_head.manage", "FIN-02", "ChargeHeadCreate", "ChargeHead", money=True)
ep("Finance setup", "patch", "S/charge-heads/{head_id}", "Update a charge head", "fin.charge_head.manage", "FIN-02", "ChargeHeadUpdate", "ChargeHead", money=True)
ep("Finance setup", "get", "S/billing-policies", "Billing policies", "fin.policy.manage", "FIN-03", None, "BillingPolicy", "list")
ep("Finance setup", "post", "S/billing-policies", "Create a billing policy from a template", "fin.policy.manage", "FIN-03", "BillingPolicyCreate", "BillingPolicy", money=True)
ep("Finance setup", "get", "S/billing-policies/{policy_id}", "Get a policy with its versions", "fin.policy.manage", "FIN-03", None, "BillingPolicy")
ep("Finance setup", "post", "S/billing-policies/{policy_id}/versions", "Create a new policy version", "fin.policy.manage", "FIN-03", "PolicyVersionCreate", "PolicyVersion", money=True)
ep("Finance setup", "get", "S/policy-versions/{version_id}", "Get a policy version", "fin.policy.manage", "FIN-03", None, "PolicyVersion")
ep("Finance setup", "post", "S/policy-versions/{version_id}/simulate", "Simulate amounts per unit, optionally compared with another version (USP-21)", "fin.policy.manage", "FIN-03, USP-21", "SimulateRequest", "SimulationResult")

# Billing
ep("Billing", "get", "S/billing-runs", "Billing runs", "fin.invoice.read", "FIN-04", None, "BillingRun", "list", params=["status:query:str"])
ep("Billing", "post", "S/billing-runs", "Create a billing run", "fin.billing_run.create", "FIN-04", "BillingRunCreate", "BillingRun", money=True)
ep("Billing", "get", "S/billing-runs/{run_id}", "Get a billing run", "fin.invoice.read", "FIN-04", None, "BillingRun")
ep("Billing", "get", "S/billing-runs/{run_id}/results", "Per-unit preview results", "fin.invoice.read", "FIN-04", None, "RunResultRow", "list", params=["q:query:str"])
ep("Billing", "get", "S/billing-runs/{run_id}/diff", "Difference against the previous period", "fin.invoice.read", "FIN-04", None, "RunDiffRow", "list")
for cmd, cap, s in [("compute", "fin.billing_run.create", "Compute the preview (async)"), ("submit", "fin.billing_run.create", "Submit for approval"),
                    ("reject", "fin.billing_run.approve", "Reject with reason"), ("approve", "fin.billing_run.approve", "Approve (not the creator; step-up required)"),
                    ("publish", "fin.billing_run.publish", "Publish: issue invoices and notify (async)"), ("cancel", "fin.billing_run.create", "Cancel a draft or preview"),
                    ("supersede", "fin.billing_run.approve", "Supersede a published run with credit notes")]:
    ep("Billing", "post", "S/billing-runs/{run_id}/" + cmd, s, cap, "FIN-04", "Decision", "BillingRun", "accepted" if cmd in ("compute", "publish") else "one", money=True)
ep("Billing", "get", "S/invoices", "Invoices (filters: unit_id, status, kind, period, overdue)", "fin.invoice.read", "FIN-05", None, "Invoice", "list",
   params=["unit_id:query:uuid", "status:query:str", "kind:query:str", "period_start:query:date", "overdue:query:bool", "q:query:str"])
ep("Billing", "post", "S/invoices", "Raise a one-off invoice (transfer fee, recovery)", "fin.adjustment.create", "FIN-29", "OneOffInvoiceCreate", "Invoice", money=True)
ep("Billing", "get", "S/invoices/{invoice_id}", "Get an invoice with lines and explanations", "fin.invoice.read", "FIN-05", None, "Invoice")
ep("Billing", "post", "S/invoices/{invoice_id}/dispute", "Mark disputed (stops late fees and reminders)", "fin.adjustment.create", "FIN-33", "Decision", "Invoice", money=True)
ep("Billing", "post", "S/invoices/{invoice_id}/undispute", "Clear the dispute flag", "fin.adjustment.create", "FIN-33", "Decision", "Invoice", money=True)
ep("Billing", "get", "S/adjustments", "Credit notes, waivers and debit adjustments", "fin.invoice.read", "FIN-04", None, "Adjustment", "list")
ep("Billing", "post", "S/adjustments", "Create an adjustment", "fin.adjustment.create", "FIN-04", "AdjustmentCreate", "Adjustment", money=True)
for cmd, cap in [("submit", "fin.adjustment.create"), ("approve", "fin.adjustment.approve"), ("reject", "fin.adjustment.approve")]:
    ep("Billing", "post", "S/adjustments/{adjustment_id}/" + cmd, cmd.capitalize() + " an adjustment", cap, "FIN-04", "Decision", "Adjustment", money=True)

# Collections
ep("Collections", "get", "S/finance/summary", "Collections summary and aging", "fin.report.read", "FIN-30", None, "FinanceSummary", params=["period_start:query:date"])
ep("Collections", "get", "S/payments", "Payments (filters: unit_id, method, status, from, to)", "fin.invoice.read", "FIN-07, FIN-08", None, "Payment", "list",
   params=["unit_id:query:uuid", "method:query:str", "status:query:str", "from:query:date", "to:query:date"])
ep("Collections", "get", "S/payments/{payment_id}", "Get a payment with allocations", "fin.invoice.read", "FIN-11", None, "Payment")
ep("Collections", "post", "S/payments/offline", "Record a cash, cheque or bank transfer payment", "fin.payment.verify", "FIN-08", "OfflinePaymentCreate", "Payment", money=True)
ep("Collections", "post", "S/payments/{payment_id}/allocate", "Allocate manually to invoice lines", "fin.payment.allocate", "FIN-11", "ManualAllocate", "Payment", money=True)
ep("Collections", "post", "S/payments/{payment_id}/reverse", "Reverse a payment (bounce, refund, chargeback, error)", "fin.payment.reverse", "FIN-33", "Reverse", "Payment", money=True)
ep("Collections", "get", "S/units/{unit_id}/upi-pay", "Direct UPI payment instruction (UPI ID, amount, reference, app links) for a unit's open dues", "fin.invoice.read", "FIN-38", None, "UpiPayInstruction", params=["invoice_ids:query:str"])
ep("Collections", "get", "S/payment-claims", "Payment claims (filter: status)", "fin.invoice.read", "FIN-08", None, "PaymentClaim", "list", params=["status:query:str", "unit_id:query:uuid"])
ep("Collections", "post", "S/payment-claims", "Report a payment (resident or officer)", "fin.payment_claim.create", "FIN-08", "PaymentClaimCreate", "PaymentClaim", money=True)
ep("Collections", "get", "S/payment-claims/{claim_id}", "Get a claim", "fin.invoice.read", "FIN-08", None, "PaymentClaim")
ep("Collections", "post", "S/payment-claims/{claim_id}/verify", "Verify a claim (creates payment and allocation)", "fin.payment.verify", "FIN-08", "ClaimVerify", "PaymentClaim", money=True)
ep("Collections", "post", "S/payment-claims/{claim_id}/reject", "Reject a claim with reason", "fin.payment.verify", "FIN-08", "Decision", "PaymentClaim", money=True)
ep("Collections", "post", "S/payment-claims/{claim_id}/withdraw", "Withdraw own claim", "fin.payment_claim.create", "FIN-08", "Decision", "PaymentClaim", money=True)
ep("Collections", "get", "S/cheques", "Cheques in hand", "fin.invoice.read", "FIN-08", None, "Cheque", "list", params=["status:query:str"])
for cmd in ("deposit", "clear", "bounce"):
    ep("Collections", "post", "S/cheques/{cheque_id}/" + cmd, cmd.capitalize() + " a cheque", "fin.payment.verify", "FIN-08", "Decision", "Cheque", money=True)
ep("Collections", "post", "S/payment-orders", "Create a gateway order for a unit's dues", "fin.payment_claim.create", "FIN-07", "PaymentOrderCreate", "PaymentOrder", money=True)
ep("Collections", "get", "/pay/{token}", "Public pay page data from a WhatsApp link (no sign-in)", "public", "FIN-07, USP-18", None, "PublicPayPage")
ep("Collections", "post", "/pay/{token}/order", "Create a gateway order from the public pay page", "public", "FIN-07", None, "PaymentOrder", money=True)
ep("Collections", "post", "/pay/{token}/upi-report", "After paying by direct UPI, report the UPI reference (UTR); creates a payment claim for verification", "public", "FIN-38", "PublicUpiReport", "PublicUpiReportResult", money=True)
ep("Collections", "post", "/webhooks/{provider}", "Gateway or WhatsApp webhook (signature verified)", "webhook", "FIN-07, INT-02", None, None, "none")
ep("Collections", "get", "S/receipts", "Receipts", "fin.invoice.read", "FIN-05", None, "Receipt", "list", params=["unit_id:query:uuid", "from:query:date", "to:query:date"])
ep("Collections", "post", "S/units/{unit_id}/refunds", "Request a refund of a unit's advance", "fin.payment.reverse", "FIN-12", "RefundCreate", "Payment", money=True)
ep("Collections", "post", "S/reminders/send-now", "Send reminders now to selected units", "fin.reminder.manage", "FIN-14", "ReminderSendNow", "Accepted", "accepted", idem=True)
ep("Collections", "get", "S/reminder-logs", "Reminder history", "fin.reminder.manage", "FIN-14", None, "ReminderLog", "list", params=["unit_id:query:uuid"])

# Block collection coordination (FIN-40). Dedicated operations returning fixed projections; officers use the same operations with scope all.
ep("Collections", "get", "S/blocks/{block_id}/collection", "Payment status of the units of a block for one billing period (fixed projection: no amounts or payment data)", "fin.block_collection.read", "FIN-40", None, "BlockCollectionSummary", params=["period:query:str"])
ep("Collections", "get", "S/units/{unit_id}/collection-follow-ups", "Follow-up history of a unit (resolution label only for representatives)", "fin.block_collection.read", "FIN-40", None, "CollectionFollowUp", "list")
ep("Collections", "post", "S/units/{unit_id}/collection-follow-ups", "Log a follow-up or escalate to the treasurer (append-only; says_paid sends the resident the report-a-payment link; disputes_charge escalates at once)", "fin.block_collection.follow_up", "FIN-40", "CollectionFollowUpCreate", "CollectionFollowUp", idem=True)
ep("Collections", "post", "S/units/{unit_id}/collection-reminders", "Send an approved reminder template to the unit's billing contact (limits, exclusions and quiet hours apply; queued, re-checked when sent)", "fin.block_collection.remind", "FIN-40, FIN-14", "CollectionReminderCreate", "Accepted", "accepted", idem=True)
ep("Collections", "get", "S/collection-escalations", "Escalations from block representatives (filter: status)", "fin.reminder.manage", "FIN-40, FIN-14", None, "CollectionEscalation", "list", params=["status:query:str"])
ep("Collections", "post", "S/collection-escalations/{followup_id}/resolve", "Record the treasurer's resolution of an escalation", "fin.reminder.manage", "FIN-40", "EscalationResolve", "CollectionEscalation", idem=True)
ep("Collections", "get", "S/block-collection/settings", "Collection coordination: state, allowed capabilities, limits, pending activation", "fin.block_collection.manage", "FIN-40", None, "BlockCollectionSettings")
ep("Collections", "put", "S/block-collection/settings", "Narrow collection coordination: switch it off, remove capabilities, tighten limits (widening needs an activation)", "fin.block_collection.manage", "FIN-40", "BlockCollectionSettingsUpdate", "BlockCollectionSettings", idem=True)
ep("Collections", "post", "S/block-collection/activation", "Request to turn collection coordination on or widen it; needs a second officer and the treasurer (decision C2); all officers are notified", "fin.block_collection.manage", "FIN-40", "CollectionActivationCreate", "CollectionActivation", idem=True)
ep("Collections", "post", "S/block-collection/activation/{activation_id}/approve", "Approve an activation (not the requester; the two approvers must include the holder of fin.account.manage)", "fin.block_collection.manage", "FIN-40", "Decision", "CollectionActivation", idem=True)
ep("Collections", "post", "S/block-collection/activation/{activation_id}/cancel", "Cancel (requester) or decline (another officer) an activation request", "fin.block_collection.manage", "FIN-40", "Decision", "CollectionActivation", idem=True)
ep("Collections", "get", "S/units/{unit_id}/reminders-received", "Reminders sent to this unit and who sent them (residents see their own unit)", "fin.invoice.read", "FIN-40", None, "ReminderReceived", "list")
ep("Collections", "post", "S/reminder-logs/{reminder_id}/reports", "Report a reminder as misuse (goes to the president and treasurer)", "fin.invoice.read", "FIN-40", "ReminderReportCreate", "ReminderReport", idem=True)
ep("Collections", "get", "S/reminder-reports", "Reported reminders (filter: status)", "fin.block_collection.manage", "FIN-40", None, "ReminderReport", "list", params=["status:query:str"])
ep("Collections", "post", "S/reminder-reports/{report_id}/review", "Mark a report as reviewed with a note", "fin.block_collection.manage", "FIN-40", "Decision", "ReminderReport", idem=True)


# Reconciliation
ep("Reconciliation", "post", "S/statement-imports", "Upload a bank statement", "fin.statement.import", "FIN-09", "StatementImportCreate", "StatementImport", "accepted", money=True)
ep("Reconciliation", "get", "S/statement-imports/{import_id}", "Statement import status, continuity check and attestation", "fin.statement.import", "FIN-09", None, "StatementImport")
ep("Reconciliation", "post", "S/statement-imports/{import_id}/attest", "Attest a statement: a different officer enters the closing balance from the bank's own channel without seeing ours (reconciliation-rules.md section 8)", "fin.statement.attest", "FIN-09, FIN-38", "StatementAttest", "StatementImport", money=True)
ep("Reconciliation", "get", "S/statement-lines", "Statement lines (filters: status, bank_account_id, from, to)", "fin.statement.import", "FIN-09", None, "StatementLine", "list",
   params=["status:query:str", "bank_account_id:query:uuid", "from:query:date", "to:query:date"])
ep("Reconciliation", "get", "S/statement-lines/{line_id}/proposals", "Match proposals with reasons", "fin.statement.import", "FIN-09", None, "MatchProposal", "list")
ep("Reconciliation", "post", "S/statement-lines/{line_id}/accept", "Accept a proposal or assign a unit", "fin.payment.verify", "FIN-09", "AcceptMatch", "StatementLine", money=True)
ep("Reconciliation", "post", "S/statement-lines/{line_id}/confirm", "Second officer confirms a match above the single-officer limit (not the officer who accepted it)", "fin.statement.attest", "FIN-09", "Decision", "StatementLine", money=True)
ep("Reconciliation", "post", "S/statement-lines/{line_id}/decline", "Second officer declines a pending match with reason (line returns to proposed)", "fin.statement.attest", "FIN-09", "Decision", "StatementLine", money=True)
ep("Reconciliation", "post", "S/statement-lines/{line_id}/suspense", "Move to suspense (unidentified)", "fin.payment.verify", "FIN-09", "Decision", "StatementLine", money=True)
ep("Reconciliation", "post", "S/statement-lines/{line_id}/identify", "Identify a suspense item to a unit", "fin.payment.verify", "FIN-09", "AcceptMatch", "StatementLine", money=True)
ep("Reconciliation", "post", "S/statement-lines/{line_id}/ignore", "Ignore with reason (debits, non-member credits)", "fin.payment.verify", "FIN-09", "Decision", "StatementLine", money=True)
ep("Reconciliation", "get", "S/match-rules", "Remembered payer rules", "fin.statement.import", "FIN-09", None, "MatchRule", "list")
ep("Reconciliation", "post", "S/match-rules/{rule_id}/disable", "Disable a remembered rule", "fin.statement.import", "FIN-09", None, "MatchRule")

# Expenses and ledger
ep("Expenses", "get", "S/vendors", "Vendors", "fin.report.read", "HLP-09, FIN-15", None, "Vendor", "list", params=["q:query:str"])
ep("Expenses", "post", "S/vendors", "Create a vendor", "fin.vendor.manage", "FIN-15", "VendorCreate", "Vendor", money=True)
ep("Expenses", "patch", "S/vendors/{vendor_id}", "Update a vendor", "fin.vendor.manage", "FIN-15", "VendorUpdate", "Vendor", money=True)
ep("Expenses", "get", "S/expenses", "Expenses (filters: status, vendor_id, from, to)", "fin.report.read", "FIN-15", None, "Expense", "list",
   params=["status:query:str", "vendor_id:query:uuid", "from:query:date", "to:query:date"])
ep("Expenses", "post", "S/expenses", "Create an expense (draft)", "fin.expense.create", "FIN-15", "ExpenseCreate", "Expense", money=True)
ep("Expenses", "get", "S/expenses/{expense_id}", "Get an expense", "fin.report.read", "FIN-15", None, "Expense")
ep("Expenses", "patch", "S/expenses/{expense_id}", "Edit a draft expense", "fin.expense.create", "FIN-15", "ExpenseUpdate", "Expense", money=True)
for cmd, cap in [("submit", "fin.expense.create"), ("approve", "fin.expense.approve"), ("reject", "fin.expense.approve"), ("cancel", "fin.expense.create"), ("void", "fin.expense.approve")]:
    ep("Expenses", "post", "S/expenses/{expense_id}/" + cmd, cmd.capitalize() + " an expense", cap, "FIN-15", "Decision", "Expense", money=True)
ep("Expenses", "post", "S/expenses/{expense_id}/payments", "Record payment to vendor", "fin.expense.pay", "FIN-16", "ExpensePaymentCreate", "Expense", money=True)
ep("Ledger", "get", "S/manual-journals", "Manual journals", "fin.report.read", "FIN-20", None, "ManualJournal", "list")
ep("Ledger", "post", "S/manual-journals", "Create a manual journal", "fin.journal.create", "FIN-20", "ManualJournalCreate", "ManualJournal", money=True)
for cmd, cap in [("submit", "fin.journal.create"), ("approve", "fin.journal.approve"), ("reject", "fin.journal.approve")]:
    ep("Ledger", "post", "S/manual-journals/{journal_id}/" + cmd, cmd.capitalize() + " a manual journal", cap, "FIN-20", "Decision", "ManualJournal", money=True)
ep("Ledger", "get", "S/journal-entries", "Journal entries (filters: from, to, source_type, account_id)", "fin.report.read", "FIN-21", None, "JournalEntry", "list",
   params=["from:query:date", "to:query:date", "source_type:query:str", "account_id:query:uuid"])
ep("Ledger", "get", "S/journal-entries/{entry_id}", "Get a journal entry", "fin.report.read", "FIN-21", None, "JournalEntry")
ep("Ledger", "get", "S/reports/{report_key}", "Run a report (json, csv or pdf via format)", "fin.report.read", "FIN-21, ANL-02", None, "Report",
   params=["format:query:str", "from:query:date", "to:query:date", "as_of:query:date", "unit_id:query:uuid", "account_id:query:uuid"])
ep("Ledger", "get", "S/periods", "Financial periods", "fin.report.read", "FIN-22", None, "Period", "list", params=["fiscal_year:query:str"])
ep("Ledger", "post", "S/periods/{period_id}/close", "Close a period", "fin.period.close", "FIN-22", "Decision", "Period", money=True)
ep("Ledger", "post", "S/periods/{period_id}/reopen", "Reopen a closed period (reason required)", "fin.period.reopen", "FIN-22", "Decision", "Period", money=True)
ep("Ledger", "get", "S/approvals/pending", "My pending approvals across all types", "signed_in", "FIN-15, FIN-04", None, "PendingApproval", "list")
ep("Ledger", "get", "S/open-books", "Open Books view for members (USP-01)", "fin.open_books.read", "USP-01", None, "OpenBooks", params=["period:query:str"])
ep("Ledger", "get", "S/open-books/settings", "Open Books settings", "fin.open_books.manage", "USP-01", None, "OpenBooksSettings")
ep("Ledger", "put", "S/open-books/settings", "Update Open Books settings", "fin.open_books.manage", "USP-01", "OpenBooksSettings", "OpenBooksSettings", money=True)

# Community
ep("Notices", "get", "S/notices", "Notices (filters: status, category, q)", "com.notice.read", "COM-01, COM-05", None, "Notice", "list", params=["status:query:str", "category:query:str", "q:query:str"])
ep("Notices", "post", "S/notices", "Create a notice (draft)", "com.notice.create", "COM-01", "NoticeCreate", "Notice")
ep("Notices", "get", "S/notices/{notice_id}", "Get a notice", "com.notice.read", "COM-01", None, "Notice")
ep("Notices", "patch", "S/notices/{notice_id}", "Edit a draft notice", "com.notice.create", "COM-01", "NoticeUpdate", "Notice")
for cmd, cap in [("submit", "com.notice.create"), ("approve", "com.notice.approve"), ("send", "com.notice.create"), ("archive", "com.notice.create")]:
    ep("Notices", "post", "S/notices/{notice_id}/" + cmd, cmd.capitalize() + " a notice", cap, "COM-01, COM-02", "Decision", "Notice", "accepted" if cmd == "send" else "one", idem=(cmd == "send"))
ep("Notices", "get", "S/notices/{notice_id}/delivery-report", "Delivery and read report", "com.notice.create", "COM-02", None, "DeliveryReport")
ep("Notices", "get", "S/notices/{notice_id}/failed-recipients", "Failed recipients, paged (filter: channel)", "com.notice.create", "COM-02", None, "FailedRecipient", "list", params=["channel:query:str"])
ep("Notices", "post", "S/notices/{notice_id}/read", "Mark read (resident)", "com.notice.read", "COM-03", None, None, "none")
ep("Notices", "post", "S/notices/{notice_id}/acknowledge", "Acknowledge (resident)", "com.notice.read", "COM-03", None, None, "none")
ep("Notices", "get", "S/notice-templates", "Notice templates", "com.notice.create", "COM-19", None, "NoticeTemplate", "list")
ep("Polls", "get", "S/polls", "Polls", "com.poll.read", "COM-09", None, "Poll", "list", params=["status:query:str"])
ep("Polls", "post", "S/polls", "Create a poll", "com.poll.create", "COM-09", "PollCreate", "Poll")
ep("Polls", "get", "S/polls/{poll_id}", "Get a poll", "com.poll.read", "COM-09", None, "Poll")
ep("Polls", "post", "S/polls/{poll_id}/close", "Close a poll now", "com.poll.create", "COM-09", "Decision", "Poll")
ep("Polls", "post", "S/polls/{poll_id}/vote", "Vote (one per eligible unit)", "com.poll.vote", "COM-09", "Vote", "Poll")
ep("Polls", "get", "S/polls/{poll_id}/results", "Poll results (respects visibility)", "com.poll.read", "COM-09", None, "PollResults")
ep("Messaging", "get", "S/messages", "Message log with delivery status", "plt.message_log.read", "GEN-04, INT-02", None, "MessageLog", "list", params=["template_key:query:str", "status:query:str", "from:query:date"])
ep("Messaging", "get", "S/messaging/usage", "Messages and cost this month", "plt.message_log.read", "INT-16", None, "MessagingUsage")

# Helpdesk
ep("Helpdesk", "get", "S/ticket-categories", "Ticket categories and SLAs", "hlp.ticket.create", "HLP-02", None, "TicketCategory", "list")
ep("Helpdesk", "post", "S/ticket-categories", "Create a category", "hlp.settings.manage", "HLP-02, HLP-04", "TicketCategoryCreate", "TicketCategory")
ep("Helpdesk", "patch", "S/ticket-categories/{category_id}", "Update a category", "hlp.settings.manage", "HLP-02", "TicketCategoryUpdate", "TicketCategory")
ep("Helpdesk", "get", "S/tickets", "Tickets (filters: status, category_id, assignee, unit_id, overdue, mine)", "hlp.ticket.read", "HLP-01, HLP-03", None, "Ticket", "list",
   params=["status:query:str", "category_id:query:uuid", "assignee_user_id:query:uuid", "unit_id:query:uuid", "overdue:query:bool", "mine:query:bool", "q:query:str"])
ep("Helpdesk", "post", "S/tickets", "Raise a ticket", "hlp.ticket.create", "HLP-01", "TicketCreate", "Ticket")
ep("Helpdesk", "get", "S/tickets/{ticket_id}", "Get a ticket with its timeline", "hlp.ticket.read", "HLP-05", None, "Ticket")
ep("Helpdesk", "post", "S/tickets/{ticket_id}/comments", "Comment or internal note", "hlp.ticket.read", "HLP-05", "TicketComment", "Ticket")
ep("Helpdesk", "post", "S/tickets/{ticket_id}/assign", "Assign", "hlp.ticket.manage", "HLP-03", "TicketAssign", "Ticket")
for cmd, cap in [("start", "hlp.ticket.coordinate"), ("wait", "hlp.ticket.coordinate"), ("resume", "hlp.ticket.coordinate"), ("resolve", "hlp.ticket.manage"),
                 ("reopen", "hlp.ticket.create"), ("close", "hlp.ticket.create"), ("cancel", "hlp.ticket.create")]:
    ep("Helpdesk", "post", "S/tickets/{ticket_id}/" + cmd, cmd.capitalize() + " a ticket", cap, "HLP-03, HLP-06", "TicketTransition", "Ticket")
ep("Helpdesk", "post", "S/tickets/{ticket_id}/escalate", "Escalate a ticket to the society's administrators (block representatives; no assignment, resolution or internal notes)", "hlp.ticket.escalate", "PLT-24, HLP-04", "TicketEscalate", "Ticket")
ep("Helpdesk", "post", "S/tickets/{ticket_id}/rate", "Rate a resolved ticket", "hlp.ticket.create", "HLP-06", "TicketRate", "Ticket")
ep("Helpdesk", "get", "S/helpdesk/summary", "Helpdesk summary", "hlp.ticket.read", "HLP-18", None, "HelpdeskSummary")

# Platform support and analytics
ep("Support", "get", "/platform/societies", "Search societies (platform staff)", "platform.support", "PLT-09", None, "SupportSocietyHit", "list", params=["q:query:str"])
ep("Support", "post", "/platform/support-grants", "Request consented, time-boxed support access (starts only after a society admin approves)", "platform.support", "PLT-09", "SupportGrantCreate", "SupportGrant")
ep("Support", "get", "S/support-grants", "Support access requests and sessions for this society", "plt.role.manage", "PLT-09", None, "SupportGrant", "list", params=["status:query:str"])
ep("Support", "post", "S/support-grants/{grant_id}/approve", "Approve a support access request", "plt.role.manage", "PLT-09", "Decision", "SupportGrant")
ep("Support", "post", "S/support-grants/{grant_id}/decline", "Decline a support access request", "plt.role.manage", "PLT-09", "Decision", "SupportGrant")
ep("Support", "post", "S/support-grants/{grant_id}/revoke", "End an active support session early", "plt.role.manage", "PLT-09", "Decision", "SupportGrant")
ep("Support", "get", "/platform/recovery-cases", "Platform-assisted recovery cases (sole-officer and no-admin societies)", "platform.admin", "PLT-09, NFR-10", None, "RecoveryRequest", "list", params=["status:query:str"])
ep("Support", "post", "/platform/recovery-cases", "Open a platform-assisted recovery with evidence (72-hour cooling-off and a notice to every member; ADR-0009)", "platform.admin", "PLT-09, NFR-10", "PlatformRecoveryCaseCreate", "RecoveryRequest", idem=True)
ep("Support", "post", "/platform/recovery-cases/{request_id}/approve", "Platform approval of a recovery (identity verified; second platform admin once there is more than one)", "platform.admin", "PLT-09, NFR-10", "Decision", "RecoveryRequest", idem=True)
ep("Support", "get", "/platform/requests/{request_id}/trace", "Trace a request id through API, jobs and messages", "platform.support", "GEN-19", None, "RequestTrace")
ep("Analytics", "post", "/events", "Record product analytics events (no personal data)", "signed_in", "ANL-12", "AnalyticsEvent", None, "none")


# ---------------------------------------------------------------------------
# Builders
# ---------------------------------------------------------------------------

def type_schema(t):
    if t.startswith("["):
        return {"type": "array", "items": type_schema(t[1:-1])}
    if t.startswith("@"):
        return {"$ref": "#/components/schemas/" + t[1:]}
    if t.startswith("enum("):
        return {"type": "string", "enum": t[5:-1].split("|")}
    return {
        "uuid": {"type": "string", "format": "uuid"},
        "str": {"type": "string"},
        "int": {"type": "integer"},
        "paise": {"type": "integer", "format": "int64", "minimum": 0, "description": "Amount in paise (1 rupee = 100 paise)"},
        "bool": {"type": "boolean"},
        "date": {"type": "string", "format": "date"},
        "datetime": {"type": "string", "format": "date-time"},
        "obj": {"type": "object", "additionalProperties": True},
    }[t]


def build_schema(fields):
    props, req = {}, []
    for f in fields:
        name, t = f.split(":", 1)
        optional = name.endswith("?")
        name = name.rstrip("?")
        s = type_schema(t)
        if optional and "$ref" not in s:
            s = dict(s)
            s["nullable"] = True
        props[name] = s
        if not optional:
            req.append(name)
    out = {"type": "object", "properties": props}
    if req:
        out["required"] = req
    return out


def full_path(p):
    if p == "S/":
        return "/v1/societies/{society_id}"
    return "/v1/societies/{society_id}/" + p[2:] if p.startswith("S/") else "/v1" + p


def path_params(path):
    import re
    return re.findall(r"{(\w+)}", path)


# Feature control (ADR-0007): which catalogue feature guards each operation.
# None = core (never switchable). Mode "block_all": reads and writes refused when off.
# Mode "reads_allowed": finance history stays readable when the feature is off (books must stay complete);
# writes are refused. Webhooks are never blocked: money already in flight must be recorded.
FEATURE_BY_TAG = {
    "Residents": "res.module", "Finance setup": "fin.module", "Billing": "fin.module", "Collections": "fin.module",
    "Reconciliation": "fin.module", "Expenses": "fin.module", "Ledger": "fin.module",
    "Notices": "com.module", "Messaging": "com.module", "Polls": "com.polls", "Helpdesk": "hlp.module",
}
FEATURE_BY_PATH = [  # (exact path, feature) more specific than the tag
    ("S/directory", "res.directory"), ("S/payment-orders", "fin.gateway"), ("/pay/{token}/order", "fin.gateway"),
    ("/pay/{token}/upi-report", "fin.direct_upi"), ("S/units/{unit_id}/upi-pay", "fin.direct_upi"),
    ("S/open-books", "fin.open_books"), ("S/open-books/settings", "fin.open_books"),
    # PLT-24 and FIN-40: block administration and collection coordination. The settings and activation operations stay under fin.module so they work to switch it on.
    ("S/blocks/{block_id}/representatives", "res.block_admin"), ("S/blocks/{block_id}/summary", "res.block_admin"),
    ("S/role-assignments/{assignment_id}/blocks", "res.block_admin"), ("S/tickets/{ticket_id}/escalate", "res.block_admin"),
    ("S/blocks/{block_id}/collection", "fin.block_collection"), ("S/units/{unit_id}/collection-follow-ups", "fin.block_collection"),
    ("S/units/{unit_id}/collection-reminders", "fin.block_collection"), ("S/collection-escalations", "fin.block_collection"),
    ("S/collection-escalations/{followup_id}/resolve", "fin.block_collection"),
]
READS_ALLOWED_TAGS = {"Finance setup", "Billing", "Collections", "Reconciliation", "Expenses", "Ledger"}

def feature_for(e):
    if e["cap"] == "webhook":
        return None, None
    for path, key in FEATURE_BY_PATH:
        if e["path"] == path:
            return key, ("reads_allowed" if e["method"] == "get" and e["module"] in READS_ALLOWED_TAGS and key == "fin.module" else "block_all")
    key = FEATURE_BY_TAG.get(e["module"])
    if key is None:
        return None, None
    return key, ("reads_allowed" if e["method"] == "get" and e["module"] in READS_ALLOWED_TAGS else "block_all")


# Record scope (audit SR-10): how the service narrows records after the capability check.
#   society       every record of the society in context
#   own_or_all    "O" holders see only their own records (own unit, own claims, own tickets); "Y" holders see all
#   owner_object  files: access follows the capability and scope of the record that owns the file
#   self          the signed-in user's own data
#   pay_token     public pay link: only the unit and dues the token was issued for
#   provider      webhook: verified provider signature, then provider confirmation
#   platform      platform staff routes (never society data)
#   none          sign-in steps
#   block_or_all        PLT-24: "K" holders see only records of their assigned blocks; "Y" holders see all (collection, summaries, notices, coordination)
#   block_own_or_all    PLT-24: as own_or_all, and "K" holders also see their assigned blocks (units, residents, tickets)
BLOCK_OWN_CAPS = {"res.unit.read", "res.resident.read", "hlp.ticket.read", "hlp.ticket.create"}
BLOCK_CAPS = {"com.notice.create", "hlp.ticket.coordinate", "hlp.ticket.escalate", "anl.block_summary.read",
              "fin.block_collection.read", "fin.block_collection.follow_up", "fin.block_collection.remind"}
# Operations whose capability is block-scopable but whose records stay as before: society-wide lists, and resident actions on a ticket
# (reopen, close, cancel, rate) that a representative may take only on tickets they raised themselves (PLT-24).
SCOPE_UNCHANGED = {("get", "S/ticket-categories"), ("get", "S/notice-templates"), ("post", "S/tickets/{ticket_id}/reopen"), ("post", "S/tickets/{ticket_id}/close"),
                   ("post", "S/tickets/{ticket_id}/cancel"), ("post", "S/tickets/{ticket_id}/rate")}
OWN_CAPS = {"plt.privacy.request", "res.unit.read", "res.resident.read", "res.resident.manage", "res.vehicle.manage", "fin.invoice.read",
            "fin.payment_claim.create", "com.poll.vote", "hlp.ticket.create", "hlp.ticket.read", "anl.dashboard.read"}


def scope_for(e):
    if e["cap"] == "webhook":
        return "provider"
    if e["cap"] == "public":
        return "pay_token" if e["path"].startswith("/pay/") else "none"
    if e["cap"].startswith("platform."):
        return "platform"
    if e["module"] == "Files":
        return "owner_object"
    if not e["path"].startswith("S/"):
        return "self"
    if e["path"] in ("S/approvals/pending", "S/recovery-requests/{request_id}/cancel", "S/recovery-requests/{request_id}", "S/recovery-requests/{request_id}/attest"):
        return "self"
    if (e["method"], e["path"]) in SCOPE_UNCHANGED:
        return "own_or_all" if e["cap"] in OWN_CAPS else "society"
    if e["cap"] in BLOCK_OWN_CAPS:
        return "block_own_or_all"
    if e["cap"] in BLOCK_CAPS:
        return "block_or_all"
    return "own_or_all" if e["cap"] in OWN_CAPS else "society"


# Step-up (ADR-0009 section 3; capability-matrix.md "Multi-factor and step-up").
#   window      a step-up within the last 15 minutes on this session is enough
#   per_action  a code for this action, whatever the window
STEP_UP = {
    ("post", "S/billing-runs/{run_id}/approve"): "window", ("post", "S/billing-runs/{run_id}/publish"): "window", ("post", "S/billing-runs/{run_id}/supersede"): "window",
    ("post", "S/payments/offline"): "window", ("post", "S/payment-claims/{claim_id}/verify"): "window", ("post", "S/payments/{payment_id}/reverse"): "window",
    ("post", "S/statement-lines/{line_id}/accept"): "window", ("post", "S/statement-lines/{line_id}/identify"): "window", ("post", "S/statement-lines/{line_id}/confirm"): "window",
    ("post", "S/statement-imports/{import_id}/attest"): "window", ("post", "S/units/{unit_id}/refunds"): "window",
    ("post", "S/adjustments/{adjustment_id}/approve"): "window", ("post", "S/expenses/{expense_id}/approve"): "window", ("post", "S/expenses/{expense_id}/payments"): "window",
    ("post", "S/manual-journals/{journal_id}/approve"): "window", ("post", "S/opening-batches/{batch_id}/confirm"): "window",
    ("post", "S/periods/{period_id}/close"): "window", ("post", "S/periods/{period_id}/reopen"): "window",
    ("post", "S/roles"): "window", ("patch", "S/roles/{role_id}"): "window", ("post", "S/members/{membership_id}/roles"): "window",
    ("post", "S/role-assignments/{assignment_id}/end"): "window", ("post", "S/role-assignments/{assignment_id}/activate"): "window",
    ("put", "S/settings"): "window", ("post", "S/support-grants/{grant_id}/approve"): "window",
    ("post", "S/role-assignments/{assignment_id}/blocks"): "window", ("put", "S/block-collection/settings"): "window",
    ("post", "S/block-collection/activation"): "window", ("post", "S/block-collection/activation/{activation_id}/approve"): "window",
    ("post", "S/bank-accounts"): "per_action", ("post", "S/exports"): "per_action", ("post", "S/recovery-requests"): "per_action",
    ("post", "S/recovery-requests/{request_id}/approve"): "per_action", ("post", "/me/mfa/recovery-codes"): "per_action",
    ("put", "/platform/features/{feature_key}"): "per_action", ("post", "/platform/features/{feature_key}/bulk"): "per_action",
    ("put", "/platform/societies/{society_id}/features/{feature_key}"): "window", ("delete", "/platform/societies/{society_id}/features/{feature_key}"): "window",
    ("put", "/platform/societies/{society_id}/community-type"): "window",
    ("post", "/platform/recovery-cases"): "per_action", ("post", "/platform/recovery-cases/{request_id}/approve"): "per_action",
}


def step_up_for(e):
    return STEP_UP.get((e["method"], e["path"]))


def build_openapi():
    comps = {k: build_schema(v) for k, v in S.items()}
    comps["Problem"] = {
        "type": "object",
        "description": "RFC 9457 problem details with platform extensions (see error-codes.md). type is a relative URI /errors/{code} so it never depends on a domain (ADR-0005)",
        "properties": {
            "type": {"type": "string", "description": "Relative URI /errors/{code}"}, "title": {"type": "string"}, "status": {"type": "integer"}, "detail": {"type": "string"},
            "code": {"type": "string", "description": "Stable machine code, module.object.reason"},
            "feature_key": {"type": "string", "description": "Only with plt.feature_not_enabled: the switched-off feature"},
            "reason": {"type": "string", "description": "Only with plt.feature_not_enabled: platform_off, not_in_plan, owner_off, committee_off, needs:<key> or scheduled_off"},
            "request_id": {"type": "string"},
            "errors": {"type": "array", "items": {"type": "object", "properties": {"field": {"type": "string"}, "code": {"type": "string"}, "message": {"type": "string"}}}},
        },
        "required": ["title", "status", "code", "request_id"],
    }
    paths = {}
    for e in E:
        p = full_path(e["path"])
        params = [{"name": n, "in": "path", "required": True, "schema": {"type": "string", "format": "uuid"} if n.endswith("_id") else {"type": "string"}} for n in path_params(p)]
        for q in e["params"]:
            n, loc, t = q.split(":")
            params.append({"name": n, "in": loc, "required": False, "schema": type_schema(t)})
        if e["kind"] == "list":
            params += [{"name": "limit", "in": "query", "schema": {"type": "integer", "default": 50, "maximum": 200}},
                       {"name": "cursor", "in": "query", "schema": {"type": "string"}}]
        if e["idem"] and e["method"] == "post":
            params.append({"name": "Idempotency-Key", "in": "header", "required": True, "schema": {"type": "string", "format": "uuid"}})
        op = {
            "tags": [e["module"]],
            "summary": e["summary"],
            "operationId": (e["method"] + "_" + (p[len("/v1/societies/{society_id}/"):] if p.startswith("/v1/societies/{society_id}/") else p.replace("/v1/", "")).replace("/", "_").replace("{", "").replace("}", "").replace("-", "_")).strip("_"),
            "description": "Requirements: " + e["reqs"] + ". Capability: `" + e["cap"] + "`. Record scope: `" + scope_for(e) + "`." + (" Money command." if e["money"] else "")
                           + (" Idempotency-Key required." if e["idem"] and e["method"] == "post" else "")
                           + ((" Step-up required (" + step_up_for(e) + "; ADR-0009): 403 `auth.step_up_required` without it.") if step_up_for(e) else "")
                           + ((" Feature: `" + feature_for(e)[0] + "` (" + feature_for(e)[1] + "); when off for the society: 403 `plt.feature_not_enabled`" + (" for writes, reads still allowed." if feature_for(e)[1] == "reads_allowed" else ".")) if feature_for(e)[0] else (" Core: not switchable." if e["cap"] != "webhook" else " Webhook: never blocked by feature switches (money in flight is always recorded).")),
            "x-capability": e["cap"],
            "x-scope": scope_for(e),
            "x-step-up": step_up_for(e),
            "x-requirements": [r.strip() for r in e["reqs"].split(",")],
            "x-projection": ("block_collection" if e["cap"] == "fin.block_collection.read" else None),  # a generated contract test fails if the response schema gains a field outside the allowlist (AT-FIN-39)
            "x-feature": feature_for(e)[0],
            "x-feature-mode": feature_for(e)[1],
            "parameters": params,
            "responses": {},
        }
        if e["req"]:
            op["requestBody"] = {"required": True, "content": {"application/json": {"schema": {"$ref": "#/components/schemas/" + e["req"]}}}}
        ok = {"one": "200", "list": "200", "none": "204", "accepted": "202"}[e["kind"]]
        if e["method"] == "post" and e["kind"] == "one" and not any(x in e["path"] for x in ["/approve", "/reject", "/submit", "/cancel", "/verify", "/allocate", "/reverse",
                                                                                      "/close", "/reopen", "/confirm", "/validate", "/commit", "/end", "/archive", "/remove",
                                                                                      "/withdraw", "/deposit", "/clear", "/bounce", "/accept", "/suspense", "/identify", "/ignore",
                                                                                      "/disable", "/complete", "/refuse", "/assign", "/start", "/wait", "/resume", "/resolve",
                                                                                      "/rate", "/vote", "/undispute", "/dispute", "/supersede", "/auth/", "/order", "/review", "/escalate", "}/blocks"]):
            ok = "201"
        if e["kind"] == "list":
            body = {"type": "object", "properties": {"items": {"type": "array", "items": {"$ref": "#/components/schemas/" + e["resp"]}}, "next_cursor": {"type": "string", "nullable": True}}, "required": ["items"]}
            op["responses"][ok] = {"description": "OK", "content": {"application/json": {"schema": body}}}
        elif e["resp"] and ok != "204":
            op["responses"][ok] = {"description": "OK", "content": {"application/json": {"schema": {"$ref": "#/components/schemas/" + e["resp"]}}}}
        else:
            op["responses"][ok] = {"description": "OK"}
        public_codes = ["400", "403", "404", "422", "429"] if feature_for(e)[0] else ["400", "404", "422", "429"]
        if e["path"] == "/auth/refresh":
            public_codes = ["400", "401", "404", "409", "422", "429"]  # 401 family revoked or expired; 409 auth.refresh_superseded (ADR-0009 section 5)
        for code in (["400", "401", "403", "404", "409", "422", "429"] if e["cap"] not in ("public", "webhook") else public_codes):
            op["responses"][code] = {"$ref": "#/components/responses/Problem"}
        if e["cap"] in ("public", "webhook"):
            op["security"] = []
        paths.setdefault(p, {})
        paths[p][e["method"]] = op
    return {
        "openapi": "3.0.3",
        "info": {"title": "Platform API", "version": "1.0.0-wave1", "license": {"name": "Proprietary"},
                 "description": "Wave 1 contract. Generated by generate_api_spec.py. Conventions: docs/03-engineering/39-backend-conventions.md and ADR-0001. Money is integer paise. Times UTC."},
        "servers": [{"url": "http://localhost:8000", "description": "local"}, {"url": "https://api.dev.platform.example", "description": "dev (real domain from config/platform/brand.json)"}],
        "security": [{"cookieAuth": []}, {"bearerAuth": []}],
        "paths": paths,
        "components": {
            "schemas": comps,
            "responses": {"Problem": {"description": "Error", "content": {"application/problem+json": {"schema": {"$ref": "#/components/schemas/Problem"}}}}},
            "securitySchemes": {"cookieAuth": {"type": "apiKey", "in": "cookie", "name": "cos_access"}, "bearerAuth": {"type": "http", "scheme": "bearer", "bearerFormat": "JWT"}},
        },
    }


def build_catalogue():
    out = ["# API endpoint catalogue (wave 1)", "",
           "Generated by `generate_api_spec.py` together with `openapi.yaml`. Do not edit by hand.", "",
           "Status: Draft, needs founder approval. Paths shown with `S/` are under `/v1/societies/{society_id}/`; others are under `/v1`.", "",
           "Columns: **Cap** is the capability checked (`capability-matrix.md`; pseudo-capabilities `public`, `signed_in`, `mfa_pending`, `webhook`, `platform.*`); **Scope** is the record scope applied after the capability (`society`, `own_or_all`, `block_own_or_all`, `block_or_all`, `owner_object`, `self`, `pay_token`, `provider`, `platform`, `none`; see the generator); **Feature** is the switch that guards it (`../platform/feature-control.md`; `core` = never switchable; `*` = reads stay allowed when off); **M** marks money commands; **I** marks commands that require an Idempotency-Key (all money commands plus messaging, exports and recovery); **Step-up** is `window` (15 minutes) or `per_action` (ADR-0009); **Req** are BRD requirement IDs.", ""]
    mods = []
    for e in E:
        if e["module"] not in mods:
            mods.append(e["module"])
    for m in mods:
        out += ["## " + m, "", "| Method | Path | Summary | Cap | Scope | Feature | M | I | Step-up | Request | Response | Req |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        for e in [x for x in E if x["module"] == m]:
            resp = ("page of " + e["resp"]) if e["kind"] == "list" else (e["resp"] or ("202" if e["kind"] == "accepted" else "204"))
            fk, fm = feature_for(e)
            feat = ("`" + fk + "`" + (" *" if fm == "reads_allowed" else "")) if fk else ("never blocked" if e["cap"] == "webhook" else "core")
            out.append("| {} | `{}` | {} | `{}` | {} | {} | {} | {} | {} | {} | {} | {} |".format(e["method"].upper(), e["path"], e["summary"], e["cap"], scope_for(e), feat,
                       "M" if e["money"] else "", "I" if (e["idem"] and e["method"] == "post") else "", step_up_for(e) or "", e["req"] or "", resp, e["reqs"]))
        out.append("")
    out += ["## Totals", "", "{} operations, {} schemas.".format(len(E), len(S)), ""]
    return "\n".join(out)


if __name__ == "__main__":
    with open(os.path.join(HERE, "openapi.yaml"), "w") as f:
        yaml.safe_dump(build_openapi(), f, sort_keys=False, allow_unicode=True, width=200)
    with open(os.path.join(HERE, "endpoint-catalogue.md"), "w") as f:
        f.write(build_catalogue())
    print("operations:", len(E), "schemas:", len(S))
