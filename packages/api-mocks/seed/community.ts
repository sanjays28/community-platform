// Tickets, notices and polls for a demo society. Fictional, short, English only, and free of personal details and legal wording
// (Kannada and other languages come with the i18n ticket). The eight categories are the ones of HLP-02 in the helpdesk module.
import type { components } from "@platform/api-client";

import { addDays, dayOf, stamp, type Day } from "./calendar.ts";
import { uuid } from "./ids.ts";
import { Rng } from "./rng.ts";
import type { BuiltSociety, Person } from "./society.ts";
import { AS_OF, START } from "./simulate.ts";

type Schemas = components["schemas"];
export type TicketCategory = Schemas["TicketCategory"];
export type Ticket = Schemas["Ticket"];
export type TicketEvent = Schemas["TicketEvent"];
export type Notice = Schemas["Notice"];
export type Poll = Schemas["Poll"];

const CATEGORIES: ReadonlyArray<{ name: string; safety: boolean; titles: readonly string[] }> = [
  { name: "Plumbing", safety: false, titles: ["Water leak near the stairwell", "Low water pressure on the top floor", "Dripping tap in the common washroom"] },
  { name: "Electrical", safety: true, titles: ["Corridor light not working", "Flickering lights in the parking area", "Exposed wire near the meter room"] },
  { name: "Lift", safety: true, titles: ["Lift stops between floors", "Lift door closes too fast", "Lift display not working"] },
  { name: "Security", safety: false, titles: ["Gate left open at night", "Visitor register not filled", "Broken light at the main gate"] },
  { name: "Housekeeping", safety: false, titles: ["Staircase not cleaned", "Garbage not collected from the lobby", "Overflowing dustbin near the lift"] },
  { name: "Parking", safety: false, titles: ["Vehicle parked in a reserved slot", "Visitor vehicle blocking the ramp", "Faded parking markings"] },
  { name: "Noise", safety: false, titles: ["Loud music late at night", "Drilling outside permitted hours", "Noise from the common hall"] },
  { name: "Others", safety: false, titles: ["Request for a notice board", "Garden bench is broken", "Suggestion for a recycling bin"] },
];

const STATUSES: ReadonlyArray<[Ticket["status"], number]> = [["new", 6], ["assigned", 6], ["in_progress", 8], ["waiting", 4], ["resolved", 8], ["closed", 22], ["reopened", 3], ["cancelled", 3]];

/** A timestamp `minutes` after a day and time, with integer arithmetic only. */
function after(day: Day, hour: number, minutes: number): string {
  const total = hour * 60 + minutes;
  return stamp(day + Math.floor(total / 1440), Math.floor((total % 1440) / 60), total % 60);
}

export function buildCategories(ns: string): TicketCategory[] {
  return CATEGORIES.map((c, i) => ({
    id: uuid("ticket-category", i, ns),
    name: c.name,
    is_safety: c.safety,
    sla_first_response_minutes: c.safety ? 15 : 60,
    sla_resolution_minutes: c.safety ? 240 : 1440,
    is_active: true,
  }));
}

