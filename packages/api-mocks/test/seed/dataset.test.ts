import { describe, expect, it } from "vitest";

import { AS_OF, FILES, SCHEMA_OF, generateDataset } from "../../seed/dataset.ts";
import { dayOf, iso } from "../../seed/calendar.ts";
import { LARGE_BLOCKS, SMALL_RWA, SUNRISE } from "../../seed/society.ts";
import { contract, paiseValues, problems as schemaProblems } from "../helpers.ts";

const SEED = 20261130;
const data = generateDataset(SUNRISE, SEED);
const items = (name: string): Array<Record<string, any>> => data.files[name] as Array<Record<string, any>>;

describe("W1-S0-05 Sunrise Residency: shape and history (seed-and-demo-data.md section 3)", () => {
  it("W1-S0-05 has 200 units, 12 published monthly runs and 2,400 regular invoices ending on the fixed as-of date", () => {
    expect(iso(AS_OF)).toBe("2026-11-30");
    expect(items("units")).toHaveLength(200);
    const runs = items("billing-runs");
    expect(runs).toHaveLength(12);
    expect(runs.every((r) => r.status === "published" && r.unit_count === 200)).toBe(true);
    expect(items("invoices").filter((i) => i.kind === "regular")).toHaveLength(2400);
    expect(runs[0]?.period_start).toBe("2025-12-01");
    expect(runs[11]?.period_end).toBe("2026-11-30");
  });

  it("W1-S0-05 every output file exists and is listed, and none is empty except the ones the demo does not use", () => {
    for (const name of FILES) expect(data.files[name], name).toBeDefined();
    for (const name of ["units", "people", "invoices", "payments", "receipts", "journal-entries", "tickets", "notices", "polls", "vendors", "expenses", "statement-lines"]) expect(items(name).length, name).toBeGreaterThan(0);
  });

  it("W1-S0-05 amounts come from the policy, never random: maintenance is Rs 3.00 per sq ft of carpet area and the sinking fund Rs 500 per flat", () => {
    const area = new Map(items("units").map((u) => [u.id, Number(u.carpet_area_sqft)]));
    for (const inv of items("invoices").filter((i) => i.kind === "regular")) {
      const maint = inv.lines.find((l: any) => l.charge_head_code === "MAINTENANCE");
      const sink = inv.lines.find((l: any) => l.charge_head_code === "SINKING_FUND");
      expect(maint.amount_paise).toBe(300 * (area.get(inv.unit_id) ?? NaN));
      expect(sink.amount_paise).toBe(50000);
      expect(inv.total_paise).toBe(maint.amount_paise + sink.amount_paise);
    }
  });

  it("W1-S0-05 invoice numbers are gap-free per financial year: the series restarts in April", () => {
    const numbers = items("invoices").map((i) => i.number as string);
    for (const fy of ["2025-26", "2026-27"]) {
      const mine = numbers.filter((n) => n.startsWith(`INV/${fy}/`)).map((n) => Number(n.split("/")[2])).sort((a, b) => a - b);
      expect(mine.length).toBeGreaterThan(0);
      expect(mine).toEqual(mine.map((_, i) => i + 1));
    }
    expect(numbers.some((n) => n.startsWith("INV/2025-26/")) && numbers.some((n) => n.startsWith("INV/2026-27/"))).toBe(true);
  });

  it("W1-S0-05 due date is the issue date plus 15 days and the issue date is the 5th", () => {
    for (const inv of items("invoices").filter((i) => i.kind === "regular")) {
      expect(inv.issue_date.slice(8)).toBe("05");
      expect(inv.due_date.slice(8)).toBe("20");
    }
  });
});

