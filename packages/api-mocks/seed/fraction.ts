// Exact rational arithmetic with BigInt, so a money calculation stays exact until its single rounding step
// (docs/04-specs/accounting/calculation-rules.md section 3). No floating point anywhere.
const abs = (n: bigint): bigint => (n < 0n ? -n : n);

function gcd(a: bigint, b: bigint): bigint {
  let x = abs(a);
  let y = abs(b);
  while (y !== 0n) [x, y] = [y, x % y];
  return x;
}

/** Division that floors toward minus infinity. */
export function floorDiv(a: bigint, b: bigint): bigint {
  const q = a / b;
  return a % b !== 0n && a < 0n !== b < 0n ? q - 1n : q;
}

export class Fraction {
  readonly n: bigint;
  readonly d: bigint;

  constructor(n: bigint, d: bigint = 1n) {
    if (d === 0n) throw new Error("fraction with a zero denominator");
    const g = gcd(n, d) || 1n;
    const sign = d < 0n ? -1n : 1n;
    this.n = (sign * n) / g;
    this.d = (sign * d) / g;
  }

  add(other: Fraction): Fraction {
    return new Fraction(this.n * other.d + other.n * this.d, this.d * other.d);
  }

  mul(other: Fraction): Fraction {
    return new Fraction(this.n * other.n, this.d * other.d);
  }

  div(other: Fraction): Fraction {
    return new Fraction(this.n * other.d, this.d * other.n);
  }

  equals(other: Fraction): boolean {
    return this.n === other.n && this.d === other.d;
  }

  floor(): bigint {
    return floorDiv(this.n, this.d);
  }
}

/** Round half up (0.5 away from zero for positive values) to a multiple of `precision` (1 paisa, or 100 paise for the rupee). */
export function roundHalfUp(value: Fraction, precision: bigint): bigint {
  const scaled = value.div(new Fraction(precision)).add(new Fraction(1n, 2n));
  return scaled.floor() * precision;
}