export function buildTickets(built: BuiltSociety, categories: TicketCategory[], rng: Rng): Ticket[] {
  const ns = built.shape.slug;
  const people = built.people;
  const staff: Person[] = [built.officers.secretary, built.officers.treasurer, built.officers.president];
  const tickets: Ticket[] = [];
  let eventCounter = 0;
  const plan = STATUSES.flatMap(([status, n]) => Array.from({ length: n }, () => status));
  for (let i = 0; i < plan.length; i++) {
    const status = plan[i] as Ticket["status"];
    const spec = CATEGORIES[i % CATEGORIES.length] as (typeof CATEGORIES)[number];
    const category = categories[i % CATEGORIES.length] as TicketCategory;
    const created = START + 10 + rng.int(AS_OF - START - 40);
    const raiser = rng.pick(people);
    const unitLink = raiser.units[0];
    const unit = unitLink ? built.units.find((u) => u.id === unitLink.unit_id) : undefined;
    const common = rng.chance(35) || !unit;
    const hour = 9 + rng.int(9);
    const assignee = staff[i % staff.length] as Person;
    const respondBy = after(created, hour, category.sla_first_response_minutes);
    const resolveBy = after(created, hour, category.sla_resolution_minutes);
    const events: TicketEvent[] = [];
    const event = (kind: TicketEvent["kind"], actor: string, day: Day, body?: string, from?: string, to?: string): void => {
      events.push({ id: uuid("ticket-event", eventCounter++, ns), kind, actor_name: actor, created_at: after(day, hour, 30), attachment_file_ids: [], ...(body ? { body } : {}), ...(from ? { from_status: from } : {}), ...(to ? { to_status: to } : {}) });
    };
    const progressed = status !== "new" && status !== "cancelled";
    if (progressed) event("assignment", assignee.full_name, created, `Assigned to ${assignee.full_name}`);
    if (["in_progress", "waiting", "resolved", "closed", "reopened"].includes(status)) event("status_change", assignee.full_name, created + 1, undefined, "assigned", "in_progress");
    if (status === "waiting") event("status_change", assignee.full_name, created + 2, "Waiting for a spare part", "in_progress", "waiting");
    const resolvedDay = ["resolved", "closed", "reopened"].includes(status) ? created + 2 + rng.int(4) : undefined;
    if (resolvedDay !== undefined) event("status_change", assignee.full_name, resolvedDay, "Resolved and checked", "in_progress", "resolved");
    if (status === "closed") event("status_change", raiser.full_name, (resolvedDay ?? created) + 1, undefined, "resolved", "closed");
    if (status === "reopened") event("status_change", raiser.full_name, (resolvedDay ?? created) + 2, "The problem is back", "resolved", "reopened");
    if (status === "cancelled") event("status_change", raiser.full_name, created, "Raised by mistake", "new", "cancelled");
    const open = ["new", "assigned", "in_progress", "reopened"].includes(status);
    const breached = open && addDays(created, Math.floor(category.sla_resolution_minutes / 1440)) + 1 < AS_OF && rng.chance(60);
    tickets.push({
      id: uuid("ticket", i, ns),
      version: 1,
      created_at: stamp(created, hour),
      number: `T-${String(i + 1).padStart(6, "0")}`,
      category_id: category.id,
      category_name: category.name,
      ...(unit ? { unit_id: unit.id, unit_no: unit.unit_no, block_id: unit.block_id ?? "", block_name: unit.block_name ?? "" } : {}),
      location_text: common ? `${unit?.block_name ?? "Tower A"} common area` : `Flat ${unit?.unit_no}`,
      title: spec.titles[i % spec.titles.length] as string,
      description: "Reported by a resident. Please check and update.",
      priority: spec.safety ? "urgent" : (["low", "normal", "normal", "high"] as const)[rng.int(4)] as Ticket["priority"],
      status,
      raised_by_name: raiser.full_name,
      ...(progressed ? { assignee_user_id: assignee.id, assignee_name: assignee.full_name } : {}),
      first_response_due_at: respondBy,
      resolution_due_at: resolveBy,
      sla_breached: breached,
      ...(resolvedDay !== undefined ? { resolved_at: after(resolvedDay, hour, 20) } : {}),
      ...(status === "closed" && rng.chance(60) ? { rating: 3 + rng.int(3) } : {}),
      attachment_file_ids: [],
      events,
    });
  }
  return tickets;
}

interface NoticeSpec {
  title: string;
  body: string;
  category: Notice["category"];
  status: Notice["status"];
  day: Day;
  ack?: boolean;
  emergency?: boolean;
  pinned?: boolean;
}

const D = (m: number, d: number, y = 2026): Day => dayOf(y, m, d);

