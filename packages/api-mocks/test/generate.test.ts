import { spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

import { operations } from "@platform/api-client";
import { CONTRACT, GENERATE, GENERATED } from "./helpers.ts";

const run = (...args: string[]) => spawnSync("node", [GENERATE, ...args], { encoding: "utf-8" });
const read = (dir: string, file: string) => readFileSync(join(dir, file), "utf-8");
const tempDir = () => mkdtempSync(join(tmpdir(), "w1-s0-04-mocks-"));

function tinyContract(withOperationId = true, extra: string[] = []): string {
  const file = join(tempDir(), "openapi.yaml");
  writeFileSync(
    file,
    [
      "openapi: 3.0.3",
      "info: {title: tiny, version: '1'}",
      "paths:",
      "  /v1/things/{thing_id}:",
      "    get:",
      withOperationId ? "      operationId: get_thing" : "      summary: no id",
      "      responses:",
      "        '200': {description: ok, content: {application/json: {schema: {$ref: '#/components/schemas/Thing'}}}}",
      "        '404': {description: missing}",
      "    delete:",
      "      operationId: delete_thing",
      "      responses:",
      "        '204': {description: gone}",
      ...extra,
      "components:",
      "  schemas:",
      "    Thing: {type: object, properties: {id: {type: string}}}",
      "",
    ].join("\n"),
  );
  return file;
}

describe("W1-S0-04 mock generator", () => {
  it("W1-S0-04 writes operations.ts and schemas.json with msw-style paths and the success status of each operation", () => {
    const out = tempDir();
    const result = run("--contract", tinyContract(), "--out", out);
    expect(result.status, result.stderr).toBe(0);
    const text = read(out, "operations.ts");
    expect(text).toContain('operationId: "get_thing"');
    expect(text).toContain('path: "/v1/things/:thing_id"');
    expect(text).toContain("status: 200");
    expect(text).toContain("status: 204");
    expect(Object.keys(JSON.parse(read(out, "schemas.json")))).toEqual(["Thing"]);
  });

  it("W1-S0-04 the output is identical on a second run", () => {
    const contract = tinyContract();
    const a = tempDir();
    const b = tempDir();
    run("--contract", contract, "--out", a);
    run("--contract", contract, "--out", b);
    for (const file of ["operations.ts", "schemas.json"]) expect(read(a, file)).toBe(read(b, file));
  });

  it("W1-S0-04 operations.ts says it is generated and must not be edited", () => {
    const out = tempDir();
    run("--contract", tinyContract(), "--out", out);
    expect(read(out, "operations.ts").split("\n")[0]).toContain("Do not edit by hand");
  });

  it("W1-S0-04 a flag with no value is refused instead of falling back to the default folder", () => {
    for (const flag of ["--out", "--contract"]) {
      const result = run(flag);
      expect(result.status).toBe(2);
      expect(result.stderr).toContain(flag);
    }
  });

  it("W1-S0-04 an operation without an operationId is refused", () => {
    const result = run("--contract", tinyContract(false), "--out", tempDir());
    expect(result.status).not.toBe(0);
    expect(result.stderr).toContain("operationId");
  });

  it("W1-S0-04 a duplicate operationId is refused and nothing is written", () => {
    const contract = tinyContract(true, ["  /v1/other:", "    get:", "      operationId: get_thing", "      responses:", "        '200': {description: ok}"]);
    const out = tempDir();
    const result = run("--contract", contract, "--out", out);
    expect(result.status).not.toBe(0);
    expect(result.stderr).toContain("get_thing");
    expect(existsSync(join(out, "operations.ts"))).toBe(false);
  });

  it("W1-S0-04 an operation without any 2xx response is refused", () => {
    const contract = tinyContract(true, ["  /v1/broken:", "    get:", "      operationId: get_broken", "      responses:", "        '404': {description: missing}"]);
    const result = run("--contract", contract, "--out", tempDir());
    expect(result.status).not.toBe(0);
    expect(result.stderr).toContain("get_broken");
  });

  it("W1-S0-04 a method msw cannot mock (TRACE) is refused, never skipped, so no operation is left without a handler", () => {
    const contract = tinyContract(true, ["  /v1/traced:", "    trace:", "      operationId: trace_it", "      responses:", "        '200': {description: ok}"]);
    const out = tempDir();
    const result = run("--contract", contract, "--out", out);
    expect(result.status).not.toBe(0);
    expect(result.stderr).toContain("TRACE");
    expect(existsSync(join(out, "operations.ts"))).toBe(false);
  });

  it("W1-S0-04 the committed generated files are exactly what the real contract produces (CI fails if stale)", () => {
    const out = tempDir();
    const result = run("--contract", CONTRACT, "--out", out);
    expect(result.status, result.stderr).toBe(0);
    for (const file of ["operations.ts", "schemas.json"]) expect(read(GENERATED, file)).toBe(read(out, file));
  });

  it("W1-S0-04 the mock table and the client table list the same operations", async () => {
    const { mockOperations } = await import("../generated/operations.ts");
    expect(mockOperations.map((o) => o.operationId).sort()).toEqual(operations.map((o) => o.operationId).sort());
  });
});
