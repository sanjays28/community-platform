// The society's books: invoices, payments, allocations, advances and the journal, built only from the events of
// docs/04-specs/accounting/posting-rules.md. The demo generator drives this; tests replay the spec's worked examples through it.
import { allocate, type LineAllocation, type OpenLine } from "./allocation.ts";
import { fiscalYear, type Day } from "./calendar.ts";
import { uuid } from "./ids.ts";
import { Ledger, type Entry, type EntryInput, type Line } from "./ledger.ts";

export interface InvoiceLineArgs {
  chargeHeadCode: string;
  description: string;
  /** The account the line credits (4101 maintenance, 3201 sinking fund, 4106 late fee). */
  account: string;
  /** Settlement rank: 1 late fee, 2 arrears, 3 maintenance and other income, 4 fund heads, 5 other. */
  rank: number;
  amount: number;
  explanation?: string;
}

export class InvoiceLine {
  allocated = 0;
  credited = 0;
  readonly id: string;
  readonly chargeHeadCode: string;
  readonly description: string;
  readonly account: string;
  readonly rank: number;
  readonly amount: number;
  readonly explanation: string | undefined;

  constructor(id: string, chargeHeadCode: string, description: string, account: string, rank: number, amount: number, explanation?: string) {
    this.id = id;
    this.chargeHeadCode = chargeHeadCode;
    this.description = description;
    this.account = account;
    this.rank = rank;
    this.amount = amount;
    this.explanation = explanation;
  }

  outstanding(): number {
    return this.amount - this.allocated - this.credited;
  }
}

export interface IssueArgs {
  day: Day;
  hour?: number;
  kind: "regular" | "late_fee";
  unitId: string;
  unitNo: string;
  dueDay: Day;
  periodStart?: Day;
  periodEnd?: Day;
  runId?: string;
  billingPartyName?: string;
  lines: InvoiceLineArgs[];
  postedBy: string;
}

export class Invoice {
  readonly allocations: Array<{ day: Day; paymentId: string; lineId: string; amount: number }> = [];
  readonly credits: Array<{ day: Day; lineId: string; amount: number; number: string }> = [];
  readonly id: string;
  readonly number: string;
  readonly args: IssueArgs;
  readonly lines: InvoiceLine[];

  constructor(id: string, number: string, args: IssueArgs, lines: InvoiceLine[]) {
    this.id = id;
    this.number = number;
    this.args = args;
    this.lines = lines;
  }

  get kind(): "regular" | "late_fee" {
    return this.args.kind;
  }
  get unitId(): string {
    return this.args.unitId;
  }
  get unitNo(): string {
    return this.args.unitNo;
  }
  get issueDay(): Day {
    return this.args.day;
  }
  get dueDay(): Day {
    return this.args.dueDay;
  }

  total(): number {
    return this.lines.reduce((n, l) => n + l.amount, 0);
  }

  outstanding(): number {
    return this.lines.reduce((n, l) => n + l.outstanding(), 0);
  }

  /** The invoice's own outstanding principal on a day: payments and credits dated on or before it are counted. */
  outstandingPrincipalOn(day: Day): number {
    const paid = this.allocations.filter((a) => a.day <= day).reduce((n, a) => n + a.amount, 0);
    const credited = this.credits.filter((c) => c.day <= day).reduce((n, c) => n + c.amount, 0);
    return this.total() - paid - credited;
  }

  /** Derived from allocations and credit notes (docs/04-specs/state-machines.md section 2). */
  status(): "issued" | "partly_paid" | "paid" | "cancelled" {
    const credited = this.lines.reduce((n, l) => n + l.credited, 0);
    if (credited === this.total()) return "cancelled";
    if (this.outstanding() === 0) return "paid";
    return this.lines.some((l) => l.allocated > 0) || credited > 0 ? "partly_paid" : "issued";
  }
}

export interface PaymentAllocation extends LineAllocation {
  day: Day;
  invoiceNumber: string;
  chargeHeadCode: string;
}

export interface ReceiveArgs {
  day: Day;
  hour?: number;
  unitId: string;
  unitNo: string;
  amount: number;
  channel: "gateway" | "bank" | "cash";
  postedBy: string;
  named?: ReadonlySet<string>;
  extras?: Record<string, unknown>;
}

export class Payment {
  readonly allocations: PaymentAllocation[] = [];
  settled = false;
  readonly id: string;
  readonly args: ReceiveArgs;
  readonly receiptNumber: string;

  constructor(id: string, args: ReceiveArgs, receiptNumber: string) {
    this.id = id;
    this.args = args;
    this.receiptNumber = receiptNumber;
  }

  get unallocated(): number {
    return this.args.amount - this.allocations.reduce((n, a) => n + a.amount, 0);
  }

