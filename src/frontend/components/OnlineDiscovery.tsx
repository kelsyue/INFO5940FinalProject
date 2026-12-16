import { useEffect, useRef, useState } from "react";
import { Edit } from "../state/trip";
import { Api } from "../api";
import { OnlinePlace } from "../contracts";
import L from "leaflet";
import coords from "../catalog-coordinates.json";
import "leaflet/dist/leaflet.css";

type Place = { id: string; name: string; lat: number; lon: number; detail: string; category: string };
async function lookup(path: string): Promise<Place[]> {
  const response = await fetch("/api/v1/discovery/" + path, { credentials: "same-origin" });
  if (!response.ok) throw new Error("Online search is unavailable. Try again later.");
  return response.json();
}

export function PlacesMap({ places }: { places: OnlinePlace[] }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!ref.current || !places.length) return;
    const map = L.map(ref.current, { scrollWheelZoom: false });
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>', maxZoom: 19 }).addTo(map);
    const bounds: L.LatLngTuple[] = [];
    places.forEach((place, i) => {
      const point: L.LatLngTuple = [place.lat, place.lon];
      bounds.push(point);
      L.circleMarker(point, { radius: 9, color: "#a5373e", fillOpacity: 0.8 }).addTo(map).bindTooltip(`${i + 1}. ${place.name}`, { direction: "top" });
    });
    if (bounds.length === 1) map.setView(bounds[0], 13); else map.fitBounds(bounds, { padding: [30, 30], maxZoom: 14 });
    return () => { map.remove(); };
  }, [places]);
  if (!places.length) return null;
  return <section><h3>Places on your map</h3><p>Map tiles are loaded from OpenStreetMap.</p><div ref={ref} style={{ height: 300, borderRadius: 12 }} aria-label="Map of selected places" /><ol>{places.map((p) => <li key={p.id}>{p.name}</li>)}</ol></section>;
}

export function DestinationSearch({ t, set }: Edit) {
  const [query, setQuery] = useState("");
  const [matches, setMatches] = useState<Place[]>([]);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  async function search() {
    setBusy(true); setMessage("");
    try { const data = await lookup("search?q=" + encodeURIComponent(query)); setMatches(data); if (!data.length) setMessage("No destinations found. Try another search."); }
    catch { setMatches([]); setMessage("Destination search is unavailable. Please try again."); }
    finally { setBusy(false); }
  }
  async function chooseDestination(place: Place) {
    setBusy(true); setMessage("");
    try {
      const params = new URLSearchParams({ lat: String(place.lat), lon: String(place.lon) });
      const response = await fetch("/api/v1/discovery/timezone?" + params, { credentials: "same-origin" });
      if (!response.ok) throw new Error();
      const data: { timezone: string } = await response.json();
      if (!data.timezone) throw new Error();
      set({ city: place.id, destination_name: [place.name, place.detail].filter(Boolean).join(", "), destination_lat: place.lat, destination_lon: place.lon, timezone: data.timezone, places: [], must: [], avoid: [], confirmed: {} });
      setMatches([]); setQuery(""); setMessage("");
    } catch { setMessage("Could not determine the time zone for this destination. Please try again."); }
    finally { setBusy(false); }
  }
  function chooseCity(city: string) {
    set({ city, destination_name: null, destination_lat: null, destination_lon: null, timezone: "America/New_York", places: [], must: [], avoid: [], confirmed: {} });
    setMatches([]); setQuery(""); setMessage("");
  }
  return <div className="destination-field">
    <label htmlFor="destination-search">Destination</label>
    <div className="search-box"><input id="destination-search" type="search" aria-label="Search destinations" value={query} onChange={(e) => setQuery(e.target.value)} placeholder={t.destination_name || (t.city === "NYC" ? "New York City" : "Washington, DC")} onKeyDown={(e) => { if (e.key === "Enter") { e.preventDefault(); if (query.trim().length >= 2 && !busy) search(); } }} /><button type="button" disabled={busy || query.trim().length < 2} onClick={search}>Search</button></div>
    <p className="destination-source">Searches use OpenStreetMap data.</p>
    <div className="destination-quick"><span>Quick picks</span><button type="button" aria-pressed={t.city === "NYC"} onClick={() => chooseCity("NYC")}>New York City</button><button type="button" aria-pressed={t.city === "DC"} onClick={() => chooseCity("DC")}>Washington, DC</button></div>
    {matches.length > 0 && <div className="destination-results" aria-label="Destination results">{matches.map((p) => <button type="button" disabled={busy} key={p.id} onClick={() => chooseDestination(p)}>{p.name}{p.detail && ` · ${p.detail}`}</button>)}</div>}
    <p role="status">{busy ? "Searching…" : message}</p>
  </div>;
}

