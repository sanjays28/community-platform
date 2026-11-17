// The society, its blocks, units, people and memberships. Everything is invented and deterministic for a given seed.
import type { components } from "@platform/api-client";

import { Rng } from "./rng.ts";
import { dayOf, iso, stamp } from "./calendar.ts";
import { fakeEmail, fakePhone } from "./fiction.ts";
import { uuid } from "./ids.ts";
import { DENIED_NAMES, FAMILY_NAMES, GIVEN_NAMES, GROUPS, type Language } from "./names.ts";

type Schemas = components["schemas"];
export type Society = Schemas["Society"];
export type Block = Schemas["Block"];
export type Unit = Schemas["Unit"];
export type Person = Schemas["Person"];
export type UnitMembership = Schemas["UnitMembership"];

export interface BlockShape {
  letter: string;
  name: string;
  firstFloor: number;
  floors: number;
  perFloor: number;
}

export interface Shape {
  slug: string;
  name: string;
  legalForm: string;
  communityType: string;
  blocks: readonly BlockShape[];
  /** Percent of 2 BHK among 2 and 3 BHK units; 100 for a society of 2 BHK only. Ignored when `bhk` is fixed. */
  twoBhkPercent: number;
  /** A fixed bedroom count for every unit (the 1 BHK block shape). */
  bhk?: number;
  /** Carpet areas in whole square feet by bedroom count (demo values, not a business rule). */
  carpet: Readonly<Record<number, readonly number[]>>;
  /** The demo billing policy (demo values, not a business rule): maintenance per sq ft of carpet area or flat, plus an optional flat sinking fund, in paise. */
  policy: { basis: "area" | "flat"; rate: number; sinking: number };
}

const towers = (names: string, floors: number, perFloor: number, firstFloor = 1): BlockShape[] =>
  names.split("").map((letter) => ({ letter, name: `Tower ${letter}`, firstFloor, floors, perFloor }));

export const SUNRISE: Shape = {
  slug: "sunrise-residency",
  name: "Sunrise Residency",
  legalForm: "Apartment owners' association",
  communityType: "apartment",
  blocks: towers("ABCD", 10, 5),
  twoBhkPercent: 60,
  carpet: { 2: [1000, 1050, 1100, 1150], 3: [1350, 1400, 1450, 1500, 1550] },
  // The demo policy of the spec's own worked examples: Rs 3.00 per sq ft plus a Rs 500 sinking fund per flat.
  policy: { basis: "area", rate: 300, sinking: 50000 },
};

export const SMALL_RWA: Shape = {
  slug: "hasiru-apartments",
  name: "Hasiru Apartments",
  legalForm: "Residents' welfare association",
  communityType: "apartment",
  blocks: towers("AB", 6, 5, 0),
  twoBhkPercent: 100,
  carpet: { 2: [900, 950, 1000, 1050] },
  // The spec says "flat rate billing" without an amount: Rs 1,500 per flat is a demo value.
  policy: { basis: "flat", rate: 150000, sinking: 0 },
};

export const LARGE_BLOCKS: Shape = {
  slug: "demo-housing-blocks",
  name: "Demo Housing Blocks",
  legalForm: "Residents' welfare association",
  communityType: "government_housing",
  blocks: towers("ABCDEF", 7, 12),
  twoBhkPercent: 0,
  bhk: 1,
  carpet: { 1: [450, 475, 500, 525, 550] },
  // The spec says "low maintenance amount" without a number: Rs 400 per flat is a demo value.
  policy: { basis: "flat", rate: 40000, sinking: 0 },
};

export interface BuiltSociety {
  shape: Shape;
  society: Society;
  blocks: Block[];
  units: Unit[];
  people: Person[];
  memberships: UnitMembership[];
  /** Three owners who act as the committee in approvals (president, secretary, treasurer). */
  officers: { president: Person; secretary: Person; treasurer: Person };
}

const pad3 = (n: number): string => String(n).padStart(3, "0");

