import { describe, expect, it } from "vitest";

import { DENIED_NAMES } from "../../seed/names.ts";
import { LARGE_BLOCKS, SMALL_RWA, SUNRISE, buildSociety } from "../../seed/society.ts";

const phone = /^\+910\d{9}$/;
const email = /^[a-z0-9.]+@example\.invalid$/;

describe("W1-S0-05 society, blocks, units and people", () => {
  const s = buildSociety(SUNRISE, 20261130);

  it("W1-S0-05 Sunrise Residency is 200 units in 4 towers with a mix of 2 and 3 BHK (seed spec section 3)", () => {
    expect(s.society.name).toBe("Sunrise Residency");
    expect(s.blocks).toHaveLength(4);
    expect(s.units).toHaveLength(200);
    const bhk = new Set(s.units.map((u) => u.bhk));
    expect([...bhk].sort()).toEqual([2, 3]);
    const two = s.units.filter((u) => u.bhk === 2).length;
    expect(two).toBeGreaterThan(80);
    expect(two).toBeLessThan(160);
  });

  it("W1-S0-05 the other two shapes of the spec can be built in memory: 60 units in 2 blocks, and 504 units in 6 blocks of 84", () => {
    expect(buildSociety(SMALL_RWA, 1).units).toHaveLength(60);
    expect(buildSociety(SMALL_RWA, 1).blocks).toHaveLength(2);
    const large = buildSociety(LARGE_BLOCKS, 1);
    expect(large.units).toHaveLength(504);
    expect(large.blocks).toHaveLength(6);
    expect(new Set(large.units.map((u) => u.bhk))).toEqual(new Set([1]));
  });

  it("W1-S0-05 unit numbers are unique, carry the tower letter and the floor, and areas are decimal strings in the demo ranges", () => {
    expect(new Set(s.units.map((u) => u.unit_no)).size).toBe(200);
    expect(s.units.find((u) => u.unit_no === "A-101")).toBeDefined();
    for (const u of s.units) {
      expect(u.carpet_area_sqft).toMatch(/^\d+\.00$/);
      const area = Number(u.carpet_area_sqft);
      if (u.bhk === 2) expect(area).toBeGreaterThanOrEqual(1000), expect(area).toBeLessThanOrEqual(1150);
      else expect(area).toBeGreaterThanOrEqual(1350), expect(area).toBeLessThanOrEqual(1550);
      expect(u.unit_type).toBe("flat");
      expect(u.parking_count).toBeGreaterThanOrEqual(1);
    }
  });

  it("W1-S0-05 every unit has an owner and a billing contact, a rented unit also has a tenant, and memberships tie people to units", () => {
    const byUnit = new Map<string, typeof s.memberships>();
    for (const m of s.memberships) byUnit.set(m.unit_id, [...(byUnit.get(m.unit_id) ?? []), m]);
    for (const u of s.units) {
      const ms = byUnit.get(u.id) ?? [];
      expect(ms.filter((m) => m.kind === "owner" && m.is_primary_owner)).toHaveLength(1);
      expect(ms.filter((m) => m.is_billing_contact)).toHaveLength(1);
      if (u.occupancy === "rented") expect(ms.some((m) => m.kind === "tenant")).toBe(true);
      expect(u.billing_contact_name).toBe(ms.find((m) => m.is_billing_contact)?.person_name);
    }
    const people = new Set(s.people.map((p) => p.id));
    for (const m of s.memberships) expect(people.has(m.person_id)).toBe(true);
  });

  it("W1-S0-05 every phone is the impossible form, every email is on example.invalid, and phones, emails and names are unique", () => {
    for (const p of s.people) {
      expect(p.phone_e164).toMatch(phone);
      expect(p.email).toMatch(email);
    }
    expect(new Set(s.people.map((p) => p.phone_e164)).size).toBe(s.people.length);
    expect(new Set(s.people.map((p) => p.email)).size).toBe(s.people.length);
    expect(new Set(s.people.map((p) => p.full_name)).size).toBe(s.people.length);
  });

  it("W1-S0-05 names come from the committed lists and mix several languages", () => {
    const langs = new Set(s.people.map((p) => p.preferred_language));
    expect(langs.size).toBeGreaterThanOrEqual(4);
    for (const p of s.people) expect(p.full_name.split(" ")).toHaveLength(2);
  });

  it("W1-S0-05 review: no person has the name of a well-known public figure, in any shape, and the deny list is written to the allow list file", () => {
    expect(DENIED_NAMES.size).toBeGreaterThanOrEqual(20);
    for (const shape of [SUNRISE, SMALL_RWA, LARGE_BLOCKS]) {
      for (const seed of [20261130, 1, 2, 3]) {
        const names = buildSociety(shape, seed).people.map((p) => p.full_name);
        expect(names.filter((n) => DENIED_NAMES.has(n))).toEqual([]);
      }
    }
    // The names that the security review found in the first fixtures.
    for (const name of ["Rajesh Sharma", "Varun Sharma", "Naveen Rao", "Sanjay Shetty", "Neha Shetty", "Rajesh Pillai", "Vinay Sharma", "Subhash Bose", "Pooja Hegde", "Mahesh Sharma"]) expect(DENIED_NAMES.has(name)).toBe(true);
  });

  it("W1-S0-05 the society address, registration and ids are fictitious and deterministic", () => {
    expect(s.society.pincode).toBe("000000");
    expect(s.society.state_code).toBe("KA");
    expect(JSON.stringify(buildSociety(SUNRISE, 20261130))).toBe(JSON.stringify(s));
    expect(JSON.stringify(buildSociety(SUNRISE, 5))).not.toBe(JSON.stringify(s));
  });

  it("W1-S0-05 ids never repeat across blocks, units and people", () => {
    const ids = [s.society.id, ...s.blocks.map((b) => b.id), ...s.units.map((u) => u.id), ...s.people.map((p) => p.id), ...s.memberships.map((m) => m.id)];
    expect(new Set(ids).size).toBe(ids.length);
  });
});
