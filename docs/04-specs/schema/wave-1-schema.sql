-- Wave 1 schema (reference DDL). Brand-neutral by rule (ADR-0005): no product name in any identifier.
-- Status: Draft, needs founder and specialist backend review before the first migration.
-- Conventions: docs/04-specs/schema/README.md and ADR-0001.
-- This file is the target. Alembic migrations are generated to reach it, in small reviewed steps.
-- Money: bigint paise. Rates: integer basis points or paise per unit. Time: timestamptz UTC. Business dates: date (Asia/Kolkata).
-- Standard columns on mutable tenant tables (written out on each table):
--   created_at, created_by, updated_at, updated_by, version, archived_at

create extension if not exists pgcrypto;
create extension if not exists pg_trgm;
create extension if not exists btree_gist;

-- Functions created by the migrator are not executable by PUBLIC unless granted (ADR-0008 section 4.2)
alter default privileges revoke execute on functions from public;

-- =====================================================================
-- Roles (run once by the migrator role)
-- =====================================================================
-- Roles and their grants: ADR-0008 and the SECURITY section at the end of this file.
-- Passwords are never written here; they are set by infrastructure from Secrets Manager.

-- =====================================================================
-- PLATFORM (PLT)  tables without society_id are platform-level
-- =====================================================================

