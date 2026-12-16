import { render, screen } from "@testing-library/react";
import { DayCards } from "../../src/frontend/components/DayCards";
import { SaveStatus } from "../../src/frontend/components/SaveStatus";
import { SourceDetails } from "../../src/frontend/components/SourceDetails";
import { MapInteraction } from "../../src/frontend/components/MapInteraction";
import { initial } from "../../src/frontend/state/trip";
it("announces partial success and identifies a reference", () => {
  render(
    <>
      <SaveStatus message="Saved locally, backup failed." />
      <SourceDetails
        name="TCAT"
        s={{
          url: "https://tcatbus.com/",
          checked: "2026-12-14",
          status: "reference-link",
        }}
      />
    </>,
  );
  expect(screen.getByRole("status")).toHaveTextContent("backup failed");
  expect(screen.getByRole("link", { name: /TCAT/ })).toHaveAttribute(
    "rel",
    "noreferrer",
  );
});

it("reveals the matching day when a map stop is selected", () => {
  const venue = {
    id: "b",
    name: "Second-day stop",
    tags: ["art"],
    zone: "Mall",
    duration: 60,
    fee: 0,
    hours: null,
    source: {
      url: "https://example.com",
      checked: "2026-12-14",
      status: "reference-link",
    },
  };
  const day = { known: 0, group: 0, complete: true, issues: [] };
  const plan = {
    trip: initial(),
    days: [
      { ...day, date: "2026-12-15", visits: [] },
      {
        ...day,
        date: "2026-12-16",
        visits: [
          { venue, start: 600, end: 660, travel: 0, evidence: "estimate" },
        ],
      },
    ],
    issues: [],
  } as unknown as import("../../src/frontend/contracts").Plan;
  const { rerender } = render(
    <MapInteraction.Provider value={{ select: () => {} }}>
      <DayCards compact p={plan} />
    </MapInteraction.Provider>,
  );
  expect(screen.queryByRole("button", { name: "Second-day stop" })).toBeNull();
  rerender(
    <MapInteraction.Provider value={{ active: "b", select: () => {} }}>
      <DayCards compact p={plan} />
    </MapInteraction.Provider>,
  );
  expect(screen.getByRole("button", { name: "Second-day stop" })).toBeVisible();
});

it("links consecutive stops to labeled transit and walking directions", () => {
  const source = {
    url: "https://example.com",
    checked: "2026-12-14",
    status: "reference-link",
  };
  const venue = (id: string, name: string) => ({
    id,
    name,
    tags: ["art"],
    zone: "Midtown",
    duration: 60,
    fee: 0,
    hours: null,
    source,
  });
  const visit = (id: string, name: string, start: number) => ({
    venue: venue(id, name),
    start,
    end: start + 60,
    travel: 15,
    evidence: "estimate",
  });
  const plan = {
    trip: { city: "NYC", adults: 1, food: 0 },
    days: [
      {
        date: "2026-12-15",
        visits: [
          visit("a", "First museum", 600),
          visit("b", "Second museum", 700),
        ],
        known: 0,
        group: 0,
        complete: true,
        issues: [],
      },
    ],
    issues: [],
  } as unknown as import("../../src/frontend/contracts").Plan;
  render(<DayCards p={plan} />);
  const travel = screen.getByRole("region", { name: "Travel between places" });
  expect(travel).toHaveTextContent("First museum → Second museum");
  const transit = screen.getByRole("link", { name: "Transit in Google Maps" });
  const target = new URL(transit.getAttribute("href")!);
  expect(target.searchParams.get("origin")).toContain("First museum");
  expect(target.searchParams.get("destination")).toContain("Second museum");
  expect(target.searchParams.get("travelmode")).toBe("transit");
  expect(
    screen.getByRole("link", { name: "Walking in Google Maps" }),
  ).toBeInTheDocument();
  expect(
    screen.getByText(/Route availability and travel times are not verified/),
  ).toBeInTheDocument();
});

it("checks the exact stop gap and hides stale route results", async () => {
  const { TransitLeg } = await import("../../src/frontend/components/TransitLeg");
  const user = (await import("@testing-library/user-event")).default.setup();
  const venue = (id: string) => ({ id, name: id, tags: [], zone: "x", duration: 60, fee: 0, hours: null, source: { url: "https://example.com", checked: "2026-12-15", status: "estimate" }, lat: 40, lon: -73 });
  const from = { venue: venue("a"), start: 540, end: 600, travel: 0, evidence: "estimate" };
  const to = { venue: venue("b"), start: 630, end: 690, travel: 0, evidence: "estimate" };
  const api = vi.fn().mockResolvedValue({ available: true, source: "Feed", routes: [{ start: "10:00", end: "10:30", duration: 1800, legs: [], validation: { status: "fits", reason: "Scheduled only" } }] });
  const { rerender } = render(<TransitLeg from={from} to={to} date="2026-12-15" timezone="America/New_York" api={api} />);
  await user.click(screen.getByRole("button", { name: "View transit options" }));
  expect(await screen.findByText(/Fits this stop gap/)).toBeVisible();
  expect(api).toHaveBeenCalledWith("transit/route", "POST", expect.objectContaining({ departure_time: "10:00", arrival_deadline: "10:30" }));
  rerender(<TransitLeg from={from} to={{ ...to, start: 620 }} date="2026-12-15" timezone="America/New_York" api={api} />);
  expect(screen.queryByText(/Fits this stop gap/)).toBeNull();
});