export function OnlineDiscovery({ t, set, localNames = {}, api, hideMap = false }: Edit & { localNames?: Record<string, string>; api?: Api; hideMap?: boolean }) {
  const [checkedAvailability, setCheckedAvailability] = useState<Record<string, string>>({});
  const [placeQuery, setPlaceQuery] = useState("");
  const [results, setResults] = useState<Place[]>([]);
  const [recommended, setRecommended] = useState<Place[]>([]);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const current = useRef(0);
  const places = t.places || [];
  async function searchPlace() {
    const id = ++current.current;
    setBusy(true); setMessage("");
    try {
      const data = await lookup("search?q=" + encodeURIComponent(placeQuery + " " + (t.destination_name || (t.city === "NYC" ? "New York City" : "Washington DC"))));
      if (id === current.current) { setResults(data); if (!data.length) setMessage("No places found. Try another search."); }
    } catch { if (id === current.current) setMessage("Place search is unavailable. Please try again."); }
    finally { if (id === current.current) setBusy(false); }
  }
  useEffect(() => {
    let active = true;
    const lat = t.destination_lat ?? (t.city === "NYC" ? 40.758 : t.city === "DC" ? 38.89 : undefined);
    const lon = t.destination_lon ?? (t.city === "NYC" ? -73.985 : t.city === "DC" ? -77.03 : undefined);
    if (lat === undefined || lon === undefined || !t.interests.length) { setRecommended([]); return; }
    const timer = window.setTimeout(() => {
      const args = new URLSearchParams({ lat: String(lat), lon: String(lon) });
      t.interests.forEach((interest) => args.append("interest", interest));
      lookup("recommendations?" + args).then((data) => { if (active) setRecommended(data); }).catch(() => { if (active) setRecommended([]); });
    }, 600);
    return () => { active = false; window.clearTimeout(timer); };
  }, [t.city, t.destination_lat, t.destination_lon, t.interests.join("|")]);
  useEffect(() => {
    let active = true;
    setCheckedAvailability({});
    if (!api) return;
    const selected = new Set(places.map((p) => p.id));
    const candidates = [...new Map([...results, ...recommended].filter((p) => !selected.has(p.id)).map((p) => [p.id, p])).values()].slice(0, Math.min(10, 24 - places.length));
    if (!candidates.length) return;
    Promise.all(candidates.map(async (place) => {
      try {
        const response = await fetch("/api/v1/discovery/place/" + encodeURIComponent(place.id), { credentials: "same-origin" });
        const details = response.ok ? await response.json() : {};
        return { id: place.id, name: place.name, lat: place.lat, lon: place.lon, category: place.category || "", duration: 60, checked: new Date().toISOString().slice(0, 10), opening_hours_info: details.opening_hours || null } as OnlinePlace;
      } catch { return null; }
    })).then(async (checks) => {
      if (!active) return;
      const candidatesWithDetails = checks.filter((place): place is OnlinePlace => place !== null);
      if (!candidatesWithDetails.length) return;
      try {
        const status = await api<Record<string, string>>("attractions/availability", "POST", { ...t, places: [...places, ...candidatesWithDetails] });
        if (active) setCheckedAvailability(status);
      } catch { /* Unknown is safer than assuming a place is available. */ }
    });
    return () => { active = false; };
  }, [api, results, recommended, JSON.stringify(t)]);
  async function select(place: Place) {
    if (places.some((p) => p.id === place.id)) return;
    if (places.length >= 24 || t.must.length >= 24) { setMessage("You can select up to 24 places."); return; }
    setBusy(true);
    let details: {opening_hours?: string | null; fee?: string | null; charge?: string | null} = {};
    try {
      const response = await fetch("/api/v1/discovery/place/" + encodeURIComponent(place.id), {credentials: "same-origin"});
      if (response.ok) details = await response.json();
    } catch { /* The place remains selectable when details are unavailable. */ }
    const admission = [details.fee ? `Fee: ${details.fee}` : "", details.charge ? `Charge: ${details.charge}` : ""].filter(Boolean).join(" · ");
    const record: OnlinePlace = { id: place.id, name: place.name, lat: place.lat, lon: place.lon, category: place.category || "", duration: 60, checked: new Date().toISOString().slice(0,10), opening_hours_info: details.opening_hours || null, admission_info: admission || null };
    set({ places: [...places, record], must: [...t.must, place.id] });
    setBusy(false);
  }
  function cards(items: Place[]) {
    const normalize = (value: string) => value.toLowerCase().replace(/^the\s+/, "").replace(/[^a-z0-9]/g, "");
    const selectedNames = places.map((p) => normalize(p.name));
    const seen = new Set<string>();
    const local = new Set(Object.values(localNames).map(normalize));
    const unique = items.filter((place) => { const key = normalize(place.name); if (seen.has(key) || local.has(key)) return false; seen.add(key); return true; });
    return <div className="venue-scroll">{unique.map((place) => <div className="venue-card" key={place.id}><div className="venue-content"><strong>{place.name}</strong><p>{place.detail || place.category}</p>{checkedAvailability[place.id] !== "fits" && <p className="availability-warning">{checkedAvailability[place.id] === "unavailable" ? "Unavailable during your selected times." : "Hours unavailable or unverified for your dates."}</p>}<button type="button" disabled={places.some((p) => p.id === place.id) || selectedNames.includes(normalize(place.name))} onClick={() => select(place)}>{places.some((p) => p.id === place.id) || selectedNames.includes(normalize(place.name)) ? "Added" : "Add to must-sees"}</button></div></div>)}</div>;
  }
  return <section className="venue-picker" aria-label="Find must-sees">
    <h3>Find must-sees</h3><p>Search uses OpenStreetMap data and sends your query to the search provider.</p><div className="search-box"><input aria-label="Search places" value={placeQuery} onChange={(e) => setPlaceQuery(e.target.value)} placeholder="Search attractions" onKeyDown={(e) => { if (e.key === "Enter") e.preventDefault(); }} /><button type="button" disabled={busy || placeQuery.trim().length < 2} onClick={searchPlace}>Search</button></div>
    {results.length > 0 && cards(results)}
    {recommended.length > 0 && <><h3>Recommended places</h3>{cards(recommended)}</>}
    {places.map((p) => <div key={p.id}><strong>{p.name}</strong> · estimated {p.duration} min <p>Reported hours: {p.opening_hours_info || "Unknown"} · Reported admission: {p.admission_info || "Unknown"}. OpenStreetMap information may be incomplete; verify with the venue.</p> <button type="button" onClick={() => { const confirmed = { ...t.confirmed }; delete confirmed[p.id]; const requested_meal_days = { ...t.requested_meal_days }; delete requested_meal_days[p.id]; set({ requested_meal_days, places: places.filter((x) => x.id !== p.id), must: t.must.filter((id) => id !== p.id), confirmed }); }}>Remove</button><label>Confirm date and opening window to schedule<input type="date" value={t.confirmed[p.id]?.[0] || t.start} onChange={(e) => set({ confirmed: { ...t.confirmed, [p.id]: [e.target.value, t.confirmed[p.id]?.[1] || "", t.confirmed[p.id]?.[2] || ""] } })} /><input aria-label={`Opening time for ${p.name}`} type="time" value={t.confirmed[p.id]?.[1] || ""} onChange={(e) => set({ confirmed: { ...t.confirmed, [p.id]: [t.confirmed[p.id]?.[0] || t.start, e.target.value, t.confirmed[p.id]?.[2] || ""] } })} /><input aria-label={`Closing time for ${p.name}`} type="time" value={t.confirmed[p.id]?.[2] || ""} onChange={(e) => set({ confirmed: { ...t.confirmed, [p.id]: [t.confirmed[p.id]?.[0] || t.start, t.confirmed[p.id]?.[1] || "", e.target.value] } })} /></label></div>)}
    {!hideMap && <PlacesMap places={[...places, ...t.must.flatMap((id) => { const point = (coords as Record<string, {lat: number; lon: number}>)[id]; return point ? [{ id, name: localNames[id] || id, ...point, category: "", duration: 60, checked: "" }] : []; })]} />}{t.must.some((id) => !places.some((place) => place.id === id) && !(id in coords)) && <p>Some selected places do not have map coordinates yet.</p>}<p role="status">{busy ? "Searching…" : message}</p>
  </section>;
}
