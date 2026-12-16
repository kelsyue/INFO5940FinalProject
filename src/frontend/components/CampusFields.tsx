import { Edit } from "../state/trip";
import { Trip } from "../contracts";
export function CampusFields({ t, set }: Edit) {
  return (
    <>
      <label>
        Planning mode
        <select
          data-testid="trip-mode"
          value={t.mode}
          onChange={(e) => set({ mode: e.target.value as Trip["mode"] })}
        >
          <option>General</option>
          <option>Cornell</option>
        </select>
      </label>
      <label>
        Traveling from
        <input value={t.mode === "Cornell" ? (t.campus ? `${t.campus} Campus, Ithaca` : "Ithaca, NY") : (t.travel_origin || "")} readOnly={t.mode === "Cornell"} onChange={(e) => set({ travel_origin: e.target.value })} placeholder="City or airport" />
      </label>
      <label>Travel date (optional)<input type="date" value={t.travel_date || ""} onChange={(e) => set({ travel_date: e.target.value || null })} /></label>
      <label>Earliest time you can leave (optional)<input type="time" value={t.travel_earliest || ""} onChange={(e) => set({ travel_earliest: e.target.value || null })} /></label>
      <label>Return travel date (optional)<input type="date" aria-invalid={!!(t.return_date && ((t.travel_date && t.return_date < t.travel_date) || (t.start && t.return_date < t.start)))} aria-describedby="return-date-guidance" value={t.return_date || ""} onChange={(e) => set({ return_date: e.target.value || null })} /><small id="return-date-guidance">{t.return_date && ((t.travel_date && t.return_date < t.travel_date) || (t.start && t.return_date < t.start)) ? "Choose a return date on or after outbound travel and itinerary start." : "Optional; must not precede outbound travel or itinerary start."}</small></label>
      <label>Earliest return time (optional)<input type="time" value={t.return_earliest || ""} onChange={(e) => set({ return_earliest: e.target.value || null })} /></label>
      {t.mode === "Cornell" && (
        <>
          <label>
            Campus area
            <select
              data-testid="trip-campus"
              value={t.campus || ""}
              required
              onChange={(e) => set({ campus: e.target.value })}
            >
              <option value="">Select area</option>
              {["North", "West", "Central"].map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          </label>
          {t.city === "NYC" ? (
            <>
              <label>
                TCAT destination
                <select
                  data-testid="trip-terminal"
                  value={t.terminal || ""}
                  onChange={(e) => set({ terminal: e.target.value || null })}
                >
                  <option value="">No stop selected</option>
                  <option>Commons</option>
                  <option>Airport</option>
                  <option>Schwartz</option>
                </select>
              </label>
              <label>
                Boarding time
                <input
                  data-testid="trip-board"
                  type="time"
                  value={t.board || ""}
                  onChange={(e) => set({ board: e.target.value || null })}
                />
              </label>
              <label>
                Boarding margin (min)
                <input
                  data-testid="trip-margin"
                  type="number"
                  min={15}
                  max={1440}
                  value={t.margin}
                  onChange={(e) => set({ margin: +e.target.value })}
                />
              </label>
            </>
          ) : (
            <p>Campus connections are limited to the NYC corridor.</p>
          )}
        </>
      )}
    </>
  );
}
