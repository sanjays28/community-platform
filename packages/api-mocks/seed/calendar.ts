// Dates as whole days since 1970-01-01, with no use of the clock or the Date object (the generator must be deterministic).
// Conversions follow Howard Hinnant's civil-date algorithms.
export type Day = number;

export function dayOf(year: number, month: number, day: number): Day {
  const y = month <= 2 ? year - 1 : year;
  const era = Math.floor(y / 400);
  const yoe = y - era * 400;
  const doy = Math.floor((153 * (month + (month > 2 ? -3 : 9)) + 2) / 5) + day - 1;
  const doe = yoe * 365 + Math.floor(yoe / 4) - Math.floor(yoe / 100) + doy;
  return era * 146097 + doe - 719468;
}

export function civil(days: Day): [number, number, number] {
  const z = days + 719468;
  const era = Math.floor(z / 146097);
  const doe = z - era * 146097;
  const yoe = Math.floor((doe - Math.floor(doe / 1460) + Math.floor(doe / 36524) - Math.floor(doe / 146096)) / 365);
  const doy = doe - (365 * yoe + Math.floor(yoe / 4) - Math.floor(yoe / 100));
  const mp = Math.floor((5 * doy + 2) / 153);
  const d = doy - Math.floor((153 * mp + 2) / 5) + 1;
  const m = mp < 10 ? mp + 3 : mp - 9;
  return [yoe + era * 400 + (m <= 2 ? 1 : 0), m, d];
}

const pad = (n: number, width = 2): string => String(n).padStart(width, "0");

export function iso(day: Day): string {
  const [y, m, d] = civil(day);
  return `${pad(y, 4)}-${pad(m)}-${pad(d)}`;
}

export function addDays(day: Day, n: number): Day {
  return day + n;
}

export function endOfMonth(day: Day): Day {
  const [y, m] = civil(day);
  return m === 12 ? dayOf(y + 1, 1, 1) - 1 : dayOf(y, m + 1, 1) - 1;
}

/** The same day of month n months later; a day that does not exist (31 February) becomes the last day of that month. */
export function addMonths(day: Day, n: number): Day {
  const [y, m, d] = civil(day);
  const index = y * 12 + (m - 1) + n;
  const year = Math.floor(index / 12);
  const month = (index % 12 + 12) % 12 + 1;
  const last = civil(endOfMonth(dayOf(year, month, 1)))[2];
  return dayOf(year, month, Math.min(d, last));
}

/** The society's financial year, April to March, as "2026-27". */
export function fiscalYear(day: Day): string {
  const [y, m] = civil(day);
  const start = m >= 4 ? y : y - 1;
  return `${start}-${pad((start + 1) % 100)}`;
}

/** A timestamp in the society's time zone (Asia/Kolkata, +05:30), for date-time fields. */
export function stamp(day: Day, hour = 10, minute = 0): string {
  return `${iso(day)}T${pad(hour)}:${pad(minute)}:00+05:30`;
}
