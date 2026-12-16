import { useEffect, useMemo, useRef, useState } from "react";
import { Api } from "../api";
import { Trip, Venue, OnlinePlace } from "../contracts";
import { Icon } from "./Icon";
import credits from "../image-credits.json";
import {
  cityName,
  CORNELL,
  distance,
  located,
  MapPlace,
  money,
  onlineVenue,
  SearchPlace,
} from "./mapModel";

export function DestinationCard({
  venue: v,
  active,
  selected,
  bookmarked,
  choose,
  hover,
  unhover,
  add,
  bookmark,
  disabled,
}: {
  venue: Venue;
  active?: boolean;
  selected: boolean;
  bookmarked: boolean;
  choose: () => void;
  hover: () => void;
  unhover: () => void;
  add: () => void;
  bookmark: () => void;
  disabled?: boolean;
}) {
  const image = (credits as Record<string, { src: string }>)[v.id];
  const point = located(v);
  return (
    <article
      className={`discovery-card${active ? " is-selected" : ""}`}
      data-place-id={v.id}
      onMouseEnter={hover}
      onMouseLeave={unhover}
      onFocus={hover}
      onBlur={(event) => { if (!event.currentTarget.contains(event.relatedTarget)) unhover(); }}
    >
      <button
        className="discovery-thumbnail"
        onClick={choose}
        aria-label={`View ${v.name}`}
      >
        {image ? (
          <img src={image.src} alt="" loading="lazy" />
        ) : (
          <span className="place-monogram">
            <Icon
              name={v.tags.some((x) => /nature|park/.test(x)) ? "map" : "trip"}
            />
          </span>
        )}
      </button>
      <div className="discovery-card-main">
        <span className="card-category">{v.tags.slice(0, 2).join(" · ")}</span>
        <button className="place-name" onClick={choose}>
          {v.name}
        </button>
        <span className="card-meta">
          {v.estimated_duration ? "~" : ""}
          {v.duration} min visit <span>·</span>{" "}
          {v.fee === null
            ? "Cost unverified"
            : v.fee === 0
              ? "Free admission"
              : `${money(v.fee)} / person`}
        </span>
        <span className="card-distance">
          {point
            ? `${distance(CORNELL, point).toFixed(1)} km from Cornell · straight-line`
            : "Campus distance unavailable"}
        </span>
        <div className="card-actions">
          <button
            className={selected ? "added-button" : "add-button"}
            disabled={disabled}
            onClick={add}
          >
            <Icon name={selected ? "check" : "plus"} />
            {selected ? "Added to trip" : "Add to trip"}
          </button>
          <button
            className="bookmark-button"
            aria-label={`${bookmarked ? "Unsave" : "Bookmark"} ${v.name}`}
            aria-pressed={bookmarked}
            onClick={bookmark}
          >
            <Icon name="bookmark" />
          </button>
        </div>
      </div>
    </article>
  );
}

