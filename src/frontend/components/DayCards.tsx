import { Plan } from "../contracts";
import { SourceDetails } from "./SourceDetails";
import { FoodSuggestions } from "./FoodSuggestions";
import { TransitLeg } from "./TransitLeg";
import { PlacesMap } from "./OnlineDiscovery";
import coords from "../catalog-coordinates.json";
import { Api } from "../api";
import credits from "../image-credits.json";
import { useContext, useEffect, useState } from "react";
import { MapInteraction } from "./MapInteraction";
type ImageCredit = {
  src: string;
  credit: string;
  license: string;
  url: string;
};
const images: Record<string, ImageCredit> = credits;
function directions(
  from: string,
  to: string,
  city: string,
  mode: "transit" | "walking",
) {
  const destination =
    city === "NYC"
      ? "New York City, NY"
      : city === "DC"
        ? "Washington, DC"
        : city;
  const params = new URLSearchParams({
    api: "1",
    origin: `${from}, ${destination}`,
    destination: `${to}, ${destination}`,
    travelmode: mode,
  });
  return `https://www.google.com/maps/dir/?${params.toString()}`;
}
const withLocation = (visit: import("../contracts").Visit) => {
  const point = (coords as Record<string, { lat: number; lon: number }>)[
    visit.venue.id
  ];
  return point && visit.venue.lat == null
    ? { ...visit, venue: { ...visit.venue, ...point } }
    : visit;
};
const money = (n: number | null) =>
  n === null ? "Fee unknown" : "$" + (n / 100).toFixed(2);