export function buildSociety(shape: Shape, seed: number): BuiltSociety {
  const rng = new Rng(seed);
  const ns = shape.slug;
  const created = stamp(dayOf(2025, 10, 1));
  const society: Society = {
    id: uuid("society", 0, ns),
    version: 1,
    created_at: created,
    name: shape.name,
    legal_form: shape.legalForm,
    registration_no: "DEMO-REG-0001",
    address_line: "1 Sample Road",
    city: "Bengaluru",
    state_code: "KA",
    pincode: "000000",
    timezone: "Asia/Kolkata",
    fy_start_month: 4,
    default_language: "en",
    community_type: shape.communityType,
    status: "active",
  };

  const blocks: Block[] = shape.blocks.map((b, i) => ({
    id: uuid("block", i, ns),
    version: 1,
    created_at: created,
    name: b.name,
    floors: b.floors,
    sort_order: i + 1,
  }));

  const usedNames = new Set<string>();
  const people: Person[] = [];
  const memberships: UnitMembership[] = [];
  let personCounter = 0;

  const newPerson = (): Person => {
    let group = rng.int(100);
    let language: Language = "en";
    for (const g of GROUPS) {
      if (group < g.weight) {
        language = g.language;
        break;
      }
      group -= g.weight;
    }
    for (let attempt = 0; ; attempt++) {
      if (attempt > 10_000) throw new Error(`no unused name left for language ${language}: the name lists are too small for this society`);
      const given = rng.pick(GIVEN_NAMES[language]);
      const family = rng.pick(FAMILY_NAMES);
      const full = `${given} ${family}`;
      if (usedNames.has(full) || DENIED_NAMES.has(full)) continue;
      usedNames.add(full);
      const n = personCounter++;
      const person: Person = {
        id: uuid("person", n, ns),
        version: 1,
        created_at: created,
        full_name: full,
        phone_e164: fakePhone(n),
        email: fakeEmail(`${given}.${family}`, n),
        preferred_language: language,
        directory_visibility: rng.chance(60) ? "all" : rng.chance(80) ? "committee" : "hidden",
        has_login: rng.chance(70),
        units: [],
      };
      people.push(person);
      return person;
    }
  };

  const units: Unit[] = [];
  let unitCounter = 0;
  let membershipCounter = 0;
  const joined = iso(dayOf(2025, 10, 1));

  const link = (unit: Unit, person: Person, kind: UnitMembership["kind"], primary: boolean, billing: boolean): void => {
    memberships.push({
      id: uuid("membership", membershipCounter++, ns),
      version: 1,
      created_at: created,
      unit_id: unit.id,
      person_id: person.id,
      person_name: person.full_name,
      kind,
      is_primary_owner: primary,
      is_billing_contact: billing,
      valid_from: joined,
    });
    person.units.push({ unit_id: unit.id, unit_no: unit.unit_no, kind, is_billing_contact: billing });
  };

  shape.blocks.forEach((b, blockIndex) => {
    const block = blocks[blockIndex];
    if (!block) return;
    for (let f = 0; f < b.floors; f++) {
      const floor = b.firstFloor + f;
      for (let p = 1; p <= b.perFloor; p++) {
        const bhk = shape.bhk ?? (rng.chance(shape.twoBhkPercent) ? 2 : 3);
        const areas = shape.carpet[bhk] ?? [1000];
        const area = rng.pick(areas);
        const roll = rng.int(100);
        const occupancy: Unit["occupancy"] = roll < 70 ? "occupied" : roll < 95 ? "rented" : "vacant";
        const owner = newPerson();
        const tenant = occupancy === "rented" ? newPerson() : undefined;
        const tenantPays = tenant !== undefined && rng.chance(20);
        const unit: Unit = {
          id: uuid("unit", unitCounter++, ns),
          version: 1,
          created_at: created,
          block_id: block.id,
          block_name: block.name,
          unit_no: `${b.letter}-${pad3(floor * 100 + p)}`,
          floor,
          unit_type: "flat",
          bhk,
          carpet_area_sqft: `${area}.00`,
          built_status: "built",
          occupancy,
          parking_count: rng.chance(35) ? 2 : 1,
          owner_name: owner.full_name,
          billing_contact_name: tenantPays && tenant ? tenant.full_name : owner.full_name,
          outstanding_paise: 0,
        };
        units.push(unit);
        link(unit, owner, "owner", true, !tenantPays);
        if (tenant) link(unit, tenant, "tenant", false, tenantPays);
      }
    }
  });

  // Committee: the first owner of three different blocks (or of the first blocks, in a society with fewer blocks).
  const ownerOf = (unit: Unit | undefined): Person => {
    const person = people.find((x) => x.full_name === unit?.owner_name);
    if (!person) throw new Error("no owner for the committee");
    return person;
  };
  const firstUnitOfBlock = (i: number): Unit | undefined => units.find((u) => u.block_id === blocks[i % blocks.length]?.id);
  const officers = { president: ownerOf(firstUnitOfBlock(0)), secretary: ownerOf(firstUnitOfBlock(1)), treasurer: ownerOf(firstUnitOfBlock(2)) };
  for (const p of [officers.president, officers.secretary, officers.treasurer]) p.has_login = true;

  return { shape, society, blocks, units, people, memberships, officers };
}