export function ExplorePanel({
  t,
  set,
  venues,
  api,
  points,
  active,
  hovered,
  setHovered,
  select,
  bookmarked,
  bookmark,
  busy,
  readOnly,
  area,
  resetArea,
  origin,
  itinerary,
}: {
  t: Trip;
  set: (patch: Partial<Trip>) => void;
  venues: Venue[];
  api: Api;
  points: (places: MapPlace[]) => void;
  active?: string;
  hovered?: string;
  setHovered: (id?: string) => void;
  select: (id: string) => void;
  bookmarked: Venue[];
  bookmark: (v: Venue) => void;
  busy: boolean;
  readOnly: boolean;
  area?: { lat: number; lon: number; key: number };
  resetArea: () => void;
  origin: string;
  itinerary: () => void;
}) {
  const [query, search] = useState(""),
    [suggestions, suggest] = useState<SearchPlace[]>([]),
    [online, results] = useState<SearchPlace[]>([]);
  const [searching, wait] = useState(false),
    [error, fail] = useState(""),
    [retry, again] = useState(0);
  const [filters, showFilters] = useState(false),
    [cost, filterCost] = useState("any"),
    [duration, filterDuration] = useState("any"),
    [category, filterCategory] = useState("");
  const [radius, filterRadius] = useState("any"),
    [sort, sortBy] = useState("relevance");
  const [detail, open] = useState<Venue>(),
    [status, say] = useState(""),
    [undo, restore] = useState<Partial<Trip>>();
  const [adding, addPending] = useState(false);
  const [page, setPage] = useState(0);
  useEffect(() => setPage(0), [query, cost, duration, category, radius, sort, t.city, area?.key]);
  const scroll = useRef(0),
    detailBack = useRef<HTMLButtonElement>(null),
    sequence = useRef(0);
  const latest = useRef({ city: t.city, readOnly });
  latest.current = { city: t.city, readOnly };
  const lat =
    area?.lat ??
    t.destination_lat ??
    (t.city === "NYC" ? 40.758 : t.city === "DC" ? 38.89 : CORNELL.lat);
  const lon =
    area?.lon ??
    t.destination_lon ??
    (t.city === "NYC" ? -73.985 : t.city === "DC" ? -77.03 : CORNELL.lon);
  useEffect(() => {
    let live = true;
    if ((t.city === "NYC" || t.city === "DC") && !area) {
      results([]);
      wait(false);
      return;
    }
    wait(true);
    fail("");
    const p = new URLSearchParams({ lat: String(lat), lon: String(lon) });
    (t.interests.length ? t.interests : ["nature"]).forEach((i) =>
      p.append("interest", i),
    );
    api<SearchPlace[]>("discovery/recommendations?" + p)
      .then((r) => {
        if (live) results(r);
      })
      .catch(() => {
        if (live) {
          results([]);
          fail(
            "Nearby discovery is unavailable. Try again, search by name, or explore the city catalogs.",
          );
        }
      })
      .finally(() => {
        if (live) wait(false);
      });
    return () => {
      live = false;
    };
  }, [api, t.city, lat, lon, t.interests.join("|"), retry, area?.key]);
  useEffect(() => {
    const id = ++sequence.current;
    if (query.trim().length < 2) {
      suggest([]);
      return;
    }
    const timer = window.setTimeout(async () => {
      try {
        const p = new URLSearchParams({
          q: `${query.trim()} ${cityName(t)}`.slice(0, 100),
        });
        const r = await api<SearchPlace[]>("discovery/search?" + p);
        if (id === sequence.current) suggest(r);
      } catch {
        if (id === sequence.current) {
          suggest([]);
          fail(
            "Online autocomplete is unavailable. Catalog matches remain available.",
          );
        }
      }
    }, 400);
    return () => {
      sequence.current++;
      window.clearTimeout(timer);
    };
  }, [api, query, t.city]);
  const selectedPlaces = (t.places || []).map(onlineVenue);
  const all = useMemo(
    () =>
      [
        ...new Map(
          [...venues, ...online.map(onlineVenue), ...selectedPlaces].map(
            (v) => [v.id, v],
          ),
        ).values(),
      ].filter(
        (v) => !area || (located(v) && distance(area, located(v)!) <= 10),
      ),
    [venues, online, JSON.stringify(t.places), area?.key],
  );
  const matches = useMemo(() => {
    const data = all.filter((v) => {
      const point = located(v);
      return (
        (!query ||
          `${v.name} ${v.tags.join(" ")} ${v.zone}`
            .toLowerCase()
            .includes(query.toLowerCase())) &&
        (!category || v.tags.some((x) => x.includes(category))) &&
        (cost === "any" || (v.fee !== null && v.fee <= Number(cost))) &&
        (duration === "any" || v.duration <= Number(duration)) &&
        (radius === "any" ||
          (point && distance(CORNELL, point) <= Number(radius)))
      );
    });
    return data.sort((a, b) =>
      sort === "cost"
        ? (a.fee ?? Infinity) - (b.fee ?? Infinity)
        : sort === "duration"
          ? a.duration - b.duration
          : sort === "distance"
            ? (located(a) ? distance(CORNELL, located(a)!) : Infinity) -
              (located(b) ? distance(CORNELL, located(b)!) : Infinity)
            : b.tags.filter((x) => t.interests.includes(x)).length -
              a.tags.filter((x) => t.interests.includes(x)).length,
    );
  }, [
    all,
    query,
    category,
    cost,
    duration,
    radius,
    sort,
    t.interests.join("|"),
  ]);
  useEffect(() => {
    points(matches.flatMap((v) => (located(v) ? [located(v)!] : [])));
  }, [matches]);
  useEffect(() => {
    if (active && detail && active !== detail.id) {
      const next = all.find((v) => v.id === active);
      if (next) open(next);
    }
    if (active && !detail)
      document
        .querySelector(`[data-place-id="${CSS.escape(active)}"]`)
        ?.scrollIntoView?.({ block: "nearest", behavior: "smooth" });
  }, [active]);
  function details(v: Venue) {
    scroll.current = document.getElementById("explore-scroll")?.scrollTop || 0;
    open(v);
    select(v.id);
    requestAnimationFrame(() => detailBack.current?.focus());
  }
  function back() {
    open(undefined);
    requestAnimationFrame(() => {
      const panel = document.getElementById("explore-scroll");
      if (panel) panel.scrollTop = scroll.current;
      document
        .querySelector<HTMLButtonElement>(
          `[data-place-id="${CSS.escape(detail!.id)}"] .place-name`,
        )
        ?.focus({ preventScroll: true });
    });
  }
  async function toggle(v: Venue) {
    if (readOnly) {
      say(
        "Open My Itinerary to revise the saved trip, or start a new trip from Saved.",
      );
      return;
    }
    if (busy || adding) return;
    fail("");
    if (t.must.includes(v.id)) {
      restore({
        must: t.must,
        avoid: t.avoid,
        places: t.places,
        confirmed: t.confirmed,
        requested_meal_days: t.requested_meal_days,
      });
      const confirmed = { ...t.confirmed };
      delete confirmed[v.id];
      const meals = { ...t.requested_meal_days };
      delete meals[v.id];
      set({
        must: t.must.filter((id) => id !== v.id),
        places: t.places?.filter((p) => p.id !== v.id),
        confirmed,
        requested_meal_days: meals,
      });
      say(`${v.name} removed.`);
      return;
    }
    if (t.must.length >= 24) {
      fail("You can select up to 24 places.");
      return;
    }
    const local = venues.some((p) => p.id === v.id);
    let places = t.places || [];
    if (!local && !places.some((p) => p.id === v.id)) {
      const point = located(v);
      if (!point || places.length >= 24) {
        fail(
          "This place cannot be added without coordinates or space in the trip.",
        );
        return;
      }
      addPending(true);
      let info: { opening_hours?: string; fee?: string; charge?: string } = {};
      try {
        info = await api("discovery/place/" + encodeURIComponent(v.id));
      } catch {
        /* Preserve the existing unknown-hours confirmation workflow. */
      }
      if (latest.current.city !== t.city || latest.current.readOnly) {
        addPending(false);
        return;
      }
      places = [
        ...places,
        {
          id: v.id,
          name: v.name,
          lat: point.lat,
          lon: point.lon,
          category: v.tags[0] || "",
          duration: v.duration,
          checked: v.source.checked,
          opening_hours_info: info.opening_hours || null,
          admission_info:
            [info.fee, info.charge].filter(Boolean).join(" · ") || null,
        },
      ];
      addPending(false);
    }
    restore({ must: t.must, avoid: t.avoid, places: t.places });
    set({
      must: [...t.must, v.id],
      avoid: t.avoid.filter((id) => id !== v.id),
      places,
    });
    say(`${v.name} added. Review dates and hours when planning your route.`);
    select(v.id);
  }
  const card = (v: Venue) => (
    <DestinationCard
      key={v.id}
      venue={v}
      active={active === v.id || hovered === v.id}
      selected={t.must.includes(v.id)}
      bookmarked={bookmarked.some((p) => p.id === v.id)}
      choose={() => details(v)}
      hover={() => setHovered(v.id)}
      unhover={() => setHovered(undefined)}
      add={() => toggle(v)}
      bookmark={() => bookmark(v)}
      disabled={busy || adding}
    />
  );
  function city(city: string) {
    if (city === t.city) {
      resetArea();
      return;
    }
    if (readOnly) {
      say("Start a new trip from Saved to change destination.");
      return;
    }
    search("");
    resetArea();
    suggest([]);
    open(undefined);
    select("");
    set(
      city === "Ithaca"
        ? {
            city,
            destination_name: "Ithaca",
            destination_lat: CORNELL.lat,
            destination_lon: CORNELL.lon,
            timezone: "America/New_York",
            places: [],
            must: [],
            avoid: [],
            confirmed: {},
          }
        : {
            city,
            destination_name: null,
            destination_lat: null,
            destination_lon: null,
            timezone: "America/New_York",
            places: [],
            must: [],
            avoid: [],
            confirmed: {},
          },
    );
  }
  return (
    <>
      <div className="explore-top">
        <div className="section-heading">
          <div>
            <span className="overline">A LITTLE TIME. A GOOD PLAN.</span>
            <h1>Where to next?</h1>
          </div>
          <span className="cornell-tag">From Cornell</span>
        </div>
        <div className="explore-search">
          <Icon name="search" />
          <input
            aria-label="Find a destination"
            type="search"
            placeholder="Museums, parks, a little escape…"
            value={query}
            maxLength={80}
            onChange={(e) => {
              search(e.target.value);
              fail("");
            }}
            role="combobox"
            aria-expanded={!!suggestions.length}
            aria-controls="explore-suggestions"
            autoComplete="off"
            onKeyDown={(e) => {
              if (e.key === "Escape") suggest([]);
              if (e.key === "ArrowDown") {
                e.preventDefault();
                document
                  .querySelector<HTMLButtonElement>(
                    "#explore-suggestions button",
                  )
                  ?.focus();
              }
            }}
          />
        </div>
        {!!suggestions.length && (
          <div
            id="explore-suggestions"
            className="autocomplete"
            aria-label="Search suggestions"
          >
            {suggestions.map((p) => (
              <button
                key={p.id}
                onClick={() => {
                  results((old) => [
                    ...new Map([...old, p].map((p) => [p.id, p])).values(),
                  ]);
                  search("");
                  suggest([]);
                  details(onlineVenue(p));
                }}
              >
                <Icon name="map" />
                <span>
                  {p.name}
                  <small>{p.detail}</small>
                </span>
                <Icon name="chevron" />
              </button>
            ))}
          </div>
        )}
        <div className="city-switch" aria-label="Explore area">
          {["Ithaca", "NYC", "DC"].map((id) => (
            <button
              key={id}
              aria-pressed={t.city === id}
              disabled={busy}
              onClick={() => city(id)}
            >
              {id === "NYC"
                ? "New York"
                : id === "DC"
                  ? "Washington, DC"
                  : "Around Ithaca"}
            </button>
          ))}
        </div>
        <div className="discovery-filters">
          <button
            aria-pressed={cost === "2000"}
            onClick={() => filterCost(cost === "2000" ? "any" : "2000")}
          >
            Under $20
          </button>
          <button
            aria-pressed={duration === "60"}
            onClick={() => filterDuration(duration === "60" ? "any" : "60")}
          >
            Between classes
          </button>
          <button
            aria-pressed={category === "nature"}
            onClick={() =>
              filterCategory(category === "nature" ? "" : "nature")
            }
          >
            Outdoors
          </button>
          <button aria-expanded={filters} onClick={() => showFilters(!filters)}>
            <Icon name="filter" />
            More filters
          </button>
        </div>
        {filters && (
          <section className="more-filters" aria-label="More discovery filters">
            <div className="pair">
              <label>
                Admission per person
                <select
                  value={cost}
                  onChange={(e) => filterCost(e.target.value)}
                >
                  <option value="any">Any / unknown</option>
                  <option value="0">Free admission</option>
                  <option value="2000">Up to $20</option>
                  <option value="5000">Up to $50</option>
                </select>
              </label>
              <label>
                Visit duration
                <select
                  value={duration}
                  onChange={(e) => filterDuration(e.target.value)}
                >
                  <option value="any">Any duration</option>
                  <option value="60">Up to 1 hour</option>
                  <option value="120">Up to 2 hours</option>
                </select>
              </label>
              <label>
                Activity type
                <select
                  value={category}
                  onChange={(e) => filterCategory(e.target.value)}
                >
                  <option value="">All activities</option>
                  {[
                    "art",
                    "history",
                    "nature",
                    "food",
                    "architecture",
                    "shopping",
                  ].map((c) => (
                    <option key={c}>{c}</option>
                  ))}
                </select>
              </label>
              <label>
                Distance from Cornell
                <select
                  value={radius}
                  onChange={(e) => filterRadius(e.target.value)}
                >
                  <option value="any">Any distance</option>
                  <option value="2">Within 2 km</option>
                  <option value="5">Within 5 km</option>
                  <option value="20">Within 20 km</option>
                </select>
              </label>
            </div>
            <p>
              Distance is straight-line. “Between classes” filters visits to 60
              minutes; allow additional travel time. TCAT access, indoor status
              and student discounts are unverified. Check official sources. Trip
              budget, group size and schedule are in{" "}
              <button className="text-button" onClick={itinerary}>
                My Itinerary
              </button>
              .
            </p>
            <button
              className="text-button"
              onClick={() => {
                filterCost("any");
                filterDuration("any");
                filterCategory("");
                filterRadius("any");
              }}
            >
              Reset filters
            </button>
          </section>
        )}
      </div>
      <div id="explore-scroll" className="tab-scroll">
        {detail ? (
          <section className="destination-detail">
            <button ref={detailBack} className="text-button" onClick={back}>
              <Icon name="back" />
              Back to results
            </button>
            {(
              credits as Record<
                string,
                { src: string; credit: string; url: string; license: string }
              >
            )[detail.id] && (
              <figure>
                <img
                  src={
                    (credits as Record<string, { src: string }>)[detail.id].src
                  }
                  alt={detail.name}
                />
                <figcaption>
                  <a
                    href={
                      (credits as Record<string, { url: string }>)[detail.id]
                        .url
                    }
                    target="_blank"
                    rel="noreferrer"
                  >
                    Photo:{" "}
                    {
                      (
                        credits as Record<
                          string,
                          { credit: string; license: string }
                        >
                      )[detail.id].credit
                    }{" "}
                    ·{" "}
                    {
                      (credits as Record<string, { license: string }>)[
                        detail.id
                      ].license
                    }
                  </a>
                </figcaption>
              </figure>
            )}
            <span className="overline">{detail.tags.join(" · ")}</span>
            <h2>{detail.name}</h2>
            <div className="detail-facts">
              <span>
                <Icon name="clock" />
                {detail.estimated_duration ? "About " : ""}
                {detail.duration} min visit
              </span>
              <span>
                {detail.fee === null
                  ? "Admission unverified"
                  : `${money(detail.fee)} / person`}
              </span>
            </div>
            <p>
              Starting from {origin}. Campus travel time, transit availability
              and student discounts need verification.
            </p>
            <p>
              Hours:{" "}
              {detail.hours?.join(" – ") ||
                "Unknown. Confirm dates and hours in My Itinerary before scheduling."}
            </p>
            <a href={detail.source.url} target="_blank" rel="noreferrer">
              View source and verify details ↗
            </a>
            <p className="muted">
              Checked {detail.source.checked} · {detail.source.status}
            </p>
            <div className="detail-actions">
              <button
                className="primary"
                disabled={busy || adding}
                onClick={() => toggle(detail)}
              >
                {t.must.includes(detail.id)
                  ? "Remove from trip"
                  : "Add to trip"}
              </button>
              <button onClick={() => bookmark(detail)}>
                <Icon name="bookmark" />
                {bookmarked.some((p) => p.id === detail.id)
                  ? "Unsave place"
                  : "Save place"}
              </button>
            </div>
          </section>
        ) : (
          <>
            <div className="results-heading">
              <div>
                <h2>
                  {query
                    ? "Search results"
                    : area
                      ? "Around the map"
                      : t.city === "Ithaca"
                        ? "A change of scenery"
                        : `Explore ${cityName(t)}`}
                </h2>
                <span>
                  {searching
                    ? "Finding places…"
                    : `${matches.length} places · ${area ? "near map center" : cityName(t)}`}
                </span>
              </div>
              <label className="sort-label">
                <span className="sr-only">Sort destinations</span>
                <select
                  aria-label="Sort destinations"
                  value={sort}
                  onChange={(e) => sortBy(e.target.value)}
                >
                  <option value="relevance">Recommended</option>
                  <option value="cost">Admission cost</option>
                  <option value="distance">Campus distance</option>
                  <option value="duration">Visit duration</option>
                </select>
              </label>
            </div>
            {searching && (
              <div
                className="skeleton-list"
                aria-label="Loading destinations"
                role="status"
              >
                {[1, 2, 3].map((i) => (
                  <div className="card-skeleton" key={i}>
                    <i />
                    <span />
                    <span />
                  </div>
                ))}
              </div>
            )}
            {error && (
              <div className="inline-error" role="alert">
                {error}
                <button onClick={() => again((n) => n + 1)}>
                  Retry nearby search
                </button>
              </div>
            )}
            {!searching && !matches.length && (
              <div className="empty-state">
                <Icon name="search" />
                <h3>
                  {query ||
                  cost !== "any" ||
                  duration !== "any" ||
                  category ||
                  radius !== "any"
                    ? "No places match yet"
                    : "Find your next small adventure"}
                </h3>
                <p>
                  Try a different search or clear filters. Nearby places depend
                  on live OpenStreetMap data; city catalogs are available for
                  New York and Washington, DC.
                </p>
              </div>
            )}
            <div className="discovery-list">{matches.slice(Math.min(page, Math.max(0, Math.ceil(matches.length / 3) - 1)) * 3, (Math.min(page, Math.max(0, Math.ceil(matches.length / 3) - 1)) + 1) * 3).map(card)}</div>
            {matches.length > 3 && (
              <nav aria-label="Destination pages">
                <button type="button" disabled={page <= 0} onClick={() => setPage((n) => Math.max(0, n - 1))}>Previous places</button>
                <span aria-live="polite"> Page {Math.min(page + 1, Math.ceil(matches.length / 3))} of {Math.ceil(matches.length / 3)} </span>
                <button type="button" disabled={page >= Math.ceil(matches.length / 3) - 1} onClick={() => setPage((n) => n + 1)}>Next places</button>
              </nav>
            )}
            <p className="discovery-note">
              Admission estimates exclude food and travel. Online data may be
              incomplete. No discounts or transit schedules are assumed.
            </p>
          </>
        )}
      </div>
      {status && (
        <div className="selection-status" role="status">
          <span>{status}</span>
          {undo && (
            <button
              onClick={() => {
                set(undo);
                restore(undefined);
                say("Selection restored.");
              }}
            >
              Undo
            </button>
          )}
          <button
            aria-label="Dismiss selection message"
            onClick={() => {
              say("");
              restore(undefined);
            }}
          >
            <Icon name="close" />
          </button>
        </div>
      )}
    </>
  );
}
