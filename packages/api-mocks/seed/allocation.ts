// Payment allocation, the default settlement order (docs/04-specs/accounting/calculation-rules.md section 6):
// invoices with the oldest due date first; within an invoice, late fee and interest, arrears, maintenance and other income heads,
// fund heads, other charges (`rank` 1 to 5); a line is paid in full before the next; the rest stays as an advance.
// A payer who names invoices has those paid first. The rule used is stored on every allocation.
import type { Day } from "./calendar.ts";

export interface OpenLine {
  invoiceId: string;
  lineId: string;
  chargeHeadCode: string;
  /** 1 late fee, 2 arrears, 3 maintenance and other income, 4 fund heads, 5 other. */
  rank: number;
  dueDay: Day;
  issueDay: Day;
  outstanding: number;
}

export interface LineAllocation {
  invoiceId: string;
  lineId: string;
  amount: number;
  rule: "default_v1" | "payer_named";
}

export function allocate(amount: number, lines: readonly OpenLine[], named: ReadonlySet<string> = new Set()): { allocations: LineAllocation[]; advance: number } {
  const order = [...lines]
    .filter((l) => l.outstanding > 0)
    .sort((a, b) => {
      const an = named.has(a.invoiceId) ? 0 : 1;
      const bn = named.has(b.invoiceId) ? 0 : 1;
      return an - bn || a.dueDay - b.dueDay || a.issueDay - b.issueDay || (a.invoiceId < b.invoiceId ? -1 : a.invoiceId > b.invoiceId ? 1 : 0) || a.rank - b.rank || (a.lineId < b.lineId ? -1 : 1);
    });
  let left = amount;
  const allocations: LineAllocation[] = [];
  for (const line of order) {
    if (left <= 0) break;
    const take = Math.min(left, line.outstanding);
    allocations.push({ invoiceId: line.invoiceId, lineId: line.lineId, amount: take, rule: named.has(line.invoiceId) ? "payer_named" : "default_v1" });
    left -= take;
  }
  return { allocations, advance: left };
}