describe("W1-S0-05 payments: the realistic mix and the arrears", () => {
  const pays = items("payments");
  const share = (method: string) => pays.filter((p) => p.verification_method === method).length / pays.length;

  it("W1-S0-05 payments split about 60:20:10 between gateway UPI, bank transfer and cash (normalised over the paid invoices)", () => {
    const gateway = pays.filter((p) => p.verification_method === "gateway_signature").length / pays.length;
    const bank = pays.filter((p) => p.verification_method === "statement_auto").length / pays.length;
    const cash = pays.filter((p) => p.verification_method === "officer").length / pays.length;
    expect(gateway).toBeGreaterThan(0.6);
    expect(gateway).toBeLessThan(0.74);
    expect(bank).toBeGreaterThan(0.15);
    expect(bank).toBeLessThan(0.3);
    expect(cash).toBeGreaterThan(0.05);
    expect(cash).toBeLessThan(0.17);
    expect(share("gateway_signature") + share("statement_auto") + share("officer") + share("statement_manual")).toBeCloseTo(1, 5);
  });

  it("W1-S0-05 10% of units (20 of 200) are in arrears, with their oldest unpaid due date 30 to 120 days before the as-of date", () => {
    const units = items("units").filter((u) => u.outstanding_paise > 0);
    expect(units).toHaveLength(20);
    const asOf = AS_OF;
    for (const u of units) {
      const oldest = items("invoices").filter((i) => i.unit_id === u.id && i.outstanding_paise > 0 && i.kind === "regular").map((i) => i.due_date).sort()[0];
      const [y, m, d] = (oldest as string).split("-").map(Number) as [number, number, number];
      const age = asOf - dayOf(y, m, d);
      expect(age).toBeGreaterThanOrEqual(30);
      expect(age).toBeLessThanOrEqual(120);
    }
  });

  it("W1-S0-05 every payment has a receipt and the receipt amounts match", () => {
    const receipts = items("receipts");
    expect(receipts).toHaveLength(pays.length);
    const byPayment = new Map(receipts.map((r) => [r.payment_id, r]));
    for (const p of pays) {
      expect(byPayment.get(p.id)?.amount_paise).toBe(p.amount_paise);
      expect(byPayment.get(p.id)?.number).toBe(p.receipt_number);
    }
  });

  it("W1-S0-05 late fees are 2% monthly after 10 days of the outstanding principal, as separate invoices of kind late_fee", () => {
    const late = items("invoices").filter((i) => i.kind === "late_fee");
    expect(late.length).toBeGreaterThan(40);
    const regular = items("invoices").filter((i) => i.kind === "regular");
    const inArrears = new Set(items("units").filter((u) => u.outstanding_paise > 0).map((u) => u.id));
    for (const l of late) {
      expect(l.lines).toHaveLength(1);
      expect(l.lines[0].charge_head_code).toBe("LATE_FEE");
      expect(l.issue_date).toBe(l.due_date);
      const mine = regular.filter((r) => r.unit_id === l.unit_id && r.due_date < l.issue_date);
      // The principal is what the invoice still owed that day, so a fee is never more than 2% of the invoice total.
      expect(mine.some((r) => r.total_paise * 200 >= l.total_paise * 10000), `${l.number}`).toBe(true);
      // A unit that is not in arrears paid its invoice in full, so its one fee is exactly 2% of the invoice.
      if (!inArrears.has(l.unit_id)) expect(mine.some((r) => r.total_paise * 200 === l.total_paise * 10000), `${l.number}`).toBe(true);
    }
  });

  it("W1-S0-05 a few credit notes waive late fees: 5 late fee invoices are cancelled with CN numbers in the journal", () => {
    expect(items("invoices").filter((i) => i.status === "cancelled")).toHaveLength(5);
    const cn = items("journal-entries").filter((e) => e.posting_rule === "P-04");
    expect(cn).toHaveLength(5);
    for (const e of cn) expect(e.memo).toMatch(/^Credit note CN\/\d{4}-\d{2}\/\d{6} against INV\//);
  });

  it("W1-S0-05 two unidentified bank credits wait in suspense and one was identified later (P-18 and P-19)", () => {
    const lines = items("statement-lines");
    expect(lines.filter((l) => l.status === "suspense")).toHaveLength(2);
    expect(lines.filter((l) => l.status === "identified")).toHaveLength(1);
    expect(items("journal-entries").filter((e) => e.posting_rule === "P-18")).toHaveLength(3);
    expect(items("journal-entries").filter((e) => e.posting_rule === "P-19")).toHaveLength(1);
  });
});

describe("W1-S0-05 the books reconcile (posting-rules.md invariants)", () => {
  it("W1-S0-05 every invariant passes on the generated data", () => {
    expect(data.problems).toEqual([]);
  });

  it("W1-S0-05 every journal entry balances, uses only posting rules of the table, and carries the dimensions the chart requires", () => {
    const allowed = new Set(["P-01", "P-02", "P-04", "P-10", "P-11", "P-12", "P-14", "P-15", "P-16", "P-17", "P-18", "P-19", "P-20", "P-30", "P-31"]);
    for (const e of items("journal-entries")) {
      expect(allowed.has(e.posting_rule), e.posting_rule).toBe(true);
      const d = e.lines.reduce((n: number, l: any) => n + l.debit_paise, 0);
      const c = e.lines.reduce((n: number, l: any) => n + l.credit_paise, 0);
      expect(d).toBe(c);
      for (const l of e.lines) {
        expect(Number(l.debit_paise > 0) + Number(l.credit_paise > 0)).toBe(1);
        if (l.account_code === "1201" || l.account_code === "2101") expect(l.unit_no).toBeDefined();
        if (l.account_code === "2301") expect(l.vendor_name).toBeDefined();
      }
    }
  });

  it("W1-S0-05 the receivable of every unit equals what its invoices still owe, and units show it as outstanding_paise", () => {
    const owed = new Map<string, number>();
    for (const i of items("invoices")) owed.set(i.unit_id, (owed.get(i.unit_id) ?? 0) + i.outstanding_paise);
    for (const u of items("units")) expect(u.outstanding_paise).toBe(owed.get(u.id) ?? 0);
  });

  it("W1-S0-05 the accounts file balances: debits equal credits across the chart, 3901 is zero and the bank never went negative", () => {
    const acc = new Map(items("accounts").map((a) => [a.code, a]));
    expect(acc.get("3901")?.balance_paise).toBe(0);
    expect(acc.get("1101")?.balance_paise).toBeGreaterThan(0);
    expect(acc.get("1902")?.balance_paise).toBeGreaterThanOrEqual(0);
    expect(data.minBankBalance).toBeGreaterThanOrEqual(0);
  });

  it("W1-S0-05 all money is an integer number of paise, never a float", () => {
    const seen = JSON.stringify(data.files);
    expect(seen).not.toMatch(/_paise":-?\d+\.\d/);
    for (const name of FILES) for (const [where, value] of paiseValues(data.files[name])) expect(Number.isSafeInteger(value), `${name}${where}`).toBe(true);
  });
});

describe("W1-S0-05 expenses, tickets, notices and polls", () => {
  it("W1-S0-05 five vendors bill every month; bills older than the as-of month are paid and the latest bills are approved and payable", () => {
    expect(items("vendors")).toHaveLength(5);
    const ex = items("expenses");
    expect(ex).toHaveLength(60);
    expect(ex.filter((e) => e.status === "paid").length).toBe(55);
    expect(ex.filter((e) => e.status === "approved").length).toBe(5);
    for (const e of ex) {
      expect(e.tds_paise).toBe(0);
      expect(e.net_payable_paise).toBe(e.gross_paise);
    }
    const payable = items("vendors").reduce((n, v) => n + v.payable_paise, 0);
    expect(payable).toBe(ex.filter((e) => e.status === "approved").reduce((n, e) => n + e.gross_paise, 0));
  });

  it("W1-S0-05 tickets cover all 8 states and all 8 categories of HLP-02, with their SLA fields", () => {
    const t = items("tickets");
    expect(t.length).toBeGreaterThanOrEqual(60);
    expect(new Set(t.map((x) => x.status))).toEqual(new Set(["new", "assigned", "in_progress", "waiting", "resolved", "closed", "reopened", "cancelled"]));
    expect(items("ticket-categories").map((c) => c.name).sort()).toEqual(["Electrical", "Housekeeping", "Lift", "Noise", "Others", "Parking", "Plumbing", "Security"]);
    for (const x of t.filter((y) => y.status === "resolved" || y.status === "closed")) expect(x.resolved_at).toBeDefined();
  });

  it("W1-S0-05 there are notices in several states and two polls (one open, one closed)", () => {
    expect(items("notices").length).toBeGreaterThanOrEqual(8);
    expect(new Set(items("notices").map((n) => n.status)).size).toBeGreaterThanOrEqual(3);
    expect(items("polls").map((p) => p.status).sort()).toEqual(["closed", "open"]);
    for (const n of items("notices")) expect(n.audience).toEqual({ all: true });
  });
});

describe("W1-S0-05 the data fits the contract and stays inside one society", () => {
  it("W1-S0-05 every record of every file validates against its schema in docs/04-specs/api/openapi.yaml", () => {
    const bad: string[] = [];
    for (const name of FILES) {
      const schema = contract.components.schemas[SCHEMA_OF[name] as string];
      expect(schema, name).toBeDefined();
      for (const [i, record] of (data.files[name] as unknown[]).entries()) {
        const found = schemaProblems(schema, record);
        if (found.length) bad.push(`${name}[${i}]: ${found[0]}`);
        if (bad.length > 12) break;
      }
    }
    expect(bad).toEqual([]);
  });

  it("W1-S0-05 every reference resolves inside the society: payments, receipts, allocations, memberships, expenses", () => {
    const ids = (n: string) => new Set(items(n).map((x) => x.id));
    const units = ids("units");
    const people = ids("people");
    const invoices = ids("invoices");
    const payments = ids("payments");
    const vendors = ids("vendors");
    for (const m of items("memberships")) expect(units.has(m.unit_id) && people.has(m.person_id)).toBe(true);
    for (const p of items("payments")) {
      expect(units.has(p.unit_id)).toBe(true);
      for (const a of p.allocations) expect(invoices.has(a.invoice_id)).toBe(true);
    }
    for (const r of items("receipts")) expect(payments.has(r.payment_id)).toBe(true);
    for (const e of items("expenses")) expect(vendors.has(e.vendor_id)).toBe(true);
    for (const i of items("invoices")) expect(units.has(i.unit_id)).toBe(true);
    expect(units.size).toBe(200);
  });

  it("W1-S0-05 two societies generated side by side share no id", () => {
    const other = generateDataset(SMALL_RWA, SEED);
    const mine = new Set(Object.values(data.files).flat().map((x: any) => x.id).filter(Boolean));
    const theirs = Object.values(other.files).flat().map((x: any) => x.id).filter(Boolean);
    expect(theirs.length).toBeGreaterThan(100);
    expect(theirs.filter((id) => mine.has(id))).toEqual([]);
    expect(other.society_id).not.toBe(data.society_id);
  });
});

describe("W1-S0-05 determinism", () => {
  it("W1-S0-05 the same seed gives byte-identical files and a different seed gives different data", () => {
    const again = generateDataset(SUNRISE, SEED);
    for (const name of FILES) expect(JSON.stringify(again.files[name])).toBe(JSON.stringify(data.files[name]));
    expect(JSON.stringify(generateDataset(SUNRISE, SEED + 1).files["people"])).not.toBe(JSON.stringify(data.files["people"]));
  });

  it("W1-S0-05 review: the seed also changes the money and the dates, not only the names", () => {
    const other = generateDataset(SUNRISE, SEED + 1);
    for (const name of ["invoices", "payments", "journal-entries", "tickets"]) expect(JSON.stringify(other.files[name]), name).not.toBe(JSON.stringify(data.files[name]));
  });
});

describe("W1-S0-05 the other two shapes of the spec can be built in memory and reconcile", () => {
  it("W1-S0-05 the 60-unit society has 60 units, 720 regular invoices and passes every invariant", () => {
    const s = generateDataset(SMALL_RWA, SEED);
    expect((s.files["units"] as unknown[]).length).toBe(60);
    expect((s.files["invoices"] as any[]).filter((i) => i.kind === "regular")).toHaveLength(720);
    expect(s.problems).toEqual([]);
  });

  it("W1-S0-05 the 504-unit society has 504 units and passes every invariant", () => {
    const s = generateDataset(LARGE_BLOCKS, SEED);
    expect((s.files["units"] as unknown[]).length).toBe(504);
    expect((s.files["invoices"] as any[]).filter((i) => i.kind === "regular")).toHaveLength(504 * 12);
    expect(s.problems).toEqual([]);
  });
});
