import { describe, expect, it } from "vitest";
import { getResponse } from "msw";

import { operations } from "@platform/api-client";
import { createHandlers } from "../src/index.ts";
import { loadFixtures } from "../src/node.ts";
import { contract, problems } from "./helpers.ts";

const dataset = loadFixtures();
const S = dataset.societyId;
const BASE = "http://localhost:8000";

type Json = Record<string, unknown>;
const withData = createHandlers({}, { dataset });
const plain = createHandlers();

async function get(handlers: typeof withData, path: string, method = "GET") {
  const response = await getResponse(handlers, new Request(`${BASE}${path}`, { method }));
  return { status: response?.status ?? 0, body: (await response?.json().catch(() => null)) as Json | null };
}

const schemaOf = (operationId: string): unknown => {
  for (const item of Object.values(contract.paths)) {
    for (const op of Object.values(item) as Array<Record<string, unknown>>) {
      if (op["operationId"] === operationId) {
        const responses = op["responses"] as Record<string, { content?: Record<string, { schema: unknown }> }>;
        const status = Object.keys(responses).find((s) => s.startsWith("2")) ?? "";
        return responses[status]?.content?.["application/json"]?.schema;
      }
    }
  }
  throw new Error(`no operation ${operationId}`);
};

describe("W1-S0-05 fixture handlers (opt-in, read only)", () => {
  it("W1-S0-05 without a dataset every default stays exactly what W1-S0-04 served", async () => {
    expect(plain).toHaveLength(operations.length);
    const list = await get(plain, `/v1/societies/${S}/invoices`);
    expect(list.body?.["items"]).toHaveLength(1); // the placeholder example, not the fixtures
    const me = await get(plain, "/v1/me");
    expect((me.body as Json)["display_name"]).toBe("Demo Resident");
  });

  it("W1-S0-05 with a dataset there is still exactly one handler per operation", () => {
    expect(withData).toHaveLength(operations.length);
  });

  it("W1-S0-05 a list serves the fixture records, one page at a time, and the cursor walks to the end", async () => {
    const all = dataset.files["invoices"] ?? [];
    expect(all.length).toBeGreaterThan(200);
    const seen: unknown[] = [];
    let cursor: string | null = null;
    let pages = 0;
    do {
      const query: string = `limit=200${cursor ? `&cursor=${encodeURIComponent(cursor)}` : ""}`;
      const page = await get(withData, `/v1/societies/${S}/invoices?${query}`);
      expect(page.status).toBe(200);
      seen.push(...(page.body?.["items"] as unknown[]));
      cursor = (page.body?.["next_cursor"] as string | null) ?? null;
      pages += 1;
    } while (cursor && pages < 100);
    expect(seen).toHaveLength(all.length);
    expect(pages).toBeGreaterThan(1);
    expect(new Set(seen.map((i) => (i as Json)["id"])).size).toBe(all.length);
  });

  it("W1-S0-05 the default page size is 50 and the limit is capped at 200", async () => {
    const dflt = await get(withData, `/v1/societies/${S}/invoices`);
    expect(dflt.body?.["items"] as unknown[]).toHaveLength(50);
    const big = await get(withData, `/v1/societies/${S}/invoices?limit=5000`);
    expect(big.body?.["items"] as unknown[]).toHaveLength(200);
  });

  it("W1-S0-05 a bad limit or cursor is a 422 problem, never a crash", async () => {
    for (const q of ["limit=0", "limit=abc", "limit=-1", "cursor=not-a-cursor"]) {
      const r = await get(withData, `/v1/societies/${S}/invoices?${q}`);
      expect(r.status, q).toBe(422);
      expect(r.body?.["code"], q).toBe("common.validation_failed");
    }
  });

  it("W1-S0-05 invoices filter by unit and by status", async () => {
    const unit = (dataset.files["units"] ?? [])[0] as Json;
    const byUnit = await get(withData, `/v1/societies/${S}/invoices?unit_id=${unit["id"]}&limit=200`);
    const items = byUnit.body?.["items"] as Json[];
    expect(items.length).toBeGreaterThan(0);
    expect(items.every((i) => i["unit_id"] === unit["id"])).toBe(true);
    const paid = await get(withData, `/v1/societies/${S}/invoices?status=paid&limit=200`);
    expect((paid.body?.["items"] as Json[]).every((i) => i["status"] === "paid")).toBe(true);
  });

  it("W1-S0-05 a detail returns the record, and an unknown id is 404 common.not_found", async () => {
    const invoice = (dataset.files["invoices"] ?? [])[0] as Json;
    const ok = await get(withData, `/v1/societies/${S}/invoices/${invoice["id"]}`);
    expect(ok.status).toBe(200);
    expect(ok.body?.["id"]).toBe(invoice["id"]);
    const missing = await get(withData, `/v1/societies/${S}/invoices/00000000-0000-4000-8000-000000000000`);
    expect(missing.status).toBe(404);
    expect(missing.body?.["code"]).toBe("common.not_found");
  });

  it("W1-S0-05 a foreign society id is 404 common.not_found on every fixture-backed route (tenant isolation)", async () => {
    const foreign = "00000000-0000-4000-8000-0000000000ff";
    const routes = [
      `/v1/societies/${foreign}`,
      `/v1/societies/${foreign}/units`,
      `/v1/societies/${foreign}/invoices`,
      `/v1/societies/${foreign}/payments`,
      `/v1/societies/${foreign}/journal-entries`,
      `/v1/societies/${foreign}/tickets`,
      `/v1/societies/${foreign}/dashboard`,
      `/v1/societies/${foreign}/settings`,
      `/v1/societies/${foreign}/finance/summary`,
    ];
    for (const route of routes) {
      const r = await get(withData, route);
      expect(r.status, route).toBe(404);
      expect(r.body?.["code"], route).toBe("common.not_found");
    }
  });

  it("W1-S0-05 review: a foreign society id with a real record id is still 404, for every fixture-backed detail route", async () => {
    const foreign = "00000000-0000-4000-8000-0000000000ff";
    const id = (file: string) => ((dataset.files[file] ?? [])[0] as Json)["id"];
    const routes = [
      `/invoices/${id("invoices")}`, `/payments/${id("payments")}`, `/units/${id("units")}`, `/units/${id("units")}/memberships`, `/people/${id("people")}`,
      `/journal-entries/${id("journal-entries")}`, `/tickets/${id("tickets")}`, `/notices/${id("notices")}`, `/polls/${id("polls")}`, `/expenses/${id("expenses")}`,
      `/billing-runs/${id("billing-runs")}`, `/billing-policies/${id("billing-policies")}`, `/policy-versions/${id("policy-versions")}`,
    ];
    for (const route of routes) {
      const real = await get(withData, `/v1/societies/${S}${route}`);
      expect(real.status, route).toBe(200);
      const wrong = await get(withData, `/v1/societies/${foreign}${route}`);
      expect(wrong.status, route).toBe(404);
      expect(wrong.body?.["code"], route).toBe("common.not_found");
    }
  });

  it("W1-S0-05 GET /v1/me comes from the dataset and the society matches", async () => {
    const me = await get(withData, "/v1/me");
    expect(me.status).toBe(200);
    expect((me.body?.["memberships"] as Json[])[0]?.["society_id"]).toBe(S);
  });

  it("W1-S0-05 every fixture-backed read answers 200 with a body that validates against its contract schema", async () => {
    const unit = (dataset.files["units"] ?? [])[0] as Json;
    const paths: Array<[string, string]> = [
      ["get_societies_society_id", ""],
      ["get_settings", "/settings"],
      ["get_dashboard", "/dashboard"],
      ["get_finance_summary", "/finance/summary"],
      ["get_blocks", "/blocks"],
      ["get_units", "/units"],
      ["get_units_unit_id", `/units/${unit["id"]}`],
      ["get_units_unit_id_memberships", `/units/${unit["id"]}/memberships`],
      ["get_people", "/people"],
      ["get_accounts", "/accounts"],
      ["get_bank_accounts", "/bank-accounts"],
      ["get_charge_heads", "/charge-heads"],
      ["get_billing_policies", "/billing-policies"],
      ["get_billing_runs", "/billing-runs"],
      ["get_invoices", "/invoices"],
      ["get_payments", "/payments"],
      ["get_receipts", "/receipts"],
      ["get_journal_entries", "/journal-entries"],
      ["get_vendors", "/vendors"],
      ["get_expenses", "/expenses"],
      ["get_statement_lines", "/statement-lines"],
      ["get_ticket_categories", "/ticket-categories"],
      ["get_tickets", "/tickets"],
      ["get_notices", "/notices"],
      ["get_polls", "/polls"],
    ];
    const bad: string[] = [];
    for (const [operationId, tail] of paths) {
      const r = await get(withData, `/v1/societies/${S}${tail}`);
      if (r.status !== 200) {
        bad.push(`${operationId}: status ${r.status}`);
        continue;
      }
      const issues = problems(schemaOf(operationId), r.body);
      if (issues.length) bad.push(`${operationId}: ${issues.slice(0, 2).join("; ")}`);
    }
    expect(bad).toEqual([]);
  });

  it("W1-S0-05 detail routes validate against their schema too", async () => {
    const pick = (file: string) => ((dataset.files[file] ?? [])[0] as Json)["id"];
    const cases: Array<[string, string]> = [
      ["get_invoices_invoice_id", `/invoices/${pick("invoices")}`],
      ["get_payments_payment_id", `/payments/${pick("payments")}`],
      ["get_journal_entries_entry_id", `/journal-entries/${pick("journal-entries")}`],
      ["get_tickets_ticket_id", `/tickets/${pick("tickets")}`],
      ["get_notices_notice_id", `/notices/${pick("notices")}`],
      ["get_polls_poll_id", `/polls/${pick("polls")}`],
      ["get_people_person_id", `/people/${pick("people")}`],
      ["get_expenses_expense_id", `/expenses/${pick("expenses")}`],
      ["get_billing_runs_run_id", `/billing-runs/${pick("billing-runs")}`],
    ];
    const bad: string[] = [];
    for (const [operationId, tail] of cases) {
      const r = await get(withData, `/v1/societies/${S}${tail}`);
      const issues = r.status === 200 ? problems(schemaOf(operationId), r.body) : [`status ${r.status}`];
      if (issues.length) bad.push(`${operationId}: ${issues.slice(0, 2).join("; ")}`);
    }
    expect(bad).toEqual([]);
  });

  it("W1-S0-05 writes stay placeholders and change nothing (mocks are stateless)", async () => {
    const before = await get(withData, `/v1/societies/${S}/units?limit=200`);
    const post = await getResponse(
      withData,
      new Request(`${BASE}/v1/societies/${S}/blocks`, { method: "POST", headers: { "content-type": "application/json" }, body: "{}" }),
    );
    expect(post?.status).toBe(201);
    const after = await get(withData, `/v1/societies/${S}/units?limit=200`);
    expect(after.body).toEqual(before.body);
    const blocks = await get(withData, `/v1/societies/${S}/blocks`);
    expect((blocks.body?.["items"] as unknown[]).length).toBe((dataset.files["blocks"] ?? []).length);
  });

  it("W1-S0-05 an operation without fixtures keeps its placeholder, and a caller override still wins", async () => {
    const reports = await get(withData, `/v1/societies/${S}/reports/trial_balance`);
    expect(reports.status).toBe(200);
    const custom = createHandlers({ get_invoices: () => new Response(JSON.stringify({ items: [], next_cursor: null }), { headers: { "content-type": "application/json" } }) }, { dataset });
    const r = await get(custom, `/v1/societies/${S}/invoices`);
    expect(r.body?.["items"]).toEqual([]);
  });
});
