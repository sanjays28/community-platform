// A whole demo society as API-shaped records, one list per resource. Deterministic: the same shape and seed give the same bytes.
import { buildCategories, buildNotices, buildPolls, buildTickets } from "./community.ts";
import { exportFiles } from "./export.ts";
import { checkInvariants } from "./invariants.ts";
import { Rng } from "./rng.ts";
import { AS_OF, simulate } from "./simulate.ts";
import { buildSociety, type Shape } from "./society.ts";

export { AS_OF };

/** The files of a society's fixtures, in the order they are written. */
export const FILES = [
  "society", "blocks", "units", "people", "memberships", "charge-heads", "billing-policies", "policy-versions", "billing-runs", "invoices", "payments", "receipts",
  "accounts", "bank-accounts", "journal-entries", "vendors", "expenses", "statement-lines", "ticket-categories", "tickets", "notices", "polls", "settings", "dashboard", "finance-summary", "me",
] as const;
export type FileName = (typeof FILES)[number];

/** The schema of docs/04-specs/api/openapi.yaml that every record of a file must fit. */
export const SCHEMA_OF: Record<FileName, string> = {
  society: "Society", blocks: "Block", units: "Unit", people: "Person", memberships: "UnitMembership", "charge-heads": "ChargeHead", "billing-policies": "BillingPolicy",
  "policy-versions": "PolicyVersion", "billing-runs": "BillingRun", invoices: "Invoice", payments: "Payment", receipts: "Receipt", accounts: "Account", "bank-accounts": "BankAccount",
  "journal-entries": "JournalEntry", vendors: "Vendor", expenses: "Expense", "statement-lines": "StatementLine", "ticket-categories": "TicketCategory", tickets: "Ticket",
  notices: "Notice", polls: "Poll", settings: "SocietySettings", dashboard: "AdminDashboard", "finance-summary": "FinanceSummary", me: "Me",
};

export interface Dataset {
  slug: string;
  society_id: string;
  seed: number;
  files: Record<string, unknown[]>;
  /** Invariant failures (posting-rules.md). Empty when the books reconcile. */
  problems: string[];
  minBankBalance: number;
}

/** Keeps the community random stream (tickets) independent of the stream that makes the society and the books. Changing it changes the tickets. */
const COMMUNITY_STREAM_SALT = 0x51ed270b;

export function generateDataset(shape: Shape, seed: number): Dataset {
  const built = buildSociety(shape, seed);
  const sim = simulate(built, seed);
  const rng = new Rng((seed ^ COMMUNITY_STREAM_SALT) >>> 0);
  const categories = buildCategories(shape.slug);
  const community = { categories, tickets: buildTickets(built, categories, rng), notices: buildNotices(built, shape.slug), polls: buildPolls(built, shape.slug) };
  const files = exportFiles(built, sim, community);
  for (const name of FILES) if (!files[name]) throw new Error(`the generator did not produce ${name}`);
  return { slug: shape.slug, society_id: built.society.id, seed, files, problems: checkInvariants(sim, built), minBankBalance: sim.minBankBalance };
}
