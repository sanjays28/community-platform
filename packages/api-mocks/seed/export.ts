// Turns the simulation into API-shaped records: exactly the resources of docs/04-specs/api/openapi.yaml, so the mock handlers can
// serve them as they are. Derived views (dashboard, finance summary) follow demo derivations recorded in fixtures/README.md.
import type { Invoice as BookInvoice, Payment as BookPayment } from "./books.ts";
import { CHART, type AccountType } from "./accounts.ts";
import { dayOf, iso, stamp, type Day } from "./calendar.ts";
import type { Ticket, Notice, Poll, TicketCategory } from "./community.ts";
import { FAKE_IFSC, FAKE_UPI } from "./fiction.ts";
import { uuid } from "./ids.ts";
import { AS_OF, START, type Simulation } from "./simulate.ts";
import type { BuiltSociety } from "./society.ts";

type Rec = Record<string, unknown>;
const NORMAL_DEBIT: ReadonlySet<AccountType> = new Set(["asset", "expense"]);

export interface Community {
  categories: TicketCategory[];
  tickets: Ticket[];
  notices: Notice[];
  polls: Poll[];
}

export function exportFiles(built: BuiltSociety, sim: Simulation, community: Community): Record<string, Rec[]> {
  const ns = built.shape.slug;
  const { books } = sim;
  const created = stamp(dayOf(2025, 10, 1));
  const accountId = (code: string): string => uuid("account", CHART.findIndex((a) => a.code === code), ns);
  const unitNo = new Map(built.units.map((u) => [u.id, u.unit_no]));
  const vendorName = new Map(sim.vendors.map((v) => [v.id, v.name]));
  const officers = built.officers;

  const chargeHeads: Rec[] = [
    { code: "LATE_FEE", name: "Late payment charges", account: "4106", kind: "income", rank: 1 },
    { code: "MAINTENANCE", name: "Maintenance charges", account: "4101", kind: "income", rank: 3 },
    ...(built.shape.policy.sinking > 0 ? [{ code: "SINKING_FUND", name: "Sinking fund", account: "3201", kind: "fund", rank: 4 }] : []),
  ].map((h, i) => ({ id: uuid("charge-head", i, ns), version: 1, created_at: created, code: h.code, name: h.name, account_id: accountId(h.account as string), account_code: h.account, kind: h.kind, settlement_rank: h.rank, tax_rate_bp: 0, is_active: true }));
  const headId = (code: string): string => (chargeHeads.find((h) => h.code === code) as Rec).id as string;

  const policyId = uuid("policy", 0, ns);
  const firstIssue = sim.runs[0]?.issueDay ?? START;
  const components: Rec[] = [{ charge_head_id: headId("MAINTENANCE"), kind: "per_unit_rate", rate: built.shape.policy.rate, basis: built.shape.policy.basis === "area" ? "carpet_area" : "flat", rounding: "paisa", label: "Maintenance" }];
  if (built.shape.policy.sinking > 0) components.push({ charge_head_id: headId("SINKING_FUND"), kind: "per_unit_rate", rate: built.shape.policy.sinking, basis: "flat", rounding: "paisa", label: "Sinking fund per flat" });
  const policyVersion: Rec = { id: uuid("policy-version", 0, ns), policy_id: policyId, version_no: 1, effective_from: iso(START), components, frozen_at: stamp(firstIssue, 10), created_at: created };
  const policy: Rec = { id: policyId, name: "Monthly maintenance", frequency: "monthly", is_active: true, latest_version: policyVersion };

  const runs: Rec[] = sim.runs.map((r) => ({ id: r.id, version: 1, created_at: stamp(r.createdDay, 11), policy_version_id: policyVersion.id, period_start: iso(r.periodStart), period_end: iso(r.periodEnd), issue_date: iso(r.issueDay), due_date: iso(r.dueDay), status: "published", unit_count: r.unitCount, total_paise: r.total, created_by_name: officers.treasurer.full_name, approved_by_name: officers.president.full_name, approved_at: stamp(r.approvedDay, 16), published_at: stamp(r.issueDay, 10) }));

  const invoiceRec = (i: BookInvoice): Rec => ({
    id: i.id, number: i.number, kind: i.kind, unit_id: i.unitId, unit_no: i.unitNo,
    ...(i.args.billingPartyName ? { billing_party_name: i.args.billingPartyName } : {}),
    ...(i.args.periodStart !== undefined ? { period_start: iso(i.args.periodStart), period_end: iso(i.args.periodEnd ?? i.args.periodStart) } : {}),
    issue_date: iso(i.issueDay), due_date: iso(i.dueDay), total_paise: i.total(), outstanding_paise: i.outstanding(), status: i.status(), disputed: false,
    lines: i.lines.map((l) => ({ id: l.id, charge_head_code: l.chargeHeadCode, description: l.description, amount_paise: l.amount, tax_paise: 0, outstanding_paise: l.outstanding(), ...(l.explanation ? { explanation: l.explanation } : {}) })),
    ...(sim.runOf.has(i.id) ? { run_id: sim.runOf.get(i.id) } : {}),
  });
  const invoices = [...books.invoices].sort((a, b) => a.issueDay - b.issueDay || (a.number < b.number ? -1 : 1)).map(invoiceRec);

  const paymentRec = (p: BookPayment): Rec => {
    const meta = sim.paymentMeta.get(p.id);
    return {
      id: p.id, unit_id: p.args.unitId, unit_no: p.args.unitNo, amount_paise: p.args.amount, received_on: iso(p.args.day),
      method: meta?.method ?? "other", verification_method: meta?.verification ?? "officer", verified_by_name: meta?.verifiedBy ?? "System", verified_at: stamp(p.args.day, p.args.hour ?? 11),
      unallocated_paise: p.unallocated, status: p.status(),
      allocations: p.allocations.map((a) => ({ invoice_id: a.invoiceId, invoice_number: a.invoiceNumber, invoice_line_id: a.lineId, charge_head_code: a.chargeHeadCode, amount_paise: a.amount, settlement_rule: a.rule })),
      receipt_number: p.receiptNumber,
    };
  };
  const payments = books.payments.map(paymentRec);
  const receipts: Rec[] = books.payments.map((p, i) => ({ id: uuid("receipt", i, ns), number: p.receiptNumber, payment_id: p.id, unit_no: p.args.unitNo, amount_paise: p.args.amount, issued_at: stamp(p.args.day, p.args.hour ?? 11, 2), voided: false }));

  const ledger = books.ledger;
  const accounts: Rec[] = CHART.map((a, i) => {
    const net = ledger.balance(a.code);
    return { id: uuid("account", i, ns), version: 1, created_at: created, code: a.code, name: a.name, type: a.type, is_system: a.system, is_active: true, balance_paise: NORMAL_DEBIT.has(a.type) ? net : 0 - net };
  });
  const accountName = new Map(CHART.map((a) => [a.code, a.name]));
  const journal: Rec[] = ledger.entries.map((e) => ({
    id: e.id, entry_date: iso(e.day), posting_rule: e.rule, source_type: e.sourceType, source_id: e.sourceId, memo: e.memo, posted_by_name: e.postedBy, posted_at: e.at,
    lines: e.lines.map((l) => ({ account_code: l.account, account_name: accountName.get(l.account) ?? l.account, debit_paise: l.debit, credit_paise: l.credit, ...(l.unitId ? { unit_no: unitNo.get(l.unitId) } : {}), ...(l.vendorId ? { vendor_name: vendorName.get(l.vendorId) } : {}) })),
  }));

  const vendors: Rec[] = sim.vendors.map((v) => ({
    id: v.id, version: 1, created_at: created, name: v.name, category: v.category, phone_e164: v.phone, email: v.email, gstin: v.gstin, pan: v.pan, tds_rate_bp: 0, is_active: true,
    payable_paise: sim.expenses.filter((e) => e.vendorId === v.id && e.payDay === undefined).reduce((n, e) => n + e.gross, 0),
  }));
  const expenses: Rec[] = sim.expenses.map((e) => ({
    id: e.id, version: 1, created_at: stamp(e.billDay, 11), vendor_id: e.vendorId, vendor_name: e.vendorName, bill_no: e.billNo, bill_date: iso(e.billDay), description: `Monthly bill from ${e.vendorName}`,
    gross_paise: e.gross, tds_paise: 0, net_payable_paise: e.gross, paid_paise: e.payDay === undefined ? 0 : e.gross,
    lines: [{ account_id: accountId(e.account), account_code: e.account, description: "Monthly service", amount_paise: e.gross }],
    attachment_file_ids: [], status: e.payDay === undefined ? "approved" : "paid",
    approvals: Array.from({ length: e.levels }, (_, k) => ({ level: k + 1, approver_name: k === 0 ? officers.treasurer.full_name : officers.president.full_name, decision: "approved", decided_at: stamp(e.approveDay, 10 + k) })),
    approval_levels_required: e.levels, created_by_name: officers.secretary.full_name,
  }));

  const statementLines: Rec[] = sim.statementLines.map((l) => ({
    id: l.id, value_date: iso(l.day), narration: l.narration, direction: "credit", amount_paise: l.amount,
    parsed: { utr: l.utr, ...(l.unitNo ? { unit_token: l.unitNo } : {}), payer_name: l.payerName }, status: l.status, age_days: AS_OF - l.day,
    ...(l.status !== "suspense" ? { accepted_by_name: officers.treasurer.full_name } : {}),
  }));

  const settings: Rec = {
    version: 1, due_days: 15, invoice_rounding: "paisa",
    late_fee: { mode: "percent_monthly", grace_days: 10, rate_bp: 200, min_outstanding_paise: 10000 },
    reminders: { enabled: true, buckets: ["3_days_before_due", "on_due_date", "7_days_after", "15_days_after", "30_days_after"], min_outstanding_paise: 10000, channels: ["whatsapp", "sms", "email"] },
    settlement_order: ["late_fee", "arrears", "maintenance_and_income", "fund", "other"],
    auto_verify_enabled: true, auto_verify_limit_paise: 1_000_000, cash_maker_checker_limit_paise: 1_000_000,
    expense_approval_bands: [{ up_to_paise: 10_000_000, levels: 1, approver_role_keys: ["TRE"] }, { levels: 2, approver_role_keys: ["TRE", "PRE"] }],
    notice_requires_approval: false, quiet_hours: { from: "21:00", to: "07:00" }, languages: ["en"], ticket_reopen_days: 7, ticket_auto_close_days: 3,
  };

  // Derived views (demo derivations, recorded in fixtures/README.md).
  const regular = books.invoices.filter((i) => i.kind === "regular");
  const lastRun = sim.runs[sim.runs.length - 1];
  const inMonth = (day: Day, ref: Day): boolean => iso(day).slice(0, 7) === iso(ref).slice(0, 7);
  const billedThisMonth = lastRun?.total ?? 0;
  const collectedThisMonth = books.payments.filter((p) => inMonth(p.args.day, AS_OF)).reduce((n, p) => n + p.args.amount, 0);
  const openInvoices = books.invoices.filter((i) => i.outstanding() > 0);
  const outstandingTotal = openInvoices.reduce((n, i) => n + i.outstanding(), 0);
  const waiting = books.suspense.filter((s) => !s.identified);
  const open = community.tickets.filter((t) => !["resolved", "closed", "cancelled"].includes(t.status));
  const dashboard: Rec = {
    as_of: stamp(AS_OF, 23, 59), billed_this_month_paise: billedThisMonth, collected_this_month_paise: collectedThisMonth, outstanding_total_paise: outstandingTotal,
    collection_rate_bp: billedThisMonth === 0 ? 0 : Number((BigInt(collectedThisMonth) * 10000n) / BigInt(billedThisMonth)),
    units_overdue: new Set(openInvoices.filter((i) => i.dueDay < AS_OF).map((i) => i.unitId)).size,
    suspense_count: waiting.length, ...(waiting.length > 0 ? { suspense_oldest_days: AS_OF - Math.min(...waiting.map((s) => s.day)) } : {}),
    pending_claims: 0, pending_approvals: 0, open_tickets: open.length, tickets_sla_breached: community.tickets.filter((t) => t.sla_breached).length, unread_alerts: [],
    collection_trend: sim.runs.map((r) => ({ period: iso(r.periodStart).slice(0, 7), billed_paise: r.total, collected_paise: books.payments.filter((p) => inMonth(p.args.day, r.periodStart)).reduce((n, p) => n + p.args.amount, 0) })),
  };
  const bucketOf = (days: number): string => (days <= 0 ? "current" : days <= 30 ? "d1_30" : days <= 60 ? "d31_60" : days <= 90 ? "d61_90" : "d90_plus");
  const aging = ["current", "d1_30", "d31_60", "d61_90", "d90_plus"].map((bucket) => {
    const rows = openInvoices.filter((i) => bucketOf(AS_OF - i.dueDay) === bucket);
    return { bucket, units: new Set(rows.map((i) => i.unitId)).size, amount_paise: rows.reduce((n, i) => n + i.outstanding(), 0) };
  });
  const sumBy = (channel: string): number => books.payments.filter((p) => p.args.channel === channel).reduce((n, p) => n + p.args.amount, 0);
  const financeSummary: Rec = {
    billed_paise: books.invoices.reduce((n, i) => n + i.total(), 0), collected_paise: books.payments.reduce((n, p) => n + p.args.amount, 0), outstanding_paise: outstandingTotal,
    advance_paise: built.units.reduce((n, u) => n + books.unitAdvance(u.id), 0), suspense_paise: waiting.reduce((n, s) => n + s.amount, 0), aging,
    by_mode: { gateway: sumBy("gateway"), bank: sumBy("bank"), cash: sumBy("cash") },
  };

  const me: Rec = {
    user_id: officers.treasurer.id, display_name: officers.treasurer.full_name, phone_e164: officers.treasurer.phone_e164, email: officers.treasurer.email, preferred_language: officers.treasurer.preferred_language,
    memberships: [{ society_id: built.society.id, society_name: built.society.name, role_keys: ["TRE"], capabilities: ["res.directory.read", "res.resident.read", "fin.invoice.read", "com.notice.read"], unit_ids: officers.treasurer.units.map((u) => u.unit_id), requires_mfa: true, block_scopes: null }],
    mfa_enrolled: true, platform_roles: [], session_state: "active",
  };

  const units = built.units.map((u) => ({ ...u, outstanding_paise: books.unitOutstanding(u.id) }));
  const bank: Rec = { id: uuid("bank-account", 0, ns), account_id: accountId("1101"), bank_name: "Demo Bank", account_no_last4: "0000", ifsc: FAKE_IFSC, upi_vpa: FAKE_UPI, upi_payee_name: built.society.name, upi_vpa_kind: "merchant", upi_confirmation: "statement", is_default: true };
  void regular;

  return {
    society: [built.society as unknown as Rec], blocks: built.blocks as unknown as Rec[], units: units as unknown as Rec[], people: built.people as unknown as Rec[], memberships: built.memberships as unknown as Rec[],
    "charge-heads": chargeHeads, "billing-policies": [policy], "policy-versions": [policyVersion], "billing-runs": runs, invoices, payments, receipts, accounts, "bank-accounts": [bank], "journal-entries": journal,
    vendors, expenses, "statement-lines": statementLines, "ticket-categories": community.categories as unknown as Rec[], tickets: community.tickets as unknown as Rec[], notices: community.notices as unknown as Rec[], polls: community.polls as unknown as Rec[],
    settings: [settings], dashboard: [dashboard], "finance-summary": [financeSummary], me: [me],
  };
}
