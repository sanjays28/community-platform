// Every payment, approval and message-sending command sends an Idempotency-Key made when the form opens, so a double tap is safe
// (Eng 41, docs/03-engineering/39-backend-conventions.md section 39.5). The client never adds one on its own: a key per request
// would make a retry look like a new command.
const HEX = Array.from({ length: 256 }, (_, i) => i.toString(16).padStart(2, "0"));

/**
 * A random UUID version 4. crypto.randomUUID exists only in secure contexts (https and localhost), so a plain-HTTP staging page or
 * an older WebView would throw; crypto.getRandomValues works everywhere. With neither, this throws instead of making a weak key.
 */
export function newIdempotencyKey(): string {
  const crypto = globalThis.crypto;
  if (typeof crypto?.randomUUID === "function") return crypto.randomUUID();
  if (typeof crypto?.getRandomValues !== "function") {
    throw new Error("No secure random source for an Idempotency-Key: crypto.getRandomValues is missing (add a crypto polyfill on this platform)");
  }
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  bytes[6] = ((bytes[6] ?? 0) & 0x0f) | 0x40; // version 4
  bytes[8] = ((bytes[8] ?? 0) & 0x3f) | 0x80; // variant 10
  const h = Array.from(bytes, (b) => HEX[b] ?? "00");
  return `${h.slice(0, 4).join("")}-${h.slice(4, 6).join("")}-${h.slice(6, 8).join("")}-${h.slice(8, 10).join("")}-${h.slice(10).join("")}`;
}
