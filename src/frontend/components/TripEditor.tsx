import { useState, useRef, useEffect } from "react";
import { Edit } from "../state/trip";
import { Api } from "../api";
import { Venue } from "../contracts";
import { CampusFields } from "./CampusFields";
import credits from "../image-credits.json";
import { Icon } from "./Icon";
import { OnlineDiscovery, DestinationSearch } from "./OnlineDiscovery";
type ImageCredit = {
  src: string;
  credit: string;
  license: string;
  url: string;
};
const images: Record<string, ImageCredit> = credits;
import { WindowEditor } from "./WindowEditor";
export function TripEditor({
  t,
  set,
  venues,
  submit,
  busy,
  api,
  modelReady,
  compact = false,
}: Edit & {
  venues: Venue[];
  submit: (text: string) => void;
  busy: boolean;
  api?: Api;
  modelReady?: boolean;
  compact?: boolean;
}) {
  const [text, write] = useState("");
  const [errors, setErrors] = useState<string[]>([]);
  const errorSummary = useRef<HTMLDivElement>(null);
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [aiMode, setAiMode] = useState(false);
  const [settingsPage, setSettingsPage] = useState(0);
  const [availability, setAvailability] = useState<Record<string, string>>({});
  useEffect(() => {
    let active = true;
    setAvailability({});
    if (!api) return;
    const timer = window.setTimeout(() => {
      api<Record<string, string>>("attractions/availability", "POST", t)
        .then((data) => {
          if (active) setAvailability(data);
        })
        .catch(() => {
          if (active) setAvailability({});
        });
    }, 350);
    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, [api, JSON.stringify(t)]);
  const availabilityMessage = (id: string) =>
    availability[id] === "unavailable"
      ? "Unavailable during your selected times."
      : availability[id] === "unknown"
        ? "Hours unavailable or unverified for your dates."
        : "";
  const [query, search] = useState("");
  const [area, filter] = useState("");
  const rail = useRef<HTMLDivElement>(null);
  const zones: Record<string, string> = {
    CentralPark: "Central Park",
    Mall: "National Mall",
    WestMall: "West Potomac Park",
    Basin: "Tidal Basin",
    Village: "Greenwich Village",
  };
  const areaName = (v: Venue) => zones[v.zone] || v.zone;
  const suggestions =
    t.city === "NYC"
      ? ["Midtown", "Central Park"]
      : ["National Mall", "Tidal Basin"];
  const matches = venues.filter(
    (v) =>
      (!area || areaName(v) === area) &&
      query
        .toLowerCase()
        .trim()
        .split(/\s+/)
        .every((word) =>
          [
            v.name,
            v.id,
            areaName(v),
            v.zone,
            ...v.tags,
            v.fee === 0 ? "free" : "",
          ]
            .join(" ")
            .toLowerCase()
            .includes(word),
        ),
  );
  const move = (direction: number) => {
    const node = rail.current;
    if (node)
      node.scrollBy({
        left: direction * ((node.firstElementChild?.clientWidth || 245) + 18),
        behavior: "smooth",
      });
  };
  return (
    <form
      id="trip-settings-form"
      className={compact ? "compact-trip-editor" : undefined}
      noValidate
      onSubmit={(e) => {
        e.preventDefault();
        const issues: string[] = [];
        const fields: Record<string, string> = {};
        if (!t.travel_origin?.trim()) fields.origin = "Enter your starting location above.";
        if (!t.city?.trim() || !t.timezone) fields.destination = "Choose a destination with a known time zone.";
        if (!t.start || !Number.isFinite(Date.parse(t.start))) fields.start = "Choose a valid start date.";
        if (!Number.isInteger(t.days) || t.days < 1 || t.days > 5) fields.days = "Enter 1–5 days.";
        if (!Number.isInteger(t.adults) || t.adults < 1 || t.adults > 4) fields.adults = "Enter 1–4 travelers.";
        if (!Number.isFinite(t.budget) || t.budget < 2500 || t.budget > 30000) fields.budget = "Enter a daily budget between $25 and $300 per adult.";
        if (!Number.isFinite(t.food) || t.food < 0 || t.food > t.budget) fields.food = "Enter a food allowance within the daily budget.";
        if (!t.interests.length || t.interests.length > 4) fields.interests = "Choose 1–4 interests.";
        issues.push(...Object.values(fields));
        for (const input of Array.from(
          e.currentTarget.querySelectorAll<
            HTMLInputElement | HTMLSelectElement
          >("input, select"),
        )) {
          if (!input.willValidate || input.validity.valid) continue;
          const label =
            input.closest("label")?.childNodes[0]?.textContent?.trim() ||
            input.getAttribute("aria-label") ||
            "Field";
          const explanation = input.validity.valueMissing
            ? "is required"
            : input.validity.rangeUnderflow
              ? `must be at least ${input.getAttribute("min")}`
              : input.validity.rangeOverflow
                ? `must be at most ${input.getAttribute("max")}`
                : "needs a valid value";
          issues.push(`${label} ${explanation}.`);
        }
        if (!t.interests.length) issues.push("Choose at least one interest.");
        if (t.travel_date && t.return_date && t.return_date < t.travel_date)
          issues.push(
            "Return travel date must be on or after the outbound date.",
          );
        if (t.return_date && t.start && t.return_date < t.start)
          issues.push(
            "Return travel date cannot be before the itinerary starts.",
          );
        if (
          t.arrival_instant &&
          t.departure_instant &&
          Date.parse(t.arrival_instant) >= Date.parse(t.departure_instant)
        )
          issues.push(
            "Confirmed arrival must be before the confirmed return departure.",
          );
        if (t.first && t.first[0] && t.first[1] && t.first[0] >= t.first[1])
          issues.push("First day end time must be after its start time.");
        if (t.last && t.last[0] && t.last[1] && t.last[0] >= t.last[1])
          issues.push("Last day end time must be after its start time.");
        Object.entries(t.confirmed).forEach(([id, w]) => {
          if (w.some((x) => !x))
            issues.push(
              `Complete the verified hours for ${venues.find((v) => v.id === id)?.name || "the selected place"}.`,
            );
          else if (w[1] >= w[2])
            issues.push(
              `Closing time must be after opening time for ${venues.find((v) => v.id === id)?.name || "the selected place"}.`,
            );
        });
        setErrors([...new Set(issues)]);
        setFieldErrors(fields);
        if (issues.length) {
          if (fields.start || fields.days || fields.adults || fields.budget || fields.food || fields.destination || fields.origin) setSettingsPage(0);
          else if (fields.interests) setSettingsPage(1);
          requestAnimationFrame(() => errorSummary.current?.focus());
          return;
        }
        if (!busy) {
          submit(text);
        }
      }}
    >
      {errors.length > 0 && (
        <div className="form-errors" role="alert" tabIndex={-1} ref={errorSummary}>
          <strong>Please update your trip details:</strong>
          <ul>
            {errors.map((issue) => (
              <li key={issue}>{issue}</li>
            ))}
          </ul>
        </div>
      )}
      <div className="trip-heading">
        <div>
          <small>New trip</small>
          <h2>Plan your trip</h2>
          <p className="form-intro">
            Set your dates, budget and favorite places.
          </p>
        </div>
        <div className={"trip-snap " + t.city}>
          <div>
            <strong>
              {t.destination_name ||
                (t.city === "NYC" ? "New York City" : "Washington, DC")}
            </strong>
            <span>
              {t.days || "–"} {t.days === 1 ? "day" : "days"} ·{" "}
              {t.adults || "–"} {t.adults === 1 ? "adult" : "adults"}
            </span>
          </div>
        </div>
      </div>
      <fieldset disabled={busy}>
        <p className="settings-progress">Trip settings {settingsPage + 1} of 3 · Required fields are marked *</p>
        <div hidden={compact && settingsPage !== 0}>
        <div className="planning-choice" role="group" aria-label="Choose planning method">
          <button type="button" aria-pressed={aiMode} onClick={() => setAiMode(true)}>Plan with AI</button>
          <button type="button" aria-pressed={!aiMode} onClick={() => setAiMode(false)}>Build your own</button>
        </div>
        <details
          className="planner-disclosure"
          open={aiMode || !compact}
        >
          <summary>
            <Icon name="edit" />
            Plan with your local Qwen assistant
          </summary>
          <section
            className="assistant-card"
            aria-labelledby="new-assistant-title"
          >
            <div className="assistant-card-heading">
              <div>
                <span className="assistant-kicker">
                  YOUR LOCAL AI TRIP ASSISTANT
                </span>
                <h3 id="new-assistant-title">Tell Qwen what matters to you</h3>
              </div>
              <span className="assistant-status">
                {modelReady === undefined
                  ? "Checking model"
                  : modelReady
                    ? "Local model ready"
                    : "Local model offline"}
              </span>
            </div>
            <p>
              Describe a supported preference in your own words. Review the
              interpretation before creating your itinerary.
            </p>
            <label htmlFor="trip-ai-request">
              Your trip instructions <span>(optional)</span>
            </label>
            <textarea
              id="trip-ai-request"
              data-testid="trip-text"
              maxLength={2000}
              value={text}
              onChange={(e) => write(e.target.value)}
              placeholder="For example: Make the pace relaxed."
            />
            <div className="assistant-examples">
              <span>Try:</span>
              <button
                type="button"
                onClick={() => write("Make the pace relaxed.")}
              >
                A relaxed pace
              </button>
              <button
                type="button"
                onClick={() => write("Make the pace balanced.")}
              >
                A balanced pace
              </button>
            </div>
            <p className="assistant-note">
              Qwen runs locally. Dates, budget and travel details below remain
              your confirmed inputs. Food requests may use the structured
              planner.
            </p>
          </section>
        </details>
        <div className="pair">
          {!compact && (
            <>
              <DestinationSearch t={t} set={set} />
              <CampusFields t={t} set={set} />
            </>
          )}
          <label>
            Start date <span aria-hidden="true">*</span>
            <input
              required
              data-testid="trip-start"
              type="date"
              aria-invalid={!!fieldErrors.start}
              aria-describedby={fieldErrors.start ? "error-start" : undefined}
              value={t.start}
              onChange={(e) => set({ start: e.target.value })}
            />
            {fieldErrors.start && <small id="error-start" className="field-error">{fieldErrors.start}</small>}
          </label>
          {(["days", "adults", "budget", "food"] as const).map((k) => {
            const money = k === "food" || k === "budget",
              scale = money ? 100 : 1;
            return (
              <label key={k}>
                {
                  (
                    {
                      days: "Number of days",
                      adults: "Travelers",
                      budget: "Daily budget",
                      food: "Food allowance",
                    } as const
                  )[k]
                }
                {money ? " ($ / adult)" : ""}
                <span aria-hidden="true"> *</span>
                <input
                  data-testid={"trip-" + k}
                  required
                  type="number"
                  aria-invalid={!!fieldErrors[k]}
                  aria-describedby={fieldErrors[k] ? `error-${k}` : undefined}
                  min={k === "food" ? 0 : money ? 25 : 1}
                  max={
                    k === "food"
                      ? t.budget / 100
                      : money
                        ? 300
                        : k === "days"
                          ? 5
                          : 4
                  }
                  step={1 / scale}
                  value={Number.isFinite(t[k]) ? t[k] / scale : ""}
                  onChange={(e) =>
                    set({ [k]: Math.round(e.target.valueAsNumber * scale) })
                  }
                />
                {fieldErrors[k] && <small id={`error-${k}`} className="field-error">{fieldErrors[k]}</small>}
              </label>
            );
          })}
        </div>
        {compact && (
          <details className="planner-disclosure">
            <summary>Destination, campus & travel dates</summary>
            <div className="pair">
              <DestinationSearch t={t} set={set} />
              <CampusFields t={t} set={set} />
            </div>
          </details>
        )}
        </div>
        <div hidden={compact && settingsPage !== 1}>
        <h3>Interests · choose 1–4 *</h3>
        {fieldErrors.interests && <p className="field-error" role="alert">{fieldErrors.interests}</p>}
        <div className="chips">
          {[
            "art",
            "history",
            "nature",
            "architecture",
            "shopping",
            "pop culture",
            "food",
          ].map((x) => {
            const on = t.interests.includes(x);
            return (
              <button
                data-testid={"interest-" + x}
                key={x}
                type="button"
                aria-pressed={on}
                disabled={!on && t.interests.length >= 4}
                onClick={() =>
                  set({
                    interests: on
                      ? t.interests.filter((y) => x !== y)
                      : [...t.interests, x],
                  })
                }
              >
                {x}
              </button>
            );
          })}
        </div>
        {!t.interests.length && <p role="alert">Choose an interest.</p>}
        <div className="pair">
          <label>
            Pace
            <select
              data-testid="trip-pace"
              value={t.pace}
              onChange={(e) => set({ pace: e.target.value })}
            >
              <option>Relaxed</option>
              <option>Balanced</option>
              <option>Packed</option>
            </select>
          </label>
          <label>
            Prioritize
            <select
              data-testid="trip-rank"
              value={t.ranking}
              onChange={(e) => set({ ranking: e.target.value })}
            >
              <option value="Interests">Interests first</option>
              <option value="Travel">Less travel</option>
            </select>
          </label>
        </div>
        <details
          className="planner-disclosure"
          open={compact ? undefined : true}
        >
          <summary>
            Optional places & verified hours · {t.must.length} selected
          </summary>
          <OnlineDiscovery
            hideMap={compact}
            t={t}
            set={set}
            api={api}
            localNames={Object.fromEntries(venues.map((v) => [v.id, v.name]))}
          />
          <section className="venue-picker" aria-label="Recommended places">
            <div className="picker-head">
              <h3>Recommended for you</h3>
              <span>Based on your interests</span>
            </div>
            <div
              className="venue-scroll"
              role="region"
              aria-label="Interest recommendations"
              tabIndex={0}
            >
              {venues
                .filter(
                  (v) =>
                    v.tags.some((tag) => t.interests.includes(tag)) &&
                    !t.avoid.includes(v.id),
                )
                .slice(0, 12)
                .map((v) => (
                  <div className="venue-card" key={v.id}>
                    {images[v.id] && (
                      <div className="venue-image">
                        <img src={images[v.id].src} alt="" loading="lazy" />
                        <a
                          className="venue-photo-credit"
                          href={images[v.id].url}
                          target="_blank"
                          rel="noreferrer"
                        >
                          Photo: {images[v.id].credit} · {images[v.id].license}
                        </a>
                      </div>
                    )}
                    <div className="venue-content">
                      <div className="venue-tags">
                        {v.tags
                          .filter((tag) => t.interests.includes(tag))
                          .map((tag) => (
                            <span key={tag}>{tag}</span>
                          ))}
                      </div>
                      <strong>{v.name}</strong>
                      {availabilityMessage(v.id) && (
                        <p className="availability-warning" role="status">
                          {availabilityMessage(v.id)}
                        </p>
                      )}
                      <p className="venue-meta">
                        {v.zone} · {v.duration} min
                      </p>
                      <button
                        type="button"
                        aria-pressed={t.must.includes(v.id)}
                        onClick={() =>
                          set({
                            must: t.must.includes(v.id)
                              ? t.must.filter((id) => id !== v.id)
                              : [...t.must, v.id],
                            avoid: t.avoid.filter((id) => id !== v.id),
                          })
                        }
                      >
                        {t.must.includes(v.id)
                          ? "Remove from must-sees"
                          : "Add to must-sees"}
                      </button>
                    </div>
                  </div>
                ))}
            </div>
          </section>
          <section className="venue-picker" aria-label="Must-sees">
            <div className="picker-head">
              <h3>
                Must-sees (optional) <span>{t.must.length} selected</span>
              </h3>
              <div className="search-box">
                <Icon name="search" />
                <input
                  type="search"
                  data-testid="place-search"
                  aria-label="Search saved city places"
                  placeholder="Search places, areas or interests"
                  value={query}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") e.preventDefault();
                  }}
                  onChange={(e) => search(e.target.value)}
                />
              </div>
            </div>
            <div className="filters">
              <span>Suggested areas</span>
              {suggestions.map((name) => (
                <button
                  type="button"
                  key={name}
                  data-testid={"area-" + name}
                  aria-pressed={area === name}
                  onClick={() => filter(area === name ? "" : name)}
                >
                  <Icon name="map" />
                  {name}
                </button>
              ))}
              {(area || query) && (
                <button
                  type="button"
                  data-testid="clear-search"
                  onClick={() => {
                    filter("");
                    search("");
                  }}
                >
                  Clear filters
                </button>
              )}
              <div className="rail-buttons">
                <span role="status">
                  {matches.length} {matches.length === 1 ? "place" : "places"}
                </span>
                {[-1, 1].map((d) => (
                  <button
                    type="button"
                    key={d}
                    data-testid={"browse-" + d}
                    aria-label={d === 1 ? "Next places" : "Previous places"}
                    onClick={() => move(d)}
                  >
                    <Icon name="chevron" />
                  </button>
                ))}
              </div>
            </div>
            {!matches.length && (
              <p>No matches. Try a different area or search term.</p>
            )}
            <div
              key={t.city + area + query}
              ref={rail}
              className="venue-scroll"
              role="region"
              aria-label="Places to visit"
              tabIndex={0}
            >
              {matches.map((v) => (
                <div
                  key={v.id}
                  className="venue-card"
                  data-choice={
                    t.must.includes(v.id)
                      ? "must"
                      : t.avoid.includes(v.id)
                        ? "avoid"
                        : ""
                  }
                >
                  {images[v.id] ? (
                    <div className="venue-image">
                      <img src={images[v.id].src} alt="" loading="lazy" />
                      <a
                        className="venue-photo-credit"
                        href={images[v.id].url}
                        target="_blank"
                        rel="noreferrer"
                        aria-label={"Photo credit for " + v.name}
                      >
                        Photo: {images[v.id].credit} · {images[v.id].license}
                      </a>
                    </div>
                  ) : (
                    <div
                      className={
                        "venue-image venue-illustration " +
                        (t.city === "NYC" ? "nyc" : "dc")
                      }
                    >
                      <span>ILLUSTRATION</span>
                    </div>
                  )}
                  <button
                    className="favorite"
                    type="button"
                    data-testid={"favorite-" + v.id}
                    aria-label={"Must see " + v.name}
                    aria-pressed={t.must.includes(v.id)}
                    onClick={() =>
                      set({
                        must: t.must.includes(v.id)
                          ? t.must.filter((x) => x !== v.id)
                          : [...t.must, v.id],
                        avoid: t.avoid.filter((x) => x !== v.id),
                      })
                    }
                  >
                    <Icon name="heart" />
                  </button>
                  <div className="venue-content">
                    <div className="venue-tags">
                      {v.tags.slice(0, 3).map((tag) => (
                        <span key={tag}>{tag}</span>
                      ))}
                    </div>
                    <div className="venue-title">
                      <Icon name="map" />
                      <strong>{v.name}</strong>
                    </div>
                    {availabilityMessage(v.id) && (
                      <p className="availability-warning" role="status">
                        {availabilityMessage(v.id)}
                      </p>
                    )}
                    <p className="venue-meta">
                      {v.duration} min ·{" "}
                      {v.fee === null
                        ? "Price unknown"
                        : v.fee === 0
                          ? "Free"
                          : "$" + (v.fee / 100).toFixed(2) + " / adult"}
                    </p>
                    <label>
                      <select
                        aria-label={"Preference for " + v.name}
                        data-testid={"venue-" + v.id}
                        value={
                          t.must.includes(v.id)
                            ? "must"
                            : t.avoid.includes(v.id)
                              ? "avoid"
                              : ""
                        }
                        onChange={(e) => {
                          const list = (k: "must" | "avoid") => [
                            ...t[k].filter((id) => id !== v.id),
                            ...(e.target.value === k ? [v.id] : []),
                          ];
                          set({ must: list("must"), avoid: list("avoid") });
                        }}
                      >
                        <option value="">Optional</option>
                        <option value="must">Must see</option>
                        <option value="avoid">Avoid</option>
                      </select>
                    </label>
                    <a
                      className="venue-source"
                      aria-label={"Official site for " + v.name}
                      href={v.source.url}
                      target="_blank"
                      rel="noreferrer"
                    >
                      Official site ↗
                    </a>
                    {(!v.hours ||
                      t.start < v.source.checked ||
                      Date.parse(t.start) - Date.parse(v.source.checked) >
                        365 * 86400000) && (
                      <>
                        <label>
                          <input
                            type="checkbox"
                            data-testid={"confirm-" + v.id}
                            checked={!!t.confirmed[v.id]}
                            onChange={(e) => {
                              const confirmed = { ...t.confirmed };
                              if (e.target.checked)
                                confirmed[v.id] = [t.start, "", ""];
                              else delete confirmed[v.id];
                              set({ confirmed });
                            }}
                          />{" "}
                          I verified this venue’s hours
                        </label>
                        {t.confirmed[v.id]?.map((x, i) => (
                          <label key={i}>
                            {["Date", "Opens", "Closes"][i]}
                            <input
                              data-testid={v.id + i}
                              type={i ? "time" : "date"}
                              required
                              value={x}
                              onChange={(e) => {
                                const w = [...t.confirmed[v.id]] as [
                                  string,
                                  string,
                                  string,
                                ];
                                w[i] = e.target.value;
                                set({
                                  confirmed: { ...t.confirmed, [v.id]: w },
                                });
                              }}
                            />
                          </label>
                        ))}
                      </>
                    )}
                  </div>
                </div>
              ))}
            </div>
            {t.must.length > 0 && (
              <div className="picks">
                {venues
                  .filter((v) => t.must.includes(v.id))
                  .map((v) => (
                    <button
                      key={v.id}
                      type="button"
                      data-testid={"remove-" + v.id}
                      aria-label={"Remove " + v.name}
                      onClick={() =>
                        set({ must: t.must.filter((x) => x !== v.id) })
                      }
                    >
                      {v.name} ×
                    </button>
                  ))}
              </div>
            )}
          </section>
        </details>
        </div>
        <div hidden={compact && settingsPage !== 2}>
        <details
          className="planner-disclosure"
          open={compact ? undefined : true}
        >
          <summary>
            Daily schedule & travel buffers · {t.first?.join("–")}
          </summary>
          <WindowEditor t={t} set={set} />
        </details>
        <label>
          Meal or personal break{" "}
          <select
            value={t.meal_break_minutes ?? 45}
            onChange={(e) =>
              set({ meal_break_minutes: Number(e.target.value) })
            }
          >
            <option value={0}>No reserved break</option>
            <option value={30}>30 minutes</option>
            <option value={45}>45 minutes (default)</option>
            <option value={60}>60 minutes</option>
            <option value={90}>90 minutes</option>
          </select>
        </label>
        <p className="assistant-note">
          On days available from 11 AM to 2 PM, the planner reserves this time
          within that period. This is not a restaurant reservation.
        </p>
        {Object.values(t.confirmed).some((w) => w.some((x) => !x)) && (
          <p role="alert">Complete the hours for each place you verified.</p>
        )}
        </div>
        <div className="settings-actions">
          {compact && settingsPage > 0 && <button type="button" onClick={() => setSettingsPage(settingsPage - 1)}>Previous settings</button>}
          {compact && settingsPage < 2 && <button type="button" onClick={() => {
            const issues: Record<string, string> = {};
            if (settingsPage === 0) {
              if (!t.travel_origin?.trim()) issues.origin = "Enter your starting location above.";
              if (!t.city?.trim() || !t.timezone) issues.destination = "Choose a destination with a known time zone.";
              if (!t.start || !Number.isFinite(Date.parse(t.start))) issues.start = "Choose a valid start date.";
              if (!Number.isInteger(t.days) || t.days < 1 || t.days > 5) issues.days = "Enter 1–5 days.";
              if (!Number.isInteger(t.adults) || t.adults < 1 || t.adults > 4) issues.adults = "Enter 1–4 travelers.";
              if (!Number.isFinite(t.budget) || t.budget < 2500 || t.budget > 30000) issues.budget = "Enter a daily budget between $25 and $300 per adult.";
              if (!Number.isFinite(t.food) || t.food < 0 || t.food > t.budget) issues.food = "Enter a food allowance within the daily budget.";
              if (t.travel_date && t.return_date && t.return_date < t.travel_date) issues.dates = "Return travel date must be on or after outbound date.";
              if (t.return_date && t.start && t.return_date < t.start) issues.dates = "Return travel date cannot be before the itinerary starts.";
              if (t.arrival_instant && t.departure_instant && Date.parse(t.arrival_instant) >= Date.parse(t.departure_instant)) issues.dates = "Confirmed arrival must be before return departure.";
            } else if (!t.interests.length || t.interests.length > 4) issues.interests = "Choose 1–4 interests.";
            setFieldErrors(issues);
            setErrors(Object.values(issues));
            if (!Object.keys(issues).length) setSettingsPage(settingsPage + 1);
          }}>Next settings</button>}
        <button hidden={compact} data-testid="trip-run" className="primary">
          {text ? "Review interpretation" : "Create itinerary"} →
        </button>
        </div>
      </fieldset>
    </form>
  );
}
