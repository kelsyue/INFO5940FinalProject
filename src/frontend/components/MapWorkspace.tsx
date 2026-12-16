import {
  CSSProperties,
  ReactNode,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { Api } from "../api";
import { Plan, Trip, Venue } from "../contracts";
import { Icon } from "./Icon";
import { MapCanvas } from "./MapCanvas";
import { ExplorePanel } from "./ExplorePanel";
import { MapInteraction } from "./MapInteraction";
import {
  cityName,
  CORNELL,
  located,
  MapPlace,
  money,
  onlineVenue,
} from "./mapModel";

type Tab = "explore" | "itinerary" | "review" | "saved";
export function MapWorkspace({
  t,
  set,
  venues,
  plan,
  api,
  busy,
  readOnly,
  canSave,
  saved,
  children,
}: {
  t: Trip;
  set: (patch: Partial<Trip>) => void;
  venues: Venue[];
  plan?: Plan;
  api: Api;
  busy: boolean;
  readOnly: boolean;
  canSave: boolean;
  saved: ReactNode;
  children: ReactNode;
}) {
  const [tab, switchTab] = useState<Tab>("explore"),
    [collapsed, collapse] = useState(false),
    [width, resize] = useState(35);
  const [stepError, setStepError] = useState("");
  const [sheet, expand] = useState(1),
    [points, setPoints] = useState<MapPlace[]>([]),
    [active, select] = useState<string>(),
    [hovered, setHovered] = useState<string>();
  const [bookmarks, storeBookmarks] = useState<Venue[]>([]),
    [bookmarkNotice, notify] = useState("");
  const [area, searchArea] = useState<{
    lat: number;
    lon: number;
    key: number;
  }>();
  const [origin, startAt] = useState(
    t.travel_origin || (t.campus ? `${t.campus} Campus` : "Cornell University"),
  );
  const dragY = useRef(0),
    dragSheet = useRef(1),
    dragged = useRef(false);
  const routes = useMemo(
    () =>
      plan?.days.map((d) =>
        d.visits.flatMap((v) => (located(v.venue) ? [located(v.venue)!] : [])),
      ) || [
        t.must.flatMap((id) => {
          const v =
            venues.find((p) => p.id === id) ||
            (t.places || []).filter((p) => p.id === id).map(onlineVenue)[0];
          return v && located(v) ? [located(v)!] : [];
        }),
      ],
    [plan, venues, JSON.stringify(t.must), JSON.stringify(t.places)],
  );
  const focus = useMemo(
    () =>
      t.destination_lat != null && t.destination_lon != null
        ? { lat: t.destination_lat, lon: t.destination_lon }
        : t.city === "NYC"
          ? { lat: 40.758, lon: -73.985 }
          : t.city === "DC"
            ? { lat: 38.89, lon: -77.03 }
            : CORNELL,
    [t.city, t.destination_lat, t.destination_lon],
  );
  useEffect(() => {
    if (plan || busy) {
      switchTab("itinerary");
      expand(1);
      collapse(false);
    }
  }, [plan, busy]);
  useEffect(() => {
    searchArea(undefined);
    select(undefined);
  }, [t.city]);
  useEffect(() => {
    if (readOnly)
      startAt(
        t.travel_origin ||
          (t.campus ? `${t.campus} Campus` : "Cornell University"),
      );
  }, [readOnly, t.travel_origin, t.campus]);
  function bookmark(v: Venue) {
    const exists = bookmarks.some((p) => p.id === v.id);
    storeBookmarks((old) =>
      exists ? old.filter((p) => p.id !== v.id) : [...old, v],
    );
    notify(
      exists
        ? `${v.name} removed from saved places.`
        : `${v.name} saved for this session.`,
    );
  }
  async function copyTrip() {
    if (!plan) return;
    const clock = (n: number) =>
      `${String(Math.floor(n / 60)).padStart(2, "0")}:${String(n % 60).padStart(2, "0")}`;
    const text = [
      cityName(plan.trip),
      `${plan.trip.start} · ${plan.trip.adults} travelers · ${plan.trip.timezone || "America/New_York"}`,
      ...plan.days.flatMap((day) => [
        day.date,
        ...day.visits.map(
          (v) =>
            `${clock(v.start)}–${clock(v.end)} ${v.venue.name} · ${v.venue.fee === null ? "admission unknown" : money(v.venue.fee)} · ${v.venue.source.url}`,
        ),
      ]),
      "Estimates only. Transport and lodging excluded. Verify hours and provider schedules.",
    ].join("\n");
    try {
      await navigator.clipboard.writeText(text);
      notify(
        "Trip summary copied. Share the text; your private app URL stays on this Mac.",
      );
    } catch {
      notify(
        "Clipboard unavailable. Enable clipboard access in your browser to copy the trip summary.",
      );
    }
  }
  const go = (next: Tab) => {
    if (next === "itinerary" && !origin.trim()) { setStepError("Enter a starting location before planning your route."); return; }
    if (next === "review" && !plan) { setStepError("Create an itinerary before reviewing it."); return; }
    setStepError("");
    switchTab(next);
    collapse(false);
    if (sheet === 0) expand(1);
  };
  const visitCount = plan
    ? plan.days.reduce((n, d) => n + d.visits.length, 0)
    : t.must.length;
  const known = plan
    ? plan.days.reduce((n, d) => n + d.known, 0)
    : t.must.reduce(
        (n, id) => n + (venues.find((v) => v.id === id)?.fee || 0),
        0,
      );
  const complete = plan
    ? plan.days.every((d) => d.complete)
    : t.must.every((id) => venues.find((v) => v.id === id)?.fee != null);
  const travel = plan?.days.reduce(
    (n, d) => n + d.visits.reduce((n, v) => n + v.travel, 0),
    0,
  );
  const totalDuration = plan?.days.reduce(
    (n, d) =>
      n + (d.visits.length ? d.visits.at(-1)!.end - d.visits[0].start : 0),
    0,
  );
  return (
    <MapInteraction.Provider value={{ active, select }}>
      <main
        className={`map-workspace${collapsed ? " panel-collapsed" : ""} sheet-${sheet}`}
        style={{ "--panel-width": `${width}%` } as CSSProperties}
      >
        <MapCanvas
          places={points}
          routes={routes}
          active={active}
          hovered={hovered}
          setHovered={setHovered}
          select={(id) => {
            select(id);
            if (id)
              go(
                plan?.days.some((d) => d.visits.some((v) => v.venue.id === id))
                  ? "itinerary"
                  : "explore",
              );
          }}
          focus={focus}
          origin={origin}
          fitRoute={tab === "review"}
          areaSearch={(p) => {
            searchArea({ ...p, key: Date.now() });
            go("explore");
          }}
        />
        <button
          className="panel-expand"
          aria-label="Expand planning panel"
          aria-expanded={!collapsed}
          onClick={() => collapse(false)}
        >
          <Icon name="menu" />
          <span>Plan your trip</span>
        </button>
        <section className="planning-panel" aria-label="Trip planning panel">
          <button
            className="sheet-handle"
            aria-label={`Planning sheet ${["collapsed", "half expanded", "fully expanded"][sheet]}. Activate to change height.`}
            onClick={() => {
              if (dragged.current) {
                dragged.current = false;
                return;
              }
              expand((sheet + 1) % 3);
            }}
            onPointerDown={(e) => {
              e.currentTarget.setPointerCapture(e.pointerId);
              dragged.current = false;
              dragY.current = e.clientY;
              dragSheet.current = sheet;
            }}
            onPointerUp={(e) => {
              const delta = dragY.current - e.clientY;
              if (Math.abs(delta) > 35) {
                dragged.current = true;
                expand(
                  Math.max(
                    0,
                    Math.min(2, dragSheet.current + (delta > 0 ? 1 : -1)),
                  ),
                );
                e.preventDefault();
              }
            }}
          >
            <span />
          </button>
          <div className="panel-toolbar">
            <div>
              <Icon name="map" />
              <span>YOUR NEXT WAY OUT</span>
            </div>
            <details className="profile-menu">
              <summary aria-label="Profile and saved trips"><span className="profile-avatar" aria-hidden="true">BR</span><span>Profile</span><Icon name="chevron" /></summary>
              <button type="button" onClick={(e) => { go("saved"); e.currentTarget.closest("details")?.removeAttribute("open"); }}><Icon name="bookmark" /> Saved trips and places</button>
            </details>
            <button
              className="icon-button"
              aria-label="Collapse planning panel"
              aria-expanded={!collapsed}
              onClick={() => collapse(true)}
            >
              <Icon name="menu" />
            </button>
          </div>
          <nav
            className="workspace-tabs"
            role="tablist"
            aria-label="Travel workspace"
          >
            {(
              [
                ["explore", "1 Choose places", "search"],
                ["itinerary", "2 Plan route", "trip"],
                ["review", "3 Review & save", "check"],
              ] as const
            ).map(([id, label, icon], i) => (
              <button
                key={id}
                id={`tab-${id}`}
                role="tab"
                aria-selected={tab === id}
                aria-controls={`view-${id}`}
                disabled={id === "review" && !plan}
                tabIndex={tab === id ? 0 : -1}
                onClick={() => go(id)}
                onKeyDown={(e) => {
                  if (
                    ["ArrowRight", "ArrowLeft", "Home", "End"].includes(e.key)
                  ) {
                    e.preventDefault();
                    const tabs: Tab[] = ["explore", "itinerary", "review"];
                    const n =
                      e.key === "Home"
                        ? 0
                        : e.key === "End"
                          ? 2
                          : (i + (e.key === "ArrowRight" ? 1 : 2)) % 3;
                    go(tabs[n]);
                    document.getElementById(`tab-${tabs[n]}`)?.focus();
                  }
                }}
              >
                <Icon name={icon} />
                {label}
                {id === "itinerary" && visitCount > 0 && (
                  <span className="tab-count">{visitCount}</span>
                )}
              </button>
            ))}
          </nav>
          <div className="starting-point">
            <Icon name="locate" />
            <label>
              <span>Starting from *</span>
              <input
                aria-label="Starting location"
                required
                aria-invalid={!!stepError && !origin.trim()}
                aria-describedby={stepError && !origin.trim() ? "starting-location-error" : undefined}
                list="cornell-starts"
                value={origin}
                disabled={busy || readOnly}
                onChange={(e) => {
                  const value = e.target.value;
                  startAt(value);
                  const campus = {
                    "North Campus": "North",
                    "West Campus": "West",
                    "Central Campus": "Central",
                  }[value];
                  set({
                    travel_origin: value,
                    ...(campus
                      ? { mode: "Cornell", campus }
                      : { mode: "General", campus: null }),
                  });
                }}
              />
              <datalist id="cornell-starts">
                {[
                  "Cornell University",
                  "North Campus",
                  "West Campus",
                  "Central Campus",
                  "Collegetown",
                ].map((p) => (
                  <option key={p} value={p} />
                ))}
              </datalist>
            </label>
          </div>
          {stepError && !origin.trim() && <p id="starting-location-error" className="field-error">Enter a starting location.</p>}
          {stepError && <p role="alert" className="inline-error">{stepError}</p>}
          <section
            id="view-explore"
            role="tabpanel"
            aria-labelledby="tab-explore"
            hidden={tab !== "explore"}
            className="workspace-view"
          >
            <ExplorePanel
              t={t}
              set={set}
              venues={venues}
              api={api}
              points={setPoints}
              active={active}
              hovered={hovered}
              setHovered={setHovered}
              select={select}
              bookmarked={bookmarks}
              bookmark={bookmark}
              busy={busy}
              readOnly={readOnly}
              area={area}
              resetArea={() => searchArea(undefined)}
              origin={origin}
              itinerary={() => go("itinerary")}
            />
          </section>
          <section
            id="view-itinerary"
            role="tabpanel"
            aria-labelledby="tab-itinerary"
            hidden={tab !== "itinerary"}
            className="workspace-view"
          >
            <div className="tab-scroll planner-content">
              {!plan && (
                <div className="itinerary-intro">
                  <span className="overline">MAKE IT YOUR DAY</span>
                  <h1>Your itinerary</h1>
                  <p>
                    {t.must.length
                      ? `${t.must.length} must-sees selected. Set your dates and review a plan.`
                      : "Choose a few places in Explore, or let the planner find a starting point."}
                  </p>
                </div>
              )}
              {plan && (
                <div className="itinerary-tools">
                  <button onClick={copyTrip}>
                    <Icon name="copy" />
                    Copy trip summary
                  </button>
                  <details>
                    <summary>Editing your schedule</summary>
                    <p>
                      Add or remove visits through the existing revision
                      controls. Every saved change needs a checked preview and
                      confirmation. Arbitrary drag reordering, per-stop time
                      edits, persistent trip names and public share links are
                      not supported by this API. For a new plan, choose “Less
                      travel” to prioritize shorter transfers.
                    </p>
                  </details>
                </div>
              )}
              {children}
            </div>
          </section>
          <section id="view-review" role="tabpanel" aria-labelledby="tab-review" hidden={tab !== "review"} className="workspace-view">
            <div className="tab-scroll review-content">
              <h1>Review your itinerary</h1>
              <p>Review the details and any unverified information before saving. Go back to make changes.</p>
              {plan && <>
                {routes.flat().length < plan.days.reduce((n, day) => n + day.visits.length, 0) && <p role="status">Some stops have no verified coordinates and are not shown on the map.</p>}
                <dl>
                  <div><dt>Destination</dt><dd>{cityName(plan.trip)}</dd></div>
                  <div><dt>Starting location</dt><dd>{plan.trip.travel_origin || origin || "Not provided"}</dd></div>
                  <div><dt>Dates</dt><dd>{plan.trip.start} · {plan.trip.days} days</dd></div>
                  <div><dt>Travelers</dt><dd>{plan.trip.adults}</dd></div>
                  <div><dt>Daily budget per traveler</dt><dd>{money(plan.trip.budget)}</dd></div>
                  <div><dt>Estimated costs</dt><dd>{!complete && known === 0 ? "Unknown" : `${money(known)} per traveler`}{!complete && " · incomplete; some admission is unknown"}</dd></div>
                  <div><dt>Transportation</dt><dd>Connections and travel times are estimates; transport and lodging costs are excluded.</dd></div>
                </dl>
                {plan.days.map(day => <section key={day.date}><h2>{day.date}</h2><ol>{day.visits.map(v => <li key={v.venue.id}>{String(Math.floor(v.start / 60)).padStart(2, "0")}:{String(v.start % 60).padStart(2, "0")}–{String(Math.floor(v.end / 60)).padStart(2, "0")}:{String(v.end % 60).padStart(2, "0")} {v.venue.name} · {v.venue.fee === null ? "admission unknown" : money(v.venue.fee)} · {v.travel} min estimated travel</li>)}</ol>{day.issues.map(issue => <p key={issue}>{issue}</p>)}</section>)}
                {plan.issues.map(issue => <p key={issue}>{issue}</p>)}
                <p>Check opening hours, travel and any unknown costs before relying on this plan.</p>
                {canSave && <button type="button" className="primary" onClick={() => document.querySelector<HTMLButtonElement>('[data-testid="plan-save"]')?.click()}>Confirm and save</button>}
              </>}
            </div>
          </section>
          <section
            id="view-saved"
            role="tabpanel"
            aria-label="Saved trips and places"
            hidden={tab !== "saved"}
            className="workspace-view"
          >
            <div className="tab-scroll saved-content">
              <div className="section-heading">
                <div>
                  <span className="overline">GOOD PLANS, KEPT CLOSE</span>
                  <h1>Your saved places & trips</h1>
                </div>
              </div>
              <div
                onClick={(e) => {
                  if (
                    (e.target as HTMLElement).closest(
                      '[data-testid="trip-new"]',
                    )
                  )
                    go("itinerary");
                }}
              >
                {saved}
              </div>
              <section className="session-bookmarks">
                <h2>
                  Bookmarked places <span>{bookmarks.length}</span>
                </h2>
                <p className="muted">
                  Bookmarks stay in this session. Save an itinerary to keep a
                  trip in protected storage.
                </p>
                {!bookmarks.length && (
                  <div className="empty-state">
                    <Icon name="bookmark" />
                    <h3>Somewhere worth coming back to</h3>
                    <p>Tap the bookmark on a destination to keep it here.</p>
                    <button onClick={() => go("explore")}>
                      Explore places
                    </button>
                  </div>
                )}
                {bookmarks.map((v) => (
                  <article className="saved-place" key={v.id}>
                    <Icon name="map" />
                    <div>
                      <strong>{v.name}</strong>
                      <span>{v.tags.join(" · ")}</span>
                      <a href={v.source.url} target="_blank" rel="noreferrer">
                        View source ↗
                      </a>
                    </div>
                    <button
                      aria-label={`Unsave ${v.name}`}
                      onClick={() => bookmark(v)}
                    >
                      <Icon name="bookmark" />
                    </button>
                  </article>
                ))}
              </section>
            </div>
          </section>
          <footer className="trip-summary">
            <div className="summary-heading">
              <span>
                <strong>{visitCount}</strong>{" "}
                {plan ? "scheduled stops" : "selected places"}
              </span>
              <span>
                {complete ? (plan ? "Trip estimate" : "Known admission") : "Known subtotal · costs incomplete"}{" "}
                <strong>{!complete && known === 0 ? "Unknown" : money(known)}</strong>
                <small>/ person</small>
              </span>
            </div>
            <details>
              <summary>
                Cost & time breakdown <Icon name="chevron" />
              </summary>
              <dl>
                <div>
                  <dt>Travel between stops</dt>
                  <dd>
                    {travel === undefined
                      ? "Not planned yet"
                      : `${travel} min · estimated`}
                  </dd>
                </div>
                <div>
                  <dt>Scheduled duration</dt>
                  <dd>
                    {totalDuration === undefined
                      ? "Not planned yet"
                      : `${Math.floor(totalDuration / 60)}h ${totalDuration % 60}m across ${plan!.days.length} days`}
                  </dd>
                </div>
                <div>
                  <dt>Remaining activities & food budget</dt>
                  <dd>
                    {plan
                      ? `${money(t.budget * t.days - known)}${complete ? "" : " · known costs only"}`
                      : "Calculated after planning"}
                  </dd>
                </div>
                <div>
                  <dt>Group subtotal ({t.adults})</dt>
                  <dd>{!complete && known === 0 ? "Unknown" : money(known * t.adults)}</dd>
                </div>
              </dl>
              <p>
                Transport and lodging excluded.
                {!complete && " Some admission costs are unknown."}
                {!plan && " Food is added by the planner."}
              </p>
            </details>
            <div className="route-step-actions">
              {tab !== "explore" && <button type="button" disabled={busy} onClick={() => go(tab === "review" ? "itinerary" : "explore")}>Back</button>}
              {tab === "explore" && <button type="button" className="primary summary-action" disabled={busy} onClick={() => go("itinerary")}>Next: Plan route</button>}
              {tab === "itinerary" && !plan && !readOnly && <button type="submit" form="trip-settings-form" className="primary summary-action" disabled={busy}>{busy ? "Planning…" : "Generate itinerary"}</button>}
              {tab === "itinerary" && plan && <button type="button" className="primary summary-action" disabled={busy} onClick={() => go("review")}>Next: Review & save</button>}
              {tab === "saved" && <button type="button" onClick={() => go("explore")}>Return to planning</button>}
            </div>
          </footer>
        </section>
        <div
          className="panel-resizer"
          role="separator"
          aria-label="Resize planning panel"
          aria-orientation="vertical"
          aria-valuemin={30}
          aria-valuemax={65}
          aria-valuenow={width}
          tabIndex={collapsed ? -1 : 0}
          onKeyDown={(e) => {
            if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
              e.preventDefault();
              resize(
                Math.max(
                  30,
                  Math.min(65, width + (e.key === "ArrowRight" ? 2 : -2)),
                ),
              );
            }
          }}
          onPointerDown={(e) => {
            e.currentTarget.setPointerCapture(e.pointerId);
          }}
          onPointerMove={(e) => {
            if (e.currentTarget.hasPointerCapture(e.pointerId))
              resize(
                Math.max(
                  30,
                  Math.min(65, (e.clientX / window.innerWidth) * 100),
                ),
              );
          }}
        >
          <span />
        </div>
        {bookmarkNotice && (
          <div className="bookmark-toast" role="status">
            {bookmarkNotice}
            <button
              aria-label="Dismiss bookmark message"
              onClick={() => notify("")}
            >
              <Icon name="close" />
            </button>
          </div>
        )}
      </main>
    </MapInteraction.Provider>
  );
}
