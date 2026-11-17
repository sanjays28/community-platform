// The twelve months of history of a demo society, played day by day through the engine (books.ts): monthly billing runs, payments by
// a realistic mix of channels, late fees, gateway settlements, cash deposits, vendor bills, a few credit notes and bank credits that
// wait in suspense. Amounts come only from the policy. Every choice that the specs leave open is a "demo choice, not a business rule"
// and is listed in packages/api-mocks/fixtures/README.md.
import { Books, type Invoice, type Payment } from "./books.ts";
import { addDays, civil, dayOf, endOfMonth, type Day } from "./calendar.ts";
import { componentAmount } from "./calc.ts";
import { fakeEmail, fakeGstin, fakePan, fakePhone, fakeUtr } from "./fiction.ts";
import { hundredths, rupees } from "./format.ts";
import { uuid } from "./ids.ts";
import { chargeDays, percentFee } from "./lateFee.ts";
import { Rng } from "./rng.ts";
import type { BuiltSociety, Unit } from "./society.ts";

export const OPENING_DAY = dayOf(2025, 11, 30);
export const START = dayOf(2025, 12, 1);
export const AS_OF = dayOf(2026, 11, 30);
export const MONTHS = 12;
const ISSUE_DAY = 5;
const DUE_DAYS = 15;
const GRACE_DAYS = 10;
const LATE_RATE_BP = 200;
export const MIN_OUTSTANDING = 10000; // Rs 100: no late fee below this (calculation-rules.md section 7)

export interface Run {
  id: string;
  index: number;
  periodStart: Day;
  periodEnd: Day;
  issueDay: Day;
  dueDay: Day;
  total: number;
  unitCount: number;
  createdDay: Day;
  approvedDay: Day;
}

export interface StatementLineRec {
  id: string;
  day: Day;
  amount: number;
  narration: string;
  utr: string;
  unitNo?: string;
  payerName: string;
  status: "matched" | "suspense" | "identified";
  paymentId?: string;
}

export interface PaymentMeta {
  channel: "gateway" | "bank" | "cash";
  method: "upi" | "neft" | "imps" | "cash";
  verification: "gateway_signature" | "statement_auto" | "statement_manual" | "officer";
  verifiedBy: string;
  statementLineId?: string;
}

export interface VendorRec {
  id: string;
  name: string;
  category: string;
  account: string;
  phone: string;
  email: string;
  pan: string;
  gstin: string;
}

export interface ExpenseRec {
  id: string;
  vendorId: string;
  vendorName: string;
  account: string;
  billDay: Day;
  approveDay: Day;
  payDay: Day | undefined;
  gross: number;
  billNo: string;
  levels: number;
}

export interface Simulation {
  books: Books;
  runs: Run[];
  runOf: Map<string, string>;
  statementLines: StatementLineRec[];
  paymentMeta: Map<string, PaymentMeta>;
  vendors: VendorRec[];
  expenses: ExpenseRec[];
  defaulters: Set<string>;
  creditedInvoices: Set<string>;
  minBankBalance: number;
  openingBank: number;
  unitAmounts: Map<string, { maintenance: number; sinking: number }>;
}

interface PayJob {
  unit: Unit;
  month: number;
  channel: "gateway" | "bank" | "cash";
  overpay: boolean;
}

const VENDORS: ReadonlyArray<{ name: string; category: string; account: string; pct: number; spread: number }> = [
  { name: "Demo Guard Services", category: "security", account: "5101", pct: 33, spread: 0 },
  { name: "Demo Cleaning Services", category: "housekeeping", account: "5102", pct: 18, spread: 0 },
  { name: "Demo Lift Care", category: "lift", account: "5104", pct: 7, spread: 0 },
  { name: "Demo Electricity Board", category: "electricity", account: "5108", pct: 13, spread: 4 },
  { name: "Demo Water Tankers", category: "water", account: "5107", pct: 9, spread: 4 },
];

const monthIndex = (day: Day): number => {
  const [y, m] = civil(day);
  return y * 12 + (m - 1) - (2025 * 12 + 11);
};

