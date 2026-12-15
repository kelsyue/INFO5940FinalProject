import { Trip } from "../contracts";

const minute = (value: string) => { const [h, m] = value.split(":").map(Number); return h * 60 + m; };
const clock = (value: number) => `${String(Math.floor(value / 60)).padStart(2, "0")}:${String(value % 60).padStart(2, "0")}`;
function localBoundary(instant: string, delta: number, zone: string) {
  const date = new Date(Date.parse(instant) + delta * 60000);
  const parts = new Intl.DateTimeFormat("en-CA", { timeZone: zone, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", second: "2-digit", hourCycle: "h23" }).formatToParts(date);
  const get = (name: string) => parts.find((p) => p.type === name)?.value || "";
  return { date: `${get("year")}-${get("month")}-${get("day")}`, minutes: Number(get("hour")) * 60 + Number(get("minute")), seconds: Number(get("second")) };
}
export function travelWindows(t: Trip) {
  if (!t.start || !t.days || !t.first?.every(Boolean) || !t.last?.every(Boolean)) return [];
  const zone = t.timezone || "America/New_York";
  const arrival = t.arrival_instant ? localBoundary(t.arrival_instant, t.after, zone) : null;
  const departure = t.departure_instant ? localBoundary(t.departure_instant, -t.before, zone) : null;
  return Array.from({ length: t.days }, (_, i) => {
    const date = new Date(`${t.start}T00:00:00Z`); date.setUTCDate(date.getUTCDate() + i);
    const day = date.toISOString().slice(0, 10);
    const starts = [], ends = [];
    if (i > 0 && i < t.days - 1) { starts.push(540); ends.push(1080); }
    if (i === 0) { starts.push(minute(t.first![0])); ends.push(minute(t.first![1])); if (t.arrival) starts.push(minute(t.arrival) + t.after); }
    if (i === t.days - 1) { starts.push(minute(t.last![0])); ends.push(minute(t.last![1])); if (t.departure) ends.push(minute(t.departure) - t.before); }
    if (arrival) { if (day < arrival.date) starts.push(1440); else if (day === arrival.date) starts.push(arrival.minutes + (arrival.seconds ? 1 : 0)); }
    if (departure) { if (day > departure.date) ends.push(0); else if (day === departure.date) ends.push(departure.minutes); }
    const start = Math.max(...starts), end = Math.min(...ends);
    return { day, start, end };
  });
}
export function TravelWindowPreview({ t }: { t: Trip }) {
  if (!t.arrival_instant && !t.departure_instant) return null;
  let windows: ReturnType<typeof travelWindows>;
  try { windows = travelWindows(t); } catch { return <p role="alert">Travel times or the destination time zone could not be read. Check your trip details.</p>; }
  return <section className="travel-options" aria-label="Activity windows after travel buffers"><strong>Activity windows after travel buffers</strong><p>Times shown in {t.timezone || "America/New_York"}. Review these before creating your itinerary.</p><ul>{windows.map(({day,start,end}) => <li key={day}>{day}: {start >= end ? "No activity time fits. Adjust your window or travel time." : `${clock(start)}–${clock(end)}`}</li>)}</ul></section>;
}
