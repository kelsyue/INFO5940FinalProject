import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { vi } from "vitest";
import { OnlineDiscovery, DestinationSearch } from "../../src/frontend/components/OnlineDiscovery";
import { initial } from "../../src/frontend/state/trip";

it("automatically resolves the destination time zone", async () => {
  const fetchMock = vi.spyOn(globalThis, "fetch").mockImplementation(async (url) => ({ ok: true, json: async () => String(url).includes("timezone?") ? { timezone: "Europe/Paris" } : [{ id: "osm_node_1", name: "Paris", detail: "France", lat: 48.85, lon: 2.35, category: "city" }] }) as Response);
  const set = vi.fn();
  render(<DestinationSearch t={initial()} set={set} />);
  fireEvent.change(screen.getByLabelText("Search destinations"), { target: { value: "Paris" } });
  fireEvent.click(screen.getByRole("button", { name: "Search" }));
  fireEvent.click(await screen.findByRole("button", { name: /Paris · France/ }));
  await waitFor(() => expect(set).toHaveBeenCalledWith(expect.objectContaining({ city: "osm_node_1", destination_name: "Paris, France", timezone: "Europe/Paris" })));
  expect(screen.queryByLabelText(/time zone/i)).toBeNull();
  fetchMock.mockRestore();
});

it("adds an online must-see with unknown hours and an estimated duration", async () => {
  const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue({ ok: true, json: async () => [{ id: "osm_node_2", name: "Museum", detail: "Paris", lat: 48.86, lon: 2.34, category: "museum" }] } as Response);
  const set = vi.fn();
  render(<OnlineDiscovery t={{ ...initial(), destination_name: "Paris, France" }} set={set} />);
  fireEvent.change(screen.getByLabelText("Search places"), { target: { value: "Museum" } });
  fireEvent.click(screen.getByRole("button", { name: "Search" }));
  await waitFor(() => expect(screen.getByRole("button", { name: "Add to must-sees" })).toBeInTheDocument());
  fireEvent.click(screen.getByRole("button", { name: "Add to must-sees" }));
  await waitFor(() => expect(set).toHaveBeenCalledWith(expect.objectContaining({ must: ["osm_node_2"], places: [expect.objectContaining({ name: "Museum", duration: 60 })] })));
  fetchMock.mockRestore();
});