  status(): "verified" | "partly_allocated" | "allocated" {
    if (this.unallocated === 0) return "allocated";
    return this.allocations.length > 0 ? "partly_allocated" : "verified";
  }
}

export interface SuspenseItem {
  id: string;
  day: Day;
  amount: number;
  identified: boolean;
}

const PREFIX = { invoice: "INV", receipt: "RCP", credit_note: "CN" } as const;
const SOURCE_FUND = "sinking";

export class Books {
  readonly ledger: Ledger;
  readonly invoices: Invoice[] = [];
  readonly payments: Payment[] = [];
  readonly suspense: SuspenseItem[] = [];
  readonly creditNotes: Array<{ id: string; number: string; day: Day; invoiceId: string; lineId: string; amount: number }> = [];
  readonly #namespace: string;
  readonly #counters = new Map<string, number>();
  #lineCounter = 0;

  constructor(namespace = "demo-society") {
    this.#namespace = namespace;
    this.ledger = new Ledger(namespace);
  }

  /** Next gap-free document number of a kind in the financial year of `day`: INV/2026-27/000001. */
  nextNumber(kind: keyof typeof PREFIX, day: Day): string {
    const fy = fiscalYear(day);
    const key = `${kind}|${fy}`;
    const n = (this.#counters.get(key) ?? 0) + 1;
    this.#counters.set(key, n);
    return `${PREFIX[kind]}/${fy}/${String(n).padStart(6, "0")}`;
  }

  #post(input: EntryInput): Entry {
    return this.ledger.post(input);
  }

  openLines(unitId: string): OpenLine[] {
    const out: OpenLine[] = [];
    for (const inv of this.invoices) {
      if (inv.unitId !== unitId) continue;
      for (const l of inv.lines) {
        if (l.outstanding() > 0) out.push({ invoiceId: inv.id, lineId: l.id, chargeHeadCode: l.chargeHeadCode, rank: l.rank, dueDay: inv.dueDay, issueDay: inv.issueDay, outstanding: l.outstanding() });
      }
    }
    return out;
  }

  unitOutstanding(unitId: string): number {
    return this.invoices.filter((i) => i.unitId === unitId).reduce((n, i) => n + i.outstanding(), 0);
  }

  /** Verified payments of a unit that are not yet applied (the advance held in 2101). */
  unitAdvance(unitId: string): number {
    return this.payments.filter((p) => p.args.unitId === unitId).reduce((n, p) => n + p.unallocated, 0);
  }

