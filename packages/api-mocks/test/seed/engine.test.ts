// Replays the worked examples of docs/04-specs/accounting/calculation-rules.md and posting-rules.md through the generator's engine
// BEFORE any demo data is built. If an example disagrees with the engine, the engine is wrong: the examples are never changed.
import { describe, expect, it } from "vitest";

import { allocate, type OpenLine } from "../../seed/allocation.ts";
import { Books } from "../../seed/books.ts";
import { dayOf, iso } from "../../seed/calendar.ts";
import { componentAmount } from "../../seed/calc.ts";
import { Fraction, roundHalfUp } from "../../seed/fraction.ts";
import { chargeDays, percentFee } from "../../seed/lateFee.ts";
import { Ledger } from "../../seed/ledger.ts";

const rs = (n: number): number => n * 100; // rupees to paise

describe("W1-S0-05 calculation-rules.md example 3.1: per-unit rate with a multiplier and rupee rounding", () => {
  it("W1-S0-05 example 3.1: rate 300 paise per sq ft, 1,125 sq ft, vacant 50% multiplier, rounded to the rupee is Rs 1,688", () => {
    const c = { rate: 300, basis: "area" as const, rounding: "rupee" as const };
    expect(componentAmount(c, 112500n, [5000])).toBe(168800);
  });

  it("W1-S0-05 example 3.1 without the vacancy multiplier is Rs 3,375", () => {
    expect(componentAmount({ rate: 300, basis: "area", rounding: "rupee" }, 112500n, [])).toBe(337500);
  });

  it("W1-S0-05 the demo policy gives the invoice amounts of posting example 1: Rs 3,000, Rs 3,750 and Rs 4,500", () => {
    const c = { rate: 300, basis: "area" as const, rounding: "paisa" as const };
    expect([100000n, 125000n, 150000n].map((a) => componentAmount(c, a, []))).toEqual([rs(3000), rs(3750), rs(4500)]);
  });

  it("W1-S0-05 a flat component is the rate itself, and min and max clamp the result", () => {
    expect(componentAmount({ rate: 50000, basis: "flat", rounding: "paisa" }, 0n, [])).toBe(50000);
    expect(componentAmount({ rate: 300, basis: "area", rounding: "paisa", minPaise: 400000 }, 100000n, [])).toBe(400000);
    expect(componentAmount({ rate: 300, basis: "area", rounding: "paisa", maxPaise: 200000 }, 100000n, [])).toBe(200000);
  });

  it("W1-S0-05 rounding is one step on exact fractions: 2.5 paise rounds up, 2.4 rounds down", () => {
    expect(roundHalfUp(new Fraction(5n, 2n), 1n)).toBe(3n);
    expect(roundHalfUp(new Fraction(12n, 5n), 1n)).toBe(2n);
  });
});

