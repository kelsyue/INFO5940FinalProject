import { useState } from "react";
import { Saved } from "../contracts";
import { Icon } from "./Icon";
export function SavedTrips({
  rows,
  active,
  choose,
  more,
  reset,
}: {
  rows: Saved[];
  active?: string;
  choose: (id?: string) => void;
  more?: () => void;
  reset: () => void;
}) {
  const [collapsed, setCollapsed] = useState(false);
  return (
    <aside
      className={"sidebar" + (collapsed ? " sidebar-collapsed" : "")}
      aria-label="Trip navigation"
    >
      <div className="sidebar-top">
        <span className="sidebar-name">Trips</span>
        <button
          type="button"
          className="icon-button sidebar-toggle"
          data-testid="sidebar-toggle"
          aria-label={collapsed ? "Expand navigation" : "Collapse navigation"}
          aria-expanded={!collapsed}
          onClick={() => setCollapsed(!collapsed)}
        >
          <Icon name="menu" />
        </button>
      </div>
      <button
        className="sidebar-new"
        data-testid="trip-new"
        title="New trip"
        onClick={() => choose()}
      >
        <Icon name="plus" />
        <span>New trip</span>
      </button>
      <div className="sidebar-label">SAVED TRIPS</div>
      {!rows.length && <p className="aside-empty">No saved trips yet.</p>}
      <div className="saved-list">
        {rows.map((r) => (
          <button
            className="saved"
            key={r.id}
            data-testid={"trip-" + r.id}
            aria-current={r.id === active}
            title={r.city + " · " + r.start}
            onClick={() => choose(r.id)}
          >
            <Icon name="trip" />
            <span>
              <strong>
                {r.city === "NYC" ? "New York City" : r.city === "DC" ? "Washington, DC" : r.city}
              </strong>
              <small>
                {r.start} · {r.days} {r.days === 1 ? "day" : "days"}
              </small>
            </span>
          </button>
        ))}
      </div>
      {more && (
        <button
          className="sidebar-link"
          aria-label="More trips"
          data-testid="trip-more"
          onClick={more}
        >
          <Icon name="chevron" />
          <span>More trips</span>
        </button>
      )}
      {!!rows.length && (
        <button
          className="sidebar-link reset-link"
          data-testid="trip-reset"
          onClick={reset}
        >
          <span>Reset all plans</span>
        </button>
      )}
    </aside>
  );
}