const clock = (n: number) => {
  const hour = Math.floor(n / 60);
  return `${hour % 12 || 12}:${String(n % 60).padStart(2, "0")} ${hour < 12 ? "AM" : "PM"}`;
};
const displayDate = (value: string) => {
  const [year, month, day] = value.split("-").map(Number);
  return new Intl.DateTimeFormat("en-US", {
    weekday: "long",
    month: "long",
    day: "numeric",
    timeZone: "UTC",
  }).format(new Date(Date.UTC(year, month - 1, day)));
};
export function DayCards({
  p,
  api,
  foodSuggestions = false,
  compact = false,
}: {
  p: Plan;
  api?: Api;
  foodSuggestions?: boolean;
  compact?: boolean;
}) {
  const [selectedDay, setDay] = useState(0);
  const { active, select } = useContext(MapInteraction);
  useEffect(() => {
    if (!compact || !active) return;
    const day = p.days.findIndex((d) =>
      d.visits.some((v) => v.venue.id === active),
    );
    if (day >= 0) setDay(day);
  }, [active, compact, p.days]);
  return (
    <div className="days">
      <div className="itinerary-heading">
        <div>
          <small>Your itinerary</small>
          <h3>Day by day</h3>
        </div>
        <span>Times in {p.trip.timezone || "America/New_York"}</span>
      </div>
      {compact && (
        <nav className="day-tabs" aria-label="Itinerary days">
          {p.days.map((d, i) => (
            <button
              key={d.date}
              aria-pressed={selectedDay === i}
              onClick={() => setDay(i)}
            >
              Day {i + 1}
              <span>{d.date.slice(5)}</span>
            </button>
          ))}
        </nav>
      )}
      {p.days.map((d, i) => (
        <article
          className="day-card"
          key={d.date}
          hidden={compact && selectedDay !== i}
        >
          <div className="day-header">
            <div>
              <span className="day-number">
                DAY {String(i + 1).padStart(2, "0")}
              </span>
              <h3>{displayDate(d.date)}</h3>
            </div>
            <span className="stop-count">
              {d.visits.length} {d.visits.length === 1 ? "stop" : "stops"}
            </span>
          </div>
          {d.visits.length === 0 && (
            <p className="empty-day">
              No activities scheduled. Review the notes below or adjust your
              preferences.
            </p>
          )}
          {d.activity_window && (
            <p>
              Activity window: {clock(d.activity_window[0])} –{" "}
              {clock(d.activity_window[1])}
            </p>
          )}
          {d.meal_break && (
            <p>
              Meal or personal break: {clock(d.meal_break[0])} –{" "}
              {clock(d.meal_break[1])} · no restaurant reserved
            </p>
          )}
          {!!d.gaps?.length && (
            <p>
              Open time:{" "}
              {d.gaps.map(([a, b]) => `${clock(a)} – ${clock(b)}`).join(", ")}.
              Availability and other constraints may limit options.
            </p>
          )}
          {d.search_limited && (
            <p>
              Planning searched a bounded set of options; other combinations may
              exist.
            </p>
          )}
          <div className="timeline">
            {d.visits.map((x, visitIndex) => (
              <div
                key={x.venue.id}
                className={
                  "stop" + (active === x.venue.id ? " is-selected" : "")
                }
                data-place-id={x.venue.id}
                onMouseEnter={() => select(x.venue.id)}
                onFocus={() => select(x.venue.id)}
              >
                <div className="stop-time">
                  {clock(x.start)}
                  <span>{clock(x.end)}</span>
                </div>
                <div className="stop-content">
                  <div className="place-detail">
                    <div>
                      <span className="place-kicker">
                        {x.venue.tags.slice(0, 2).join(" / ")}
                      </span>
                      <h4>
                        <button
                          className="timeline-place"
                          onClick={() => select(x.venue.id)}
                        >
                          {x.venue.name}
                        </button>
                      </h4>
                      <p className="stop-meta">
                        {x.venue.zone} <span>·</span> {money(x.venue.fee)}{" "}
                        <span>·</span>{" "}
                        {x.venue.estimated_duration ? "About " : ""}
                        {x.venue.duration} min
                      </p>
                      <p className="evidence-label">
                        {x.evidence}
                        {x.travel > 0 && ` · ${x.travel} min estimated travel`}
                        {visitIndex > 0 &&
                          d.coverage_version === 1 &&
                          ` · ${{ Relaxed: 30, Balanced: 20, Packed: 10 }[p.trip.pace as "Relaxed" | "Balanced" | "Packed"]} min pace break`}
                      </p>
                      <SourceDetails s={x.venue.source} name={x.venue.name} />
                    </div>
                    {images[x.venue.id] ? (
                      <figure className="place-photo">
                        <img
                          src={images[x.venue.id].src}
                          alt={x.venue.name}
                          loading="lazy"
                        />
                        <figcaption>
                          <a
                            href={images[x.venue.id].url}
                            target="_blank"
                            rel="noreferrer"
                          >
                            {images[x.venue.id].credit} ·{" "}
                            {images[x.venue.id].license}
                          </a>
                        </figcaption>
                      </figure>
                    ) : (
                      <div
                        className={
                          "place-fallback " +
                          (p.trip.city === "NYC" ? "nyc" : "dc")
                        }
                        role="img"
                        aria-label="Illustrated cityscape"
                      >
                        <span>ILLUSTRATION</span>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
          <FoodSuggestions
            day={d}
            enabled={
              (foodSuggestions || !!p.trip.food_suggestions) &&
              !d.visits.some(
                (visit) =>
                  p.trip.requested_meal_days?.[visit.venue.id] === d.date,
              )
            }
            fallback={
              p.trip.destination_lat != null && p.trip.destination_lon != null
                ? { lat: p.trip.destination_lat, lon: p.trip.destination_lon }
                : undefined
            }
          />
          <div className="day-total">
            <div>
              <span>
                {d.complete ? "Estimated daily total" : "Known subtotal"}
              </span>
              <strong>
                {!d.complete && d.known === 0 ? "Unknown" : money(d.known)} <small>per adult</small>
              </strong>
            </div>
            <div>
              <span>
                For {p.trip.adults}{" "}
                {p.trip.adults === 1 ? "traveler" : "travelers"}
              </span>
              <strong>
                {!d.complete && d.group === 0 ? "Unknown" : money(d.group)} <small>group</small>
              </strong>
            </div>
          </div>
          {d.issues.map((x) => (
            <p className="notice" key={x}>
              {x}
            </p>
          ))}
        </article>
      ))}
      {!compact && (
        <PlacesMap
          places={p.days
            .flatMap((day) => day.visits)
            .map(withLocation)
            .filter(
              (visit) => visit.venue.lat != null && visit.venue.lon != null,
            )
            .map((visit) => ({
              id: visit.venue.id,
              name: visit.venue.name,
              lat: visit.venue.lat!,
              lon: visit.venue.lon!,
              category: "",
              duration: visit.venue.duration,
              checked: visit.venue.source.checked,
            }))}
        />
      )}
      <details
        className="map-travel planner-disclosure"
        role="region"
        aria-label="Travel between places"
        open={compact ? undefined : true}
      >
        <summary>Transit, walking & route details</summary>
        <h3>Travel between places</h3>
        <p>
          Compare options for each day. The first stop has no assumed starting
          point.
        </p>
        {p.days.map(
          (day, dayIndex) =>
            day.visits.length > 1 && (
              <section key={day.date} aria-label={`Day ${dayIndex + 1} travel`}>
                <h4>
                  Day {dayIndex + 1} · {displayDate(day.date)}
                </h4>
                {day.visits.slice(1).map((visit, index) => {
                  const previous = day.visits[index];
                  return (
                    <section
                      className="travel-options"
                      key={`${previous.venue.id}-${visit.venue.id}`}
                      aria-label={`Travel to ${visit.venue.name}`}
                    >
                      <strong>
                        {previous.venue.name} → {visit.venue.name}
                      </strong>
                      <TransitLeg
                        from={withLocation(previous)}
                        to={withLocation(visit)}
                        date={day.date}
                        timezone={p.trip.timezone || "America/New_York"}
                        api={api}
                      />
                      <div className="travel-links">
                        <a
                          href={directions(
                            previous.venue.name,
                            visit.venue.name,
                            p.trip.destination_name || p.trip.city,
                            "transit",
                          )}
                          target="_blank"
                          rel="noreferrer"
                        >
                          Transit in Google Maps
                        </a>
                        <a
                          href={directions(
                            previous.venue.name,
                            visit.venue.name,
                            p.trip.destination_name || p.trip.city,
                            "walking",
                          )}
                          target="_blank"
                          rel="noreferrer"
                        >
                          Walking in Google Maps
                        </a>
                      </div>
                      <p>
                        Route availability and travel times are not verified
                        here.
                      </p>
                    </section>
                  );
                })}
              </section>
            ),
        )}
      </details>
      <p className="cost-note">
        Estimates include {money(p.trip.food)} for food per adult daily.
        Transport and lodging are excluded.
      </p>
      {p.issues.map((x) => (
        <p className="notice" key={x}>
          {x}
        </p>
      ))}
    </div>
  );
}
