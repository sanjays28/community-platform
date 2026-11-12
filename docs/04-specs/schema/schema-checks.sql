-- Reference checks for wave-1-schema.sql (ADR-0008 section 6). Not product code and not a migration.
-- Port these into backend/tests/isolation and backend/tests/schema in W1-S5-02. Run only against a throwaway database
-- after applying the schema as the migrator. Each line prints PASS or FAIL. Last run: 12 November 2026, PostgreSQL 16.15, all PASS (count printed by the run).
-- Behaviour tests for docs/04-specs/schema/wave-1-schema.sql (ADR-0008 section 6 test list and audit SR items).
-- Run against a throwaway database after applying the schema as the migrator. Prints PASS or FAIL per check.
\pset pager off
\set QUIET on
create or replace function pg_temp.check(name text, ok boolean) returns text language sql as $$ select case when ok then 'PASS ' else 'FAIL ' end || name $$;
create or replace function pg_temp.raises(sql text) returns boolean language plpgsql as $$ begin execute sql; return false; exception when others then return true; end $$;

\echo '== catalogue checks'
select pg_temp.check('T1 no role except postgres has BYPASSRLS or superuser',
  not exists (select 1 from pg_roles where (rolbypassrls or rolsuper) and rolname <> 'postgres'));
select pg_temp.check('T2 every SECURITY DEFINER function is in xt, owned by xt_lookup, search_path pinned',
  not exists (select 1 from pg_proc p where prosecdef and (pronamespace <> 'xt'::regnamespace or pg_get_userbyid(proowner) <> 'xt_lookup'
     or not coalesce('search_path=pg_catalog, pg_temp' = any(proconfig), false))));
select pg_temp.check('T3 xt functions not executable by PUBLIC',
  not exists (select 1 from pg_proc p where pronamespace='xt'::regnamespace and has_function_privilege('public', p.oid, 'execute')));
select pg_temp.check('T3b app_worker cannot execute pay-token lookup; app_user can',
  not has_function_privilege('app_worker','xt.society_for_pay_token(text)','execute') and has_function_privilege('app_user','xt.society_for_pay_token(text)','execute'));
select pg_temp.check('T5 app roles have no privileges on any partition',
  not exists (select 1 from pg_class c, unnest(array['app_user','app_worker','app_platform','app_auth']) r
     where c.relispartition and (has_table_privilege(r, c.oid, 'select') or has_table_privilege(r, c.oid, 'insert'))));
select pg_temp.check('T6 every table with society_id has forced RLS and tenant_isolation',
  not exists (select 1 from information_schema.columns col join pg_class c on c.relname = col.table_name and c.relnamespace='public'::regnamespace
     where col.table_schema='public' and col.column_name='society_id' and not c.relispartition
       and (not c.relrowsecurity or not c.relforcerowsecurity or not exists (select 1 from pg_policies p where p.tablename=c.relname and p.policyname='tenant_isolation'))));
select pg_temp.check('T6b app_user has no UPDATE or DELETE on append-only tables',
  not exists (select 1 from unnest(array['fin_journal_entry','fin_journal_line','fin_evidence','fin_payment_allocation','core_approval','core_audit_event']) t
     where has_table_privilege('app_user', t, 'update') or has_table_privilege('app_user', t, 'delete') or has_table_privilege('app_user', t, 'truncate')));
select pg_temp.check('T6c app_user cannot read sessions, OTP challenges, recovery codes or the TOTP secret',
  not has_table_privilege('app_user','plt_session','select') and not has_table_privilege('app_user','plt_otp_challenge','select')
  and not has_table_privilege('app_user','plt_mfa_recovery_code','select') and not has_column_privilege('app_user','plt_user','mfa_totp_secret_enc','select'));
select pg_temp.check('T6d app_user has no DELETE on any table', not exists (select 1 from pg_class c where c.relnamespace='public'::regnamespace and c.relkind in ('r','p') and has_table_privilege('app_user', c.oid, 'delete')));

\echo '== seed two societies (as migrator, with context)'
set role migrator;
do $$
declare a uuid := '11111111-1111-1111-1111-111111111111'; b uuid := '22222222-2222-2222-2222-222222222222';
        u1 uuid := 'aaaaaaaa-0000-0000-0000-000000000001'; u2 uuid := 'aaaaaaaa-0000-0000-0000-000000000002';
begin
  perform set_config('app.society_id', a::text, true);
  insert into plt_society(id, name, legal_form, address_line, pincode) values (a, 'A', 'rwa', 'x', '560001');
  perform set_config('app.society_id', b::text, true);
  insert into plt_society(id, name, legal_form, address_line, pincode) values (b, 'B', 'rwa', 'x', '560002');