export function buildNotices(built: BuiltSociety, ns: string): Notice[] {
  const author = built.officers.secretary.full_name;
  const specs: NoticeSpec[] = [
    { title: "Annual lift maintenance on Saturday", body: "The lifts of all towers will be serviced on Saturday between 10 am and 1 pm. Please use the stairs during this time.", category: "maintenance", status: "sent", day: D(1, 14) },
    { title: "General body meeting in December", body: "The general body meeting will be held in the community hall. The agenda is on the notice board.", category: "meeting", status: "sent", day: D(11, 20), ack: true, pinned: true },
    { title: "Water tank cleaning", body: "The overhead tanks will be cleaned on Sunday. Water supply may be interrupted for two hours.", category: "maintenance", status: "sent", day: D(3, 6) },
    { title: "Festival celebration in the community hall", body: "Residents are invited for the festival celebration in the community hall on Friday evening.", category: "event", status: "sent", day: D(10, 12) },
    { title: "Maintenance invoices for this month are out", body: "This month's maintenance invoices are available in the app. The last date for payment without a late charge is the 20th.", category: "finance", status: "sent", day: D(11, 5) },
    { title: "Water supply interrupted this evening", body: "The water supply will be off from 5 pm to 8 pm today for a pipe repair.", category: "emergency", status: "sent", day: D(7, 22), emergency: true },
    { title: "Parking rules reminder", body: "Please park only in your allotted slot. Visitor vehicles should use the visitor area.", category: "general", status: "archived", day: D(2, 9) },
    { title: "Fire drill next month", body: "A fire drill will be held next month. Details will follow.", category: "general", status: "scheduled", day: D(12, 3) },
    { title: "Draft: terrace cleaning schedule", body: "Draft schedule for the terrace cleaning. Not yet sent.", category: "maintenance", status: "draft", day: D(11, 28) },
    { title: "Security desk timings", body: "The security desk is staffed round the clock. Please carry your gate pass at night.", category: "general", status: "sent", day: D(5, 18) },
  ];
  return specs.map((s, i) => ({
    id: uuid("notice", i, ns),
    version: 1,
    created_at: stamp(s.status === "sent" || s.status === "archived" ? s.day : s.day, 9),
    title: s.title,
    body_md: s.body,
    category: s.category,
    audience: { all: true },
    translations: {},
    attachment_file_ids: [],
    requires_ack: s.ack === true,
    is_emergency: s.emergency === true,
    pinned: s.pinned === true,
    ...(s.status === "scheduled" ? { scheduled_at: stamp(s.day, 9) } : {}),
    ...(s.status === "sent" || s.status === "archived" ? { sent_at: stamp(s.day, 9, 5) } : {}),
    expires_at: stamp(s.day + 30, 23, 59),
    status: s.status,
    created_by_name: author,
  }));
}

export function buildPolls(built: BuiltSociety, ns: string): Poll[] {
  const eligible = built.units.length;
  const option = (poll: number, n: number, label: string) => ({ id: uuid("poll-option", poll * 10 + n, ns), label });
  return [
    {
      id: uuid("poll", 0, ns), version: 1, created_at: stamp(D(9, 1), 9),
      question: "Should the community hall be open until 10 pm on weekends?",
      options: [option(0, 0, "Yes"), option(0, 1, "No"), option(0, 2, "No opinion")],
      allow_multiple: false, anonymous: true, eligibility: "owners", results_visibility: "after_close",
      opens_at: stamp(D(9, 5), 9), closes_at: stamp(D(9, 19), 21), status: "closed", eligible_units: eligible, votes_cast: Math.floor(eligible * 0.66),
    },
    {
      id: uuid("poll", 1, ns), version: 1, created_at: stamp(D(11, 18), 9),
      question: "Which day suits the festival celebration best?",
      options: [option(1, 0, "Friday evening"), option(1, 1, "Saturday evening"), option(1, 2, "Sunday morning")],
      allow_multiple: false, anonymous: true, eligibility: "owners_and_tenants", results_visibility: "after_close",
      opens_at: stamp(D(11, 20), 9), closes_at: stamp(D(12, 8), 21), status: "open", eligible_units: eligible, votes_cast: Math.floor(eligible * 0.31),
    },
  ];
}