describe("W1-S0-05 calculation-rules.md section 6: settlement order", () => {
  const novInvoiceLines: OpenLine[] = [
    { invoiceId: "nov", lineId: "nov-maint", chargeHeadCode: "MAINTENANCE", rank: 3, dueDay: dayOf(2026, 11, 20), issueDay: dayOf(2026, 11, 5), outstanding: rs(4500) },
    { invoiceId: "nov", lineId: "nov-sink", chargeHeadCode: "SINKING_FUND", rank: 4, dueDay: dayOf(2026, 11, 20), issueDay: dayOf(2026, 11, 5), outstanding: rs(500) },
  ];
  const lateFee: OpenLine = { invoiceId: "late", lineId: "late-1", chargeHeadCode: "LATE_FEE", rank: 1, dueDay: dayOf(2026, 11, 30), issueDay: dayOf(2026, 11, 30), outstanding: rs(100) };

  it("W1-S0-05 example 6.1: Rs 4,800 pays the November invoice first: maintenance Rs 4,500 in full, sinking fund Rs 300 of Rs 500", () => {
    const result = allocate(rs(4800), [lateFee, ...novInvoiceLines]);
    expect(result.allocations.map((a) => [a.lineId, a.amount])).toEqual([["nov-maint", rs(4500)], ["nov-sink", rs(300)]]);
    expect(result.advance).toBe(0);
    expect(result.allocations.every((a) => a.rule === "default_v1")).toBe(true);
  });

  it("W1-S0-05 example 6.1: what remains is sinking fund Rs 200 and the late fee Rs 100", () => {
    const first = allocate(rs(4800), [lateFee, ...novInvoiceLines]);
    const left = [lateFee, ...novInvoiceLines].map((l) => ({ ...l, outstanding: l.outstanding - (first.allocations.find((a) => a.lineId === l.lineId)?.amount ?? 0) })).filter((l) => l.outstanding > 0);
    expect(left.map((l) => [l.lineId, l.outstanding])).toEqual([["late-1", rs(100)], ["nov-sink", rs(200)]]);
  });

  it("W1-S0-05 within one invoice the late fee line is paid before arrears, maintenance and fund lines", () => {
    const lines: OpenLine[] = [
      { invoiceId: "i", lineId: "fund", chargeHeadCode: "SINKING_FUND", rank: 4, dueDay: 10, issueDay: 1, outstanding: 100 },
      { invoiceId: "i", lineId: "maint", chargeHeadCode: "MAINTENANCE", rank: 3, dueDay: 10, issueDay: 1, outstanding: 100 },
      { invoiceId: "i", lineId: "late", chargeHeadCode: "LATE_FEE", rank: 1, dueDay: 10, issueDay: 1, outstanding: 100 },
    ];
    expect(allocate(250, lines).allocations.map((a) => [a.lineId, a.amount])).toEqual([["late", 100], ["maint", 100], ["fund", 50]]);
  });

  it("W1-S0-05 example 6.2: Rs 2,000 with nothing owed is an advance; the next invoice of Rs 4,250 takes it and Rs 2,250 stays outstanding", () => {
    expect(allocate(rs(2000), [])).toEqual({ allocations: [], advance: rs(2000) });
    const next: OpenLine[] = [
      { invoiceId: "dec", lineId: "dec-maint", chargeHeadCode: "MAINTENANCE", rank: 3, dueDay: 1, issueDay: 1, outstanding: rs(3750) },
      { invoiceId: "dec", lineId: "dec-sink", chargeHeadCode: "SINKING_FUND", rank: 4, dueDay: 1, issueDay: 1, outstanding: rs(500) },
    ];
    const applied = allocate(rs(2000), next);
    expect(applied.allocations.reduce((n, a) => n + a.amount, 0)).toBe(rs(2000));
    expect(rs(4250) - applied.allocations.reduce((n, a) => n + a.amount, 0)).toBe(rs(2250));
  });

  it("W1-S0-05 a payer who names an invoice has it paid first, with the rule payer_named", () => {
    const lines: OpenLine[] = [
      { invoiceId: "old", lineId: "old-1", chargeHeadCode: "MAINTENANCE", rank: 3, dueDay: 5, issueDay: 1, outstanding: 100 },
      { invoiceId: "new", lineId: "new-1", chargeHeadCode: "MAINTENANCE", rank: 3, dueDay: 50, issueDay: 40, outstanding: 100 },
    ];
    const r = allocate(100, lines, new Set(["new"]));
    expect(r.allocations).toEqual([{ invoiceId: "new", lineId: "new-1", amount: 100, rule: "payer_named" }]);
  });

  it("W1-S0-05 never allocates more than the money or more than a line owes", () => {
    const r = allocate(1_000_000, novInvoiceLines);
    expect(r.allocations.reduce((n, a) => n + a.amount, 0)).toBe(rs(5000));
    expect(r.advance).toBe(1_000_000 - rs(5000));
  });
});