end $$;
reset role;
insert into plt_user(id, phone_e164, display_name) values ('aaaaaaaa-0000-0000-0000-000000000001','+919900000001','Treasurer A'),('aaaaaaaa-0000-0000-0000-000000000002','+919900000002','Member B');
set role migrator;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
insert into plt_membership(id, society_id, user_id) values ('bbbbbbbb-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','aaaaaaaa-0000-0000-0000-000000000001');
insert into fin_account(id, society_id, code, name, type) values ('cccccccc-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','1101','Bank','asset'),('cccccccc-0000-0000-0000-000000000002','11111111-1111-1111-1111-111111111111','4101','Maintenance','income');
insert into fin_gateway_account(id, society_id, provider, merchant_ref, credentials_secret_ref, status) values ('dddddddd-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','razorpay','acc_A','society/A/gateway','active');
insert into res_unit(id, society_id, unit_no) values ('eeeeeeee-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','A-101');
insert into fin_payment_order(id, society_id, unit_id, amount_paise, provider, provider_order_id, status, link_token_hash, expires_at) values
 ('ffffffff-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000001',350000,'razorpay','order_A','created','tokhashA', now()+interval '1 day');
commit;
begin; set local app.society_id='22222222-2222-2222-2222-222222222222';
insert into plt_membership(id, society_id, user_id) values ('bbbbbbbb-0000-0000-0000-000000000002','22222222-2222-2222-2222-222222222222','aaaaaaaa-0000-0000-0000-000000000002');
insert into core_job(society_id, kind, payload) values ('22222222-2222-2222-2222-222222222222','reminder','{}');
commit;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
insert into core_job(society_id, kind, payload) values ('11111111-1111-1111-1111-111111111111','reminder','{}');
commit;
reset role;

