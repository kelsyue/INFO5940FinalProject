import { render, screen, fireEvent, within } from "@testing-library/react";
import { TripEditor } from "../../src/frontend/components/TripEditor";
import { initial } from "../../src/frontend/state/trip";
it("disables duplicate submission while busy", () => {
  render(
    <TripEditor
      t={initial()}
      set={() => {}}
      busy
      venues={[]}
      submit={() => {}}
    />,
  );
  expect(screen.getByTestId("trip-run")).toBeDisabled();
  expect(screen.getByTestId("trip-rank")).toHaveValue("Interests");
  expect(screen.queryByTestId("trip-campus")).toBeNull();
});
it("lets a traveler choose a place without a separate date confirmation checkbox", () => {
  const change = vi.fn();
  const venue = {
    id: "met",
    name: "The Met",
    tags: ["art"],
    zone: "Uptown",
    duration: 120,
    fee: 3000,
    hours: ["10:00", "17:00"] as [string, string],
    source: {
      url: "https://www.metmuseum.org/",
      checked: "2026-12-14",
      status: "published-schedule",
    },
  };
  render(
    <TripEditor
      t={initial()}
      set={change}
      busy={false}
      venues={[venue]}
      submit={() => {}}
    />,
  );
  expect(screen.queryByTestId("confirm-windows")).toBeNull();
  fireEvent.change(screen.getByTestId("venue-met"), {
    target: { value: "must" },
  });
  expect(change).toHaveBeenCalledWith({ must: ["met"], avoid: [] });
});
it("combines area and text filters and keeps a must-see when cleared", () => {
  const set = vi.fn();
  const venues = ["Museum of Modern Art", "Bow Bridge"].map((name, i) => ({
    id: i ? "bridge" : "moma",
    name,
    zone: i ? "CentralPark" : "Midtown",
    tags: [i ? "nature" : "art"],
    fee: 0,
    duration: 45,
    hours: ["09:00", "17:00"] as [string, string],
    source: {
      url: "https://www.moma.org/",
      checked: "2026-12-14",
      status: "published-schedule",
    },
  }));
  render(
    <TripEditor
      t={{ ...initial(), must: ["bridge"] }}
      set={set}
      venues={venues}
      busy={false}
      submit={() => {}}
    />,
  );
  fireEvent.click(screen.getByTestId("area-Midtown"));
  expect(screen.queryByTestId("venue-bridge")).toBeNull();
  fireEvent.change(screen.getByLabelText("Search saved city places"), {
    target: { value: "nature" },
  });
  expect(screen.getByText(/No matches/)).toBeVisible();
  fireEvent.click(screen.getByTestId("clear-search"));
  expect(screen.getByTestId("venue-bridge")).toHaveValue("must");
  fireEvent.click(screen.getByTestId("favorite-moma"));
  expect(set).toHaveBeenCalledWith({ must: ["bridge", "moma"], avoid: [] });
});


it("recommends places that match selected interests", () => {
  const set = vi.fn();
  const source = { url: "https://www.moma.org/", checked: "2026-12-14", status: "published-schedule" };
  const venues = [
    { id: "gallery", name: "Gallery", tags: ["art"], zone: "Midtown", duration: 60, fee: 0, hours: null, source },
    { id: "garden", name: "Garden", tags: ["nature"], zone: "Midtown", duration: 60, fee: 0, hours: null, source },
  ];
  render(<TripEditor t={initial()} set={set} busy={false} venues={venues} submit={() => {}} />);
  const rail = screen.getByRole("region", { name: "Interest recommendations" });
  expect(rail).toHaveTextContent("Gallery");
  expect(rail).not.toHaveTextContent("Garden");
  fireEvent.click(within(rail).getByRole("button", { name: "Add to must-sees" }));
  expect(set).toHaveBeenCalledWith({ must: ["gallery"], avoid: [] });
});

it("warns on place cards when a place cannot fit the trip", async () => {
  const venue = { id: "met", name: "The Met", tags: ["art"], zone: "Uptown", duration: 120, fee: 3000, hours: ["10:00", "17:00"] as [string, string], source: { url: "https://www.metmuseum.org/", checked: "2026-12-14", status: "published-schedule" } };
  const api = vi.fn().mockResolvedValue({ met: "unavailable" });
  render(<TripEditor t={initial()} set={() => {}} busy={false} venues={[venue]} submit={() => {}} api={api} />);
  expect((await screen.findAllByText("Unavailable during your selected times.")).length).toBeGreaterThan(0);
});

it("places the local model instruction near the start and offers examples", () => {
  render(<TripEditor t={initial()} set={() => {}} busy={false} venues={[]} submit={() => {}} modelReady />);
  expect(screen.getByText("Local model ready")).toBeVisible();
  fireEvent.click(screen.getByRole("button", { name: "A relaxed pace" }));
  expect(screen.getByTestId("trip-text")).toHaveValue("Make the pace relaxed.");
});
