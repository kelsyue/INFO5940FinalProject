import { useState } from "react";
import { Api } from "../api";
import { Plan, Trip } from "../contracts";
import { SourceDetails } from "./SourceDetails";

type Journey = { departure: string; arrival: string; legs: { mode: string; label: string; from: string; to: string }[] };
type SearchResult = { available: boolean; reason?: string; results?: Journey[] };
type Direction = "outbound" | "return";

export function JourneyPanel({ p, api, onConfirmAnchor }: { p: Plan; api?: Api; onConfirmAnchor?: (patch: Partial<Trip>) => void }) {
  const t = p.trip;
  const [results, setResults] = useState<Partial<Record<Direction, SearchResult>>>({});
  const [busy, setBusy] = useState<Direction | null>(null);
  const origin = t.mode === "Cornell" ? "Ithaca" : (t.travel_origin || "");
  const destination = t.destination_name || (t.city === "NYC" ? "New York" : "Washington");
  async function search(direction: Direction) {
    const outbound = direction === "outbound";
    const travel_date = outbound ? t.travel_date : t.return_date;
    const earliest = outbound ? t.travel_earliest : t.return_earliest;
    if (!api || !travel_date || !earliest || !origin) return;
    setBusy(direction);
    try {
      const response = await api<SearchResult>("journeys/search", "POST", {
        origin: outbound ? origin : destination,
        destination: outbound ? destination : origin,
        travel_date, earliest,
      });
      setResults((old) => ({ ...old, [direction]: response }));
    } catch {
      setResults((old) => ({ ...old, [direction]: { available: false, reason: "Journey search is unavailable." } }));
    } finally { setBusy(null); }
  }
  function journeySearch(direction: Direction) {
    const outbound = direction === "outbound";
    const date = outbound ? t.travel_date : t.return_date;
    const earliest = outbound ? t.travel_earliest : t.return_earliest;
    const result = results[direction];
    return <section className="travel-options" aria-label={outbound ? "Outbound travel" : "Return travel"}>
      <h4>{outbound ? "Outbound" : "Return"}</h4>
      <p>{outbound ? origin || "Your starting point" : destination} → {outbound ? destination : origin || "Your starting point"}{date && ` · ${date}`}{earliest && ` · after ${earliest}`}</p>
      <button type="button" disabled={!!busy || !api || !date || !earliest || !origin} onClick={() => search(direction)}>{busy === direction ? "Searching journeys…" : outbound ? "Find bus and flight options" : "Find return options"}</button>
      {(!date || !earliest || !origin) && <p>Enter the {outbound ? "outbound" : "return"} travel date and earliest departure, and a starting location, in trip details to search.</p>}
      {result && !result.available && <p role="status">{result.reason}</p>}
      {result?.available && !result.results?.length && <p role="status">No options found. This does not mean there is no service.</p>}
      {result?.results?.map((journey, index) => <article className="route-card" key={index}>
        <div className="route-card-heading"><strong>Option {index + 1}</strong><span>{journey.departure} → {journey.arrival}</span></div>
        <p>Times include the provider's UTC offsets. Source: Trip Topology.</p>
        <ol className="route-legs">{journey.legs.map((leg, i) => <li key={i}><span className="route-mode">{leg.mode}{leg.label && ` · ${leg.label}`}</span><span>{leg.from} <span aria-hidden="true">→</span> {leg.to}</span></li>)}</ol>
        <p>Confirm schedules, airport access, connection times and availability with providers.</p>
        {onConfirmAnchor && <button type="button" onClick={() => onConfirmAnchor(outbound ? {arrival_instant: journey.arrival, arrival_source: "Trip Topology"} : {departure_instant: journey.departure, departure_source: "Trip Topology"})}>{outbound ? "Use this arrival time" : "Use this return departure"}</button>}
      </article>)}
    </section>;
  }
  return <section>
    {p.historical && <strong>Historical dates · verify applicability</strong>}
    <p>{t.arrival && "Arrival " + t.arrival + " + " + t.after + " min. "}{t.departure && "Departure " + t.departure + " − " + t.before + " min."}</p>
    <h3>Travel to and from your destination</h3>
    <p>Searches send the selected origin, destination, travel date and earliest departure to Trip Topology. Results are scheduled estimates, not live fares, seat availability or bookings. {t.mode === "Cornell" && "Campus access to the first or last station is not included."}</p>
    {journeySearch("outbound")}{journeySearch("return")}
    <div className="travel-links"><a href="https://www.google.com/travel/flights" target="_blank" rel="noreferrer">Find flights</a><a href="https://www.ourbus.com/" target="_blank" rel="noreferrer">Find buses with OurBus</a></div>
    {t.mode === "Cornell" && <>
      <h3>From {t.campus} Campus</h3><p>Check your own classes, research and exams separately.</p><p>{p.evidence.connection}</p>
      {t.board && <p>Board at {t.board} − {t.margin} min margin. Confirm walking time separately.</p>}
      {!p.evidence.events.length && <p>No match in the limited break calendar.</p>}
      {[...p.evidence.events, ...p.evidence.links].map((x) => <SourceDetails key={x.name} s={x} name={x.name + (x.start ? " · " + x.start + " to " + x.end : "")} />)}
      <p>Check schedules and fares with providers. No live inventory or bookings.</p>
    </>}
  </section>;
}