  #apply(day: Day, payment: Payment, openLines: OpenLine[], named: ReadonlySet<string>, amount: number): PaymentAllocation[] {
    const { allocations } = allocate(amount, openLines, named);
    const done: PaymentAllocation[] = [];
    for (const a of allocations) {
      const invoice = this.invoices.find((i) => i.id === a.invoiceId);
      const line = invoice?.lines.find((l) => l.id === a.lineId);
      if (!invoice || !line) throw new Error("allocation to an unknown line");
      line.allocated += a.amount;
      invoice.allocations.push({ day, paymentId: payment.id, lineId: line.id, amount: a.amount });
      const record: PaymentAllocation = { ...a, day, invoiceNumber: invoice.number, chargeHeadCode: line.chargeHeadCode };
      payment.allocations.push(record);
      done.push(record);
    }
    return done;
  }

  issueInvoice(args: IssueArgs): Invoice {
    const number = this.nextNumber("invoice", args.day);
    const lines = args.lines.map((l) => new InvoiceLine(uuid("invoice-line", this.#lineCounter++, this.#namespace), l.chargeHeadCode, l.description, l.account, l.rank, l.amount, l.explanation));
    const invoice = new Invoice(uuid("invoice", this.invoices.length, this.#namespace), number, args, lines);
    const total = invoice.total();
    const credits = new Map<string, number>();
    for (const l of lines) credits.set(l.account, (credits.get(l.account) ?? 0) + l.amount);
    const entryLines: Line[] = [{ account: "1201", debit: total, credit: 0, unitId: args.unitId }];
    for (const [account, amount] of credits) entryLines.push({ account, debit: 0, credit: amount, ...(account === "3201" ? { fundId: SOURCE_FUND } : {}) });
    this.#post({ day: args.day, hour: args.hour ?? (args.kind === "late_fee" ? 2 : 10), rule: args.kind === "regular" ? "P-01" : "P-02", sourceType: "invoice", sourceId: invoice.id, memo: `Invoice ${number} for ${args.unitNo}`, postedBy: args.postedBy, lines: entryLines });
    this.invoices.push(invoice);
    this.#applyAdvance(invoice, args.postedBy);
    return invoice;
  }

  /** P-15: a unit's advance is applied to a new invoice, oldest advance first. */
  #applyAdvance(invoice: Invoice, postedBy: string): void {
    let applied = 0;
    for (const payment of this.payments) {
      if (payment.args.unitId !== invoice.unitId || payment.unallocated <= 0) continue;
      const open = this.openLines(invoice.unitId).filter((l) => l.invoiceId === invoice.id);
      if (open.length === 0) break;
      applied += this.#apply(invoice.issueDay, payment, open, new Set(), payment.unallocated).reduce((n, a) => n + a.amount, 0);
    }
    if (applied > 0) {
      this.#post({ day: invoice.issueDay, hour: 10, rule: "P-15", sourceType: "allocation", sourceId: invoice.id, memo: `Advance applied to ${invoice.number} for ${invoice.unitNo}`, postedBy, lines: [{ account: "2101", debit: applied, credit: 0, unitId: invoice.unitId }, { account: "1201", debit: 0, credit: applied, unitId: invoice.unitId }] });
    }
  }

  receivePayment(args: ReceiveArgs): Payment {
    const rule = args.channel === "gateway" ? "P-10" : args.channel === "bank" ? "P-11" : "P-12";
    const debit = args.channel === "gateway" ? "1902" : args.channel === "bank" ? "1101" : "1150";
    const payment = new Payment(uuid("payment", this.payments.length, this.#namespace), args, this.nextNumber("receipt", args.day));
    this.#post({ day: args.day, hour: args.hour ?? 11, rule, sourceType: "payment", sourceId: payment.id, memo: `Payment ${payment.receiptNumber} from ${args.unitNo}`, postedBy: args.postedBy, lines: [{ account: debit, debit: args.amount, credit: 0 }, { account: "2101", debit: 0, credit: args.amount, unitId: args.unitId }] });
    this.payments.push(payment);
    this.#allocatePayment(payment, args.postedBy);
    return payment;
  }

  #allocatePayment(payment: Payment, postedBy: string): void {
    const { unitId, unitNo, day, named } = payment.args;
    const done = this.#apply(day, payment, this.openLines(unitId), named ?? new Set(), payment.args.amount);
    const total = done.reduce((n, a) => n + a.amount, 0);
    if (total > 0) {
      this.#post({ day, hour: payment.args.hour ?? 11, rule: "P-14", sourceType: "allocation", sourceId: payment.id, memo: `Payment ${payment.receiptNumber} allocated for ${unitNo}`, postedBy, lines: [{ account: "2101", debit: total, credit: 0, unitId }, { account: "1201", debit: 0, credit: total, unitId }] });
    }
  }

  /** P-16: one settlement entry for all gateway payments verified before `day` and not yet settled. `fee` is the total fee including tax. */
  settleGateway(day: Day, fee: number): Entry | undefined {
    const pending = this.payments.filter((p) => p.args.channel === "gateway" && !p.settled && p.args.day < day);
    if (pending.length === 0) return undefined;
    const gross = pending.reduce((n, p) => n + p.args.amount, 0);
    if (fee > gross) throw new Error("gateway fee above the gross amount");
    for (const p of pending) p.settled = true;
    const lines: Line[] = [{ account: "1101", debit: gross - fee, credit: 0 }];
    if (fee > 0) lines.push({ account: "5301", debit: fee, credit: 0 });
    lines.push({ account: "1902", debit: 0, credit: gross });
    return this.#post({ day, hour: 6, rule: "P-16", sourceType: "payment", sourceId: pending[0]?.id ?? "", memo: `Gateway settlement of ${pending.length} payment(s)`, postedBy: "System", lines });
  }

  /** P-18: a bank credit that cannot be matched to a unit waits in suspense. */
  suspenseCredit(day: Day, amount: number, postedBy: string): SuspenseItem {
    const item: SuspenseItem = { id: uuid("suspense", this.suspense.length, this.#namespace), day, amount, identified: false };
    this.#post({ day, hour: 12, rule: "P-18", sourceType: "manual", sourceId: item.id, memo: "Bank credit not yet identified", postedBy, lines: [{ account: "1101", debit: amount, credit: 0 }, { account: "2601", debit: 0, credit: amount }] });
    this.suspense.push(item);
    return item;
  }

  /** P-19, then the money becomes a payment of the unit and is allocated (P-14). */
  identifySuspense(day: Day, amount: number, who: { unitId: string; unitNo: string; postedBy: string; extras?: Record<string, unknown> }): Payment {
    const item = this.suspense.find((s) => !s.identified && s.amount === amount);
    if (!item) throw new Error("no unidentified credit of that amount");
    item.identified = true;
    this.#post({ day, hour: 12, rule: "P-19", sourceType: "manual", sourceId: item.id, memo: `Credit identified as ${who.unitNo}`, postedBy: who.postedBy, lines: [{ account: "2601", debit: amount, credit: 0 }, { account: "2101", debit: 0, credit: amount, unitId: who.unitId }] });
    const args: ReceiveArgs = { day, hour: 12, unitId: who.unitId, unitNo: who.unitNo, amount, channel: "bank", postedBy: who.postedBy, extras: { ...who.extras, suspenseId: item.id } };
    const payment = new Payment(uuid("payment", this.payments.length, this.#namespace), args, this.nextNumber("receipt", day));
    this.payments.push(payment);
    this.#allocatePayment(payment, who.postedBy);
    return payment;
  }

  /** P-04: a credit note against one invoice line, posted to the account the line credited. */
  creditNote(args: { day: Day; invoice: Invoice; lineId: string; amount: number; postedBy: string }): { id: string; number: string } {
    const line = args.invoice.lines.find((l) => l.id === args.lineId);
    if (!line) throw new Error("credit note for an unknown line");
    if (args.amount <= 0 || args.amount > line.outstanding()) throw new Error("a credit note cannot exceed what the line still owes");
    const number = this.nextNumber("credit_note", args.day);
    const id = uuid("credit-note", this.creditNotes.length, this.#namespace);
    this.#post({ day: args.day, hour: 15, rule: "P-04", sourceType: "adjustment", sourceId: id, memo: `Credit note ${number} against ${args.invoice.number}`, postedBy: args.postedBy, lines: [{ account: line.account, debit: args.amount, credit: 0 }, { account: "1201", debit: 0, credit: args.amount, unitId: args.invoice.unitId }] });
    line.credited += args.amount;
    args.invoice.credits.push({ day: args.day, lineId: line.id, amount: args.amount, number });
    this.creditNotes.push({ id, number, day: args.day, invoiceId: args.invoice.id, lineId: line.id, amount: args.amount });
    return { id, number };
  }

  /** P-20: bank and cash balances, then the confirmation by two officers moves 3901 to 3101. */
  openingBalances(day: Day, balances: { bank: number; cash: number }, maker: string, checker: string): void {
    const total = balances.bank + balances.cash;
    const lines: Line[] = [];
    if (balances.bank > 0) lines.push({ account: "1101", debit: balances.bank, credit: 0 });
    if (balances.cash > 0) lines.push({ account: "1150", debit: balances.cash, credit: 0 });
    lines.push({ account: "3901", debit: 0, credit: total });
    this.#post({ day, hour: 9, rule: "P-20", sourceType: "opening", sourceId: uuid("opening-batch", 0, this.#namespace), memo: "Opening balances: bank and cash", postedBy: maker, lines });
    this.#post({ day, hour: 9, rule: "P-20", sourceType: "opening", sourceId: uuid("opening-batch", 0, this.#namespace), memo: `Opening balances confirmed by ${maker} and ${checker}`, postedBy: checker, lines: [{ account: "3901", debit: total, credit: 0 }, { account: "3101", debit: 0, credit: total, fundId: "general" }] });
  }

  /** P-17: cash deposited into the bank. */
  cashDeposit(day: Day, amount: number, postedBy: string): Entry {
    return this.#post({ day, hour: 14, rule: "P-17", sourceType: "payment", sourceId: uuid("cash-deposit", day, this.#namespace), memo: "Cash deposited into the bank", postedBy, lines: [{ account: "1101", debit: amount, credit: 0 }, { account: "1150", debit: 0, credit: amount }] });
  }

  /** P-30: a vendor bill approved. `tds` is deducted from the amount payable. */
  vendorBill(args: { day: Day; vendorId: string; vendorName: string; expenseAccount: string; gross: number; tds: number; sourceId: string; postedBy: string }): Entry {
    const lines: Line[] = [{ account: args.expenseAccount, debit: args.gross, credit: 0 }, { account: "2301", debit: 0, credit: args.gross - args.tds, vendorId: args.vendorId }];
    if (args.tds > 0) lines.push({ account: "2311", debit: 0, credit: args.tds });
    return this.#post({ day: args.day, hour: 12, rule: "P-30", sourceType: "expense", sourceId: args.sourceId, memo: `Bill from ${args.vendorName}`, postedBy: args.postedBy, lines });
  }

  /** P-31: a vendor paid. */
  vendorPaid(args: { day: Day; vendorId: string; vendorName: string; amount: number; via: "1101" | "1150"; sourceId: string; postedBy: string }): Entry {
    return this.#post({ day: args.day, hour: 16, rule: "P-31", sourceType: "expense", sourceId: args.sourceId, memo: `Payment to ${args.vendorName}`, postedBy: args.postedBy, lines: [{ account: "2301", debit: args.amount, credit: 0, vendorId: args.vendorId }, { account: args.via, debit: 0, credit: args.amount }] });
  }
}