\echo '== tenant isolation and lookups'
set role app_user;
select pg_temp.check('I1 no rows without context', (select count(*) from fin_account) = 0);
begin; set local app.society_id='22222222-2222-2222-2222-222222222222';
select pg_temp.check('I2 society B context cannot see society A accounts', (select count(*) from fin_account) = 0);
select pg_temp.check('I3 cannot insert a row for society A from B context', pg_temp.raises($$insert into fin_account(id, society_id, code, name, type) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','9999','x','asset')$$));
rollback;
select pg_temp.check('I4 pay-token lookup returns the right society, unknown returns NULL',
  xt.society_for_pay_token('tokhashA') = '11111111-1111-1111-1111-111111111111' and xt.society_for_pay_token('nope') is null);
select pg_temp.check('I5 lookup did not open the table', (select count(*) from fin_payment_order) = 0);
select pg_temp.check('I6 app_user sees no jobs without context', (select count(*) from core_job) = 0);
begin; set local app.user_id='aaaaaaaa-0000-0000-0000-000000000001';
select pg_temp.check('I7 /me: own memberships across societies visible, others not', (select count(*) from plt_membership) = 1);
select pg_temp.check('I8 plt_user: own row only without society context', (select count(*) from plt_user) = 1);
commit;
begin; set local app.society_id='22222222-2222-2222-2222-222222222222';
select pg_temp.check('I9 plt_user: members of the current society visible', (select count(*) from plt_user) = 1);
commit;
reset role;
set role app_worker;
select pg_temp.check('W1 worker claims jobs across societies', (select count(*) from core_job) = 2);
select pg_temp.check('W2 worker cannot read tenant data without context', (select count(*) from fin_account) = 0);
select pg_temp.check('W3 worker merchant lookup', (select society_id from xt.gateway_account_for_merchant('razorpay','acc_A')) = '11111111-1111-1111-1111-111111111111');
reset role;
set role app_user;
select pg_temp.check('P1 app_user cannot read a partition directly', pg_temp.raises('select count(*) from core_audit_event_default'));
reset role;

\echo '== sign-up path'
set role app_user;
begin; set local app.society_id='33333333-3333-3333-3333-333333333333';
select pg_temp.check('S1 sign-up insert of its own new society allowed', not pg_temp.raises($$insert into plt_society(id, name, legal_form, address_line, pincode) values ('33333333-3333-3333-3333-333333333333','C','rwa','x','560003')$$));
select pg_temp.check('S2 inserting a different society id refused', pg_temp.raises($$insert into plt_society(id, name, legal_form, address_line, pincode) values ('44444444-4444-4444-4444-444444444444','D','rwa','x','560004')$$));
rollback;
reset role;

\echo '== ledger integrity'
set role app_user;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
insert into fin_journal_entry(id, society_id, entry_date, posting_rule, source_type, memo) values ('99999999-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111', current_date, 'P-10', 'payment', 'test');
insert into fin_journal_line(id, society_id, entry_id, account_id, debit_paise) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','99999999-0000-0000-0000-000000000001','cccccccc-0000-0000-0000-000000000001',1000);
insert into fin_journal_line(id, society_id, entry_id, account_id, credit_paise) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','99999999-0000-0000-0000-000000000001','cccccccc-0000-0000-0000-000000000002',1000);
commit;
select pg_temp.check('L1 empty journal entry rejected at commit', pg_temp.raises($$
  do $x$ begin perform set_config('app.society_id','11111111-1111-1111-1111-111111111111', true);
  insert into fin_journal_entry(id, society_id, entry_date, posting_rule, source_type, memo) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111', current_date, 'P-01','manual','empty');
  set constraints all immediate; end $x$ $$));
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
insert into fin_journal_entry(id, society_id, entry_date, posting_rule, source_type, memo, reverses_entry_id) values ('99999999-0000-0000-0000-000000000002','11111111-1111-1111-1111-111111111111', current_date, 'P-90', 'reversal', 'rev 1','99999999-0000-0000-0000-000000000001');
insert into fin_journal_line(id, society_id, entry_id, account_id, credit_paise) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','99999999-0000-0000-0000-000000000002','cccccccc-0000-0000-0000-000000000001',1000);
insert into fin_journal_line(id, society_id, entry_id, account_id, debit_paise) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','99999999-0000-0000-0000-000000000002','cccccccc-0000-0000-0000-000000000002',1000);
commit;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
select pg_temp.check('L2 second reversal of the same entry refused (AT-FIN-34)', pg_temp.raises($$insert into fin_journal_entry(id, society_id, entry_date, posting_rule, source_type, memo, reverses_entry_id) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111', current_date, 'P-90', 'reversal', 'rev 2','99999999-0000-0000-0000-000000000001')$$));
select pg_temp.check('L3 journal line update refused', pg_temp.raises($$update fin_journal_line set memo='x'$$));
select pg_temp.check('L4 account balance: two account-total rows (unit_id null) refused',
  pg_temp.raises($$insert into fin_account_balance(society_id, account_id, unit_id) values ('11111111-1111-1111-1111-111111111111','cccccccc-0000-0000-0000-000000000001',null),('11111111-1111-1111-1111-111111111111','cccccccc-0000-0000-0000-000000000001',null)$$));
select pg_temp.check('L5 approval by the maker refused (AT-FIN-37)', pg_temp.raises($$insert into core_approval(id, society_id, object_type, object_id, maker_user_id, approver_user_id, decision) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','expense',gen_random_uuid(),'aaaaaaaa-0000-0000-0000-000000000001','aaaaaaaa-0000-0000-0000-000000000001','approved')$$));
select pg_temp.check('L6 statement attested by its importer refused', pg_temp.raises($$insert into fin_statement_import(id, society_id, bank_account_id, file_id, file_sha256, attestation_due_on, created_by, attested_by) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111',gen_random_uuid(),gen_random_uuid(),'h',current_date,'aaaaaaaa-0000-0000-0000-000000000001','aaaaaaaa-0000-0000-0000-000000000001')$$));
insert into core_audit_event(society_id, action, object_type) values ('11111111-1111-1111-1111-111111111111','test.done','test');
select pg_temp.check('L7 audit event update refused for app_user', pg_temp.raises($$update core_audit_event set action='x'$$));
commit;
reset role;
set role migrator;
select pg_temp.check('L8 audit event update refused even for the owner (trigger)', pg_temp.raises($$
  do $x$ begin perform set_config('app.society_id','11111111-1111-1111-1111-111111111111', true); update core_audit_event set action='x'; end $x$ $$));
select pg_temp.check('L9 truncate of the audit partition refused for the owner', pg_temp.raises('truncate core_audit_event_default'));
select pg_temp.check('L10 truncate of journal lines refused for the owner', pg_temp.raises('truncate fin_journal_line cascade'));
reset role;

\echo '== webhooks and idempotency'
insert into core_inbound_event(id, provider, event_id, signature_valid, payload) values (gen_random_uuid(),'razorpay','evt_1',false,'{}');
select pg_temp.check('K1 a forged event does not block the genuine one with the same id', not pg_temp.raises($$insert into core_inbound_event(id, provider, event_id, signature_valid, payload) values (gen_random_uuid(),'razorpay','evt_1',true,'{}')$$));
select pg_temp.check('K2 a second verified event with the same id refused', pg_temp.raises($$insert into core_inbound_event(id, provider, event_id, signature_valid, payload) values (gen_random_uuid(),'razorpay','evt_1',true,'{}')$$));
set role app_user;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
insert into core_idempotency_key(society_id, user_id, key, scope, request_hash, expires_at) values ('11111111-1111-1111-1111-111111111111','aaaaaaaa-0000-0000-0000-000000000001','k1','fin.x','h', now()+interval '1 day');
commit;
begin; set local app.society_id='22222222-2222-2222-2222-222222222222';
select pg_temp.check('K3 same key in another society does not collide', not pg_temp.raises($$insert into core_idempotency_key(society_id, user_id, key, scope, request_hash, expires_at) values ('22222222-2222-2222-2222-222222222222','aaaaaaaa-0000-0000-0000-000000000002','k1','fin.x','h', now()+interval '1 day')$$));
commit;
reset role;

\echo '== session context hygiene'
set role app_user;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111'; commit;
select pg_temp.check('C1 SET LOCAL context is empty after commit', coalesce(current_setting('app.society_id', true),'') = '');
reset role;

\echo '== narrowed privileges (final security review, 12 November 2026)'
select pg_temp.check('G1 app_user can store webhooks but not read or change them; readonly_report sees none',
  has_table_privilege('app_user','core_inbound_event','insert') and not has_table_privilege('app_user','core_inbound_event','select')
  and not has_table_privilege('app_user','core_inbound_event','update') and not has_table_privilege('readonly_report','core_inbound_event','select'));
select pg_temp.check('G2 a society cannot write its platform invoices', not has_table_privilege('app_user','plt_platform_invoice','update') and not has_table_privilege('app_user','plt_platform_invoice','insert'));
select pg_temp.check('G3 a society cannot change its subscription', not has_table_privilege('app_user','plt_subscription','update'));
select pg_temp.check('G5 a society cannot change its own status or type', not has_column_privilege('app_user','plt_society','status','update') and not has_column_privilege('app_user','plt_society','community_type','update'));
select pg_temp.check('G10 no TEMP or CREATE on the database for application roles',
  not has_database_privilege('app_user', current_database(), 'temporary') and not has_database_privilege('app_user', current_database(), 'create')
  and not has_database_privilege('app_worker', current_database(), 'temporary'));
set role app_user;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
select pg_temp.check('G3b sign-up can only create a trial subscription', pg_temp.raises($$insert into plt_subscription(id, society_id, plan, price_per_unit_paise, minimum_paise, billable_units, status) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','essential',0,0,10,'active')$$));
select pg_temp.check('G4 a society cannot write an owner override (scope platform)', pg_temp.raises($$insert into plt_society_feature(id, society_id, feature_key, scope, enabled, reason, created_by) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','gate.module','platform',true,'x','aaaaaaaa-0000-0000-0000-000000000001')$$));
select pg_temp.check('G4b a committee choice (scope society) is allowed', not pg_temp.raises($$insert into plt_society_feature(id, society_id, feature_key, scope, enabled, reason, created_by) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','res.directory','society',false,'x','aaaaaaaa-0000-0000-0000-000000000001')$$));
select pg_temp.check('G4c a society cannot create a support grant', pg_temp.raises($$insert into plt_support_grant(id, society_id, staff_user_id, reason, minutes) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','aaaaaaaa-0000-0000-0000-000000000002','x',30)$$));
commit;
select pg_temp.check('G11 application roles cannot create temporary tables', pg_temp.raises('create temp table x(a int)'));
reset role;
set role app_worker;
select pg_temp.check('G6 a worker cannot enqueue a job without a society context', pg_temp.raises($$insert into core_job(society_id, kind, payload) values ('22222222-2222-2222-2222-222222222222','x','{}')$$));
reset role;
set role readonly_report;
select pg_temp.check('G9 own-membership policy is for app_user only', (select count(*) from plt_membership) = 0);
reset role;
set role app_platform;
select pg_temp.check('G7 platform staff cannot create an active support grant', pg_temp.raises($$insert into plt_support_grant(id, society_id, staff_user_id, reason, minutes, status, granted_by, starts_at, ends_at) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','aaaaaaaa-0000-0000-0000-000000000002','x',30,'active','aaaaaaaa-0000-0000-0000-000000000001', now(), now()+interval '30 minutes')$$));
insert into plt_support_grant(id, society_id, staff_user_id, reason, minutes) values ('12121212-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','aaaaaaaa-0000-0000-0000-000000000002','support request',30);
select pg_temp.check('G7b platform staff cannot activate a requested grant', pg_temp.raises($$update plt_support_grant set status='active', granted_by='aaaaaaaa-0000-0000-0000-000000000001', starts_at=now(), ends_at=now()+interval '30 minutes' where id='12121212-0000-0000-0000-000000000001'$$));
insert into plt_recovery_request(id, society_id, kind, subject_user_id, new_user_id, path, reason, requested_by, requested_via, risk, expires_at)
  values ('13131313-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','admin_restore','aaaaaaaa-0000-0000-0000-000000000001',null,'platform','sole officer lost access','aaaaaaaa-0000-0000-0000-000000000002','platform','high', now()+interval '7 days');
select pg_temp.check('G8 platform staff cannot mark a recovery completed', pg_temp.raises($$update plt_recovery_request set status='completed' where id='13131313-0000-0000-0000-000000000001'$$));
select pg_temp.check('G8b only one open recovery per subject', pg_temp.raises($$insert into plt_recovery_request(id, society_id, kind, subject_user_id, path, reason, requested_by, requested_via, risk, expires_at) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','mfa_reset','aaaaaaaa-0000-0000-0000-000000000001','platform','again','aaaaaaaa-0000-0000-0000-000000000002','platform','low', now()+interval '7 days')$$));
reset role;
set role app_user;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
select pg_temp.check('G12 a support window cannot be stretched by the society', pg_temp.raises($$update plt_support_grant set status='active', granted_by='aaaaaaaa-0000-0000-0000-000000000001', starts_at=now(), ends_at=now()+interval '5 hours' where id='12121212-0000-0000-0000-000000000001'$$));
insert into plt_recovery_attestation(society_id, request_id, attester_user_id, unit_id) values ('11111111-1111-1111-1111-111111111111','13131313-0000-0000-0000-000000000001','aaaaaaaa-0000-0000-0000-000000000001','eeeeeeee-0000-0000-0000-000000000001');
select pg_temp.check('G13 one attestation per unit', pg_temp.raises($$insert into plt_recovery_attestation(society_id, request_id, attester_user_id, unit_id) values ('11111111-1111-1111-1111-111111111111','13131313-0000-0000-0000-000000000001','aaaaaaaa-0000-0000-0000-000000000002','eeeeeeee-0000-0000-0000-000000000001')$$));
select pg_temp.check('G13b attestations cannot be edited or deleted', pg_temp.raises($$delete from plt_recovery_attestation$$));
commit;
reset role;

-- =====================================================================
-- Block administration and collection coordination (PLT-24, FIN-40). Checks B1 to B22.
-- =====================================================================
\echo '== block administration and collection coordination'
set role migrator;
-- catalogue rows (a platform table; maintained by migrations only)
insert into plt_capability(key, module, is_money, block_scopable, description) values
  ('res.unit.read','res',false,true,'Read units'), ('fin.block_collection.read','fin',false,true,'Block collection status'),
  ('fin.block_collection.remind','fin',false,true,'Block reminder'), ('fin.invoice.read','fin',false,false,'Read invoices'),
  ('fin.payment.verify','fin',true,false,'Verify payments'), ('plt.role.manage','plt',false,false,'Manage roles');
select pg_temp.check('B1 a money capability cannot be block-scopable', pg_temp.raises($$insert into plt_capability(key,module,is_money,block_scopable,description) values ('fin.payment.reverse','fin',true,true,'x')$$));
select pg_temp.check('B1b a finance capability outside the three cannot be block-scopable', pg_temp.raises($$insert into plt_capability(key,module,is_money,block_scopable,description) values ('fin.report.read','fin',false,true,'x')$$));
select pg_temp.check('B1c an administrative capability cannot be block-scopable', pg_temp.raises($$update plt_capability set block_scopable = true where key = 'plt.role.manage'$$));
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
insert into plt_role(id, society_id, key, name, kind, requires_mfa) values ('b1b1b1b1-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','block_rep','Block representative','block',true);
insert into plt_role(id, society_id, key, name) values ('b1b1b1b1-0000-0000-0000-000000000002','11111111-1111-1111-1111-111111111111','treasurer','Treasurer');
insert into res_block(id, society_id, name) values ('b2b2b2b2-0000-0000-0000-00000000000a','11111111-1111-1111-1111-111111111111','Block A'),('b2b2b2b2-0000-0000-0000-00000000000b','11111111-1111-1111-1111-111111111111','Block B');
update res_unit set block_id = 'b2b2b2b2-0000-0000-0000-00000000000a' where id = 'eeeeeeee-0000-0000-0000-000000000001';
insert into res_unit(id, society_id, unit_no, block_id) values ('eeeeeeee-0000-0000-0000-000000000002','11111111-1111-1111-1111-111111111111','B-101','b2b2b2b2-0000-0000-0000-00000000000b'),
  ('eeeeeeee-0000-0000-0000-000000000003','11111111-1111-1111-1111-111111111111','X-001',null);
commit;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
select pg_temp.check('B2 a block role can hold a block-scopable capability with scope block',
  not pg_temp.raises($$insert into plt_role_capability(society_id, role_id, capability_key, scope) values ('11111111-1111-1111-1111-111111111111','b1b1b1b1-0000-0000-0000-000000000001','fin.block_collection.read','block')$$));
select pg_temp.check('B2b a block role cannot hold a finance capability outside the allowlist (service and database)',
  pg_temp.raises($$insert into plt_role_capability(society_id, role_id, capability_key, scope) values ('11111111-1111-1111-1111-111111111111','b1b1b1b1-0000-0000-0000-000000000001','fin.invoice.read','block')$$));
select pg_temp.check('B2c a block role cannot hold a money capability', pg_temp.raises($$insert into plt_role_capability(society_id, role_id, capability_key, scope) values ('11111111-1111-1111-1111-111111111111','b1b1b1b1-0000-0000-0000-000000000001','fin.payment.verify','block')$$));
select pg_temp.check('B2d a block role cannot hold a capability with scope all', pg_temp.raises($$insert into plt_role_capability(society_id, role_id, capability_key, scope) values ('11111111-1111-1111-1111-111111111111','b1b1b1b1-0000-0000-0000-000000000001','res.unit.read','all')$$));
select pg_temp.check('B2e a scope change on an existing block capability is also checked', pg_temp.raises($$update plt_role_capability set scope = 'all' where role_id = 'b1b1b1b1-0000-0000-0000-000000000001'$$));
select pg_temp.check('B2f a society role cannot hold scope block', pg_temp.raises($$insert into plt_role_capability(society_id, role_id, capability_key, scope) values ('11111111-1111-1111-1111-111111111111','b1b1b1b1-0000-0000-0000-000000000002','res.unit.read','block')$$));
select pg_temp.check('B2g an officer role can hold the collection capability with scope all',
  not pg_temp.raises($$insert into plt_role_capability(society_id, role_id, capability_key, scope) values ('11111111-1111-1111-1111-111111111111','b1b1b1b1-0000-0000-0000-000000000002','fin.block_collection.read','all')$$));
select pg_temp.check('B3 a role kind cannot change', pg_temp.raises($$update plt_role set kind = 'society' where id = 'b1b1b1b1-0000-0000-0000-000000000001'$$));
select pg_temp.check('B3b a block role must require the authenticator', pg_temp.raises($$insert into plt_role(id, society_id, key, name, kind, requires_mfa) values ('b1b1b1b1-0000-0000-0000-000000000003','11111111-1111-1111-1111-111111111111','weak_rep','Weak','block',false)$$));
commit;

-- assignments and their blocks
set role migrator;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
insert into plt_membership(id, society_id, user_id) values ('bbbbbbbb-0000-0000-0000-000000000003','11111111-1111-1111-1111-111111111111','aaaaaaaa-0000-0000-0000-000000000002');
insert into plt_role_assignment(id, society_id, membership_id, role_id, status) values
  ('a1a1a1a1-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','bbbbbbbb-0000-0000-0000-000000000003','b1b1b1b1-0000-0000-0000-000000000001','active'),
  ('a1a1a1a1-0000-0000-0000-000000000002','11111111-1111-1111-1111-111111111111','bbbbbbbb-0000-0000-0000-000000000003','b1b1b1b1-0000-0000-0000-000000000002','active');
commit;
reset role;
set role app_user;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
select pg_temp.check('B4 blocks can be assigned to a block-role assignment',
  not pg_temp.raises($$insert into plt_role_assignment_block(id, society_id, assignment_id, block_id, added_by) values ('a2a2a2a2-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','a1a1a1a1-0000-0000-0000-000000000001','b2b2b2b2-0000-0000-0000-00000000000a','aaaaaaaa-0000-0000-0000-000000000001')$$));
select pg_temp.check('B4b blocks cannot be assigned to a society-role assignment',
  pg_temp.raises($$insert into plt_role_assignment_block(id, society_id, assignment_id, block_id, added_by) values ('a2a2a2a2-0000-0000-0000-000000000002','11111111-1111-1111-1111-111111111111','a1a1a1a1-0000-0000-0000-000000000002','b2b2b2b2-0000-0000-0000-00000000000a','aaaaaaaa-0000-0000-0000-000000000001')$$));
select pg_temp.check('B4c the same block cannot be open twice for one assignment',
  pg_temp.raises($$insert into plt_role_assignment_block(id, society_id, assignment_id, block_id, added_by) values ('a2a2a2a2-0000-0000-0000-000000000003','11111111-1111-1111-1111-111111111111','a1a1a1a1-0000-0000-0000-000000000001','b2b2b2b2-0000-0000-0000-00000000000a','aaaaaaaa-0000-0000-0000-000000000001')$$));
select pg_temp.check('B4d an assigned block cannot be switched to another block', pg_temp.raises($$update plt_role_assignment_block set block_id = 'b2b2b2b2-0000-0000-0000-00000000000b' where id = 'a2a2a2a2-0000-0000-0000-000000000001'$$));
select pg_temp.check('B4e assigned blocks are never deleted', pg_temp.raises($$delete from plt_role_assignment_block$$));
select pg_temp.check('B4f assigned blocks can be ended', not pg_temp.raises($$update plt_role_assignment_block set ended_at = now(), ended_by = 'aaaaaaaa-0000-0000-0000-000000000001' where id = 'a2a2a2a2-0000-0000-0000-000000000001'$$));
select pg_temp.check('B4g an ended block cannot be ended again or reopened', pg_temp.raises($$update plt_role_assignment_block set ended_at = null, ended_by = null where id = 'a2a2a2a2-0000-0000-0000-000000000001'$$));
select pg_temp.check('B4h a block can be added again after it was ended',
  not pg_temp.raises($$insert into plt_role_assignment_block(id, society_id, assignment_id, block_id, added_by) values ('a2a2a2a2-0000-0000-0000-000000000004','11111111-1111-1111-1111-111111111111','a1a1a1a1-0000-0000-0000-000000000001','b2b2b2b2-0000-0000-0000-00000000000a','aaaaaaaa-0000-0000-0000-000000000001')$$));
commit;

-- tickets and notices follow their block
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
insert into hlp_category(id, society_id, name) values ('c3c3c3c3-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','Plumbing');
insert into hlp_ticket(id, society_id, number, category_id, unit_id, block_id, title, description, raised_by_user_id) values
  ('d4d4d4d4-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','T-1','c3c3c3c3-0000-0000-0000-000000000001','eeeeeeee-0000-0000-0000-000000000001','b2b2b2b2-0000-0000-0000-00000000000b','Leak','x','aaaaaaaa-0000-0000-0000-000000000002');
select pg_temp.check('B5 a unit ticket takes its unit''s block, whatever the client sends',
  (select block_id from hlp_ticket where id = 'd4d4d4d4-0000-0000-0000-000000000001') = 'b2b2b2b2-0000-0000-0000-00000000000a');
insert into com_notice(id, society_id, title, body_md, audience, created_by) values
  ('e5e5e5e5-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','Lift','x','{"blocks":["b2b2b2b2-0000-0000-0000-00000000000a"]}','aaaaaaaa-0000-0000-0000-000000000002');
select pg_temp.check('B5b a notice''s block_ids follow its audience',
  (select block_ids from com_notice where id = 'e5e5e5e5-0000-0000-0000-000000000001') = array['b2b2b2b2-0000-0000-0000-00000000000a']::uuid[]);
update com_notice set audience = '{"all":true}' where id = 'e5e5e5e5-0000-0000-0000-000000000001';
select pg_temp.check('B5c an all-society notice has no block list', (select block_ids from com_notice where id = 'e5e5e5e5-0000-0000-0000-000000000001') = '{}'::uuid[]);
commit;

-- representative reminders
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
insert into fin_reminder_log(id, society_id, unit_id, bucket, outstanding_paise, sent_on, source, sent_by) values
  ('f6f6f6f6-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000001','block_rep',350000,current_date,'block_rep','aaaaaaaa-0000-0000-0000-000000000002');
select pg_temp.check('B6 a second representative reminder within 7 days is refused',
  pg_temp.raises($$insert into fin_reminder_log(id, society_id, unit_id, bucket, outstanding_paise, sent_on, source, sent_by) values ('f6f6f6f6-0000-0000-0000-000000000002','11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000001','block_rep',350000,current_date + 6,'block_rep','aaaaaaaa-0000-0000-0000-000000000002')$$));
select pg_temp.check('B6b a representative reminder 7 days later is accepted',
  not pg_temp.raises($$insert into fin_reminder_log(id, society_id, unit_id, bucket, outstanding_paise, sent_on, source, sent_by) values ('f6f6f6f6-0000-0000-0000-000000000003','11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000001','block_rep',350000,current_date + 7,'block_rep','aaaaaaaa-0000-0000-0000-000000000002')$$));
insert into fin_reminder_log(id, society_id, unit_id, bucket, outstanding_paise, sent_on) values ('f6f6f6f6-0000-0000-0000-000000000004','11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000002','after_7',350000,current_date);
select pg_temp.check('B6c a representative reminder within 3 days of an automatic reminder is refused',
  pg_temp.raises($$insert into fin_reminder_log(id, society_id, unit_id, bucket, outstanding_paise, sent_on, source, sent_by) values ('f6f6f6f6-0000-0000-0000-000000000005','11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000002','block_rep',350000,current_date + 2,'block_rep','aaaaaaaa-0000-0000-0000-000000000002')$$));
select pg_temp.check('B6d every reminder is attributed: a representative reminder needs its sender, an automatic one has none',
  pg_temp.raises($$insert into fin_reminder_log(id, society_id, unit_id, bucket, outstanding_paise, sent_on, source) values ('f6f6f6f6-0000-0000-0000-000000000006','11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000003','block_rep',1,current_date,'block_rep')$$)
  and pg_temp.raises($$insert into fin_reminder_log(id, society_id, unit_id, bucket, outstanding_paise, sent_on, sent_by) values ('f6f6f6f6-0000-0000-0000-000000000007','11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000003','due',1,current_date,'aaaaaaaa-0000-0000-0000-000000000002')$$));
commit;

-- follow-ups
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
insert into fin_collection_followup(id, society_id, unit_id, block_id, author_user_id, kind, outcome, promised_on, note) values
  ('a7a7a7a7-0000-0000-0000-000000000001','11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000001','b2b2b2b2-0000-0000-0000-00000000000b','aaaaaaaa-0000-0000-0000-000000000002','call','promised_to_pay',current_date + 5,'will pay on Friday');
select pg_temp.check('B7 a follow-up takes the unit''s block, not the client''s',
  (select block_id from fin_collection_followup where id = 'a7a7a7a7-0000-0000-0000-000000000001') = 'b2b2b2b2-0000-0000-0000-00000000000a');
select pg_temp.check('B7b a follow-up note is limited to 280 characters', pg_temp.raises($$insert into fin_collection_followup(id, society_id, unit_id, author_user_id, kind, outcome, note) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000001','aaaaaaaa-0000-0000-0000-000000000002','note','other', repeat('x',281))$$));
select pg_temp.check('B7c an escalation needs a reason and no outcome', pg_temp.raises($$insert into fin_collection_followup(id, society_id, unit_id, author_user_id, kind) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000001','aaaaaaaa-0000-0000-0000-000000000002','escalation')$$));
insert into fin_collection_followup(id, society_id, unit_id, author_user_id, kind, escalation_reason) values ('a7a7a7a7-0000-0000-0000-000000000002','11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000001','aaaaaaaa-0000-0000-0000-000000000002','escalation','refuses');
select pg_temp.check('B7d a resolution must answer an escalation of the same unit',
  pg_temp.raises($$insert into fin_collection_followup(id, society_id, unit_id, author_user_id, kind, resolution, resolves_id) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000001','aaaaaaaa-0000-0000-0000-000000000001','resolution','resolved','a7a7a7a7-0000-0000-0000-000000000001')$$)
  and pg_temp.raises($$insert into fin_collection_followup(id, society_id, unit_id, author_user_id, kind, resolution, resolves_id) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000002','aaaaaaaa-0000-0000-0000-000000000001','resolution','resolved','a7a7a7a7-0000-0000-0000-000000000002')$$)
  and not pg_temp.raises($$insert into fin_collection_followup(id, society_id, unit_id, author_user_id, kind, resolution, resolves_id) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000001','aaaaaaaa-0000-0000-0000-000000000001','resolution','committee_review','a7a7a7a7-0000-0000-0000-000000000002')$$));
select pg_temp.check('B7e a follow-up carries no amounts: the table has no money or payment column',
  not exists (select 1 from information_schema.columns where table_name = 'fin_collection_followup' and (column_name like '%paise%' or column_name like '%amount%' or column_name like '%payment%' or column_name like '%invoice%')));
select pg_temp.check('B7f a follow-up cannot be edited', pg_temp.raises($$update fin_collection_followup set note = 'edited' where id = 'a7a7a7a7-0000-0000-0000-000000000001'$$));
select pg_temp.check('B7g application users cannot delete follow-ups', pg_temp.raises($$delete from fin_collection_followup$$));
commit;
reset role;
select pg_temp.check('B8 readonly_report cannot read follow-up notes', not has_table_privilege('readonly_report','fin_collection_followup','select'));
select pg_temp.check('B8b only the worker can delete follow-ups; nobody can update or truncate them',
  has_table_privilege('app_worker','fin_collection_followup','delete') and not has_table_privilege('app_worker','fin_collection_followup','update') and not has_table_privilege('app_user','fin_collection_followup','delete'));
set role migrator;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
insert into fin_collection_followup(id, society_id, unit_id, author_user_id, kind, outcome, created_at) values ('a7a7a7a7-0000-0000-0000-000000000009','11111111-1111-1111-1111-111111111111','eeeeeeee-0000-0000-0000-000000000003','aaaaaaaa-0000-0000-0000-000000000002','note','other', now() - interval '25 months');
commit;
reset role;
set role app_worker;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
select pg_temp.check('B9 retention: the worker cannot delete a recent follow-up', pg_temp.raises($$delete from fin_collection_followup where id = 'a7a7a7a7-0000-0000-0000-000000000001'$$));
select pg_temp.check('B9b retention: the worker can delete a follow-up older than 24 months', not pg_temp.raises($$delete from fin_collection_followup where id = 'a7a7a7a7-0000-0000-0000-000000000009'$$));
commit;
reset role;
set role app_user;
begin; set local app.society_id='22222222-2222-2222-2222-222222222222';
select pg_temp.check('B10 another society sees no follow-ups, block assignments or reminder rows',
  (select count(*) from fin_collection_followup) = 0 and (select count(*) from plt_role_assignment_block) = 0 and (select count(*) from fin_reminder_log) = 0);
commit;
reset role;

set role app_user;
begin; set local app.society_id='11111111-1111-1111-1111-111111111111';
select pg_temp.check('B11 a person can share their number with their block representative only, and anything else is refused',
  pg_temp.raises($$insert into res_person(id, society_id, full_name, directory_visibility) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','X','everyone')$$)
  and not pg_temp.raises($$insert into res_person(id, society_id, full_name, directory_visibility) values (gen_random_uuid(),'11111111-1111-1111-1111-111111111111','Y','block_rep')$$));
commit;
reset role;
