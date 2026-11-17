// The invariants of docs/04-specs/accounting/posting-rules.md ("Invariants checked nightly and after every billing run"), plus the
// checks that follow from them for vendors, suspense and the bank. The generator runs them at the end and writes nothing if one breaks.
import type { Simulation } from "./simulate.ts";
import type { BuiltSociety } from "./society.ts";

export function checkInvariants(sim: Simulation, built: BuiltSociety): string[] {
  const { books } = sim;
  const { ledger } = books;
  const problems: string[] = [];
  const add = (text: string): void => {
    if (problems.length < 20) problems.push(text);
  };

  // 4. No journal entry is unbalanced, and the whole ledger balances.
  for (const e of ledger.entries) {
    const d = e.lines.reduce((n, l) => n + l.debit, 0);
    const c = e.lines.reduce((n, l) => n + l.credit, 0);
    if (d !== c) add(`entry ${e.seq} (${e.rule}) is unbalanced: ${d} against ${c}`);
  }
  if (ledger.totalDebits() !== ledger.totalCredits()) add("the ledger does not balance");

  for (const unit of built.units) {
    // 1. The receivable of a unit equals the outstanding amount of its invoices.
    const owed = books.unitOutstanding(unit.id);
    const receivable = ledger.balance("1201", { unitId: unit.id });
    if (receivable !== owed) add(`unit ${unit.unit_no}: 1201 is ${receivable} but its invoices owe ${owed}`);
    // 2. The credits of a unit equal its unapplied payments.
    const credits = 0 - ledger.balance("2101", { unitId: unit.id });
    const advance = books.unitAdvance(unit.id);
    if (credits !== advance) add(`unit ${unit.unit_no}: 2101 holds ${credits} but unapplied payments are ${advance}`);
  }

  // 3. The gateway clearing account equals the gross of verified gateway payments not yet settled.
  const unsettled = books.payments.filter((p) => p.args.channel === "gateway" && !p.settled).reduce((n, p) => n + p.args.amount, 0);
  if (ledger.balance("1902") !== unsettled) add(`1902 is ${ledger.balance("1902")} but unsettled gateway payments are ${unsettled}`);

  // 6. Opening balance equity is zero once the opening balances are confirmed.
  if (ledger.balance("3901") !== 0) add(`3901 is ${ledger.balance("3901")}, not zero`);

  // 9. Allocations never exceed a payment, and allocations plus credits never exceed an invoice line.
  for (const p of books.payments) {
    const allocated = p.allocations.reduce((n, a) => n + a.amount, 0);
    if (allocated > p.args.amount) add(`payment ${p.receiptNumber} is over-allocated`);
  }
  for (const inv of books.invoices) for (const l of inv.lines) if (l.allocated + l.credited > l.amount || l.allocated < 0 || l.credited < 0) add(`line of ${inv.number} is over-paid or over-credited`);
  const receipts = new Set(books.payments.map((p) => p.receiptNumber));
  if (receipts.size !== books.payments.length) add("receipt numbers are not unique");

  // Vendors: 2301 per vendor equals the net of bills approved and not yet paid.
  for (const v of sim.vendors) {
    const unpaid = sim.expenses.filter((e) => e.vendorId === v.id && e.payDay === undefined).reduce((n, e) => n + e.gross, 0);
    const payable = 0 - ledger.balance("2301", { vendorId: v.id });
    if (payable !== unpaid) add(`vendor ${v.name}: 2301 holds ${payable} but unpaid bills are ${unpaid}`);
  }

  // Suspense: 2601 equals the unidentified bank credits.
  const waiting = books.suspense.filter((s) => !s.identified).reduce((n, s) => n + s.amount, 0);
  if (0 - ledger.balance("2601") !== waiting) add(`2601 holds ${0 - ledger.balance("2601")} but unidentified credits are ${waiting}`);

  // Cash and bank never go negative.
  if (sim.minBankBalance < 0) add(`the bank balance went negative (${sim.minBankBalance})`);
  if (ledger.balance("1150") < 0) add("cash in hand is negative");
  return problems;
}
