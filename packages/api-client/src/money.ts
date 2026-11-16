// Money is an integer number of paise (ADR-0001). JSON has no bigint, so the generated `int64` fields are `number`.
// A safe integer reaches 9,007,199,254,740,991 paise (about Rs 90 trillion), far above any society ledger. Never use floats or parseFloat.
export type Paise = number;

export function isPaise(value: unknown): value is Paise {
  return typeof value === "number" && Number.isSafeInteger(value);
}
