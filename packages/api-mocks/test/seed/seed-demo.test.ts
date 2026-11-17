import { spawnSync } from "node:child_process";
import { existsSync, mkdtempSync, readdirSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

import { FILES } from "../../seed/dataset.ts";
import { outputProblem } from "../../seed/write.ts";

const SCRIPT = fileURLToPath(new URL("../../scripts/seed-demo.ts", import.meta.url));
const FIXTURES = fileURLToPath(new URL("../../fixtures", import.meta.url));
const SCANNER = fileURLToPath(new URL("../../../../tools/ci/check_fixtures_fiction.py", import.meta.url));
const run = (...args: string[]) => spawnSync("node", [SCRIPT, ...args], { encoding: "utf-8", maxBuffer: 64 * 1024 * 1024 });
const out = () => mkdtempSync(join(tmpdir(), "w1-s0-05-seed-")); // temp folders are left in place
const read = (dir: string, rel: string) => readFileSync(join(dir, rel), "utf-8");
const sha = (text: string) => createHash("sha256").update(text).digest("hex");

describe("W1-S0-05 make seed-demo (the generator command)", () => {
  const dir = out();
  const result = run("--out", dir);

  it("W1-S0-05 writes one envelope file per resource, the manifest and the allow list", () => {
    expect(result.status, result.stderr).toBe(0);
    const files = readdirSync(join(dir, "sunrise-residency")).sort();
    expect(files).toEqual([...FILES.map((f) => `${f}.json`), "manifest.json"].sort());
    expect(existsSync(join(dir, "fiction-allowlist.json"))).toBe(true);
    const units = JSON.parse(read(dir, "sunrise-residency/units.json"));
    expect(typeof units.society_id).toBe("string");
    expect(units.items).toHaveLength(200);
  });

  it("W1-S0-05 the manifest records the seed, the as-of date, the counts and a hash of every file", () => {
    const m = JSON.parse(read(dir, "sunrise-residency/manifest.json"));
    expect(m.seed).toBe(20261130);
    expect(m.as_of).toBe("2026-11-30");
    expect(m.society_id).toBe(JSON.parse(read(dir, "sunrise-residency/units.json")).society_id);
    for (const f of FILES) {
      const text = read(dir, `sunrise-residency/${f}.json`);
      expect(m.files[f].sha256, f).toBe(sha(text));
      expect(m.files[f].bytes, f).toBe(Buffer.byteLength(text));
      expect(m.files[f].count, f).toBe(JSON.parse(text).items.length);
    }
  });

  it("W1-S0-05 every file has one record per line and ends with a newline, so a regeneration gives a readable diff", () => {
    const text = read(dir, "sunrise-residency/units.json");
    expect(text.split("\n").length).toBeGreaterThan(200);
    expect(text.endsWith("]}\n")).toBe(true);
  });

  it("W1-S0-05 running it twice gives byte-identical output (deterministic)", () => {
    const again = out();
    expect(run("--out", again).status).toBe(0);
    for (const f of [...FILES.map((x) => `sunrise-residency/${x}.json`), "sunrise-residency/manifest.json", "fiction-allowlist.json"]) expect(read(again, f)).toBe(read(dir, f));
  });

  it("W1-S0-05 review: the output is the same in another time zone and another language setting", () => {
    const other = out();
    const r = spawnSync("node", [SCRIPT, "--out", other], { encoding: "utf-8", maxBuffer: 64 * 1024 * 1024, env: { ...process.env, TZ: "America/Los_Angeles", LANG: "tr_TR.UTF-8", LC_ALL: "tr_TR.UTF-8" } });
    expect(r.status, r.stderr).toBe(0);
    for (const f of [...FILES.map((x) => `sunrise-residency/${x}.json`), "sunrise-residency/manifest.json", "fiction-allowlist.json"]) expect(read(other, f), f).toBe(read(dir, f));
  });

  it("W1-S0-05 review: another shape may not be written into the committed fixtures folder by default", () => {
    expect(outputProblem("sunrise", false)).toBeNull();
    expect(outputProblem("small", true)).toBeNull();
    expect(outputProblem("large", true)).toBeNull();
    expect(outputProblem("small", false)).toContain("--out");
    expect(outputProblem("large", false)).toContain("--out");
  });

  it("W1-S0-05 the output passes the fiction scan (impossible phones, reserved emails, no long digit runs)", () => {
    const scan = spawnSync("python3", [SCANNER, dir], { encoding: "utf-8" });
    expect(scan.status, scan.stdout + scan.stderr).toBe(0);
  });

  it("W1-S0-05 a flag with no value is refused instead of writing to the default folder", () => {
    for (const flag of ["--out", "--shape"]) {
      const r = run(flag);
      expect(r.status).toBe(2);
      expect(r.stderr).toContain(flag);
    }
  });

  it("W1-S0-05 an unknown shape is refused and nothing is written", () => {
    const d = out();
    const r = run("--out", d, "--shape", "nowhere");
    expect(r.status).toBe(2);
    expect(readdirSync(d)).toEqual([]);
  });

  it("W1-S0-05 review: inherited object keys are not shapes, they are refused like any unknown name and nothing is written", () => {
    for (const name of ["constructor", "toString", "__proto__", "hasOwnProperty"]) {
      const d = out();
      const r = run("--out", d, "--shape", name);
      expect(r.status, name).toBe(2);
      expect(r.stderr, name).toContain("unknown shape");
      expect(readdirSync(d), name).toEqual([]);
    }
  });

  it("W1-S0-05 the other shapes of the spec can be written to a folder of their own", () => {
    const d = out();
    const r = run("--out", d, "--shape", "small");
    expect(r.status, r.stderr).toBe(0);
    expect(JSON.parse(read(d, "hasiru-apartments/units.json")).items).toHaveLength(60);
  });
});

describe("W1-S0-05 the committed fixtures", () => {
  it("W1-S0-05 are exactly what the generator produces now (CI fails if they are stale)", () => {
    const fresh = out();
    expect(run("--out", fresh).status).toBe(0);
    for (const f of [...FILES.map((x) => `sunrise-residency/${x}.json`), "sunrise-residency/manifest.json", "fiction-allowlist.json"]) expect(read(FIXTURES, f), f).toBe(read(fresh, f));
  });

  it("W1-S0-05 review: hold exactly the generator's files, so a file the generator no longer writes cannot linger", () => {
    expect(readdirSync(join(FIXTURES, "sunrise-residency")).sort()).toEqual([...FILES.map((f) => `${f}.json`), "manifest.json"].sort());
  });

  it("W1-S0-05 hold only Sunrise Residency, and stay under the 10 MB size cap", () => {
    expect(readdirSync(FIXTURES).filter((n) => !n.endsWith(".md")).sort()).toEqual(["fiction-allowlist.json", "sunrise-residency"]);
    let bytes = 0;
    for (const f of readdirSync(join(FIXTURES, "sunrise-residency"))) bytes += readFileSync(join(FIXTURES, "sunrise-residency", f)).length;
    expect(bytes).toBeLessThan(10_000_000);
  });

  it("W1-S0-05 pass the fiction scan", () => {
    const scan = spawnSync("python3", [SCANNER, FIXTURES], { encoding: "utf-8" });
    expect(scan.status, scan.stdout + scan.stderr).toBe(0);
  });
});
