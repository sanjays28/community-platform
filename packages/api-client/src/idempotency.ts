// Every payment, approval and message-sending command sends an Idempotency-Key made when the form opens, so a double tap is safe
// (Eng 41, docs/03-engineering/39-backend-conventions.md section 39.5). The client never adds one on its own: a key per request
// would make a retry look like a new command.
export function newIdempotencyKey(): string {
  return globalThis.crypto.randomUUID();
}
