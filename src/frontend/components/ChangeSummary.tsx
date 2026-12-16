import { Plan, Trip, Venue } from "../contracts";

type NamedPlace = { id: string; name: string };
type Props = {
  changes: string[];
  before: Trip;
  after: Plan;
  beforePlan?: Plan;
  venues: Venue[];
};

const labels: Partial<Record<keyof Trip, string>> = {
  mode: "Travel mode", campus: "Campus", city: "Destination", destination_name: "Destination name",
  timezone: "Time zone", start: "Start date", days: "Days", adults: "Travelers",
  budget: "Daily budget per person", food: "Daily food allowance per person", interests: "Interests",
  pace: "Pace", ranking: "Ranking preference", must: "Must-see places", avoid: "Places to avoid",
  first: "First-day window", last: "Last-day window", arrival: "Arrival time", departure: "Departure time",
  after: "Arrival buffer (minutes)", before: "Departure buffer (minutes)", margin: "Boarding buffer (minutes)",
  terminal: "Terminal", board: "Boarding time", travel_origin: "Travel origin", travel_date: "Outbound date",
  travel_earliest: "Earliest outbound time", return_date: "Return date", return_earliest: "Earliest return time",
  arrival_instant: "Confirmed arrival", departure_instant: "Confirmed departure", meal_break_minutes: "Meal break (minutes)",
};

function addNames(index: Map<string, Set<string>>, places: NamedPlace[]) {
  for (const place of places) {
    if (!place.id || !place.name) continue;
    const names = index.get(place.id) || new Set<string>();
    names.add(place.name);
    index.set(place.id, names);
  }
}

function namesFor(props: Props) {
  const names = new Map<string, Set<string>>();
  addNames(names, props.venues);
  addNames(names, props.before.places || []);
  addNames(names, props.after.trip.places || []);
  for (const plan of [props.beforePlan, props.after]) {
    for (const day of plan?.days || []) addNames(names, day.visits.map((visit) => visit.venue));
  }
  return names;
}

function displayValue(key: keyof Trip, value: unknown, names: Map<string, Set<string>>): string | undefined {
  if (value == null || value === "") return "None";
  if (key === "must" || key === "avoid") {
    if (!Array.isArray(value) || !value.every((v) => typeof v === "string")) return undefined;
    if (!value.length) return "None";
    return value.map((id) => {
      const matches = names.get(id);
      return matches?.size === 1 ? [...matches][0] : `Place ID: ${id}`;
    }).join(", ");
  }
  if (Array.isArray(value)) {
    if (!value.every((v) => typeof v === "string")) return undefined;
    return value.length ? value.join(key === "first" || key === "last" ? "–" : ", ") : "None";
  }
  if (typeof value === "boolean") return value ? "Yes" : "No";
  if (typeof value === "number" && (key === "budget" || key === "food")) return `$${(value / 100).toFixed(2)}`;
  if (typeof value === "string" || typeof value === "number") return String(value);
  return undefined;
}

export function formatChange(change: string, props: Omit<Props, "changes">): string {
  const match = /^([a-z_]+) · .* → .*$/s.exec(change);
  if (match) {
    const key = match[1] as keyof Trip;
    const label = labels[key];
    const before = props.before[key];
    const after = props.after.trip[key];
    if (label && JSON.stringify(before) !== JSON.stringify(after)) {
      const names = namesFor({ ...props, changes: [] });
      const oldValue = displayValue(key, before, names);
      const newValue = displayValue(key, after, names);
      if (oldValue !== undefined && newValue !== undefined) return `${label}: ${oldValue} → ${newValue}`;
    }
    return `Other change: ${change}`;
  }
  if (/^\d{4}-\d{2}-\d{2} · /.test(change)) return `Itinerary for ${change.replace(" · ", ": ")}`;
  return change;
}

export function ChangeSummary(props: Props) {
  if (!props.changes.length) return <p>No verified changes were proposed.</p>;
  return <ul>{props.changes.map((change, i) => <li key={i}>{formatChange(change, props)}</li>)}</ul>;
}
