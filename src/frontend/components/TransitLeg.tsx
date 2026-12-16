import { useState } from "react";
import { Api } from "../api";
import { Visit } from "../contracts";
type Leg = { mode: string; origin: string; destination: string; route: string; start: number; end: number };
type Check = { status: "fits" | "conflicts" | "unverified"; reason: string };
type Result = { available: boolean; reason?: string; source?: string; routes?: { start: string; end: string; duration: number; legs: Leg[]; validation?: Check }[] };
export function TransitLeg({ from, to, date, timezone, api }: { from: Visit; to: Visit; date: string; timezone: string; api?: Api }) {
  const [response, set] = useState<{ key: string; result: Result }>();
  const [busy, setBusy] = useState(false);
  const key = JSON.stringify([from.venue.id, from.venue.lat, from.venue.lon, from.end, to.venue.id, to.venue.lat, to.venue.lon, to.start, date, timezone]);
  const result = response?.key === key ? response.result : undefined;
  if (from.venue.lat == null || from.venue.lon == null || to.venue.lat == null || to.venue.lon == null || !api) return null;
  const clock = (minutes: number) => `${String(Math.floor(minutes / 60)).padStart(2, "0")}:${String(minutes % 60).padStart(2, "0")}`;
  async function search() {
    setBusy(true);
    try {
      const found = await api!<Result>("transit/route", "POST", { from_lat: from.venue.lat, from_lon: from.venue.lon, to_lat: to.venue.lat, to_lon: to.venue.lon, departure_date: date, departure_time: clock(from.end), arrival_deadline: clock(to.start), timezone });
      set({ key, result: found });
    } catch { set({ key, result: { available: false, reason: "Transit lookup is unavailable; this leg is unverified." } }); }
    finally { setBusy(false); }
  }
  return <div className="transit-lookup"><button type="button" disabled={busy} onClick={search}>{busy ? "Checking transit…" : "View transit options"}</button>
    {result && !result.available && <p role="status">Unverified: {result.reason}</p>}
    {result?.available && <div><p>Routing data: {result.source}. This checks the displayed stop gap only; confirm current service. The itinerary is not automatically changed.</p>{result.routes?.map((route, i) => <div className="route-card" key={i}><div className="route-card-heading"><strong>{Math.ceil(route.duration / 60)} min</strong><span>{route.start} – {route.end}</span></div><p role="status">{route.validation?.status === "fits" ? "Fits this stop gap" : route.validation?.status === "conflicts" ? "Conflict with next stop" : "Unverified"}: {route.validation?.reason || "Route time validation is unavailable."}</p><ol className="route-legs">{route.legs.map((leg, j) => <li key={j}><span className="route-mode">{leg.mode}{leg.route && ` · ${leg.route}`}</span><span>{leg.origin} <span aria-hidden="true">→</span> {leg.destination}</span></li>)}</ol></div>)}</div>}
  </div>;
}
