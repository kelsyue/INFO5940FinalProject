import { render, screen } from "@testing-library/react";
import { vi } from "vitest";
import { FoodSuggestions } from "../../src/frontend/components/FoodSuggestions";
import { Day } from "../../src/frontend/contracts";
it("shows nearby suggestions without claiming they are scheduled or priced", async () => {
  const mock = vi.spyOn(globalThis, "fetch").mockResolvedValue({ ok: true, json: async () => [{ id: "osm_node_12", name: "Cafe One", detail: "cafe" }] } as Response);
  const day = { date: "2026-12-15", visits: [{ venue: { id: "moma", name: "MoMA" } }] } as unknown as Day;
  render(<FoodSuggestions day={day} enabled />);
  expect(await screen.findByRole("link", { name: "Cafe One" })).toHaveAttribute("href", "https://www.openstreetmap.org/node/12");
  expect(screen.getByText(/not scheduled or included/)).toBeInTheDocument();
  mock.mockRestore();
});
