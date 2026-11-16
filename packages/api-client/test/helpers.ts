import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

export const CONTRACT = fileURLToPath(new URL("../../../docs/04-specs/api/openapi.yaml", import.meta.url));
export const GENERATE = fileURLToPath(new URL("../scripts/generate.ts", import.meta.url));
export const GENERATED = fileURLToPath(new URL("../generated", import.meta.url));

/** A small contract for generator tests (nothing is deleted: temp folders are left in place). */
export function tinyContract(): string {
  const dir = mkdtempSync(join(tmpdir(), "w1-s0-04-client-"));
  const file = join(dir, "openapi.yaml");
  writeFileSync(
    file,
    [
      "openapi: 3.0.3",
      "info: {title: tiny, version: '1'}",
      "paths:",
      "  /v1/ping:",
      "    get:",
      "      operationId: get_ping",
      "      x-capability: public",
      "      x-scope: none",
      "      x-step-up: null",
      "      x-feature: null",
      "      x-feature-mode: null",
      "      x-requirements: [PLT-00]",
      "      responses:",
      "        '200': {description: ok, content: {application/json: {schema: {type: object, properties: {ok: {type: boolean}}}}}}",
      "  /v1/things:",
      "    post:",
      "      operationId: post_thing",
      "      x-capability: signed_in",
      "      x-scope: self",
      "      x-step-up: window",
      "      x-feature: res.things",
      "      x-feature-mode: reads_allowed",
      "      x-requirements: [PLT-01, PLT-02]",
      "      parameters:",
      "        - {name: Idempotency-Key, in: header, required: true, schema: {type: string}}",
      "      responses:",
      "        '204': {description: no content}",
      "",
    ].join("\n"),
  );
  return file;
}

export function tempDir(): string {
  return mkdtempSync(join(tmpdir(), "w1-s0-04-out-"));
}
