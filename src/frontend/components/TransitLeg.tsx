import { useState } from "react";
import { Api } from "../api";
import { Visit } from "../contracts";
type Leg = { mode: string; origin: string; destination: string; route: string; start: number; end: number };
type Result = { available: boolean; reason?: string; source?: string; routes?: { start: string; end: string; duration: number; legs: Leg[] }[] };
export function TransitLeg({ from, to, date, timezone, api }: { from: Visit; to: Visit; date: string; timezone: string; api?: Api }) {
  const [result, set] = useState<Result>();
  const [busy, setBusy] = useState(false);
  if (from.venue.lat == null || from.venue.lon == null || to.venue.lat == null || to.venue.lon == null || !api) return null;
  async function search() {
    setBusy(true);
    try {
      const time = `${String(Math.floor(from.end / 60)).padStart(2, "0")}:${String(from.end % 60).padStart(2, "0")}`;
      set(await api!<Result>("transit/route", "POST", { from_lat: from.venue.lat, from_lon: from.venue.lon, to_lat: to.venue.lat, to_lon: to.venue.lon, departure_date: date, departure_time: time, timezone }));
    } catch { set({ available: false, reason: "Transit lookup is unavailable." }); }
    finally { setBusy(false); }
  }
  return <div className="transit-lookup"><button type="button" disabled={busy} onClick={search}>{busy ? "Checking transit…" : "View transit options"}</button>
    {result && !result.available && <p role="status">{result.reason}</p>}
    {result?.available && <div><p>Routing data: {result.source}. Confirm current service. These routes have not been used to validate this itinerary.</p>{result.routes?.map((route, i) => <div className="route-card" key={i}><div className="route-card-heading"><strong>{Math.ceil(route.duration / 60)} min</strong><span>{route.start} – {route.end}</span></div><ol className="route-legs">{route.legs.map((leg, j) => <li key={j}><span className="route-mode">{leg.mode}{leg.route && ` · ${leg.route}`}</span><span>{leg.origin} <span aria-hidden="true">→</span> {leg.destination}</span></li>)}</ol></div>)}</div>}
  </div>;
}