create table plt_user (
  id uuid primary key,
  phone_e164 text not null unique,
  email text unique,
  display_name text not null,
  preferred_language text not null default 'en' check (preferred_language in ('en','kn','hi','ta','te','ml','mr','bn')),
  mfa_totp_secret_enc bytea,                    -- encrypted with KMS data key; null if not enrolled
  mfa_enrolled_at timestamptz,                  -- ADR-0009: set when enrolment is confirmed
  mfa_last_step bigint,                         -- last accepted TOTP time step (replay protection)
  mfa_locked_at timestamptz,                    -- set after 10 failed second-factor attempts in a day; cleared by recovery
  platform_roles text[] not null default '{}' check (platform_roles <@ array['support','finance','admin']::text[]),  -- capability matrix: platform staff roles
  status text not null default 'active' check (status in ('active','locked','deleted')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create table plt_otp_challenge (
  id uuid primary key,
  phone_e164 text not null,
  purpose text not null check (purpose in ('sign_in','step_up','phone_change')),
  code_hash text not null,                      -- HMAC-SHA256 with a server key (ADR-0009 section 5), never a plain hash
  channel text not null check (channel in ('sms','whatsapp')),
  attempts smallint not null default 0,
  expires_at timestamptz not null,
  consumed_at timestamptz,
  created_at timestamptz not null default now(),
  ip inet
);
create index on plt_otp_challenge (phone_e164, created_at desc);

create table plt_session (
  id uuid primary key,
  user_id uuid not null references plt_user(id),
  refresh_token_hash text not null unique,
  family_id uuid not null,                      -- rotation family; reuse revokes family
  device_label text,
  user_agent text,
  ip inet,
  state text not null default 'active' check (state in ('mfa_pending','active')),  -- ADR-0009: mfa_pending may only verify the second factor, enrol or log out
  mfa_at timestamptz,                           -- when the second factor was verified for this session
  is_platform boolean not null default false,   -- platform console session (own cookie, 30-minute idle timeout)
  step_up_at timestamptz,                       -- last fresh step-up code (authenticator for members who require a second factor)
  created_at timestamptz not null default now(),
  last_used_at timestamptz not null default now(),
  expires_at timestamptz not null,
  revoked_at timestamptz
);
create index on plt_session (user_id) where revoked_at is null;

create table plt_mfa_recovery_code (            -- ADR-0009: 10 single-use codes per user, slow hash (Argon2id)
  id uuid primary key,
  user_id uuid not null references plt_user(id),
  code_hash text not null,
  used_at timestamptz,
  created_at timestamptz not null default now()
);
create index on plt_mfa_recovery_code (user_id) where used_at is null;

create table plt_organization (                  -- optional parent: builder, FM company, government housing body
  id uuid primary key,
  name text not null,
  kind text not null check (kind in ('builder','fm_company','government','other')),
  created_at timestamptz not null default now()
);

create table plt_society (
  id uuid primary key,
  organization_id uuid references plt_organization(id),
  name text not null,
  legal_form text not null check (legal_form in ('cooperative','apartment_owners','rwa','company','not_formed','other')),
  registration_no text,
  gstin text,
  pan text,
  address_line text not null,
  city text not null default 'Bengaluru',
  state_code text not null default 'KA',
  pincode text not null,
  timezone text not null default 'Asia/Kolkata',
  fy_start_month smallint not null default 4 check (fy_start_month between 1 and 12),
  default_language text not null default 'en',
  community_type text not null default 'apartment',  -- preset code from config/platform/presets.json, validated by the application (ADR-0007)
  settings jsonb not null default '{}'::jsonb,  -- validated by Pydantic model SocietySettings (see API spec)
  status text not null default 'trial' check (status in ('trial','active','grace','suspended','closed')),
  created_at timestamptz not null default now(),
  created_by uuid,
  updated_at timestamptz not null default now(),
  updated_by uuid,
  version int not null default 1
);

create table plt_capability (                    -- platform catalogue of capability names
  key text primary key,                         -- e.g. fin.billing_run.approve
  module text not null,
  is_money boolean not null default false,     -- moves or approves money (step-up candidates)
  resident_baseline boolean not null default false,  -- ADR-0009: holding only baseline (or own-scope) capabilities never requires a second factor
  block_scopable boolean not null default false,     -- PLT-24: the fixed allowlist a block role may hold; extending it is a reviewed schema change
  description text not null,
  check (not block_scopable or (not is_money and key in (
    'res.unit.read','res.resident.read','hlp.ticket.create','hlp.ticket.read','hlp.ticket.coordinate','hlp.ticket.escalate',
    'com.notice.create','anl.block_summary.read','fin.block_collection.read','fin.block_collection.follow_up','fin.block_collection.remind')))
);

create table plt_role (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  key text not null,                            -- resident_owner, tenant, president, secretary, treasurer, manager, committee, auditor, custom_x
  name text not null,
  is_system boolean not null default false,
  requires_mfa boolean not null default false, -- derived by the service from the capabilities (ADR-0009 section 1); never set by a client
  kind text not null default 'society' check (kind in ('society','block')),  -- PLT-24: a block role holds only block-scopable capabilities with scope block (trigger plt_role_ceiling)
  created_at timestamptz not null default now(),
  version int not null default 1,
  unique (society_id, key),
  unique (society_id, id),
  check (kind <> 'block' or requires_mfa)       -- B2: every block representative uses an authenticator (ADR-0009 section 1)
);

create table plt_role_capability (
  society_id uuid not null,
  role_id uuid not null,
  capability_key text not null references plt_capability(key),
  scope text not null default 'all' check (scope in ('all','own','block')),
  primary key (society_id, role_id, capability_key),
  foreign key (society_id, role_id) references plt_role(society_id, id)
);

create table plt_membership (                    -- a user belongs to a society
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  user_id uuid not null references plt_user(id),
  status text not null default 'active' check (status in ('active','suspended','ended')),
  created_at timestamptz not null default now(),
  unique (society_id, user_id),
  unique (society_id, id)
);

create table plt_role_assignment (
  id uuid primary key,
  society_id uuid not null,
  membership_id uuid not null,
  role_id uuid not null,
  valid_from date not null default current_date,
  valid_to date,
  delegated_by uuid,                            -- set for time-boxed delegation
  status text not null default 'active' check (status in ('pending_mfa','pending_activation','active','ended')),  -- ADR-0009 section 2: privileged roles activate only after enrolment and confirmation
  activated_by uuid,                            -- holder of plt.role.manage who confirmed activation (or platform for N = 0 recovery)
  activated_at timestamptz,
  created_at timestamptz not null default now(),
  created_by uuid,
  foreign key (society_id, membership_id) references plt_membership(society_id, id),
  foreign key (society_id, role_id) references plt_role(society_id, id),
  unique (society_id, id)
);
create index on plt_role_assignment (society_id, membership_id);


create table plt_invitation (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  phone_e164 text not null,
  role_key text not null,
  unit_id uuid,
  token_hash text not null unique,
  expires_at timestamptz not null,
  accepted_at timestamptz,
  created_at timestamptz not null default now(),
  created_by uuid not null
);

create table plt_subscription (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  plan text not null,                          -- plan code from config/platform/plans.json, validated by the application (ADR-0005)
  price_per_unit_paise int not null,           -- Rs 10 to 20 per unit per month (BRD section 5)
  minimum_paise int not null,
  billable_units int not null,
  status text not null check (status in ('trial','active','grace','suspended','closed')),
  trial_ends_on date,
  current_period_end date,
  created_at timestamptz not null default now(),
  unique (society_id)
);

create table plt_society_feature (               -- per-society switch (GEN-14, ADR-0007): owner override or committee choice
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  feature_key text not null,                    -- key from config/platform/features.json, validated by the application
  scope text not null check (scope in ('platform','society')),  -- platform = owner override; society = committee self-service
  enabled boolean not null,
  reason text not null,                         -- why (pilot early access, goodwill, billing hold, committee preference)
  effective_from timestamptz not null default now(),  -- money features switching off are scheduled to the next billing period
  expires_on date,                              -- optional end of a temporary switch
  created_at timestamptz not null default now(),
  created_by uuid not null,
  updated_at timestamptz not null default now(),
  updated_by uuid,
  version int not null default 1,
  unique (society_id, feature_key, scope)
);

create table plt_subscription_addon (            -- add-ons and free trials per society (ADR-0007)
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  feature_key text not null,                    -- catalogue feature with an addon price
  status text not null check (status in ('trial','active','ended','cancelled')),
  price_per_unit_paise int not null check (price_per_unit_paise >= 0),  -- price recorded when started; later price changes do not apply automatically
  trial_ends_on date,
  started_on date not null default current_date,
  ended_on date,
  created_at timestamptz not null default now(),
  created_by uuid not null,
  version int not null default 1,
  check (status <> 'trial' or trial_ends_on is not null)
);
create unique index on plt_subscription_addon (society_id, feature_key) where status in ('trial','active');

create table plt_platform_feature (              -- platform-wide state per feature (no society_id: owner only, not tenant data)
  feature_key text primary key,
  state text not null default 'on' check (state in ('on','off','rollout')),  -- off = kill switch everywhere; rollout = early-access list only
  rollout_society_ids uuid[] not null default '{}',
  reason text not null,
  updated_at timestamptz not null default now(),
  updated_by uuid not null,
  version int not null default 1
);

create table plt_feature_request (               -- committee asks for a feature or add-on (A-49 to S-07)
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  feature_key text not null,
  note text,
  status text not null default 'open' check (status in ('open','contacted','granted','declined')),
  created_at timestamptz not null default now(),
  created_by uuid not null
);

create table plt_platform_invoice (              -- the platform's own invoice to the society (PLT-07), not the society's ledger
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  number text not null unique,
  period_start date not null,
  period_end date not null,
  amount_paise bigint not null,
  gst_paise bigint not null default 0,
  status text not null check (status in ('issued','paid','void')),
  due_date date not null,
  created_at timestamptz not null default now()
);

create table plt_import_job (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  kind text not null check (kind in ('units','residents','opening_balances','vendors','vehicles')),
  file_id uuid not null,
  status text not null check (status in ('uploaded','validating','validated','failed','committing','completed')),
  dry_run boolean not null default true,
  row_count int,
  error_count int,
  error_report_file_id uuid,
  created_at timestamptz not null default now(),
  created_by uuid not null,
  completed_at timestamptz
);

create table plt_support_grant (                 -- consented, time-boxed support access (PLT-09)
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  staff_user_id uuid not null references plt_user(id),
  reason text not null,
  minutes int not null check (minutes between 15 and 60),
  status text not null default 'requested' check (status in ('requested','active','declined','ended','revoked')),
  requested_at timestamptz not null default now(),
  granted_by uuid,                              -- society admin who approved (required before access starts)
  starts_at timestamptz,                        -- set on approval
  ends_at timestamptz,                          -- starts_at + minutes
  revoked_at timestamptz,
  check (status <> 'active' or (granted_by is not null and starts_at is not null and ends_at is not null)),
  check (ends_at is null or ends_at = starts_at + make_interval(mins => minutes)),   -- the window cannot be stretched (audit follow-up, T15)
  check (granted_by is null or granted_by <> staff_user_id)
);

create table plt_recovery_request (             -- ADR-0009 section 4: second-factor reset, admin restore, roles to a new account
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  kind text not null check (kind in ('mfa_reset','admin_restore','role_transfer')),
  subject_user_id uuid not null references plt_user(id),
  new_user_id uuid references plt_user(id),     -- role_transfer: the new account after a lost phone number
  path text not null check (path in ('two_officers','officer_and_platform','platform')),  -- chosen by the number of approving officers
  status text not null default 'open' check (status in ('open','cooling_off','completed','cancelled','escalated','rejected','expired')),
  reason text not null,
  evidence_file_ids uuid[] not null default '{}',
  requested_by uuid not null,
  requested_via text not null check (requested_via in ('officer','platform')),
  risk text not null default 'low' check (risk in ('low','high')),  -- low: mfa_reset (the person keeps their phone and account); high: admin_restore and role_transfer (a new account gets privileges)
  attestations_required smallint not null default 0,  -- member attestations needed (ADR-0009 section 4.3)
  attestations_count smallint not null default 0,     -- maintained by the service from plt_recovery_attestation
  platform_verified_by uuid,                    -- platform admin who verified identity and evidence
  platform_verified_at timestamptz,
  second_platform_approved_by uuid,             -- required once there is more than one platform admin
  expires_at timestamptz not null,              -- open requests expire after 7 days
  cooling_off_ends_at timestamptz,              -- 24 hours, 72 hours or 7 days by path (ADR-0009 section 4)
  completed_at timestamptz,
  cancelled_by uuid,
  cancel_reason text,
  created_at timestamptz not null default now(),
  version int not null default 1,
  check (new_user_id is not null or kind <> 'role_transfer'),
  check (second_platform_approved_by is null or second_platform_approved_by <> platform_verified_by),
  check (requested_by <> subject_user_id),
  unique (society_id, id)
);
create unique index plt_one_open_recovery_per_subject on plt_recovery_request (society_id, subject_user_id)
  where status in ('open','cooling_off','escalated');

create table plt_recovery_attestation (           -- ADR-0009 section 4.3: owners of different units confirm a high-risk recovery from their own accounts
  society_id uuid not null,
  request_id uuid not null,
  attester_user_id uuid not null references plt_user(id),
  unit_id uuid not null,
  created_at timestamptz not null default now(),
  primary key (society_id, request_id, attester_user_id),
  unique (society_id, request_id, unit_id),     -- one attestation per unit
  foreign key (society_id, request_id) references plt_recovery_request(society_id, id)
);

create table plt_consent (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  user_id uuid references plt_user(id),
  person_id uuid,
  purpose text not null,                        -- whatsapp_notifications, directory_listing, marketing, ...
  policy_version text not null,
  granted boolean not null,
  channel text not null,                        -- web, app, whatsapp, paper
  recorded_at timestamptz not null default now()
);

create table plt_data_request (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  user_id uuid not null references plt_user(id),
  kind text not null check (kind in ('access','correction','erasure','grievance')),
  details text,
  status text not null check (status in ('received','in_review','completed','refused')),
  due_on date not null,
  outcome text,
  created_at timestamptz not null default now(),
  closed_at timestamptz
);

-- =====================================================================
-- CORE (shared kernel)
-- =====================================================================

create table core_file (
  id uuid primary key,
  society_id uuid references plt_society(id),
  object_key text not null unique,              -- s3 key, prefixed by society id
  content_type text not null,
  size_bytes bigint not null,
  sha256 text,
  status text not null check (status in ('pending','scanning','ready','rejected')),
  purpose text not null,                        -- invoice_pdf, receipt_pdf, bill, claim_proof, statement, import, ticket_photo, notice_attachment, unit_document
  created_at timestamptz not null default now(),
  created_by uuid
);

create table core_number_sequence (              -- gap-free document numbers
  society_id uuid not null references plt_society(id),
  kind text not null check (kind in ('invoice','receipt','credit_note','expense','journal')),
  fiscal_year text not null,                    -- '2026-27'
  next_value bigint not null default 1,
  primary key (society_id, kind, fiscal_year)
);

create table core_outbox (
  id bigserial primary key,
  society_id uuid,
  event_type text not null,                     -- module.object.past_tense
  payload jsonb not null,
  created_at timestamptz not null default now(),
  dispatched_at timestamptz
);
create index on core_outbox (created_at) where dispatched_at is null;

create table core_job (
  id bigserial primary key,
  society_id uuid,
  queue text not null default 'default',        -- default, billing, messaging, reports, imports
  kind text not null,
  payload jsonb not null,
  status text not null default 'queued' check (status in ('queued','running','succeeded','failed','dead')),
  attempts int not null default 0,
  max_attempts int not null default 8,
  run_at timestamptz not null default now(),
  locked_by text,
  locked_at timestamptz,
  last_error text,
  dedupe_key text unique,
  created_at timestamptz not null default now(),
  finished_at timestamptz
);
create index on core_job (queue, run_at) where status = 'queued';

create table core_idempotency_key (             -- scoped to society and user (audit SR-16); a reused key with a different request_hash is refused (409)
  id bigserial primary key,
  society_id uuid,                              -- null only for /auth and /me commands
  user_id uuid,                                 -- null only for public pay-link commands
  key text not null,
  scope text not null,                          -- e.g. fin.billing_run.approve
  request_hash text not null,
  status_code int,
  response jsonb,
  created_at timestamptz not null default now(),
  expires_at timestamptz not null,
  unique nulls not distinct (society_id, user_id, scope, key)
);

create table core_inbound_event (                -- webhooks received (gateway, WhatsApp)
  id uuid primary key,
  provider text not null,
  event_id text not null,
  signature_valid boolean,                      -- null until verified; gateway events are verified by the payment worker, which alone can read the society's secret (ADR-0008 section 4.1)
  verified_at timestamptz,
  payload jsonb not null,
  received_at timestamptz not null default now(),
  processed_at timestamptz
);
-- Deduplicate only verified events, so a forged event that reuses a real id cannot pre-empt the genuine one (audit SR-15)
create unique index core_inbound_event_valid_once on core_inbound_event (provider, event_id) where signature_valid;

create table core_audit_event (
  id bigserial,
  society_id uuid,
  actor_user_id uuid,
  actor_role_key text,
  via_support_grant_id uuid,
  action text not null,                         -- e.g. fin.billing_run.approved
  object_type text not null,
  object_id uuid,
  reason text,
  before jsonb,
  after jsonb,
  request_id text,
  ip inet,
  occurred_at timestamptz not null default now(),
  primary key (id, occurred_at)
) partition by range (occurred_at);
create table core_audit_event_default partition of core_audit_event default;
create index on core_audit_event (society_id, occurred_at desc);

create table core_approval (                     -- generic approval records for maker-checker chains
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  object_type text not null,                    -- support_access, collection_activation, billing_run, expense, adjustment, manual_journal, refund, payment_reversal, opening_batch, notice, recovery, statement_attestation, statement_match, role_activation
  object_id uuid not null,
  level smallint not null default 1,
  maker_user_id uuid not null,                  -- creator of the object; the database refuses self-approval (audit SR-09)
  approver_user_id uuid not null,
  decision text not null check (decision in ('approved','rejected')),
  reason text,
  decided_at timestamptz not null default now(),
  check (approver_user_id <> maker_user_id),
  unique (society_id, object_type, object_id, level, approver_user_id)
);

-- =====================================================================
-- RESIDENTS AND UNITS (RES)
-- =====================================================================

create table res_block (                         -- tower or block
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  name text not null,                           -- 'Tower A', 'Block 3'
  floors smallint,
  sort_order int not null default 0,
  created_at timestamptz not null default now(),
  version int not null default 1,
  unique (society_id, name),
  unique (society_id, id)
);

create table plt_role_assignment_block (         -- PLT-24: the blocks a block-role assignment covers; rows are ended, never deleted
  id uuid primary key,
  society_id uuid not null,
  assignment_id uuid not null,
  block_id uuid not null,
  valid_from date not null default current_date,
  added_by uuid not null,
  created_at timestamptz not null default now(),
  ended_at timestamptz,
  ended_by uuid,
  foreign key (society_id, assignment_id) references plt_role_assignment(society_id, id),
  foreign key (society_id, block_id) references res_block(society_id, id),
  check ((ended_at is null) = (ended_by is null))
);
create unique index plt_one_open_assignment_block on plt_role_assignment_block (society_id, assignment_id, block_id) where ended_at is null;
create index on plt_role_assignment_block (society_id, block_id) where ended_at is null;

create table res_unit (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  block_id uuid,
  unit_no text not null,                        -- 'A-101'
  floor smallint,
  unit_type text not null default 'flat' check (unit_type in ('flat','villa','plot','shop','office','other')),
  bhk smallint,
  carpet_area_sqft numeric(10,2),
  super_built_up_sqft numeric(10,2),
  plot_area_sqft numeric(10,2),                 -- villas and plots (billing basis plot_area)
  built_status text check (built_status in ('vacant_plot','under_construction','built')),  -- villas and plots; null for flats
  occupancy text not null default 'occupied' check (occupancy in ('occupied','vacant','rented','renovation')),
  parking_count smallint not null default 0,
  meter_refs jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now(),
  created_by uuid,
  updated_at timestamptz not null default now(),
  updated_by uuid,
  version int not null default 1,
  archived_at timestamptz,
  unique (society_id, unit_no),
  unique (society_id, id),
  foreign key (society_id, block_id) references res_block(society_id, id)
);
create index res_unit_no_trgm on res_unit using gin (unit_no gin_trgm_ops);

create table res_person (                        -- society's record of a person (may or may not have a login)
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  user_id uuid references plt_user(id),
  full_name text not null,
  phone_e164 text,
  email text,
  alt_phone_e164 text,
  preferred_language text not null default 'en',
  directory_visibility text not null default 'committee' check (directory_visibility in ('all','committee','block_rep','hidden')),  -- block_rep: committee and my block representative (decision B4)
  quiet_hours jsonb,                            -- {"from":"22:00","to":"07:00"}
  channel_preferences jsonb not null default '{"order":["whatsapp","sms","email"]}'::jsonb,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  version int not null default 1,
  archived_at timestamptz,
  unique (society_id, id)
);
create index res_person_name_trgm on res_person using gin (full_name gin_trgm_ops);
create index on res_person (society_id, phone_e164);

create table res_unit_membership (               -- owner, co-owner, tenant, occupant over time
  id uuid primary key,
  society_id uuid not null,
  unit_id uuid not null,
  person_id uuid not null,
  kind text not null check (kind in ('owner','co_owner','tenant','occupant')),
  is_primary_owner boolean not null default false,
  is_billing_contact boolean not null default false,
  valid_from date not null,
  valid_to date,
  created_at timestamptz not null default now(),
  created_by uuid,
  version int not null default 1,
  unique (society_id, id),
  foreign key (society_id, unit_id) references res_unit(society_id, id),
  foreign key (society_id, person_id) references res_person(society_id, id),
  exclude using gist (society_id with =, unit_id with =, daterange(valid_from, coalesce(valid_to, 'infinity'::date)) with &&)
    where (is_primary_owner),
  exclude using gist (society_id with =, unit_id with =, daterange(valid_from, coalesce(valid_to, 'infinity'::date)) with &&)
    where (is_billing_contact)
);

create table res_join_request (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  user_id uuid not null references plt_user(id),
  unit_id uuid not null,
  claimed_kind text not null check (claimed_kind in ('owner','co_owner','tenant','occupant')),
  proof_file_id uuid,
  status text not null default 'pending' check (status in ('pending','approved','rejected','expired')),
  decided_by uuid,
  reason text,
  created_at timestamptz not null default now(),
  decided_at timestamptz,
  foreign key (society_id, unit_id) references res_unit(society_id, id)
);

create table res_vehicle (
  id uuid primary key,
  society_id uuid not null,
  unit_id uuid not null,
  plate_no text not null,
  kind text not null check (kind in ('car','two_wheeler','other')),
  sticker_no text,
  status text not null default 'active' check (status in ('active','removed')),
  created_at timestamptz not null default now(),
  version int not null default 1,
  unique (society_id, plate_no),
  foreign key (society_id, unit_id) references res_unit(society_id, id)
);

-- =====================================================================
-- FINANCE (FIN)
-- =====================================================================

create table fin_account (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  code text not null,
  name text not null,
  type text not null check (type in ('asset','liability','fund','income','expense')),
  is_system boolean not null default false,
  requires_unit boolean not null default false,
  requires_vendor boolean not null default false,
  parent_id uuid,
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  version int not null default 1,
  unique (society_id, code),
  unique (society_id, id)
);

create table fin_bank_account (
  id uuid primary key,
  society_id uuid not null,
  account_id uuid not null,                     -- the 11xx ledger account
  bank_name text not null,
  account_no_last4 text not null,               -- full number never stored in clear; encrypted copy below if needed
  account_no_enc bytea,
  ifsc text,
  upi_vpa text,                                 -- society's own UPI ID for direct UPI collection (FIN-38); a merchant UPI ID from the society's bank is recommended
  upi_payee_name text,                          -- name shown in the payer's UPI app; must match the bank's registered name
  upi_vpa_kind text check (upi_vpa_kind in ('merchant','personal')),  -- personal IDs have low daily inward limits; warn in A-14
  upi_confirmation text not null default 'statement' check (upi_confirmation in ('statement','bank_api')),  -- bank_api from wave 2 (FIN-39)
  is_default boolean not null default false,
  created_at timestamptz not null default now(),
  unique (society_id, id),
  foreign key (society_id, account_id) references fin_account(society_id, id)
);

create table fin_upi_pay_reference (            -- one direct UPI payment instruction shown to a payer (FIN-38)
  id uuid primary key,
  society_id uuid not null,
  unit_id uuid not null,
  bank_account_id uuid not null,
  reference text not null,                      -- short unique code put in the UPI note and transaction ref, e.g. A101-N26-7K2Q
  amount_paise bigint not null check (amount_paise > 0),
  invoice_ids uuid[] not null default '{}',
  created_at timestamptz not null default now(),
  expires_at timestamptz not null,
  claim_id uuid,                                -- set when the payer reports the UTR
  statement_line_id uuid,                       -- set when a bank statement line or bank API credit matches
  unique (society_id, reference),
  unique (society_id, id),
  foreign key (society_id, unit_id) references res_unit(society_id, id),
  foreign key (society_id, bank_account_id) references fin_bank_account(society_id, id)
);

create table fin_period (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  fiscal_year text not null,                    -- '2026-27'
  month smallint not null check (month between 1 and 12),
  starts_on date not null,
  ends_on date not null,
  status text not null default 'open' check (status in ('open','soft_closed','closed')),
  closed_by uuid,
  closed_at timestamptz,
  unique (society_id, starts_on),
  unique (society_id, id)
);

create table fin_journal_entry (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  entry_date date not null,
  number text,                                  -- JV/<FY>/<n> for manual journals; null for system postings
  posting_rule text not null,                   -- P-01, P-10, ... (posting-rules.md)
  source_type text not null,                    -- invoice, payment, allocation, expense, adjustment, manual, opening, year_close, reversal
  source_id uuid,
  memo text not null,
  reverses_entry_id uuid,
  posted_by uuid,                               -- null for system jobs (job id in memo)
  posted_at timestamptz not null default now(),
  unique (society_id, id)
);
create index on fin_journal_entry (society_id, entry_date);
create index on fin_journal_entry (society_id, source_type, source_id);

create table fin_journal_line (
  id uuid primary key,
  society_id uuid not null,
  entry_id uuid not null,
  account_id uuid not null,
  debit_paise bigint not null default 0 check (debit_paise >= 0),
  credit_paise bigint not null default 0 check (credit_paise >= 0),
  unit_id uuid,
  vendor_id uuid,
  fund_account_id uuid,
  memo text,
  check ((debit_paise > 0) <> (credit_paise > 0)),
  foreign key (society_id, entry_id) references fin_journal_entry(society_id, id),
  foreign key (society_id, account_id) references fin_account(society_id, id),
  foreign key (society_id, unit_id) references res_unit(society_id, id)
);
create index on fin_journal_line (society_id, account_id);
create index on fin_journal_line (society_id, unit_id);

create function fin_check_entry_balanced() returns trigger language plpgsql as $$
declare d bigint; c bigint;
begin
  select coalesce(sum(debit_paise),0), coalesce(sum(credit_paise),0) into d, c
    from fin_journal_line where entry_id = new.entry_id;
  if d <> c or d = 0 then
    raise exception 'journal entry % is unbalanced or empty (debit %, credit %)', new.entry_id, d, c;
  end if;
  return null;
end $$;
create constraint trigger fin_journal_balanced after insert on fin_journal_line
  deferrable initially deferred for each row execute function fin_check_entry_balanced();

create function fin_block_mutation() returns trigger language plpgsql as $$
begin raise exception '% is append-only', tg_table_name; end $$;
create trigger fin_journal_entry_immutable before update or delete on fin_journal_entry for each row execute function fin_block_mutation();
create trigger fin_journal_line_immutable before update or delete on fin_journal_line for each row execute function fin_block_mutation();

create table fin_account_balance (               -- running totals, maintained in the same transaction; verified nightly
  society_id uuid not null,
  account_id uuid not null,
  unit_id uuid,                                 -- null row = account total
  balance_paise bigint not null default 0,      -- debit positive
  unique nulls not distinct (society_id, account_id, unit_id)  -- a primary key would force unit_id NOT NULL (audit SR-07)
);

create table fin_charge_head (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  code text not null,                           -- MAINT, SINK, PARK, WATER, LATE, TRANSFER, BOUNCE
  name text not null,
  account_id uuid not null,
  kind text not null check (kind in ('income','fund')),
  settlement_rank smallint not null default 50, -- lower is paid first (calculation-rules.md section 6)
  tax_rate_bp int not null default 0,           -- GST, only for GST-registered societies
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  version int not null default 1,
  unique (society_id, code),
  unique (society_id, id),
  foreign key (society_id, account_id) references fin_account(society_id, id)
);

create table fin_policy (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  name text not null,
  frequency text not null default 'monthly' check (frequency in ('monthly','quarterly','half_yearly','yearly')),
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  unique (society_id, id)
);

create table fin_policy_version (
  id uuid primary key,
  society_id uuid not null,
  policy_id uuid not null,
  version_no int not null,
  effective_from date not null,
  rules jsonb not null,                         -- list of components (calculation-rules.md section 1), validated by Pydantic
  frozen_at timestamptz,                        -- set when first used by a billing run; immutable afterwards
  created_at timestamptz not null default now(),
  created_by uuid not null,
  unique (society_id, policy_id, version_no),
  unique (society_id, id),
  foreign key (society_id, policy_id) references fin_policy(society_id, id)
);

create table fin_billing_run (
  id uuid primary key,
  society_id uuid not null,
  policy_version_id uuid not null,
  period_start date not null,
  period_end date not null,
  issue_date date,
  due_date date,
  status text not null default 'draft' check (status in ('draft','computing','failed','preview','pending_approval','approved','publishing','published','superseded','cancelled')),
  unit_count int,
  total_paise bigint,
  supersedes_run_id uuid,
  created_at timestamptz not null default now(),
  created_by uuid not null,
  approved_by uuid,
  approved_at timestamptz,
  published_at timestamptz,
  version int not null default 1,
  check (approved_by is null or approved_by <> created_by),  -- maker-checker in the database too (AT-FIN-37)
  unique (society_id, id),
  foreign key (society_id, policy_version_id) references fin_policy_version(society_id, id)
);
create unique index fin_one_published_run_per_period on fin_billing_run (society_id, period_start)
  where status in ('publishing','published');

create table fin_billing_unit_snapshot (
  society_id uuid not null,
  run_id uuid not null,
  unit_id uuid not null,
  attributes jsonb not null,                    -- areas, bhk, block, floor, type, occupancy, parking, billing party
  billing_person_id uuid,
  primary key (society_id, run_id, unit_id),
  foreign key (society_id, run_id) references fin_billing_run(society_id, id)
);

create table fin_allocation_result (
  id uuid primary key,
  society_id uuid not null,
  run_id uuid not null,
  unit_id uuid not null,
  charge_head_id uuid not null,
  component_index smallint not null,
  amount_paise bigint not null,
  explanation jsonb not null,                   -- inputs, formula, rounding adjustment
  unique (society_id, id),
  foreign key (society_id, run_id) references fin_billing_run(society_id, id)
);

create table fin_invoice (
  id uuid primary key,
  society_id uuid not null,
  number text not null,
  kind text not null default 'regular' check (kind in ('regular','late_fee','one_off')),
  run_id uuid,
  unit_id uuid not null,
  billing_person_id uuid,
  period_start date,
  period_end date,
  issue_date date not null,
  due_date date not null,
  total_paise bigint not null check (total_paise > 0),
  outstanding_paise bigint not null,            -- cached; updated in the same transaction; checked nightly
  status text not null check (status in ('issued','partly_paid','paid','cancelled')),
  disputed boolean not null default false,
  pdf_file_id uuid,
  journal_entry_id uuid not null,
  created_at timestamptz not null default now(),
  unique (society_id, number),
  unique (society_id, id),
  foreign key (society_id, unit_id) references res_unit(society_id, id)
);
create index fin_invoice_open on fin_invoice (society_id, unit_id) where outstanding_paise > 0;
create index on fin_invoice (society_id, due_date) where status in ('issued','partly_paid');

create table fin_invoice_line (
  id uuid primary key,
  society_id uuid not null,
  invoice_id uuid not null,
  charge_head_id uuid not null,
  allocation_result_id uuid,
  description text not null,
  amount_paise bigint not null,
  tax_paise bigint not null default 0,
  outstanding_paise bigint not null,
  settlement_rank smallint not null,
  unique (society_id, id),
  foreign key (society_id, invoice_id) references fin_invoice(society_id, id)
);

create table fin_late_fee_charge (               -- prevents double charging per invoice per charge date
  society_id uuid not null,
  invoice_id uuid not null,
  charge_date date not null,
  late_fee_invoice_id uuid,
  amount_paise bigint not null,
  primary key (society_id, invoice_id, charge_date)
);

create table fin_adjustment (                    -- credit notes and debit adjustments
  id uuid primary key,
  society_id uuid not null,
  kind text not null check (kind in ('credit_note','debit_adjustment','waiver')),
  number text,                                  -- CN/<FY>/<n> on approval
  invoice_id uuid not null,
  reason_code text not null,                    -- waiver_committee, billing_error, dispute_settled, duplicate, other
  reason text not null,
  total_paise bigint not null check (total_paise > 0),
  lines jsonb not null,                         -- [{invoice_line_id, amount_paise}]
  status text not null default 'draft' check (status in ('draft','pending_approval','approved','rejected')),
  journal_entry_id uuid,
  created_at timestamptz not null default now(),
  created_by uuid not null,
  version int not null default 1,
  unique (society_id, id),
  foreign key (society_id, invoice_id) references fin_invoice(society_id, id)
);

create table fin_gateway_account (               -- the society's own merchant account at the gateway
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  provider text not null,                       -- razorpay, cashfree, fake
  merchant_ref text not null,
  credentials_secret_ref text not null,         -- name in Secrets Manager; never the secret itself
  status text not null check (status in ('pending','active','disabled')),
  settles_to_bank_account_id uuid,
  created_at timestamptz not null default now(),
  unique (society_id, provider)
);

create table fin_payment_order (                 -- order created at the gateway for a pay link
  id uuid primary key,
  society_id uuid not null,
  unit_id uuid not null,
  invoice_ids uuid[] not null default '{}',
  amount_paise bigint not null check (amount_paise > 0),
  provider text not null,
  provider_order_id text,
  status text not null check (status in ('created','attempted','paid','failed','expired')),
  link_token_hash text unique,                  -- signed short-lived link for WhatsApp pay pages
  expires_at timestamptz not null,
  created_at timestamptz not null default now(),
  foreign key (society_id, unit_id) references res_unit(society_id, id)
);

create table fin_payment_claim (
  id uuid primary key,
  society_id uuid not null,
  unit_id uuid not null,
  amount_paise bigint not null check (amount_paise > 0),
  paid_on date not null,
  method text not null check (method in ('upi','neft','imps','rtgs','cheque','cash','other')),
  reference text,
  invoice_ids uuid[] not null default '{}',
  attachment_file_ids uuid[] not null default '{}',
  status text not null default 'awaiting_verification' check (status in ('awaiting_verification','matched','verified','rejected','withdrawn')),
  evidence_id uuid,
  reject_reason text,
  source text not null default 'member' check (source in ('member','officer','public_pay_link')),
  upi_reference_id uuid,                        -- fin_upi_pay_reference when the claim follows a direct UPI payment
  created_at timestamptz not null default now(),
  created_by uuid,                              -- null only for claims from the public pay link (no sign-in)
  check (created_by is not null or source = 'public_pay_link'),
  version int not null default 1,
  unique (society_id, id),
  foreign key (society_id, unit_id) references res_unit(society_id, id)
);

create table fin_evidence (                      -- immutable record that money moved
  id uuid primary key,
  society_id uuid not null,
  source text not null check (source in ('gateway','statement','cash_book','cheque','manual')),
  external_ref text not null,                   -- gateway payment id, statement line id, cash book number
  amount_paise bigint not null,
  value_date date not null,
  bank_account_id uuid,
  raw jsonb,
  created_at timestamptz not null default now(),
  created_by uuid,
  unique (society_id, source, external_ref),
  unique (society_id, id)
);
create trigger fin_evidence_immutable before update or delete on fin_evidence for each row execute function fin_block_mutation();

create table fin_payment (
  id uuid primary key,
  society_id uuid not null,
  unit_id uuid not null,
  evidence_id uuid not null,
  amount_paise bigint not null check (amount_paise > 0),
  received_on date not null,
  method text not null,
  verification_method text not null check (verification_method in ('gateway_signature','statement_auto','statement_manual','officer','maker_checker')),
  verified_by uuid,
  verified_at timestamptz not null default now(),
  unallocated_paise bigint not null,
  status text not null check (status in ('verified','partly_allocated','allocated','reversed')),
  claim_id uuid,
  journal_entry_id uuid not null,
  unique (society_id, evidence_id),             -- one payment per evidence
  unique (society_id, id),
  foreign key (society_id, unit_id) references res_unit(society_id, id)
);

create table fin_payment_allocation (
  id uuid primary key,
  society_id uuid not null,
  payment_id uuid not null,
  invoice_line_id uuid not null,
  amount_paise bigint not null check (amount_paise > 0),
  settlement_rule text not null,                -- e.g. default_v1, payer_named
  reverses_allocation_id uuid,
  journal_entry_id uuid not null,
  created_at timestamptz not null default now(),
  unique (society_id, id),
  foreign key (society_id, payment_id) references fin_payment(society_id, id)
);

create table fin_receipt (
  id uuid primary key,
  society_id uuid not null,
  number text not null,
  payment_id uuid not null,
  amount_paise bigint not null,
  issued_at timestamptz not null default now(),
  pdf_file_id uuid,
  voided_by_entry_id uuid,
  unique (society_id, number),
  foreign key (society_id, payment_id) references fin_payment(society_id, id)
);

create table fin_cheque (
  id uuid primary key,
  society_id uuid not null,
  unit_id uuid not null,
  cheque_no text not null,
  bank_name text,
  amount_paise bigint not null,
  cheque_date date not null,
  status text not null check (status in ('received','deposited','cleared','bounced')),
  payment_id uuid,
  created_at timestamptz not null default now(),
  version int not null default 1
);

create table fin_statement_import (
  id uuid primary key,
  society_id uuid not null,
  bank_account_id uuid not null,
  file_id uuid not null,
  file_sha256 text not null,
  period_from date,
  period_to date,
  line_count int,
  auto_matched int,
  closing_balance_paise bigint,                 -- last running balance in the file
  continuity_ok boolean not null default false, -- every line's balance equals the previous balance plus credit minus debit (a sanity check, not proof)
  attestation_status text not null default 'pending' check (attestation_status in ('pending','matched','mismatch')),  -- reconciliation-rules.md section 8
  attestation_due_on date not null,             -- import date plus the society's attestation days (default 7)
  attested_by uuid,                             -- a different officer, who reads the closing balance from the bank's own channel without seeing ours
  attested_at timestamptz,
  attested_closing_paise bigint,
  attestation_source text check (attestation_source in ('netbanking','passbook','bank_issued_statement','branch_letter')),
  created_at timestamptz not null default now(),
  created_by uuid not null,
  check (attested_by is null or attested_by <> created_by),
  unique (society_id, file_sha256)
);

create table fin_statement_line (
  id uuid primary key,
  society_id uuid not null,
  import_id uuid not null,
  bank_account_id uuid not null,
  value_date date not null,
  narration text not null,
  direction text not null check (direction in ('credit','debit')),
  amount_paise bigint not null check (amount_paise > 0),
  balance_paise bigint,
  parsed jsonb not null default '{}'::jsonb,    -- utr, vpa, unit_token, cheque_no, payer_name
  status text not null default 'unmatched' check (status in ('unmatched','proposed','pending_confirmation','matched','suspense','identified','ignored')),
  accepted_by uuid,                             -- officer who accepted the match
  confirmed_by uuid,                            -- second officer, required above the single-officer limit (reconciliation-rules.md section 8)
  dedupe_hash text not null,
  created_at timestamptz not null default now(),
  check (confirmed_by is null or confirmed_by <> accepted_by),
  unique (society_id, bank_account_id, dedupe_hash),
  unique (society_id, id)
);
create index on fin_statement_line (society_id, value_date, amount_paise);

create table fin_match_proposal (
  id uuid primary key,
  society_id uuid not null,
  statement_line_id uuid not null,
  unit_id uuid,
  claim_id uuid,
  score smallint not null,
  reasons jsonb not null,                       -- [{signal, points}]
  decision text check (decision in ('accepted','rejected')),
  decided_by uuid,
  decided_at timestamptz
);

create table fin_match_rule (                    -- remembered payer to unit rules
  id uuid primary key,
  society_id uuid not null,
  unit_id uuid not null,
  payer_key text not null,                      -- vpa or account fingerprint
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  created_by uuid not null,
  unique (society_id, payer_key)
);

create table fin_vendor (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  name text not null,
  category text,
  phone_e164 text,
  email text,
  gstin text,
  pan text,
  tds_rate_bp int not null default 0,
  tds_threshold_paise bigint,
  bank_details_enc bytea,
  is_active boolean not null default true,
  created_at timestamptz not null default now(),
  version int not null default 1,
  unique (society_id, id)
);

create table fin_expense (
  id uuid primary key,
  society_id uuid not null,
  number text,                                  -- EXP/<FY>/<n>
  vendor_id uuid,
  bill_no text,
  bill_date date not null,
  description text not null,
  gross_paise bigint not null check (gross_paise > 0),
  tds_paise bigint not null default 0,
  net_payable_paise bigint not null,
  paid_paise bigint not null default 0,
  fund_account_id uuid,                         -- set when the expense is a fund utilisation
  resolution_ref text,                          -- required with fund_account_id
  attachment_file_ids uuid[] not null default '{}',
  status text not null default 'draft' check (status in ('draft','pending_approval','approved','rejected','partly_paid','paid','cancelled','voided')),
  approval_levels_required smallint not null default 1,
  journal_entry_id uuid,
  created_at timestamptz not null default now(),
  created_by uuid not null,
  version int not null default 1,
  unique (society_id, id)
);

create table fin_expense_line (
  id uuid primary key,
  society_id uuid not null,
  expense_id uuid not null,
  account_id uuid not null,                     -- 5xxx expense or 3xxx fund
  description text,
  amount_paise bigint not null check (amount_paise > 0),
  foreign key (society_id, expense_id) references fin_expense(society_id, id)
);

create table fin_expense_payment (
  id uuid primary key,
  society_id uuid not null,
  expense_id uuid not null,
  amount_paise bigint not null check (amount_paise > 0),
  paid_on date not null,
  method text not null check (method in ('neft','upi','cheque','cash','other')),
  reference text,
  from_account_id uuid not null,
  journal_entry_id uuid not null,
  created_at timestamptz not null default now(),
  created_by uuid not null
);

create table fin_manual_journal (
  id uuid primary key,
  society_id uuid not null,
  entry_date date not null,
  memo text not null,
  lines jsonb not null,                         -- [{account_id, debit_paise, credit_paise, unit_id, vendor_id}]
  attachment_file_ids uuid[] not null default '{}',
  status text not null default 'draft' check (status in ('draft','pending_approval','posted','rejected')),
  journal_entry_id uuid,
  created_at timestamptz not null default now(),
  created_by uuid not null,
  version int not null default 1
);

create table fin_opening_batch (
  id uuid primary key,
  society_id uuid not null,
  as_of_date date not null,
  lines jsonb not null,                         -- [{category, account_code, unit_no, vendor, amount_paise, side}]
  balancing_paise bigint,                       -- computed difference moved to 3101
  status text not null default 'draft' check (status in ('draft','validated','confirmed','locked')),
  confirmed_by uuid[],
  journal_entry_id uuid,
  created_at timestamptz not null default now(),
  version int not null default 1
);

create table fin_reminder_log (
  id uuid primary key,
  society_id uuid not null,
  unit_id uuid not null,
  bucket text not null,                         -- before_3, due, after_7, after_15, after_30, monthly
  outstanding_paise bigint not null,
  message_id uuid,
  sent_on date not null,
  source text not null default 'auto' check (source in ('auto','officer','block_rep')),  -- FIN-40: every reminder is attributed
  sent_by uuid,                                 -- the officer or representative who sent it; null for automatic reminders
  unique (society_id, unit_id, bucket, sent_on),
  check ((source = 'auto') = (sent_by is null)),
  check (source <> 'block_rep' or bucket = 'block_rep')  -- representative reminders use their own bucket value, so they never collide with automatic ones
);

create table fin_collection_followup (           -- FIN-40: follow-ups, escalations and the treasurer's resolutions; no amounts, no payment data
  id uuid primary key,
  society_id uuid not null,
  unit_id uuid not null,
  block_id uuid,                                -- the unit's block when written (trigger fin_collection_followup_guard); null for units without a block (officers only)
  author_user_id uuid not null,
  kind text not null check (kind in ('call','visit','message','note','escalation','resolution')),
  outcome text check (outcome in ('promised_to_pay','says_paid','disputes_charge','not_reachable','other')),
  promised_on date,
  escalation_reason text check (escalation_reason in ('not_reachable_repeatedly','refuses','disputes_charge','hardship','other')),
  resolution text check (resolution in ('resolved','committee_review','on_hold')),
  resolves_id uuid,                             -- the escalation a resolution answers
  note text check (char_length(note) <= 280),   -- short by design; guidance not to record sensitive personal information
  created_at timestamptz not null default now(),
  unique (society_id, id),
  foreign key (society_id, unit_id) references res_unit(society_id, id),
  foreign key (society_id, block_id) references res_block(society_id, id),
  foreign key (society_id, resolves_id) references fin_collection_followup(society_id, id),
  check ((kind in ('call','visit','message','note') and outcome is not null and escalation_reason is null and resolution is null and resolves_id is null)
      or (kind = 'escalation' and escalation_reason is not null and outcome is null and resolution is null and resolves_id is null)
      or (kind = 'resolution' and resolution is not null and resolves_id is not null and outcome is null and escalation_reason is null)),
  check (promised_on is null or outcome = 'promised_to_pay')
);
create index on fin_collection_followup (society_id, unit_id, created_at desc);
create index on fin_collection_followup (society_id, block_id, created_at desc) where block_id is not null;
create index on fin_collection_followup (society_id, resolves_id) where resolves_id is not null;

create table fin_open_books_setting (            -- USP-01
  society_id uuid primary key references plt_society(id),
  enabled boolean not null default false,
  detail_level text not null default 'summary' check (detail_level in ('summary','by_head','full_with_bills')),
  show_vendor_names boolean not null default true,
  show_approver_names boolean not null default true,
  resolution_ref text,                          -- general body resolution that enabled it
  updated_at timestamptz not null default now(),
  updated_by uuid
);

-- =====================================================================
-- COMMUNICATION (COM) and MESSAGING
-- =====================================================================

create table com_template (
  id uuid primary key,
  society_id uuid,                              -- null = platform default
  key text not null,                            -- bill_issued, payment_receipt, reminder_due, notice_generic, otp
  channel text not null check (channel in ('whatsapp','sms','email','push')),
  language text not null,
  provider_template_name text,                  -- approved WhatsApp template name; DLT template id for SMS
  body text not null,
  variables text[] not null default '{}',
  status text not null check (status in ('draft','submitted','approved','rejected')),
  unique (society_id, key, channel, language)
);

create table com_message (
  id uuid primary key,
  society_id uuid,
  person_id uuid,
  user_id uuid,
  template_key text not null,
  variables jsonb not null,
  category text not null check (category in ('transactional','service','community')),  -- T, S, C classes (BRD section 27)
  source_type text,
  source_id uuid,
  created_at timestamptz not null default now()
);

create table com_message_delivery (
  id uuid primary key,
  society_id uuid,
  message_id uuid not null references com_message(id),
  channel text not null,
  provider text not null,
  provider_message_id text,
  status text not null check (status in ('queued','sent','delivered','read','failed')),
  cost_paise int,
  error text,
  attempt smallint not null default 1,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index on com_message_delivery (society_id, created_at);

create table com_notice (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  title text not null,
  body_md text not null,
  category text not null default 'general' check (category in ('general','maintenance','finance','event','emergency','meeting')),
  audience jsonb not null,                      -- {"all":true} or {"blocks":[...],"kinds":["owner"],"unit_ids":[...]}
  block_ids uuid[] not null default '{}',       -- PLT-24: indexed copy of audience.blocks, filled by trigger com_sync_notice_blocks; empty means society-wide
  translations jsonb not null default '{}'::jsonb,   -- {"kn": {"title":...,"body_md":...,"machine":true}}
  attachment_file_ids uuid[] not null default '{}',
  requires_ack boolean not null default false,
  is_emergency boolean not null default false,
  pinned boolean not null default false,
  scheduled_at timestamptz,
  expires_at timestamptz,
  status text not null default 'draft' check (status in ('draft','pending_approval','scheduled','sending','sent','archived')),
  corrects_notice_id uuid,
  created_at timestamptz not null default now(),
  created_by uuid not null,
  sent_at timestamptz,
  version int not null default 1,
  unique (society_id, id)
);

create table com_notice_recipient (
  society_id uuid not null,
  notice_id uuid not null,
  person_id uuid not null,
  message_id uuid,
  read_at timestamptz,
  acknowledged_at timestamptz,
  primary key (society_id, notice_id, person_id)
);

create table com_poll (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  question text not null,
  options jsonb not null,                       -- [{"id":"a","label":"Yes"}]
  allow_multiple boolean not null default false,
  anonymous boolean not null default false,
  eligibility text not null default 'owners' check (eligibility in ('owners','owners_and_tenants','all_members')),
  results_visibility text not null default 'after_close' check (results_visibility in ('live','after_close','committee_only')),
  opens_at timestamptz not null,
  closes_at timestamptz not null,
  status text not null default 'draft' check (status in ('draft','open','closed')),
  created_at timestamptz not null default now(),
  created_by uuid not null,
  unique (society_id, id)
);

create table com_poll_vote (
  society_id uuid not null,
  poll_id uuid not null,
  unit_id uuid not null,                        -- one vote per unit
  voter_user_id uuid,                           -- null when anonymous (eligibility checked before insert)
  option_ids text[] not null,
  voted_at timestamptz not null default now(),
  primary key (society_id, poll_id, unit_id)
);

-- =====================================================================
-- HELPDESK (HLP)
-- =====================================================================

create table hlp_category (
  id uuid primary key,
  society_id uuid not null references plt_society(id),
  name text not null,
  is_safety boolean not null default false,     -- fire, lift entrapment, gas, electrical hazard
  default_assignee_user_id uuid,
  sla_first_response_minutes int not null default 240,
  sla_resolution_minutes int not null default 4320,
  is_active boolean not null default true,
  unique (society_id, name),
  unique (society_id, id)
);

create table hlp_ticket (
  id uuid primary key,
  society_id uuid not null,
  number text not null,                         -- T-000123
  category_id uuid not null,
  unit_id uuid,                                 -- null for common area
  block_id uuid,                                -- PLT-24: the unit's block when raised (trigger hlp_sync_ticket_block), or the block of a common-area ticket
  location_text text,
  title text not null,
  description text not null,
  priority text not null default 'normal' check (priority in ('low','normal','high','urgent')),
  status text not null default 'new' check (status in ('new','assigned','in_progress','waiting','resolved','closed','reopened','cancelled')),
  raised_by_user_id uuid not null,
  assignee_user_id uuid,
  first_response_due_at timestamptz,
  resolution_due_at timestamptz,
  resolved_at timestamptz,
  closed_at timestamptz,
  rating smallint check (rating between 1 and 5),
  attachment_file_ids uuid[] not null default '{}',
  created_at timestamptz not null default now(),
  version int not null default 1,
  unique (society_id, number),
  unique (society_id, id),
  foreign key (society_id, category_id) references hlp_category(society_id, id),
  foreign key (society_id, block_id) references res_block(society_id, id)
);
create index on hlp_ticket (society_id, status, resolution_due_at);
create index on hlp_ticket (society_id, block_id) where block_id is not null;

create table hlp_ticket_event (
  id uuid primary key,
  society_id uuid not null,
  ticket_id uuid not null,
  kind text not null check (kind in ('comment','internal_note','status_change','assignment','attachment')),
  body text,
  from_status text,
  to_status text,
  attachment_file_ids uuid[] not null default '{}',
  actor_user_id uuid not null,
  created_at timestamptz not null default now(),
  foreign key (society_id, ticket_id) references hlp_ticket(society_id, id)
);

-- =====================================================================
-- ANALYTICS (ANL)
-- =====================================================================

create table anl_event (                         -- first-party product analytics; no personal data in props
  id bigserial primary key,
  society_id uuid,
  user_id uuid,
  name text not null,                           -- bill_published, payment_verified, ...
  props jsonb not null default '{}'::jsonb,
  occurred_at timestamptz not null default now()
);

-- =====================================================================
-- ROW-LEVEL SECURITY: applied to every table that has a society_id column
-- Rows with a null society_id are invisible to this policy and cannot be inserted through it.
-- The few platform rows that need them get role-targeted policies in the SECURITY section (ADR-0008 section 4.1).
-- =====================================================================
do $$
declare t record;
begin
  for t in
    select c.table_name from information_schema.columns c
    join information_schema.tables tb on tb.table_name = c.table_name and tb.table_schema = c.table_schema
    where c.table_schema = 'public' and c.column_name = 'society_id' and tb.table_type = 'BASE TABLE'
      and c.table_name not like '%_default'
  loop
    execute format('alter table %I enable row level security', t.table_name);
    execute format('alter table %I force row level security', t.table_name);
    execute format($p$create policy tenant_isolation on %I
      using (society_id = nullif(current_setting('app.society_id', true), '')::uuid)
      with check (society_id = nullif(current_setting('app.society_id', true), '')::uuid)$p$, t.table_name);
  end loop;
end $$;
-- plt_society itself: rows visible only for the current society (or via the platform service role for sign-up and support)
alter table plt_society enable row level security;
alter table plt_society force row level security;
create policy society_self on plt_society using (id = nullif(current_setting('app.society_id', true), '')::uuid);

-- Grants: see the SECURITY section below (ADR-0008). Nothing is granted by default.

-- =====================================================================
-- INTEGRITY: constraints added after all tables exist (audit SR-05, SR-06, SR-08; AT-FIN-34, AT-FIN-35)
-- =====================================================================

-- Composite foreign keys that keep references inside one society
alter table fin_payment add foreign key (society_id, evidence_id) references fin_evidence(society_id, id) deferrable initially deferred;
alter table fin_payment add foreign key (society_id, journal_entry_id) references fin_journal_entry(society_id, id) deferrable initially deferred;
alter table fin_payment_allocation add foreign key (society_id, invoice_line_id) references fin_invoice_line(society_id, id) deferrable initially deferred;
alter table fin_payment_allocation add foreign key (society_id, journal_entry_id) references fin_journal_entry(society_id, id) deferrable initially deferred;
alter table fin_payment_allocation add foreign key (society_id, reverses_allocation_id) references fin_payment_allocation(society_id, id) deferrable initially deferred;
alter table fin_journal_line add foreign key (society_id, vendor_id) references fin_vendor(society_id, id) deferrable initially deferred;
alter table fin_journal_line add foreign key (society_id, fund_account_id) references fin_account(society_id, id) deferrable initially deferred;
alter table fin_journal_entry add foreign key (society_id, reverses_entry_id) references fin_journal_entry(society_id, id) deferrable initially deferred;
alter table fin_expense add foreign key (society_id, vendor_id) references fin_vendor(society_id, id) deferrable initially deferred;
alter table fin_invoice add foreign key (society_id, journal_entry_id) references fin_journal_entry(society_id, id) deferrable initially deferred;
alter table fin_receipt add foreign key (society_id, voided_by_entry_id) references fin_journal_entry(society_id, id) deferrable initially deferred;

-- One reversal per journal entry and per allocation
create unique index fin_one_reversal_per_entry on fin_journal_entry (society_id, reverses_entry_id) where reverses_entry_id is not null;
create unique index fin_one_reversal_per_allocation on fin_payment_allocation (society_id, reverses_allocation_id) where reverses_allocation_id is not null;

-- A journal entry must have at least two lines (the line trigger already checks balance)
create function fin_check_entry_not_empty() returns trigger language plpgsql as $$
begin
  if (select count(*) from fin_journal_line where entry_id = new.id) < 2 then
    raise exception 'journal entry % has fewer than two lines', new.id;
  end if;
  return null;
end $$;
create constraint trigger fin_journal_entry_not_empty after insert on fin_journal_entry
  deferrable initially deferred for each row execute function fin_check_entry_not_empty();

-- Append-only for every role, the owner included; TRUNCATE is guarded per table and per partition
create function core_block_truncate() returns trigger language plpgsql as $$
begin raise exception '% is append-only (truncate refused)', tg_table_name; end $$;

create function core_apply_append_only(t regclass) returns void language plpgsql as $$
begin
  execute format('create trigger %I before update or delete on %s for each row execute function fin_block_mutation()', 'append_only_row', t);
  execute format('create trigger %I before truncate on %s for each statement execute function core_block_truncate()', 'append_only_truncate', t);
end $$;
-- fin_journal_entry, fin_journal_line and fin_evidence already have row triggers (above); add the truncate guard
create trigger append_only_truncate before truncate on fin_journal_entry for each statement execute function core_block_truncate();
create trigger append_only_truncate before truncate on fin_journal_line for each statement execute function core_block_truncate();
create trigger append_only_truncate before truncate on fin_evidence for each statement execute function core_block_truncate();
select core_apply_append_only('fin_payment_allocation');
select core_apply_append_only('core_approval');
select core_apply_append_only('core_audit_event');          -- row trigger is cloned to partitions
select core_apply_append_only('plt_recovery_attestation');
create trigger append_only_truncate before truncate on core_audit_event_default for each statement execute function core_block_truncate();
-- The job that creates monthly partitions must add the same truncate trigger to each new partition.

-- Block administration and collection coordination (PLT-24, FIN-40). The service enforces the same rules; these triggers are the backstop
-- that holds even if a code path is wrong (threat T30).

-- Role ceiling: a block role holds only block-scopable capabilities with scope block; a society role never holds scope block
create function plt_role_ceiling() returns trigger language plpgsql as $$
declare k text; scopable boolean;
begin
  select r.kind into k from plt_role r where r.society_id = new.society_id and r.id = new.role_id;
  select c.block_scopable into scopable from plt_capability c where c.key = new.capability_key;
  if k = 'block' and (not scopable or new.scope <> 'block') then
    raise exception 'block role may hold only block-scopable capabilities with scope block (%)', new.capability_key;
  end if;
  if new.scope = 'block' and (k <> 'block' or not scopable) then
    raise exception 'scope block is only for block roles and block-scopable capabilities (%)', new.capability_key;
  end if;
  return new;
end $$;
create trigger plt_role_ceiling before insert or update on plt_role_capability for each row execute function plt_role_ceiling();

create function plt_role_kind_immutable() returns trigger language plpgsql as $$
begin
  if new.kind <> old.kind then raise exception 'role kind cannot change'; end if;
  return new;
end $$;
create trigger plt_role_kind_immutable before update on plt_role for each row execute function plt_role_kind_immutable();

-- Block assignments: only for block roles; rows are ended, never deleted or edited otherwise
create function plt_assignment_block_guard() returns trigger language plpgsql as $$
begin
  if tg_op = 'INSERT' then
    if not exists (select 1 from plt_role_assignment a join plt_role r on r.society_id = a.society_id and r.id = a.role_id
                   where a.society_id = new.society_id and a.id = new.assignment_id and r.kind = 'block') then
      raise exception 'blocks can be assigned only to a block role';
    end if;
    return new;
  elsif tg_op = 'UPDATE' then
    if old.ended_at is null and new.ended_at is not null
       and (new.id, new.society_id, new.assignment_id, new.block_id, new.valid_from, new.added_by, new.created_at)
         = (old.id, old.society_id, old.assignment_id, old.block_id, old.valid_from, old.added_by, old.created_at) then
      return new;
    end if;
    raise exception 'plt_role_assignment_block rows may only be ended, once';
  end if;
  raise exception 'plt_role_assignment_block rows are never deleted';
end $$;
create trigger plt_assignment_block_guard before insert or update or delete on plt_role_assignment_block for each row execute function plt_assignment_block_guard();
create trigger append_only_truncate before truncate on plt_role_assignment_block for each statement execute function core_block_truncate();

-- A ticket's block follows its unit; a notice's block list follows its audience
create function hlp_sync_ticket_block() returns trigger language plpgsql as $$
begin
  if new.unit_id is not null then
    select u.block_id into new.block_id from res_unit u where u.society_id = new.society_id and u.id = new.unit_id;
  end if;
  return new;
end $$;
create trigger hlp_sync_ticket_block before insert on hlp_ticket for each row execute function hlp_sync_ticket_block();

create function com_sync_notice_blocks() returns trigger language plpgsql as $$
begin
  new.block_ids := coalesce(array(select jsonb_array_elements_text(new.audience -> 'blocks')::uuid), '{}'::uuid[]);
  return new;
end $$;
create trigger com_sync_notice_blocks before insert or update of audience on com_notice for each row execute function com_sync_notice_blocks();

-- Representative reminders: one per unit per 7 days, none within 3 days of an automatic reminder (decision C5).
-- The per-period and per-representative daily limits, quiet hours and exclusions are service rules (calculation-rules.md section 8).
create function fin_reminder_rep_limit() returns trigger language plpgsql as $$
begin
  if new.source = 'block_rep' then
    perform pg_advisory_xact_lock(hashtextextended(new.society_id::text || new.unit_id::text, 0));
    if exists (select 1 from fin_reminder_log l where l.society_id = new.society_id and l.unit_id = new.unit_id
               and l.source = 'block_rep' and new.sent_on - l.sent_on < 7 and l.sent_on - new.sent_on < 7) then
      raise exception 'fin.block_collection.reminder_limit: one representative reminder per unit in 7 days';
    end if;
    if exists (select 1 from fin_reminder_log l where l.society_id = new.society_id and l.unit_id = new.unit_id
               and l.source = 'auto' and new.sent_on - l.sent_on < 3 and l.sent_on - new.sent_on < 3) then
      raise exception 'fin.block_collection.reminder_limit: within 3 days of an automatic reminder';
    end if;
  end if;
  return new;
end $$;
create trigger fin_reminder_rep_limit before insert on fin_reminder_log for each row execute function fin_reminder_rep_limit();

-- Follow-up log: append-only; the block is taken from the unit, not from the client; the only exception is the retention job
-- (role app_worker may delete rows older than 24 months, children before parents; decision C6, legal checklist item 21).
create function fin_collection_followup_guard() returns trigger language plpgsql as $$
declare tgt record;
begin
  if tg_op = 'INSERT' then
    select u.block_id into new.block_id from res_unit u where u.society_id = new.society_id and u.id = new.unit_id;
    if new.kind = 'resolution' then
      select f.kind, f.unit_id into tgt from fin_collection_followup f where f.society_id = new.society_id and f.id = new.resolves_id;
      if tgt.kind is distinct from 'escalation' or tgt.unit_id <> new.unit_id then
        raise exception 'a resolution must answer an escalation of the same unit';
      end if;
    end if;
    return new;
  elsif tg_op = 'DELETE' then
    if current_user = 'app_worker' and old.created_at < now() - interval '24 months' then
      return old;
    end if;
    raise exception 'fin_collection_followup is append-only (delete refused)';
  end if;
  raise exception 'fin_collection_followup is append-only (update refused)';
end $$;
create trigger fin_collection_followup_guard before insert or update or delete on fin_collection_followup for each row execute function fin_collection_followup_guard();
create trigger append_only_truncate before truncate on fin_collection_followup for each statement execute function core_block_truncate();

-- Receipts: only voided_by_entry_id and pdf_file_id may be filled in, once
create function fin_receipt_guard() returns trigger language plpgsql as $$
begin
  if tg_op = 'DELETE' then raise exception 'fin_receipt is append-only'; end if;
  if (new.id, new.society_id, new.number, new.payment_id, new.amount_paise, new.issued_at)
     is distinct from (old.id, old.society_id, old.number, old.payment_id, old.amount_paise, old.issued_at)
     or (old.voided_by_entry_id is not null and new.voided_by_entry_id is distinct from old.voided_by_entry_id)
     or (old.pdf_file_id is not null and new.pdf_file_id is distinct from old.pdf_file_id) then
    raise exception 'fin_receipt: only voided_by_entry_id and pdf_file_id may be set, once';
  end if;
  return new;
end $$;
create trigger fin_receipt_guard before update or delete on fin_receipt for each row execute function fin_receipt_guard();
create trigger append_only_truncate before truncate on fin_receipt for each statement execute function core_block_truncate();

-- =====================================================================
-- SECURITY: roles, grants, role-targeted policies and lookup functions (ADR-0008)
-- Applied by the migrator. No application role has BYPASSRLS, superuser, CREATE or ownership.
-- =====================================================================

-- INFRASTRUCTURE STEP: the role block below is run once by the database administrator (Terraform or the RDS master user, through
-- break-glass) before the first migration. When run by the migrator it does nothing because the roles exist.
do $$
begin
  if not exists (select 1 from pg_roles where rolname = 'migrator') then create role migrator login nobypassrls; end if;
  if not exists (select 1 from pg_roles where rolname = 'app_user') then create role app_user login nobypassrls noinherit; end if;
  if not exists (select 1 from pg_roles where rolname = 'app_auth') then create role app_auth login nobypassrls noinherit; end if;
  if not exists (select 1 from pg_roles where rolname = 'app_platform') then create role app_platform login nobypassrls noinherit; end if;
  if not exists (select 1 from pg_roles where rolname = 'app_worker') then create role app_worker login nobypassrls noinherit; end if;
  if not exists (select 1 from pg_roles where rolname = 'xt_lookup') then
    create role xt_lookup nologin nobypassrls noinherit;
    grant xt_lookup to migrator with set true, inherit false;   -- lets the migrator create the xt functions as their owner (ADR-0008 section 6, finding 2)
  end if;
  if not exists (select 1 from pg_roles where rolname = 'readonly_report') then create role readonly_report login nobypassrls noinherit; end if;
  if current_user <> 'migrator' then                           -- database-level grants: administrator only (ADR-0008 section 3.1)
    execute format('revoke all on database %I from public', current_database());
    execute format('grant connect, create on database %I to migrator', current_database());
    execute format('grant connect on database %I to app_user, app_auth, app_platform, app_worker, readonly_report', current_database());
    execute 'alter schema public owner to migrator';
  end if;
end $$;

revoke create on schema public from public;
grant usage on schema public to app_user, app_auth, app_platform, app_worker, xt_lookup, readonly_report;

-- Grant classes. Partitions are never granted (ADR-0008 decision 6); access is through the parent.
do $$
declare
  append_only text[] := array['fin_journal_entry','fin_journal_line','fin_evidence','fin_payment_allocation','core_approval','core_audit_event','anl_event','plt_recovery_attestation'];
  -- Tables with their own narrower grants below (ADR-0008 section 3.2): not granted by this loop
  special text[] := array['core_inbound_event','plt_platform_invoice','plt_subscription','plt_support_grant','fin_collection_followup'];
  -- fin_receipt is updatable only through fin_receipt_guard; core_inbound_event gets processed_at; both use the default class
  identity_tables text[] := array['plt_user','plt_session','plt_otp_challenge','plt_mfa_recovery_code'];
  platform_only text[] := array['plt_platform_feature','plt_organization'];
  catalogue text[] := array['plt_capability'];
  t record;
begin
  for t in select c.relname from pg_class c join pg_namespace n on n.oid = c.relnamespace
           where n.nspname = 'public' and c.relkind in ('r','p') and not c.relispartition
  loop
    if t.relname = any(special) then
      null;
    elsif t.relname = any(identity_tables) then
      execute format('grant select, insert, update, delete on %I to app_auth', t.relname);
    elsif t.relname = any(platform_only) then
      execute format('grant select, insert, update on %I to app_platform', t.relname);
      execute format('grant select on %I to app_user, app_worker', t.relname);
    elsif t.relname = any(catalogue) then
      execute format('grant select on %I to app_user, app_worker, app_platform', t.relname);
    elsif t.relname = any(append_only) then
      execute format('grant select, insert on %I to app_user, app_worker', t.relname);
      execute format('grant select on %I to readonly_report', t.relname);
    else
      execute format('grant select, insert, update on %I to app_user, app_worker', t.relname);
      execute format('grant select on %I to readonly_report', t.relname);
    end if;
  end loop;
end $$;
grant usage on all sequences in schema public to app_user, app_worker, app_platform, app_auth;

-- Identity tables: app_user sees its own user and members of the current society; nothing of sessions, codes or secrets
alter table plt_user enable row level security;
alter table plt_user force row level security;
create policy auth_all on plt_user for all to app_auth using (true) with check (true);
create policy user_self on plt_user for select to app_user using (id = nullif(current_setting('app.user_id', true), '')::uuid);
create policy user_self_update on plt_user for update to app_user
  using (id = nullif(current_setting('app.user_id', true), '')::uuid) with check (id = nullif(current_setting('app.user_id', true), '')::uuid);
create policy user_same_society on plt_user for select to app_user using (exists (
  select 1 from plt_membership m where m.user_id = plt_user.id and m.society_id = nullif(current_setting('app.society_id', true), '')::uuid));
create policy platform_read on plt_user for select to app_platform using (true);
grant select (id, phone_e164, email, display_name, preferred_language, platform_roles, status, mfa_enrolled_at, created_at) on plt_user to app_user, app_platform;
grant update (display_name, preferred_language, email) on plt_user to app_user;

-- Narrower grants for special tables (ADR-0008 section 3.2)
grant insert on core_inbound_event to app_user;                       -- receive and store; never read or verify
grant select, update on core_inbound_event to app_worker;             -- the payment worker verifies and processes
grant select on plt_platform_invoice to app_user;                     -- a society reads its platform invoices; never writes them
grant select, insert, update on plt_platform_invoice to app_worker;
grant select, insert on plt_subscription to app_user;                 -- sign-up creates the trial; only workers and the platform change it
grant select, insert, update on plt_subscription to app_worker;
create policy trial_only on plt_subscription as restrictive for insert to app_user with check (status = 'trial');
grant select, update on plt_support_grant to app_user;                -- the society approves, declines or revokes; it never creates
grant select, update on plt_support_grant to app_worker;              -- expiry
grant select, insert on fin_collection_followup to app_user;           -- append-only; free-text notes are not exposed to readonly_report
grant select, delete on fin_collection_followup to app_worker;         -- retention job only; the trigger allows rows older than 24 months (FIN-40)
-- A society can only make committee-scope feature choices; owner overrides are platform-only (ADR-0007)
create policy committee_scope_only_ins on plt_society_feature as restrictive for insert to app_user with check (scope = 'society');
create policy committee_scope_only_upd on plt_society_feature as restrictive for update to app_user using (scope = 'society') with check (scope = 'society');
-- A society edits its profile, never its status, type or organisation
revoke update on plt_society from app_user;
grant update (name, legal_form, registration_no, gstin, pan, address_line, city, state_code, pincode, timezone, fy_start_month,
              default_language, settings, updated_at, updated_by, version) on plt_society to app_user;

-- Own memberships and their societies across societies (for /me only)
create policy own_memberships on plt_membership for select to app_user using (user_id = nullif(current_setting('app.user_id', true), '')::uuid);
create policy member_societies on plt_society for select to app_user using (exists (
  select 1 from plt_membership m where m.society_id = plt_society.id and m.user_id = nullif(current_setting('app.user_id', true), '')::uuid));
-- plt_society_self (above) has no WITH CHECK, so its USING applies to inserts: sign-up sets app.society_id to the new id first
grant select, insert on plt_society to app_user;

-- Workers: the job queue, the outbox and the society list across societies
-- Claim and dispatch across societies; new jobs and events are written under a society's context only
create policy worker_queue_read on core_job for select to app_worker using (true);
create policy worker_queue_claim on core_job for update to app_worker using (true) with check (society_id is not null);
create policy worker_outbox_read on core_outbox for select to app_worker using (true);
create policy worker_outbox_dispatch on core_outbox for update to app_worker using (true) with check (true);
create policy worker_society_list on plt_society for select to app_worker using (true);
grant select on plt_society to app_worker;

-- Platform console (owner and support screens): platform tables and rows with no society
create policy platform_read on plt_society for select to app_platform using (true);
create policy platform_update on plt_society for update to app_platform using (true) with check (true);
create policy platform_all on plt_society_feature for all to app_platform using (true) with check (true);
create policy platform_all on plt_subscription for all to app_platform using (true) with check (true);
create policy platform_all on plt_subscription_addon for all to app_platform using (true) with check (true);
create policy platform_all on plt_support_grant for all to app_platform using (true) with check (true);
-- Platform staff can request and end support access, never activate it: consent stays with the society (T15)
create policy platform_request_only on plt_support_grant as restrictive for insert to app_platform
  with check (status = 'requested' and granted_by is null and starts_at is null and ends_at is null);
create policy platform_end_only on plt_support_grant as restrictive for update to app_platform with check (status in ('requested','ended'));
create policy platform_all on plt_feature_request for all to app_platform using (true) with check (true);
create policy platform_all on plt_platform_invoice for all to app_platform using (true) with check (true);
create policy platform_all on plt_recovery_request for all to app_platform using (true) with check (true);
-- The platform verifies and approves; completion happens only in the society's context after cooling-off and attestations (ADR-0009 section 4)
create policy platform_cannot_complete on plt_recovery_request as restrictive for all to app_platform
  using (true) with check (status in ('open','cooling_off','escalated','rejected','cancelled'));
create policy platform_insert on core_audit_event for insert to app_platform with check (true);   -- platform actions on a society appear in its audit log
create policy platform_read_own on core_audit_event for select to app_platform using (society_id is null);
create policy platform_insert on core_outbox for insert to app_platform with check (true);
create policy platform_trace on core_job for select to app_platform using (true);                 -- request trace (S-03): metadata columns only
create policy platform_files on core_file for all to app_platform using (society_id is null) with check (society_id is null);
grant select, update on plt_society to app_platform;
grant select, insert, update on plt_society_feature, plt_subscription, plt_subscription_addon, plt_support_grant,
  plt_feature_request, plt_platform_invoice, plt_recovery_request, core_file to app_platform;
grant insert on core_outbox to app_platform;
grant select, insert on core_audit_event to app_platform;
grant select (id, society_id, queue, kind, status, attempts, run_at, last_error, created_at, finished_at) on core_job to app_platform;

-- Rows with no society that tenant routes need
create policy platform_defaults_read on com_template for select to app_user, app_worker using (society_id is null);
create policy own_unscoped_keys on core_idempotency_key for all to app_user
  using (society_id is null and user_id = nullif(current_setting('app.user_id', true), '')::uuid)
  with check (society_id is null and user_id = nullif(current_setting('app.user_id', true), '')::uuid);
create policy unscoped_events on anl_event for insert to app_user with check (society_id is null);

-- Lookup functions: schema xt, owned by xt_lookup, pinned search_path, schema-qualified, ids only (ADR-0008 section 4.2)
create schema xt;
grant usage, create on schema xt to xt_lookup;
grant usage on schema xt to app_user, app_worker;

grant select (society_id, link_token_hash) on fin_payment_order to xt_lookup;
grant select (society_id, provider, provider_order_id) on fin_payment_order to xt_lookup;
grant select (id, society_id, provider, merchant_ref) on fin_gateway_account to xt_lookup;
grant select (society_id, token_hash) on plt_invitation to xt_lookup;
create policy xt_lookup_read on fin_payment_order for select to xt_lookup using (true);
create policy xt_lookup_read on fin_gateway_account for select to xt_lookup using (true);
create policy xt_lookup_read on plt_invitation for select to xt_lookup using (true);

set role xt_lookup;
alter default privileges in schema xt revoke execute on functions from public;   -- also covers xt functions added by later migrations
create function xt.society_for_pay_token(p_token_hash text) returns uuid
  language sql stable security definer set search_path = pg_catalog, pg_temp
  as $$ select o.society_id from public.fin_payment_order o where o.link_token_hash = p_token_hash $$;
create function xt.society_for_provider_order(p_provider text, p_order_id text) returns uuid
  language sql stable security definer set search_path = pg_catalog, pg_temp
  as $$ select o.society_id from public.fin_payment_order o where o.provider = p_provider and o.provider_order_id = p_order_id $$;
create function xt.gateway_account_for_merchant(p_provider text, p_merchant_ref text, out society_id uuid, out gateway_account_id uuid)
  language sql stable security definer set search_path = pg_catalog, pg_temp
  as $$ select g.society_id, g.id from public.fin_gateway_account g where g.provider = p_provider and g.merchant_ref = p_merchant_ref $$;
create function xt.society_for_invitation(p_token_hash text) returns uuid
  language sql stable security definer set search_path = pg_catalog, pg_temp
  as $$ select i.society_id from public.plt_invitation i where i.token_hash = p_token_hash $$;
reset role;
revoke execute on all functions in schema xt from public;
grant execute on function xt.society_for_pay_token(text), xt.society_for_invitation(text) to app_user;
grant execute on function xt.society_for_provider_order(text, text), xt.gateway_account_for_merchant(text, text) to app_worker;
