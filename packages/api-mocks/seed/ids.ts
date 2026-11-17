// Deterministic ids: a UUID version 4 made from a kind and a number, so ids never change between runs and never collide.
function mix(seed: number, text: string): number {
  let h = seed >>> 0;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 0x01000193) >>> 0;
  h ^= h >>> 16;
  h = Math.imul(h, 0x85ebca6b) >>> 0;
  h ^= h >>> 13;
  h = Math.imul(h, 0xc2b2ae35) >>> 0;
  return (h ^ (h >>> 16)) >>> 0;
}

const hex = (n: number): string => n.toString(16).padStart(8, "0");

export function uuid(kind: string, index: number, namespace = "demo-society"): string {
  const key = `${namespace}:${kind}:${index}`;
  const a = hex(mix(0x811c9dc5, key));
  const b = hex(mix(0x1b873593, key));
  const c = hex(mix(0xcc9e2d51, key));
  const d = hex(mix(0xe6546b64, key));
  const variant = "89ab"[parseInt(c.charAt(0), 16) % 4];
  return `${a}-${b.slice(0, 4)}-4${b.slice(5, 8)}-${variant}${c.slice(1, 4)}-${c.slice(4)}${d}`;
}
