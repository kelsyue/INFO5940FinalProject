import { useEffect, useState, useRef, useMemo } from "react";
import { client } from "./api";
import { initial, update } from "./state/trip";
import { Selection, poll } from "./state/jobs";
import { Candidate, Saved, Venue, Plan, Trip } from "./contracts";
import { SessionGate } from "./components/SessionGate";
import { SavedTrips } from "./components/SavedTrips";
import { HealthPanel, Health } from "./components/HealthPanel";
import { TripEditor } from "./components/TripEditor";
import { JobProgress } from "./components/JobProgress";
import { ChangeSummary } from "./components/ChangeSummary";
import { JourneyPanel } from "./components/JourneyPanel";
import { DayCards } from "./components/DayCards";
import { AssistantRevision } from "./components/AssistantRevision";
import { RevisionReview } from "./components/RevisionReview";
import { SaveStatus } from "./components/SaveStatus";
import { ConfirmationDialog } from "./components/ConfirmationDialog";
import { Icon } from "./components/Icon";
import { MapWorkspace } from "./components/MapWorkspace";
import { CORNELL } from "./components/mapModel";
const campusTrip = (): Trip => ({
  ...initial(),
  mode: "Cornell",
  campus: "Central",
  city: "Ithaca",
  destination_name: "Ithaca",
  destination_lat: CORNELL.lat,
  destination_lon: CORNELL.lon,
  timezone: "America/New_York",
  travel_origin: "Cornell University",
});
export default function AppShell() {
  const [csrf, set] = useState("");
  return csrf ? (
    <Workspace csrf={csrf} exit={() => set("")} />
  ) : (
    <SessionGate open={set} />
  );
}
type Base = { id: string; version: number; plan: Plan };
function Workspace({ csrf, exit }: { csrf: string; exit: () => void }) {
  const api = useMemo(() => client(csrf, exit), [csrf]);
  const sel = useRef(new Selection()).current,
    job = useRef(""),
    submitting = useRef(false),
    [t, set] = useState(campusTrip),
    [venues, list] = useState<Venue[]>([]),
    [h, health] = useState<Health>(),
    [rows, saveRows] = useState<Saved[]>([]),
    [cursor, page] = useState<string>(),
    [base, load] = useState<Base>(),
    [draft, show] = useState<Candidate>(),
    [state, progress] = useState(""),
    [jobOutcome, setJobOutcome] = useState(""),
    [message, say] = useState(""),
    [dialog, ask] = useState<{ label: string; action: () => void }>(),
    [dirty, mark] = useState(false),
    [saving, lock] = useState(false),
    [detailsOpen, setDetailsOpen] = useState(true);
  const report = (e: Error) => say(e.message);
  async function refresh(next?: string) {
    const n = sel.n;
    try {
      const [a, b] = await Promise.all([
        api<Health>("health"),
        api<{ items: Saved[]; next?: string }>(
          "itineraries" + (next ? "?cursor=" + next : ""),
        ),
      ]);
      if (sel.current(n)) {
        health(a);
        saveRows((old) => (next ? [...old, ...b.items] : b.items));
        page(b.next);
      }
    } catch (e) {
      report(e as Error);
    }
  }
  useEffect(() => {
    refresh();
    return () => {
      sel.next();
    };
  }, []);
  useEffect(() => {
    let live = true;
    list([]);
    (t.city === "NYC" || t.city === "DC"
      ? api<Venue[]>("attractions?city=" + t.city)
      : Promise.resolve([])
    )
      .then((v) => live && list(v))
      .catch(report);
    return () => {
      live = false;
    };
  }, [t.city]);
  function cancel() {
    setJobOutcome("");
    sel.next();
    if (job.current) api("jobs/" + job.current, "DELETE").catch(report);
    job.current = "";
    progress("");
  }
  async function choose(id?: string, notice = "") {
    cancel();
    const n = sel.n;
    show(undefined);
    load(undefined);
    mark(false);
    say(notice);
    set(campusTrip());
    setDetailsOpen(!id);
    if (id)
      try {
        const b = await api<Base>("itineraries/" + id);
        if (sel.current(n)) {
          load(b);
          set(b.plan.trip);
        }
      } catch (e) {
        if (sel.current(n)) report(e as Error);
      }
    if (sel.current(n)) refresh();
  }
  async function run(text: string, revision?: object) {
    if (state || saving || submitting.current) return;
    const sourceDraft = draft;
    if (revision && !base && (!sourceDraft || sourceDraft.pending)) return;
    submitting.current = true;
    const n = sel.next(),
      live = () => sel.current(n);
    show(undefined);
    progress("queued");
    setJobOutcome("");
    say("");
    try {
      const r = await api<{ job: string }>(
        revision
          ? base ? "itineraries/" + base.id + "/revision-jobs" : "planning-jobs/" + sourceDraft!.job + "/revision-jobs"
          : "planning-jobs",
        "POST",
        revision
          ? base ? { ...revision, version: base.version } : { ...revision, version: 1, confirm: sourceDraft!.confirm }
          : { trip: t, text, structured: !text },
      );
      if (!live()) {
        await api("jobs/" + r.job, "DELETE");
        return;
      }
      job.current = r.job;
      const result = await poll(api, r.job, live, progress);
      if (result && live()) {
        show(result);
        setJobOutcome(result.mode.toLowerCase().includes("fallback") || (result.pending && result.changes.length === 0) ? "failure" : "success");
        setDetailsOpen(!!result.pending && !revision);
        // Keep provisional values out of the form until the traveler accepts them.
        if (!revision && !result.pending) set(result.plan.trip);
        document.getElementById("results")?.focus();
      }
    } catch (e) {
      if (live()) { setJobOutcome("failure"); report(e as Error); }
    } finally {
      submitting.current = false;
      if (live()) {
        progress("");
        job.current = "";
      }
    }
  }
  async function mutate(action: "save" | "delete" | "reset") {
    lock(true);
    try {
      if (action === "save" && draft) {
        const receipt = await api<{ id: string; pending: boolean }>(
          "itineraries",
          "POST",
          { job: draft.job, confirm: draft.confirm, accept_partial: true },
        );
        await choose(
          receipt.id,
          receipt.pending
            ? "Saved locally, backup failed."
            : "Saved locally with backup.",
        );
      } else {
        if (action === "delete")
          await api(
            "itineraries/" + base!.id + "?version=" + base!.version,
            "DELETE",
          );
        else await api("local-plans/reset", "POST", { confirmation: h?.reset });
        await choose(undefined, "Removal complete.");
      }
    } catch (e) {
      report(e as Error);
    } finally {
      lock(false);
    }
  }
  const p = draft?.plan || base?.plan;
  const incomplete = !!p && (p.issues.length > 0 || p.days.some((day) => !day.visits.length || day.issues.some((issue) =>
    issue !== "Unknown admission. Check total before relying on budget." &&
    issue !== "Travel between these places is an unverified estimate. Check directions before relying on this schedule."
  )));
  const ids =
    base?.plan.days.flatMap((d) => d.visits.map((x) => x.venue.id)) || [];
  const legacy = ids.length !== new Set(ids).size;
  return (
    <>
      <a className="skip" data-testid="skip" href="#results">
        Skip to results
      </a>
      <header className="app-header">
        <b>
          BigRed<span>Routes</span>
        </b>
        <span className="header-caption">A Cornell state of adventure.</span>

        <HealthPanel h={h} refresh={() => refresh()} />
        <button
          data-testid="logout"
          onClick={() => api("session", "DELETE").then(exit).catch(report)}
        >
          Sign out
        </button>
      </header>
      <MapWorkspace
        t={t}
        set={(d) => {
          set((old) => update(old, d));
          mark(true);
          show(undefined);
        }}
        venues={venues}
        plan={p}
        api={api}
        busy={!!state || saving}
        readOnly={!!base}
        canSave={!!draft && !draft.pending && !incomplete}
        saved={
          <SavedTrips
            rows={rows}
            active={base?.id}
            choose={(id) =>
              dirty || draft || state
                ? ask({
                    label: "Discard unsaved work?",
                    action: () => choose(id),
                  })
                : choose(id)
            }
            more={cursor ? () => refresh(cursor) : undefined}
            reset={() =>
              ask({
                label: "Delete all local plans and recovery copies?",
                action: () => mutate("reset"),
              })
            }
          />
        }
      >
        <div
          inert={saving}
          className={
            "workspace workspace-content " +
            (p ? "has-results" : "is-editing") +
            (detailsOpen ? " details-open" : " details-closed")
          }
        >
          {p && (
            <div className="details-bar">
              <button
                type="button"
                data-testid="details-toggle"
                aria-expanded={detailsOpen}
                aria-controls="trip-details-panel"
                onClick={() => setDetailsOpen(!detailsOpen)}
              >
                <Icon name="edit" />
                {detailsOpen ? "Hide trip details" : "Edit trip details"}
              </button>
              <span>
                {t.destination_name ||
                  (t.city === "NYC"
                    ? "New York City"
                    : t.city === "DC"
                      ? "Washington, DC"
                      : t.city)}{" "}
                · {t.start} · {t.days} {t.days === 1 ? "day" : "days"}
              </span>
            </div>
          )}
          {base && !legacy && !state && !draft && (
            <details className="planner-disclosure">
              <summary>
                Ask Qwen to revise a day ·{" "}
                {h?.model ? "AI assistant ready" : "AI assistant unavailable"}
              </summary>
              <AssistantRevision
                key={base.id}
                plan={base.plan}
                ready={h?.model}
                run={(data) => run("", data)}
              />
            </details>
          )}
          {!base && draft && !draft.pending && !state && (
            <details className="planner-disclosure">
              <summary>Edit stops before saving</summary>
              <RevisionReview key={draft.job} plan={draft.plan} venues={venues} allowExpanded={false} run={(data) => run("", data)} />
            </details>
          )}
          <section
            id="trip-details-panel"
            className="panel"
            hidden={!!p && !detailsOpen}
          >
            {h && !h.model && (
              <p role="status">
                The text planner is offline. You can still plan using the fields
                below.
              </p>
            )}
            {base ? (
              <>
                <small>Saved trip · v{base.version}</small>
                <h2>
                  {t.city} / {t.start}
                </h2>
                {legacy && (
                  <button
                    data-testid="rebuild"
                    onClick={() => {
                      load(undefined);
                      mark(true);
                      setDetailsOpen(true);
                      say(
                        "Review your trip details and create a new itinerary without repeat visits.",
                      );
                    }}
                  >
                    Replan without repeats
                  </button>
                )}
                {!legacy && !state && !draft && (
                  <RevisionReview
                    key={base.id}
                    plan={base.plan}
                    venues={venues}
                    run={(data) => run("", data)}
                  />
                )}
                <button
                  data-testid="trip-delete"
                  onClick={() =>
                    ask({
                      label: "Delete this saved trip?",
                      action: () => mutate("delete"),
                    })
                  }
                >
                  Delete trip
                </button>
              </>
            ) : (
              <TripEditor
                compact
                api={api}
                modelReady={h?.model}
                key="new-trip"
                t={t}
                set={(d) => {
                  set(update(t, d));
                  mark(true);
                  show(undefined);
                }}
                venues={venues}
                busy={!!state}
                submit={(text) => run(text)}
              />
            )}
          </section>
          <section tabIndex={-1} id="results" hidden={!p && !state && !message}>
            <small>02 / Itinerary</small>
            <SaveStatus message={message} />
            <JobProgress state={state || jobOutcome} cancel={cancel} />
            {p && (
              <>
                {legacy && (
                  <p className="notice">
                    This saved trip has repeat visits. Open trip details to
                    replan it.
                  </p>
                )}
                <div className="result-title">
                  <div>
                    <span className="eyebrow">YOUR TRIP TO</span>
                    <h2>
                      {p.trip.destination_name ||
                        (p.trip.city === "NYC"
                          ? "New York City"
                          : p.trip.city === "DC"
                            ? "Washington, DC"
                            : p.trip.city)}
                    </h2>
                    <p>
                      {p.trip.start} · {p.trip.days}{" "}
                      {p.trip.days === 1 ? "day" : "days"} · {p.trip.adults}{" "}
                      {p.trip.adults === 1 ? "traveler" : "travelers"}
                    </p>
                  </div>
                  <span className="trip-badge">
                    {p.trip.mode === "Cornell" ? "Cornell trip" : "City trip"}
                  </span>
                </div>
                {draft && (
                  <>
                    <p>
                      {draft.mode.toLowerCase().includes("fallback") ? "Manual planning" : draft.mode === "Local Qwen" ? "AI-assisted planning" : "Trip plan"} · {draft.summary}
                    </p>

                    {!!draft.tool_outcomes?.length && (
                      <p>
                        Place and preference checks:{" "}
                        {draft.tool_outcomes
                          .map((x) => `${x.tool} · ${x.status}`)
                          .join(", ")}
                      </p>
                    )}
                    {draft.mode.includes("fallback") && (
                      <p>
                        The assistant could not verify a change. Use the trip
                        or revision controls to continue.
                      </p>
                    )}
                    {draft.grounded_place && (
                      <p>
                        Place verified against the available list:{" "}
                        {draft.grounded_place.name}. Source:{" "}
                        <a
                          href={draft.grounded_place.source.url}
                          target="_blank"
                          rel="noreferrer"
                        >
                          place reference
                        </a>{" "}
                        · checked {draft.grounded_place.source.checked} ·{" "}
                        {draft.grounded_place.source.status}. Hours:{" "}
                        {draft.grounded_place.hours
                          ? draft.grounded_place.hours.join("–")
                          : "unknown"}
                        ; fee:{" "}
                        {draft.grounded_place.fee === null
                          ? "unknown"
                          : `$${(draft.grounded_place.fee / 100).toFixed(2)}`}
                        .
                      </p>
                    )}
                    {draft.instruction_review && (
                      <section aria-label="Request review">
                        <strong>Your request</strong>
                        <p>{draft.instruction_review.original}</p>
                        <strong>Proposed or considered</strong>
                        <ChangeSummary changes={[...new Set([...draft.instruction_review.effects, ...draft.changes])]} before={base?.plan.trip || t} beforePlan={base?.plan} after={draft.plan} venues={venues} />
                        <p>Nothing is saved until you confirm.</p>
                        <p role="status">{draft.instruction_review.unverified}</p>
                        <strong>Not verified as applied</strong>
                        <ul>{draft.instruction_review.unverified_parts.map((part, i) => <li key={i}>{part}</li>)}</ul>
                      </section>
                    )}
                    {!draft.instruction_review && draft.changes.length > 0 && (
                      <section aria-label="Proposed changes">
                        <strong>Proposed changes</strong>
                        <ChangeSummary changes={draft.changes} before={base?.plan.trip || t} beforePlan={base?.plan} after={draft.plan} venues={venues} />
                      </section>
                    )}
                    <p role="status">{draft.question}</p>
                    {draft.scope && (
                      <button
                        data-testid="confirm-wide"
                        onClick={() =>
                          ask({
                            label: "Recompute all days with these changes?",
                            action: () =>
                              run("", {
                                day: 1,
                                expanded: draft.plan.trip,
                                broader: true,
                                proposal: draft.job,
                              }),
                          })
                        }
                      >
                        Confirm wider scope
                      </button>
                    )}
                    {!base &&
                      draft.pending &&
                      draft.mode === "Local Qwen" &&
                      (draft.plan.trip.pace !== t.pace ||
                        draft.plan.trip.ranking !== t.ranking ||
                        draft.plan.trip.interests.join() !==
                          t.interests.join()) && (
                        <button
                          className="primary"
                          onClick={() => {
                            const { pace, interests, ranking } =
                              draft.plan.trip;
                            set(update(t, { pace, interests, ranking }));
                            show(undefined);
                            mark(true);
                            setDetailsOpen(true);
                            say(
                              "Preferences applied. Create your itinerary to review and save it.",
                            );
                          }}
                        >
                          Apply preferences to trip details
                        </button>
                      )}
                    {!draft.pending && !incomplete && (
                      <button
                        className="primary"
                        data-testid="plan-save"
                        hidden
                        onClick={() =>
                          ask({
                            label:
                              p.days.some((d) => d.issues.length || !d.complete)
                                ? "Acknowledge the unverified information and save?"
                                : base
                                  ? "Accept changes and save?"
                                  : "Save this itinerary?",
                            action: () => mutate("save"),
                          })
                        }
                      >
                        Review & save
                      </button>
                    )}
                    {incomplete && <p role="alert">This itinerary is incomplete or infeasible. Adjust the highlighted constraints and generate a complete plan before saving.</p>}
                    <button
                      data-testid="plan-discard"
                      onClick={() => show(undefined)}
                    >
                      Discard preview
                    </button>
                  </>
                )}
                {(p.issues.length > 0 ||
                  p.days.some((d) => d.issues.length > 0)) && (
                  <p role="status">
                    Partial plan · review missing visits or adjust your
                    constraints.
                  </p>
                )}
                <details className="planner-disclosure">
                  <summary>Outbound, return & Cornell connections</summary>
                  <JourneyPanel
                    p={p}
                    api={api}
                    onConfirmAnchor={(patch) => {
                      set(update(!base && draft?.pending ? t : p.trip, patch));
                      mark(true);
                      show(undefined);
                      setDetailsOpen(true);
                      say(
                        "Travel time added to trip details. Review it and create a new itinerary to apply the buffers.",
                      );
                    }}
                  />
                </details>
                <DayCards
                  compact
                  p={p}
                  api={api}
                  foodSuggestions={!!draft?.food_suggestions}
                />
              </>
            )}
          </section>
        </div>
      </MapWorkspace>
      {dialog && (
        <ConfirmationDialog
          label={dialog.label}
          done={(yes) => {
            ask(undefined);
            if (yes) dialog.action();
          }}
        />
      )}
    </>
  );
}
