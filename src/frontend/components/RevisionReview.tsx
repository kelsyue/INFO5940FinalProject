import { Plan, Venue } from "../contracts";
import { WindowEditor } from "./WindowEditor";
import { useState } from "react";
export function RevisionReview({
  plan,
  venues,
  run,
  allowExpanded = true,
}: {
  plan: Plan;
  venues: Venue[];
  run: (data: object) => void;
  allowExpanded?: boolean;
}) {
  const [day, select] = useState(1);
  const [wide, set] = useState(plan.trip);
  const [order, setOrder] = useState(() => plan.days[0]?.visits.map(v => v.venue.id) || []);
  return (
    <>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const f = new FormData(e.currentTarget);
          const target = f.get("amount");
          const add = f.get("add") || null;
          run({
            day,
            count: Number(f.get("count")) || null,
            cheaper: !add && !target && !f.get("count"),
            add,
            target: target ? Math.round(Number(target) * 100) : null,
            protected: f.getAll("keep"),
            drop: f.has("drop"),
            text: f.get("text"),
          });
          e.currentTarget.reset();
          select(1);
        }}
      >
        <h3>Revise a day</h3>
        <label>
          Day
          <select
            data-testid="revision-day"
            value={day}
            onChange={(e) => { const next = +e.target.value; select(next); setOrder(plan.days[next - 1]?.visits.map(v => v.venue.id) || []); }}
          >
            {plan.days.map((d, i) => (
              <option key={d.date} value={i + 1}>
                {d.date}
              </option>
            ))}
          </select>
        </label>
        <button type="button" onClick={() => run({ day, fill: true })}>Preview a fuller day</button>
        <h4>Stop order</h4>
        <p>Move stops or remove one, then preview the validated schedule. Other days stay unchanged.</p>
        <ol>
          {order.map((id, index) => {
            const visit = plan.days[day - 1]?.visits.find(v => v.venue.id === id);
            return <li key={id}>{visit?.venue.name || id}{" "}
              <button type="button" aria-label={`Move ${visit?.venue.name || id} up`} disabled={index === 0} onClick={() => setOrder(old => { const next = [...old]; [next[index - 1], next[index]] = [next[index], next[index - 1]]; return next; })}>↑</button>{" "}
              <button type="button" aria-label={`Move ${visit?.venue.name || id} down`} disabled={index === order.length - 1} onClick={() => setOrder(old => { const next = [...old]; [next[index + 1], next[index]] = [next[index], next[index + 1]]; return next; })}>↓</button>{" "}
              <button type="button" disabled={plan.trip.must.includes(id)} title={plan.trip.must.includes(id) ? "Must-see stops are protected" : undefined} onClick={() => setOrder(old => old.filter(x => x !== id))}>Remove {visit?.venue.name || id}</button>
            </li>;
          })}
        </ol>
        <button type="button" disabled={!order.length} onClick={() => run({day, order, drop: order.length < (plan.days[day - 1]?.visits.length || 0), protected: order})}>Preview stop order</button>
        <p>Existing visits, other days, and travel anchors are preserved. Review before saving.</p>
        <label>
          Visit count (optional)
          <input
            data-testid="revision-count"
            name="count"
            type="number"
            min="1"
            max={plan.trip.fuller_day ? 6 : 4}
          />
        </label>
        <label>
          Daily target ($) · blank for general savings
          <input
            data-testid="revision-target"
            name="amount"
            type="number"
            min="0"
            max="300"
            step=".01"
          />
        </label>
        {plan.days[day - 1]?.visits.map((x) => (
          <label key={x.venue.id}>
            <input
              data-testid={"keep-" + x.venue.id}
              name="keep"
              type="checkbox"
              value={x.venue.id}
            />{" "}
            Keep {x.venue.name}
          </label>
        ))}
        <label>
          <input data-testid="revision-drop" type="checkbox" name="drop" />{" "}
          Allow optional removals
        </label>
        <label>
          Add a place using structured controls
          <select name="add" defaultValue="">
            <option value="">No place selected</option>
            {[...venues, ...(plan.trip.places || []).filter((p) => !venues.some((v) => v.id === p.id))].map((v) => <option key={v.id} value={v.id}>{v.name}</option>)}
          </select>
        </label>
        <label>
          Optional instruction · request a place already in your trip or catalog
          <input data-testid="revision-text" name="text" />
        </label>
        <button data-testid="revision-run">Preview revision</button>
        <p>Other days and travel times stay fixed here.</p>
      </form>
      {allowExpanded && <details>
        <summary data-testid="wide-open">
          Change windows or pace across days
        </summary>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            run({ day: 1, expanded: wide });
          }}
        >
          <WindowEditor t={wide} set={(d) => set({ ...wide, ...d })} />
          <label>
            Pace
            <select
              data-testid="wide-pace"
              value={wide.pace}
              onChange={(e) => set({ ...wide, pace: e.target.value })}
            >
              <option>Relaxed</option>
              <option>Balanced</option>
              <option>Packed</option>
            </select>
          </label>
          <button data-testid="wide-preview">Compare all days</button>
        </form>
      </details>}
    </>
  );
}
