import { useEffect, useState } from "react";
import { Day } from "../contracts";
import coords from "../catalog-coordinates.json";

type Suggestion = { id: string; name: string; lat: number; lon: number; detail: string };
export function FoodSuggestions({ day, enabled, fallback }: { day: Day; enabled: boolean; fallback?: {lat:number; lon:number} }) {
  const [places, setPlaces] = useState<Suggestion[]>([]);
  const [message, setMessage] = useState("");
  const first = day.visits[0]?.venue;
  const point = (first && (first.lat != null && first.lon != null ? {lat:first.lat, lon:first.lon} : (coords as Record<string,{lat:number;lon:number}>)[first.id])) || fallback;
  useEffect(() => {
    if (!enabled) return;
    if (!point) { setMessage("No location available for food suggestions on this day."); return; }
    let active = true;
    setMessage("Looking for nearby food…");
    const params = new URLSearchParams({lat:String(point.lat), lon:String(point.lon), interest:"food"});
    fetch("/api/v1/discovery/recommendations?" + params, {credentials:"same-origin"}).then((r) => { if (!r.ok) throw Error(); return r.json(); }).then((results: Suggestion[]) => { if (active) { setPlaces(results.slice(0,3)); setMessage(results.length ? "Nearby suggestions from OpenStreetMap. Check hours, prices and availability." : "No nearby food suggestions found."); } }).catch(() => { if (active) setMessage("Food suggestions are temporarily unavailable."); });
    return () => { active = false; };
  }, [enabled, day.date, point?.lat, point?.lon]);
  if (!enabled) return null;
  return <section className="food-suggestions" aria-label={`Food suggestions for ${day.date}`}><h4>Food suggestions</h4><p role="status">{message}</p><ul>{places.map((p) => <li key={p.id}><a href={`https://www.openstreetmap.org/${p.id.split("_")[1]}/${p.id.split("_")[2]}`} target="_blank" rel="noreferrer">{p.name}</a>{p.detail && ` · ${p.detail}`}</li>)}</ul><p>Suggestions are not scheduled or included in the estimated cost.</p></section>;
}
