// A small seeded random number generator (mulberry32). Same seed, same numbers, on every machine and Node version:
// it uses only 32-bit integer operations. The generator never uses Math.random or the clock.
export class Rng {
  #state: number;

  constructor(seed: number) {
    this.#state = seed >>> 0;
  }

  /** The next unsigned 32-bit integer. */
  next(): number {
    this.#state = (this.#state + 0x6d2b79f5) >>> 0;
    let t = this.#state;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return (t ^ (t >>> 14)) >>> 0;
  }

  /** An integer from 0 up to, not including, max. */
  int(max: number): number {
    return this.next() % max;
  }

  pick<T>(items: readonly T[]): T {
    const item = items[this.int(items.length)];
    if (item === undefined) throw new Error("pick from an empty list");
    return item;
  }

  /** True for about `percent` out of 100 calls. */
  chance(percent: number): boolean {
    return this.int(100) < percent;
  }
}
