// Read-only resolvers that serve the demo dataset (W1-S0-05). Opt-in: createHandlers({}, { dataset }).
// Writes are not here: they keep the placeholder 2xx and change nothing (mocks are stateless; in-memory state comes with the screen tickets).
// A society id other than the dataset's is 404 common.not_found, like the real API (error-codes.md).
import type { HttpResponseResolver } from "msw";
import { HttpResponse } from "msw";

import type { Dataset, DatasetRecord } from "./dataset.ts";
import { mockProblem } from "./problem.ts";

const DEFAULT_LIMIT = 50;
const MAX_LIMIT = 200;

/** list: file, then the query parameters that filter by an exact value of a record field. */
const LISTS: Record<string, { file: string; filters?: Record<string, string> }> = {
  get_blocks: { file: "blocks" },
  get_units: { file: "units", filters: { block_id: "block_id", occupancy: "occupancy" } },
  get_people: { file: "people" },
  get_accounts: { file: "accounts" },
  get_bank_accounts: { file: "bank-accounts" },
  get_charge_heads: { file: "charge-heads" },
  get_billing_policies: { file: "billing-policies" },
  get_billing_runs: { file: "billing-runs", filters: { status: "status" } },
  get_invoices: { file: "invoices", filters: { unit_id: "unit_id", status: "status", kind: "kind", period_start: "period_start" } },
  get_payments: { file: "payments", filters: { unit_id: "unit_id", status: "status" } },
  get_receipts: { file: "receipts" },
  get_journal_entries: { file: "journal-entries", filters: { posting_rule: "posting_rule", source_type: "source_type" } },
  get_vendors: { file: "vendors" },
  get_expenses: { file: "expenses", filters: { status: "status", vendor_id: "vendor_id" } },
  get_statement_lines: { file: "statement-lines", filters: { status: "status" } },
  get_ticket_categories: { file: "ticket-categories" },
  get_tickets: { file: "tickets", filters: { status: "status", category_id: "category_id", unit_id: "unit_id" } },
  get_notices: { file: "notices" },
  get_polls: { file: "polls", filters: { status: "status" } },
};

/** detail: file and the path parameter that holds the record id. */
const DETAILS: Record<string, { file: string; param: string }> = {
  get_units_unit_id: { file: "units", param: "unit_id" },
  get_people_person_id: { file: "people", param: "person_id" },
  get_billing_policies_policy_id: { file: "billing-policies", param: "policy_id" },
  get_policy_versions_version_id: { file: "policy-versions", param: "version_id" },
  get_billing_runs_run_id: { file: "billing-runs", param: "run_id" },
  get_invoices_invoice_id: { file: "invoices", param: "invoice_id" },
  get_payments_payment_id: { file: "payments", param: "payment_id" },
  get_expenses_expense_id: { file: "expenses", param: "expense_id" },
  get_journal_entries_entry_id: { file: "journal-entries", param: "entry_id" },
  get_notices_notice_id: { file: "notices", param: "notice_id" },
  get_polls_poll_id: { file: "polls", param: "poll_id" },
  get_tickets_ticket_id: { file: "tickets", param: "ticket_id" },
};

/** one record per society: the file holds a single item. */
const SINGLETONS: Record<string, string> = {
  get_settings: "settings",
  get_dashboard: "dashboard",
  get_finance_summary: "finance-summary",
};

const notFound = () => mockProblem({ status: 404, code: "common.not_found", title: "Not found" });
const invalid = (field: string, message: string) =>
  mockProblem({ status: 422, code: "common.validation_failed", title: "Invalid request", errors: [{ field, code: "common.invalid", message }] });

const encode = (offset: number) => btoa(`o:${offset}`);
function decode(cursor: string): number | null {
  try {
    const match = /^o:(\d{1,9})$/.exec(atob(cursor));
    return match ? Number(match[1]) : null;
  } catch {
    return null;
  }
}

function page(records: readonly DatasetRecord[], url: URL): Response {
  const rawLimit = url.searchParams.get("limit");
  let limit = DEFAULT_LIMIT;
  if (rawLimit !== null) {
    if (!/^\d{1,9}$/.test(rawLimit) || Number(rawLimit) < 1) return invalid("limit", "limit must be a whole number from 1 to 200");
    limit = Math.min(Number(rawLimit), MAX_LIMIT);
  }
  const rawCursor = url.searchParams.get("cursor");
  let offset = 0;
  if (rawCursor !== null) {
    const decoded = decode(rawCursor);
    if (decoded === null) return invalid("cursor", "cursor is not one this server issued");
    offset = decoded;
  }
  const items = records.slice(offset, offset + limit);
  const next = offset + limit < records.length ? encode(offset + limit) : null;
  return HttpResponse.json({ items, next_cursor: next });
}

type Resolvers = Record<string, HttpResponseResolver>;

/** Resolvers for the operations the dataset can answer. Merged under the caller's own overrides by createHandlers. */
export function fixtureResolvers(dataset: Dataset): Resolvers {
  const file = (name: string): readonly DatasetRecord[] => dataset.files[name] ?? [];
  const inSociety = (params: Record<string, unknown>): boolean => params["society_id"] === dataset.societyId;
  const resolvers: Resolvers = {};

  resolvers["get_me"] = () => HttpResponse.json(file("me")[0] ?? null);
  resolvers["get_societies_society_id"] = ({ params }) => (inSociety(params) ? HttpResponse.json(file("society")[0] ?? null) : notFound());

  for (const [operationId, name] of Object.entries(SINGLETONS)) {
    resolvers[operationId] = ({ params }) => (inSociety(params) ? HttpResponse.json(file(name)[0] ?? null) : notFound());
  }

  for (const [operationId, spec] of Object.entries(LISTS)) {
    resolvers[operationId] = ({ params, request }) => {
      if (!inSociety(params)) return notFound();
      const url = new URL(request.url);
      let records = file(spec.file);
      for (const [query, field] of Object.entries(spec.filters ?? {})) {
        const wanted = url.searchParams.get(query);
        if (wanted !== null) records = records.filter((record) => String(record[field]) === wanted);
      }
      return page(records, url);
    };
  }

  for (const [operationId, spec] of Object.entries(DETAILS)) {
    resolvers[operationId] = ({ params }) => {
      if (!inSociety(params)) return notFound();
      const record = file(spec.file).find((r) => r["id"] === params[spec.param]);
      return record ? HttpResponse.json(record) : notFound();
    };
  }

  resolvers["get_units_unit_id_memberships"] = ({ params, request }) => {
    if (!inSociety(params)) return notFound();
    if (!file("units").some((u) => u["id"] === params["unit_id"])) return notFound();
    return page(file("memberships").filter((m) => m["unit_id"] === params["unit_id"]), new URL(request.url));
  };

  return resolvers;
}
