import { execFileSync, spawnSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

import { CONTRACT, GENERATE, GENERATED, tempDir, tinyContract } from "./helpers.ts";

const run = (...args: string[]) => spawnSync("node", [GENERATE, ...args], { encoding: "utf-8" });
const read = (dir: string, file: string) => readFileSync(join(dir, file), "utf-8");

describe("W1-S0-04 generator", () => {
  it("W1-S0-04 writes schema.ts and operations.ts from a contract", () => {
    const out = tempDir();
    const result = run("--contract", tinyContract(), "--out", out);
    expect(result.status, result.stderr).toBe(0);
    expect(read(out, "schema.ts")).toContain("export interface paths");
    const operations = read(out, "operations.ts");
    expect(operations).toContain('operationId: "get_ping"');
    expect(operations).toContain('operationId: "post_thing"');
    expect(operations).toContain('feature: "res.things"');
    expect(operations).toContain("idempotent: true");
  });

  it("W1-S0-04 the output is identical on a second run (deterministic)", () => {
    const contract = tinyContract();
    const a = tempDir();
    const b = tempDir();
    run("--contract", contract, "--out", a);
    run("--contract", contract, "--out", b);
    for (const file of ["schema.ts", "operations.ts"]) expect(read(a, file)).toBe(read(b, file));
  });

  it("W1-S0-04 every generated file says it is generated and must not be edited", () => {
    const out = tempDir();
    run("--contract", tinyContract(), "--out", out);
    for (const file of ["schema.ts", "operations.ts"]) expect(read(out, file).split("\n")[0]).toContain("Do not edit by hand");
  });

  it("W1-S0-04 a flag with no value is refused instead of falling back to the default folder", () => {
    for (const flag of ["--out", "--contract"]) {
      const result = run(flag);
      expect(result.status).toBe(2);
      expect(result.stderr).toContain(flag);
    }
  });

  it("W1-S0-04 an unreadable contract fails and writes nothing", () => {
    const out = tempDir();
    const result = run("--contract", join(out, "missing.yaml"), "--out", out);
    expect(result.status).not.toBe(0);
    expect(existsSync(join(out, "schema.ts"))).toBe(false);
    expect(existsSync(join(out, "operations.ts"))).toBe(false);
  });

  it("W1-S0-04 a duplicate operationId is refused and nothing is written (the client table is keyed by it)", () => {
    const bad = tinyContract();
    execFileSync("python3", ["-c", `import sys; p=sys.argv[1]; t=open(p).read().replace('operationId: post_thing','operationId: get_ping'); open(p,'w').write(t)`, bad]);
    const out = tempDir();
    const result = run("--contract", bad, "--out", out);
    expect(result.status).not.toBe(0);
    expect(result.stderr).toContain("get_ping");
    expect(existsSync(join(out, "operations.ts"))).toBe(false);
  });

  it("W1-S0-04 an operation without an operationId is refused (the client and the mocks are keyed by it)", () => {
    const bad = tinyContract();
    execFileSync("python3", ["-c", `import sys; p=sys.argv[1]; t=open(p).read().replace('      operationId: get_ping\\n',''); open(p,'w').write(t)`, bad]);
    const result = run("--contract", bad, "--out", tempDir());
    expect(result.status).not.toBe(0);
    expect(result.stderr).toContain("operationId");
  });

  it("W1-S0-04 the committed generated files are exactly what the real contract produces (CI fails if stale)", () => {
    const out = tempDir();
    const result = run("--contract", CONTRACT, "--out", out);
    expect(result.status, result.stderr).toBe(0);
    for (const file of ["schema.ts", "operations.ts"]) expect(read(GENERATED, file)).toBe(read(out, file));
  });
});
