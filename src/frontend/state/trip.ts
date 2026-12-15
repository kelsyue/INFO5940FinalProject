import { Trip } from "../contracts";
export const initial = (): Trip => ({
  mode: "General",
  campus: null,
  city: "NYC",
  start: new Intl.DateTimeFormat("sv-SE", {
    timeZone: "America/New_York",
  }).format(new Date()),
  days: 2,
  adults: 1,
  budget: 7500,
  food: 2500,
  interests: ["art", "history"],
  pace: "Balanced",
  ranking: "Interests",
  fuller_day: true,
  meal_break_minutes: 45,
  must: [],
  avoid: [],
  first: ["09:00", "18:00"],
  last: ["09:00", "18:00"],
  arrival: null,
  departure: null,
  after: 60,
  before: 90,
  margin: 15,
  terminal: null,
  board: null,
  confirmed: {},
});
export function update(t: Trip, d: Partial<Trip>): Trip {
  const n = { ...t, ...d };
  if (n.city !== t.city || n.mode !== t.mode || n.travel_origin !== t.travel_origin || n.travel_date !== t.travel_date || n.travel_earliest !== t.travel_earliest)
    Object.assign(n, { arrival_instant: null, arrival_source: null });
  if (n.city !== t.city || n.mode !== t.mode || n.travel_origin !== t.travel_origin || n.return_date !== t.return_date || n.return_earliest !== t.return_earliest)
    Object.assign(n, { departure_instant: null, departure_source: null });
  if (n.city !== t.city)
    Object.assign(n, { must: [], avoid: [], confirmed: {}, requested_meal_days: {}, places: d.places ?? [] });
  if (n.mode === "General") n.campus = null;
  if (n.mode === "General" || n.city !== "NYC")
    Object.assign(n, { terminal: null, board: null, margin: 15 });
  return n;
}
export type Edit = { t: Trip; set: (d: Partial<Trip>) => void };