describe("W1-S0-05 calculation-rules.md section 7: late fees", () => {
  const due = dayOf(2026, 11, 20);

  it("W1-S0-05 example 7.1: with a 10 day grace the first charge date is 30 November and the next 30 December", () => {
    expect(chargeDays(due, 10, dayOf(2026, 12, 31)).map(iso)).toEqual(["2026-11-30", "2026-12-30"]);
    expect(chargeDays(due, 10, dayOf(2026, 11, 29))).toEqual([]);
  });

  it("W1-S0-05 example 7.1: 2% of Rs 5,000 is Rs 100 each month", () => {
    expect(percentFee(rs(5000), 200)).toBe(rs(100));
  });

  it("W1-S0-05 example 7.1: after Rs 1,000 is paid on 10 December the fee on 30 December is 2% of Rs 4,000 = Rs 80", () => {
    expect(percentFee(rs(4000), 200)).toBe(rs(80));
  });

  it("W1-S0-05 the fee rounds half up on exact fractions", () => {
    expect(percentFee(25, 200)).toBe(1); // 0.5 paisa rounds up
    expect(percentFee(24, 200)).toBe(0);
  });
});

describe("W1-S0-05 posting-rules.md worked examples 1 to 5 (the Demo Nest society: A-101, A-102, A-103)", () => {
  const nov5 = dayOf(2026, 11, 5);
  const due = dayOf(2026, 11, 20);
  const make = () => {
    const books = new Books();
    const issue = (unitId: string, maint: number, day = nov5, dueDay = due) =>
      books.issueInvoice({
        day,
        kind: "regular",
        unitId,
        unitNo: unitId,
        dueDay,
        lines: [
          { chargeHeadCode: "MAINTENANCE", description: "Maintenance", account: "4101", rank: 3, amount: maint },
          { chargeHeadCode: "SINKING_FUND", description: "Sinking fund", account: "3201", rank: 4, amount: rs(500) },
        ],
        postedBy: "System",
      });
    return { books, issue };
  };

  it("W1-S0-05 example 1: the billing run posts Dr 1201 per unit Rs 3,500, 4,250 and 5,000; Cr 4101 Rs 11,250 and 3201 Rs 1,500; total Rs 12,750", () => {
    const { books, issue } = make();
    issue("A-101", rs(3000));
    issue("A-102", rs(3750));
    issue("A-103", rs(4500));
    const l = books.ledger;
    expect(["A-101", "A-102", "A-103"].map((u) => l.balance("1201", { unitId: u }))).toEqual([rs(3500), rs(4250), rs(5000)]);
    expect(-l.balance("4101")).toBe(rs(11250));
    expect(-l.balance("3201")).toBe(rs(1500));
    expect(l.totalDebits()).toBe(rs(12750));
    expect(l.totalCredits()).toBe(rs(12750));
  });

  it("W1-S0-05 example 2: A-101 pays Rs 3,500 by gateway UPI: P-10, P-14, then P-16 settlement; A-101 owes nothing and 1902 is zero", () => {
    const { books, issue } = make();
    issue("A-101", rs(3000));
    const payment = books.receivePayment({ day: dayOf(2026, 11, 5), unitId: "A-101", unitNo: "A-101", amount: rs(3500), channel: "gateway", postedBy: "System" });
    expect(payment.allocations.reduce((n, a) => n + a.amount, 0)).toBe(rs(3500));
    expect(books.ledger.balance("1902")).toBe(rs(3500));
    expect(books.ledger.balance("2101", { unitId: "A-101" })).toBe(0);
    books.settleGateway(dayOf(2026, 11, 6), 0);
    expect(books.ledger.balance("1902")).toBe(0);
    expect(books.ledger.balance("1101")).toBe(rs(3500));
    expect(books.ledger.balance("1201", { unitId: "A-101" })).toBe(0);
    expect(books.ledger.entries.map((e) => e.rule)).toEqual(["P-01", "P-10", "P-14", "P-16"]);
  });

  it("W1-S0-05 example 2 (card variant): a 2% fee plus 18% GST on the fee is Rs 82.60; the bank gets Rs 3,417.40, 5301 is debited Rs 82.60, 1902 credited Rs 3,500", () => {
    const { books, issue } = make();
    issue("A-101", rs(3000));
    books.receivePayment({ day: dayOf(2026, 11, 5), unitId: "A-101", unitNo: "A-101", amount: rs(3500), channel: "gateway", postedBy: "System" });
    const fee = 3500_00 * 200 / 10000 + (3500_00 * 200 / 10000) * 1800 / 10000; // 7,000 + 1,260 paise, exact in integers
    expect(fee).toBe(8260);
    books.settleGateway(dayOf(2026, 11, 6), fee);
    expect(books.ledger.balance("1101")).toBe(rs(3500) - 8260);
    expect(books.ledger.balance("5301")).toBe(8260);
    expect(books.ledger.balance("1902")).toBe(0);
  });

  it("W1-S0-05 example 3: A-102 transfers Rs 5,000 by NEFT for Rs 4,250 due: P-11 then P-14, Rs 750 stays as an advance, and December's invoice applies it (P-15)", () => {
    const { books, issue } = make();
    issue("A-102", rs(3750));
    const payment = books.receivePayment({ day: dayOf(2026, 11, 8), unitId: "A-102", unitNo: "A-102", amount: rs(5000), channel: "bank", postedBy: "Treasurer" });
    expect(payment.allocations.reduce((n, a) => n + a.amount, 0)).toBe(rs(4250));
    expect(payment.unallocated).toBe(rs(750));
    expect(books.ledger.balance("1201", { unitId: "A-102" })).toBe(0);
    expect(-books.ledger.balance("2101", { unitId: "A-102" })).toBe(rs(750));
    const dec = issue("A-102", rs(3750), dayOf(2026, 12, 5), dayOf(2026, 12, 20));
    expect(books.ledger.balance("2101", { unitId: "A-102" })).toBe(0); // the advance is fully applied (not "-balance": that would be -0)
    expect(dec.outstanding()).toBe(rs(4250) - rs(750));
    expect(books.ledger.entries.map((e) => e.rule)).toEqual(["P-01", "P-11", "P-14", "P-01", "P-15"]);
  });

  it("W1-S0-05 example 4: A-103 does not pay; the 2% late fee of Rs 100 on 30 November is Dr 1201 and Cr 4106, and A-103 owes Rs 5,100 across two invoices", () => {
    const { books, issue } = make();
    const inv = issue("A-103", rs(4500));
    const fee = percentFee(inv.outstandingPrincipalOn(dayOf(2026, 11, 30)), 200);
    expect(fee).toBe(rs(100));
    const late = books.issueInvoice({ day: dayOf(2026, 11, 30), kind: "late_fee", unitId: "A-103", unitNo: "A-103", dueDay: dayOf(2026, 11, 30), lines: [{ chargeHeadCode: "LATE_FEE", description: "Late payment charge", account: "4106", rank: 1, amount: fee }], postedBy: "System" });
    expect(books.ledger.balance("4106")).toBe(-rs(100));
    expect(books.ledger.balance("1201", { unitId: "A-103" })).toBe(rs(5100));
    expect(inv.outstanding() + late.outstanding()).toBe(rs(5100));
    expect(books.ledger.entries.map((e) => e.rule)).toEqual(["P-01", "P-02"]);
  });

  it("W1-S0-05 example 5: an unidentified Rs 1,000 credit (P-18) is identified as A-103 (P-19) and allocated oldest first; A-103 then owes Rs 4,100", () => {
    const { books, issue } = make();
    const inv = issue("A-103", rs(4500));
    const late = books.issueInvoice({ day: dayOf(2026, 11, 30), kind: "late_fee", unitId: "A-103", unitNo: "A-103", dueDay: dayOf(2026, 11, 30), lines: [{ chargeHeadCode: "LATE_FEE", description: "Late payment charge", account: "4106", rank: 1, amount: rs(100) }], postedBy: "System" });
    books.suspenseCredit(dayOf(2026, 12, 2), rs(1000), "Treasurer");
    expect(books.ledger.balance("2601")).toBe(-rs(1000));
    const payment = books.identifySuspense(dayOf(2026, 12, 3), rs(1000), { unitId: "A-103", unitNo: "A-103", postedBy: "Treasurer" });
    expect(books.ledger.balance("2601")).toBe(0);
    expect(payment.allocations).toHaveLength(1);
    expect(payment.allocations[0]?.lineId).toBe(inv.lines[0]?.id); // the November maintenance line first
    expect(inv.outstanding() + late.outstanding()).toBe(rs(4100));
    expect(books.ledger.balance("1201", { unitId: "A-103" })).toBe(rs(4100));
    expect(books.ledger.entries.map((e) => e.rule)).toEqual(["P-01", "P-02", "P-18", "P-19", "P-14"]);
  });
});

