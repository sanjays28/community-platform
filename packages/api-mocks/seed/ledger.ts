// A double-entry ledger with the rules every posting follows (docs/04-specs/accounting/posting-rules.md, "Rules that apply to
// every posting"). Entries are never changed. An event that is not in the posting table is refused, never guessed.
import { CODES } from "./accounts.ts";
import { stamp, type Day } from "./calendar.ts";
import { uuid } from "./ids.ts";

/** The posting events this generator implements. Others in the table (P-03, P-05, P-13, P-21, P-32 and later) are not used by the demo. */
export const RULES: ReadonlySet<string> = new Set(["P-01", "P-02", "P-04", "P-10", "P-11", "P-12", "P-14", "P-15", "P-16", "P-17", "P-18", "P-19", "P-20", "P-30", "P-31"]);
export type SourceType = "invoice" | "payment" | "allocation" | "expense" | "adjustment" | "manual" | "opening" | "year_close" | "reversal";

export interface Line {
  account: string;
  debit: number;
  credit: number;
  unitId?: string;
  vendorId?: string;
  fundId?: string;
  memo?: string;
}

export interface EntryInput {
  day: Day;
  hour?: number;
  rule: string;
  sourceType: SourceType;
  sourceId: string;
  memo: string;
  postedBy: string;
  lines: Line[];
}

export interface Entry extends EntryInput {
  seq: number;
  id: string;
  at: string;
}

const FUND_ACCOUNTS = new Set(["3201", "3301", "3401", "3501"]);

export class Ledger {
  readonly entries: Entry[] = [];
  readonly #namespace: string;

  constructor(namespace = "demo-society") {
    this.#namespace = namespace;
  }

  post(input: EntryInput): Entry {
    if (!RULES.has(input.rule)) throw new Error(`posting rule ${input.rule} is not in the implemented posting-rules table`);
    if (input.lines.length < 2) throw new Error("an entry needs at least two lines");
    let debit = 0;
    let credit = 0;
    for (const line of input.lines) {
      if (!CODES.has(line.account)) throw new Error(`unknown account ${line.account}`);
      if (!Number.isSafeInteger(line.debit) || !Number.isSafeInteger(line.credit) || line.debit < 0 || line.credit < 0) throw new Error("amounts are whole non-negative paise");
      if ((line.debit > 0) === (line.credit > 0)) throw new Error(`line on ${line.account} must have exactly one of debit or credit`);
      if ((line.account === "1201" || line.account === "2101") && !line.unitId) throw new Error(`a line on ${line.account} needs a unit`);
      if (line.account === "2301" && !line.vendorId) throw new Error("a line on 2301 needs a vendor");
      if (FUND_ACCOUNTS.has(line.account) && !line.fundId) throw new Error(`a line on fund account ${line.account} needs a fund`);
      debit += line.debit;
      credit += line.credit;
    }
    if (debit !== credit) throw new Error(`entry does not balance: debits ${debit}, credits ${credit}`);
    const seq = this.entries.length + 1;
    const entry: Entry = { ...input, seq, id: uuid("journal", seq, this.#namespace), at: stamp(input.day, input.hour ?? 10, seq % 60) };
    this.entries.push(entry);
    return entry;
  }

  /** Debits minus credits of an account, optionally for one unit or vendor. */
  balance(account: string, filter: { unitId?: string; vendorId?: string } = {}): number {
    let sum = 0;
    for (const e of this.entries) {
      for (const l of e.lines) {
        if (l.account !== account) continue;
        if (filter.unitId !== undefined && l.unitId !== filter.unitId) continue;
        if (filter.vendorId !== undefined && l.vendorId !== filter.vendorId) continue;
        sum += l.debit - l.credit;
      }
    }
    return sum;
  }

  totalDebits(): number {
    return this.entries.reduce((n, e) => n + e.lines.reduce((m, l) => m + l.debit, 0), 0);
  }

  totalCredits(): number {
    return this.entries.reduce((n, e) => n + e.lines.reduce((m, l) => m + l.credit, 0), 0);
  }
}
