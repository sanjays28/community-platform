import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

import { CHART } from "../../seed/accounts.ts";
import { FILES, generateDataset } from "../../seed/dataset.ts";
import { SUNRISE } from "../../seed/society.ts";

// The headline numbers of the committed Sunrise Residency fixtures. They change only when the policy, the seed or the generator
// changes on purpose, in which case the fixtures are regenerated and this table is updated in the same commit.
describe("W1-S0-05 summary of the Sunrise Residency data set", () => {
  const d = generateDataset(SUNRISE, 20261130);
  const count = (name: string): number => (d.files[name] as unknown[]).length;

  it("W1-S0-05 the data set has the records the spec asks for", () => {
    expect(count("units")).toBe(200);
    expect(count("blocks")).toBe(4);
    expect(count("billing-runs")).toBe(12);
    expect(count("vendors")).toBe(5);
    expect(count("expenses")).toBe(60);
    expect(count("ticket-categories")).toBe(8);
    expect(count("tickets")).toBe(60);
    expect(count("polls")).toBe(2);
    expect(count("accounts")).toBe(61);
    expect(count("receipts")).toBe(count("payments"));
  });

  it("W1-S0-05 the whole data set stays small enough to commit", () => {
    const bytes = FILES.reduce((n, f) => n + JSON.stringify(d.files[f]).length, 0);
    expect(bytes).toBeLessThan(10_000_000);
  });

  it("W1-S0-05 the chart of accounts is exactly the template of chart-of-accounts.md: same codes, names, types and system flags", () => {
    const text = readFileSync(fileURLToPath(new URL("../../../../docs/04-specs/accounting/chart-of-accounts.md", import.meta.url)), "utf-8");
    const rows = [...text.matchAll(/^\| (\d{4}) \| (.+?) \| (Asset|Liability|Fund|Income|Expense) \|\s*(S?)\s*\|/gm)].map((m) => ({ code: m[1], name: m[2], type: (m[3] as string).toLowerCase(), system: m[4] === "S" }));
    expect(rows.length).toBe(61);
    expect(CHART.map((a) => ({ code: a.code, name: a.name, type: a.type, system: a.system }))).toEqual(rows);
  });
});