describe("W1-S0-05 posting-rules.md: rules that apply to every posting", () => {
  it("W1-S0-05 an unbalanced entry is refused", () => {
    const ledger = new Ledger();
    expect(() => ledger.post({ day: 1, rule: "P-01", sourceType: "invoice", sourceId: "x", memo: "m", postedBy: "System", lines: [{ account: "1201", unitId: "u", debit: 100, credit: 0 }, { account: "4101", debit: 0, credit: 99 }] })).toThrow(/balance/i);
  });

  it("W1-S0-05 a line has exactly one of debit or credit, never both and never neither", () => {
    const ledger = new Ledger();
    const bad = (debit: number, credit: number) => () => ledger.post({ day: 1, rule: "P-17", sourceType: "payment", sourceId: "x", memo: "m", postedBy: "System", lines: [{ account: "1101", debit, credit }, { account: "1150", debit: credit, credit: debit }] });
    expect(bad(100, 100)).toThrow();
    expect(bad(0, 0)).toThrow();
  });

  it("W1-S0-05 lines on 1201 and 2101 need a unit and lines on 2301 need a vendor", () => {
    const ledger = new Ledger();
    const post = (lines: Array<{ account: string; debit: number; credit: number; unitId?: string; vendorId?: string }>) => ledger.post({ day: 1, rule: "P-30", sourceType: "expense", sourceId: "x", memo: "m", postedBy: "System", lines });
    expect(() => post([{ account: "1201", debit: 100, credit: 0 }, { account: "4101", debit: 0, credit: 100 }])).toThrow(/unit/i);
    expect(() => post([{ account: "5101", debit: 100, credit: 0 }, { account: "2301", debit: 0, credit: 100 }])).toThrow(/vendor/i);
  });

  it("W1-S0-05 an event that is not in the posting rules table is refused", () => {
    const ledger = new Ledger();
    expect(() => ledger.post({ day: 1, rule: "P-77", sourceType: "manual", sourceId: "x", memo: "m", postedBy: "System", lines: [{ account: "1101", debit: 1, credit: 0 }, { account: "1150", debit: 0, credit: 1 }] })).toThrow(/rule/i);
  });

  it("W1-S0-05 posted entries are numbered in order and never change", () => {
    const books = new Books();
    books.openingBalances(dayOf(2025, 11, 30), { bank: rs(100000), cash: 0 }, "Treasurer", "Secretary");
    expect(books.ledger.entries.map((e) => e.seq)).toEqual([1, 2]);
    expect(books.ledger.entries.map((e) => e.rule)).toEqual(["P-20", "P-20"]);
    expect(books.ledger.balance("3901")).toBe(0);
    expect(-books.ledger.balance("3101")).toBe(rs(100000));
  });
});
