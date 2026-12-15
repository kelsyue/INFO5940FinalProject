import { Edit } from "../state/trip";
import { TravelWindowPreview } from "./TravelWindowPreview";
export function WindowEditor({ t, set }: Edit) {
  return (
    <fieldset>
      <legend>Daily schedule · {t.timezone || "America/New_York"}</legend>
      <div className="pair">
        {(["first", "last"] as const).map((k) =>
          [0, 1].map((i) => (
            <label key={k + i}>
              {k === "first" ? "First" : "Last"} day {i ? "end" : "start"}
              <input
                data-testid={k + i}
                required
                type="time"
                value={t[k]?.[i] || ""}
                onChange={(e) => {
                  const w = [...(t[k] || ["", ""])];
                  w[i] = e.target.value;
                  set({ [k]: w });
                }}
              />
            </label>
          )),
        )}
      </div>
      <p>
        {t.days === 1
          ? "Both limits apply on this date."
          : "Days in between run from 9 AM to 6 PM."}{" "}
        Past dates show historical plans.
      </p>
      <TravelWindowPreview t={t} />
      {(t.arrival_instant || t.departure_instant) && <div className="travel-options"><strong>Confirmed travel times</strong><p>Times below include the provider's UTC offset. The itinerary applies the buffers you choose.</p>{t.arrival_instant && <p>Arrival: {t.arrival_instant} · {t.arrival_source} <button type="button" onClick={() => set({arrival_instant: null, arrival_source: null})}>Remove</button></p>}{t.departure_instant && <p>Return departure: {t.departure_instant} · {t.departure_source} <button type="button" onClick={() => set({departure_instant: null, departure_source: null})}>Remove</button></p>}</div>}
      <div className="pair">
        {(["arrival", "departure"] as const).map((k) => (
          <label key={k}>
            {k === "arrival" ? "Arrival" : "Departure"} (optional)
            <input
              data-testid={k}
              type="time"
              value={t[k] || ""}
              onChange={(e) => set({ [k]: e.target.value || null })}
            />
          </label>
        ))}
        {(["after", "before"] as const).map((k) => (
          <label key={k}>
            {k === "after" ? "After arrival" : "Before departure"} (min)
            <input
              data-testid={k}
              type="number"
              min={k === "after" ? 60 : 90}
              max={1440}
              value={t[k]}
              onChange={(e) => set({ [k]: +e.target.value })}
            />
          </label>
        ))}
      </div>
    </fieldset>
  );
}
