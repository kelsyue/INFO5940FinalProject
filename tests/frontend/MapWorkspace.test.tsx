import { useState } from "react";
import { render, screen, fireEvent, within } from "@testing-library/react";
import { vi } from "vitest";
import fc from "fast-check";
import { MapWorkspace } from "../../src/frontend/components/MapWorkspace";
import { initial, update } from "../../src/frontend/state/trip";
import { Venue } from "../../src/frontend/contracts";
import { distance, groupPoints } from "../../src/frontend/components/mapModel";

vi.mock("../../src/frontend/components/MapCanvas", () => ({
  MapCanvas: ({ places, select }: any) => (
    <div data-testid="map-surface">
      {places.map((p: any) => (
        <button key={p.id} onClick={() => select(p.id)}>
          {p.name} marker
        </button>
      ))}
    </div>
  ),
}));
const venues: Venue[] = [
  {
    id: "met",
    name: "The Metropolitan Museum of Art",
    tags: ["art"],
    zone: "Uptown",
    duration: 120,
    fee: 3000,
    hours: ["10:00", "17:00"],
    source: {
      url: "https://www.metmuseum.org",
      checked: "2026-12-01",
      status: "Catalog",
    },
  },
  {
    id: "nypl",
    name: "New York Public Library",
    tags: ["architecture"],
    zone: "Midtown",
    duration: 60,
    fee: 0,
    hours: ["10:00", "17:00"],
    source: {
      url: "https://www.nypl.org",
      checked: "2026-12-01",
      status: "Catalog",
    },
  },
];
const api = vi.fn(async () => [] as any);
function Harness() {
  const [t, set] = useState(initial);
  return (
    <MapWorkspace
      t={t}
      set={(d) => set((old) => update(old, d))}
      venues={venues}
      api={api}
      busy={false}
      readOnly={false}
      canSave={false}
      saved={<p>Protected saved trips</p>}
    >
      <p>Planner retains {t.must.length} selected</p>
      <input aria-label="Existing planner field" defaultValue="kept" />
    </MapWorkspace>
  );
}
it("keeps search, planner fields and the same map mounted across tabs", () => {
  render(<Harness />);
  const map = screen.getByTestId("map-surface");
  fireEvent.change(
    screen.getByRole("combobox", { name: "Find a destination" }),
    { target: { value: "Library" } },
  );
  fireEvent.click(screen.getByRole("tab", { name: /My Itinerary/ }));
  fireEvent.change(screen.getByLabelText("Existing planner field"), {
    target: { value: "edited" },
  });
  fireEvent.click(screen.getByRole("tab", { name: "Explore" }));
  expect(
    screen.getByRole("combobox", { name: "Find a destination" }),
  ).toHaveValue("Library");
  expect(screen.getByTestId("map-surface")).toBe(map);
  fireEvent.click(screen.getByRole("tab", { name: /My Itinerary/ }));
  expect(screen.getByLabelText("Existing planner field")).toHaveValue("edited");
});
it("adds and removes through the trip state and supports undo", () => {
  render(<Harness />);
  const card = screen
    .getByRole("button", { name: "New York Public Library" })
    .closest("article")!;
  fireEvent.click(within(card).getByRole("button", { name: "Add to trip" }));
  expect(
    within(card).getByRole("button", { name: "Added to trip" }),
  ).toBeEnabled();
  fireEvent.click(within(card).getByRole("button", { name: "Added to trip" }));
  expect(
    within(card).getByRole("button", { name: "Add to trip" }),
  ).toBeEnabled();
  fireEvent.click(screen.getByRole("button", { name: "Undo" }));
  expect(
    within(card).getByRole("button", { name: "Added to trip" }),
  ).toBeEnabled();
  fireEvent.click(screen.getByRole("tab", { name: /My Itinerary/ }));
  expect(screen.getByText("Planner retains 1 selected")).toBeVisible();
});
it("shows bookmarked destinations in Saved and can remove them", () => {
  render(<Harness />);
  fireEvent.click(
    screen.getByRole("button", { name: "Bookmark New York Public Library" }),
  );
  fireEvent.click(screen.getByRole("tab", { name: "Saved" }));
  expect(screen.getByText("Protected saved trips")).toBeVisible();
  expect(
    screen.getByText("New York Public Library", { selector: "strong" }),
  ).toBeVisible();
  fireEvent.click(
    screen.getByRole("button", { name: "Unsave New York Public Library" }),
  );
  expect(screen.getByText("Somewhere worth coming back to")).toBeVisible();
});
it("synchronizes map selection with cards and restores results after details", () => {
  render(<Harness />);
  fireEvent.click(
    screen.getByRole("button", { name: "New York Public Library marker" }),
  );
  expect(
    screen
      .getByRole("button", { name: "New York Public Library" })
      .closest("article"),
  ).toHaveClass("is-selected");
  fireEvent.click(
    screen.getByRole("button", { name: "New York Public Library" }),
  );
  expect(
    screen.getByRole("heading", { name: "New York Public Library" }),
  ).toBeVisible();
  fireEvent.click(screen.getByRole("button", { name: "Back to results" }));
  expect(
    screen.getByRole("button", { name: "New York Public Library" }),
  ).toBeVisible();
});
it("supports keyboard tab navigation and panel resizing", () => {
  render(<Harness />);
  fireEvent.keyDown(screen.getByRole("tab", { name: "Explore" }), {
    key: "ArrowRight",
  });
  expect(screen.getByRole("tab", { name: "My Itinerary" })).toHaveAttribute(
    "aria-selected",
    "true",
  );
  const separator = screen.getByRole("separator");
  fireEvent.keyDown(separator, { key: "ArrowRight" });
  expect(separator).toHaveAttribute("aria-valuenow", "47");
});
it("filters known costs without treating unknown admission as free", () => {
  render(<Harness />);
  fireEvent.click(screen.getByRole("button", { name: "Under $20" }));
  expect(
    screen.queryByRole("button", { name: "The Metropolitan Museum of Art" }),
  ).toBeNull();
  expect(
    screen.getByRole("button", { name: "New York Public Library" }),
  ).toBeVisible();
});
it("clustering partitions projected coordinates without losing or duplicating IDs", () => {
  fc.assert(
    fc.property(
      fc.array(
        fc.record({
          x: fc.integer({ min: -10000, max: 10000 }),
          y: fc.integer({ min: -10000, max: 10000 }),
        }),
        { maxLength: 100 },
      ),
      (points) => {
        const places = points.map((p, id) => ({ ...p, id }));
        const groups = groupPoints(places, (p) => p, 56);
        expect(
          groups
            .flat()
            .map((p) => p.id)
            .sort((a, b) => a - b),
        ).toEqual(places.map((p) => p.id));
        for (const group of groups)
          expect(
            new Set(
              group.map(
                (p) => `${Math.floor(p.x / 56)}:${Math.floor(p.y / 56)}`,
              ),
            ).size,
          ).toBe(1);
      },
    ),
    { seed: 5940, numRuns: 100 },
  );
});
it("straight-line distance is symmetric and zero at the same location", () => {
  fc.assert(
    fc.property(
      fc.record({
        lat: fc.double({ min: -89, max: 89, noNaN: true }),
        lon: fc.double({ min: -179, max: 179, noNaN: true }),
      }),
      fc.record({
        lat: fc.double({ min: -89, max: 89, noNaN: true }),
        lon: fc.double({ min: -179, max: 179, noNaN: true }),
      }),
      (a, b) => {
        expect(distance(a, a)).toBe(0);
        expect(distance(a, b)).toBeCloseTo(distance(b, a), 8);
        expect(distance(a, b)).toBeGreaterThanOrEqual(0);
      },
    ),
    { seed: 5940, numRuns: 100 },
  );
});