export function simulate(built: BuiltSociety, seed: number): Simulation {
  const rng = new Rng((seed ^ 0x9e3779b9) >>> 0);
  const ns = built.shape.slug;
  const { policy } = built.shape;
  const books = new Books(ns);
  const treasurer = built.officers.treasurer.full_name;
  const president = built.officers.president.full_name;
  const secretary = built.officers.secretary.full_name;

  // Amounts from the policy, never random per invoice.
  const unitAmounts = new Map<string, { maintenance: number; sinking: number }>();
  let monthlyMaintenance = 0;
  for (const u of built.units) {
    const maintenance = componentAmount({ rate: policy.rate, basis: policy.basis === "area" ? "area" : "flat", rounding: "paisa" }, hundredths(u.carpet_area_sqft ?? "0"), []);
    unitAmounts.set(u.id, { maintenance, sinking: policy.sinking });
    monthlyMaintenance += maintenance;
  }
  const openingBank = Number((BigInt(monthlyMaintenance) * 2n / 1_000_000n) * 1_000_000n);
  books.openingBalances(OPENING_DAY, { bank: openingBank, cash: 0 }, treasurer, president);

  // Who behaves how: 10% of units stop paying (arrears of 2 to 4 months), a few overpay once, and a few pay late some months.
  const order = built.units.map((_, i) => i);
  for (let i = order.length - 1; i > 0; i--) {
    const j = rng.int(i + 1);
    [order[i], order[j]] = [order[j] as number, order[i] as number];
  }
  const defaulterCount = Math.floor(built.units.length / 10);
  const defaulterFrom = new Map<string, number>();
  const defaulters = new Set<string>();
  for (const idx of order.slice(0, defaulterCount)) {
    const unit = built.units[idx] as Unit;
    defaulterFrom.set(unit.id, MONTHS - (2 + rng.int(3)));
    defaulters.add(unit.id);
  }
  const advanceUnits = order.slice(defaulterCount, defaulterCount + Math.min(4, Math.floor(built.units.length / 15))).map((i) => (built.units[i] as Unit).id);
  const advanceMonths = [3, 5, 7, 9];

  const jobs = new Map<Day, PayJob[]>();
  const addJob = (day: Day, job: PayJob): void => {
    const list = jobs.get(day) ?? [];
    list.push(job);
    jobs.set(day, list);
  };
  for (let month = 0; month < MONTHS; month++) {
    const monthStart = dayOf(2025 + Math.floor((11 + month) / 12), ((11 + month) % 12) + 1, 1);
    const issue = addDays(monthStart, ISSUE_DAY - 1);
    const due = addDays(issue, DUE_DAYS);
    for (const unit of built.units) {
      const from = defaulterFrom.get(unit.id);
      if (from !== undefined && month >= from) continue; // unpaid: arrears
      const roll = rng.int(90);
      let channel: PayJob["channel"] = roll < 60 ? "gateway" : roll < 80 ? "bank" : "cash";
      const overpay = advanceUnits.indexOf(unit.id) >= 0 && advanceMonths[advanceUnits.indexOf(unit.id) % 4] === month;
      if (overpay) channel = "bank";
      const late = month < MONTHS - 1 && rng.chance(12) && !overpay;
      const payDay = late ? addDays(due, GRACE_DAYS + 1 + rng.int(15)) : addDays(issue, 1 + rng.int(DUE_DAYS - 1));
      if (payDay <= AS_OF) addJob(payDay, { unit, month, channel, overpay });
    }
  }

  const runs: Run[] = [];
  const runOf = new Map<string, string>();
  const statementLines: StatementLineRec[] = [];
  const paymentMeta = new Map<string, PaymentMeta>();
  const lateCharges = new Map<Day, Invoice[]>();
  const creditedInvoices = new Set<string>();
  let utrCounter = 0;
  let lineCounter = 0;
  let minBank = openingBank;

  // Vendors and their monthly bills (one per vendor per month; percentages of the month's maintenance, in whole rupees).
  const vendors: VendorRec[] = VENDORS.map((v, i) => ({ id: uuid("vendor", i, ns), name: v.name, category: v.category, account: v.account, phone: fakePhone(5000 + i), email: fakeEmail(v.name, 5000 + i), pan: fakePan(i + 1), gstin: fakeGstin(i + 1) }));
  const expenses: ExpenseRec[] = [];
  for (let month = 0; month < MONTHS; month++) {
    const monthStart = dayOf(2025 + Math.floor((11 + month) / 12), ((11 + month) % 12) + 1, 1);
    const billDay = addDays(monthStart, 24);
    VENDORS.forEach((v, i) => {
      const pct = v.pct + (v.spread > 0 ? rng.int(v.spread) : 0);
      const gross = Number((BigInt(monthlyMaintenance) * BigInt(pct)) / 1_000_000n) * 10_000;
      const approveDay = addDays(billDay, 1);
      const payDay = addDays(approveDay, 8);
      const vendor = vendors[i] as VendorRec;
      expenses.push({ id: uuid("expense", expenses.length, ns), vendorId: vendor.id, vendorName: vendor.name, account: v.account, billDay, approveDay, payDay: payDay <= AS_OF ? payDay : undefined, gross, billNo: `BILL-${String(i + 1).padStart(2, "0")}-${String(month + 1).padStart(3, "0")}`, levels: gross <= 10_000_000 ? 1 : 2 });
    });
  }
  const billsApprovedOn = new Map<Day, ExpenseRec[]>();
  const billsPaidOn = new Map<Day, ExpenseRec[]>();
  for (const e of expenses) {
    billsApprovedOn.set(e.approveDay, [...(billsApprovedOn.get(e.approveDay) ?? []), e]);
    if (e.payDay !== undefined) billsPaidOn.set(e.payDay, [...(billsPaidOn.get(e.payDay) ?? []), e]);
  }

  const creditNoteDays = new Set([dayOf(2026, 9, 15), dayOf(2026, 10, 8), dayOf(2026, 10, 22), dayOf(2026, 11, 5), dayOf(2026, 11, 18)]);
  const suspenseDays = new Map<Day, number>([[dayOf(2026, 9, 18), 250000], [dayOf(2026, 10, 2), 350000], [dayOf(2026, 10, 27), 400000]]);
  const identifyDay = dayOf(2026, 10, 4);

  const newStatementLine = (day: Day, amount: number, payerName: string, unitNo: string | undefined, status: StatementLineRec["status"], method: string): StatementLineRec => {
    const utr = fakeUtr(utrCounter++);
    const line: StatementLineRec = { id: uuid("statement-line", lineCounter++, ns), day, amount, utr, payerName, status, narration: `${method.toUpperCase()}/${utr}/${unitNo ?? "UNKNOWN"}/${payerName.toUpperCase()}`, ...(unitNo ? { unitNo } : {}) };
    statementLines.push(line);
    return line;
  };

  for (let day = START; day <= AS_OF; day++) {
    const [, , dom] = civil(day);
    // Billing run on the 5th: one invoice per unit, then the unit's advance (if any) is applied.
    if (dom === ISSUE_DAY) {
      const index = monthIndex(day);
      const due = addDays(day, DUE_DAYS);
      const runId = uuid("run", index, ns);
      let total = 0;
      for (const unit of built.units) {
        const amounts = unitAmounts.get(unit.id) as { maintenance: number; sinking: number };
        const lines = [{ chargeHeadCode: "MAINTENANCE", description: "Maintenance charges", account: "4101", rank: 3, amount: amounts.maintenance, explanation: policy.basis === "area" ? `Maintenance ${rupees(policy.rate)} per sq ft x ${unit.carpet_area_sqft} sq ft = ${rupees(amounts.maintenance)}` : `Maintenance ${rupees(policy.rate)} per flat` }];
        if (amounts.sinking > 0) lines.push({ chargeHeadCode: "SINKING_FUND", description: "Sinking fund", account: "3201", rank: 4, amount: amounts.sinking, explanation: `Sinking fund ${rupees(amounts.sinking)} per flat` });
        const invoice = books.issueInvoice({ day, kind: "regular", unitId: unit.id, unitNo: unit.unit_no, dueDay: due, periodStart: dayOf(...(civil(day).slice(0, 2) as [number, number]), 1), periodEnd: endOfMonth(day), runId, billingPartyName: unit.billing_contact_name ?? "", lines, postedBy: treasurer });
        total += invoice.total();
        runOf.set(invoice.id, runId);
        for (const charge of chargeDays(due, GRACE_DAYS, AS_OF)) lateCharges.set(charge, [...(lateCharges.get(charge) ?? []), invoice]);
      }
      runs.push({ id: runId, index, periodStart: dayOf(...(civil(day).slice(0, 2) as [number, number]), 1), periodEnd: endOfMonth(day), issueDay: day, dueDay: due, total, unitCount: built.units.length, createdDay: addDays(day, -3), approvedDay: addDays(day, -1) });
    }

    // Late fee job at 02:00: 2% a month of the outstanding principal, as a separate invoice.
    for (const invoice of lateCharges.get(day) ?? []) {
      const principal = invoice.outstandingPrincipalOn(day);
      if (principal <= MIN_OUTSTANDING) continue;
      const fee = percentFee(principal, LATE_RATE_BP);
      if (fee <= 0) continue;
      books.issueInvoice({ day, kind: "late_fee", unitId: invoice.unitId, unitNo: invoice.unitNo, dueDay: day, billingPartyName: invoice.args.billingPartyName ?? "", lines: [{ chargeHeadCode: "LATE_FEE", description: "Late payment charge", account: "4106", rank: 1, amount: fee, explanation: `2% of ${rupees(principal)} outstanding on ${invoice.number}` }], postedBy: "System" });
    }

    // Payments of the day.
    for (const job of jobs.get(day) ?? []) {
      let amount = books.unitOutstanding(job.unit.id);
      if (amount <= 0) continue;
      if (job.overpay) amount = Number((BigInt(amount) + 99999n) / 100000n) * 100000; // round up to a whole Rs 1,000, in integers
      const payer = (job.unit.billing_contact_name ?? "").toUpperCase();
      const bankMethod = rng.chance(60) ? "neft" : "imps";
      const meta: PaymentMeta =
        job.channel === "gateway"
          ? { channel: "gateway", method: "upi", verification: "gateway_signature", verifiedBy: "Payment gateway" }
          : job.channel === "bank"
            ? { channel: "bank", method: bankMethod, verification: "statement_auto", verifiedBy: treasurer }
            : { channel: "cash", method: "cash", verification: "officer", verifiedBy: treasurer };
      let line: StatementLineRec | undefined;
      if (job.channel === "bank") {
        line = newStatementLine(day, amount, job.unit.billing_contact_name ?? "", job.unit.unit_no, "matched", bankMethod);
        meta.statementLineId = line.id;
      }
      const payment: Payment = books.receivePayment({ day, hour: 9 + (utrCounter % 9), unitId: job.unit.id, unitNo: job.unit.unit_no, amount, channel: job.channel, postedBy: job.channel === "gateway" ? "Payment gateway" : treasurer });
      paymentMeta.set(payment.id, meta);
      if (line) line.paymentId = payment.id;
      void payer;
    }

    // Gateway settlement the next day, cash deposited on the 28th.
    books.settleGateway(day, 0);
    if (dom === 28) {
      const cash = books.ledger.balance("1150");
      if (cash > 0) books.cashDeposit(day, cash, treasurer);
    }

    // Vendor bills approved (P-30) and paid (P-31).
    for (const e of billsApprovedOn.get(day) ?? []) books.vendorBill({ day, vendorId: e.vendorId, vendorName: e.vendorName, expenseAccount: e.account, gross: e.gross, tds: 0, sourceId: e.id, postedBy: e.levels === 2 ? president : treasurer });
    for (const e of billsPaidOn.get(day) ?? []) books.vendorPaid({ day, vendorId: e.vendorId, vendorName: e.vendorName, amount: e.gross, via: "1101", sourceId: e.id, postedBy: treasurer });

    // A few late fees waived by credit note (P-04), approved by a different officer than the maker.
    if (creditNoteDays.has(day)) {
      const target = books.invoices.find((i) => i.kind === "late_fee" && i.outstanding() > 0 && i.issueDay <= day - 5 && defaulters.has(i.unitId) && !creditedInvoices.has(i.id));
      if (target) {
        const line = target.lines[0];
        if (line) {
          books.creditNote({ day, invoice: target, lineId: line.id, amount: line.outstanding(), postedBy: president });
          creditedInvoices.add(target.id);
        }
      }
    }

    // Bank credits that cannot be matched wait in suspense (P-18); one is identified two days later (P-19).
    const unmatched = suspenseDays.get(day);
    if (unmatched !== undefined) {
      books.suspenseCredit(day, unmatched, treasurer);
      newStatementLine(day, unmatched, "UNKNOWN PAYER", undefined, "suspense", "neft");
    }
    if (day === identifyDay) {
      const target = built.units.find((u) => defaulters.has(u.id) && books.unitOutstanding(u.id) >= 350000);
      const open = statementLines.find((l) => l.status === "suspense" && l.amount === 350000);
      if (target && open) {
        const payment = books.identifySuspense(day, 350000, { unitId: target.id, unitNo: target.unit_no, postedBy: treasurer });
        open.status = "identified";
        open.unitNo = target.unit_no;
        open.paymentId = payment.id;
        open.payerName = target.billing_contact_name ?? "";
        open.narration = `NEFT/${open.utr}/${target.unit_no}/${open.payerName.toUpperCase()}`;
        paymentMeta.set(payment.id, { channel: "bank", method: "neft", verification: "statement_manual", verifiedBy: treasurer, statementLineId: open.id });
      }
    }

    minBank = Math.min(minBank, books.ledger.balance("1101"));
  }
  void secretary;
  return { books, runs, runOf, statementLines, paymentMeta, vendors, expenses, defaulters, creditedInvoices, minBankBalance: minBank, openingBank, unitAmounts };
}
