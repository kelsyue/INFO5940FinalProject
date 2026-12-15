import { render, screen, fireEvent, waitFor, within } from "@testing-library/react";
import { JourneyPanel } from "../../src/frontend/components/JourneyPanel";
import { initial } from "../../src/frontend/state/trip";
import { Plan } from "../../src/frontend/contracts";

it("searches return travel with reversed endpoints and confirms its departure", async () => {
  const trip = { ...initial(), travel_origin: "Ithaca", travel_date: "2026-12-16", travel_earliest: "09:00", return_date: "2026-12-18", return_earliest: "16:00" };
  const plan = { trip, historical: false, evidence: { events: [], links: [], connection: "" } } as unknown as Plan;
  const api = vi.fn().mockResolvedValue({ available: true, results: [{ departure: "2026-12-18T17:00:00-05:00", arrival: "2026-12-18T21:00:00-05:00", legs: [{ mode: "bus", label: "Bus", from: "New York", to: "Ithaca" }] }] });
  const confirm = vi.fn();
  render(<JourneyPanel p={plan} api={api} onConfirmAnchor={confirm} />);
  fireEvent.click(screen.getByRole("button", { name: "Find return options" }));
  await waitFor(() => expect(api).toHaveBeenCalledWith("journeys/search", "POST", { origin: "New York", destination: "Ithaca", travel_date: "2026-12-18", earliest: "16:00" }));
  const region = screen.getByRole("region", { name: "Return travel" });
  fireEvent.click(await within(region).findByRole("button", { name: "Use this return departure" }));
  expect(confirm).toHaveBeenCalledWith({ departure_instant: "2026-12-18T17:00:00-05:00", departure_source: "Trip Topology" });
});

it("clearly reports no matching outbound results", async () => {
  const trip = { ...initial(), travel_origin: "Ithaca", travel_date: "2026-12-16", travel_earliest: "09:00" };
  const plan = { trip, historical: false, evidence: { events: [], links: [], connection: "" } } as unknown as Plan;
  render(<JourneyPanel p={plan} api={vi.fn().mockResolvedValue({ available: true, results: [] })} />);
  fireEvent.click(screen.getByRole("button", { name: "Find bus and flight options" }));
  expect(await screen.findByText(/No options found/)).toBeInTheDocument();
});
