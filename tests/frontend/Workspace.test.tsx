import { client } from "../../src/frontend/api";
import { vi } from "vitest";
it("expires private access", async () => {
  const expire = vi.fn();
  vi.stubGlobal(
    "fetch",
    async () => new Response('{"detail":"Expired"}', { status: 401 }),
  );
  try {
    await expect(client("x", expire)("health")).rejects.toThrow("Expired");
    expect(expire).toHaveBeenCalledOnce();
  } finally {
    vi.unstubAllGlobals();
  }
});
import { render, screen, fireEvent } from "@testing-library/react";
import { SavedTrips } from "../../src/frontend/components/SavedTrips";
it("keeps navigation usable when collapsed", () => {
  const choose = vi.fn();
  render(<SavedTrips rows={[]} choose={choose} reset={() => {}} />);
  const toggle = screen.getByTestId("sidebar-toggle");
  fireEvent.click(toggle);
  expect(toggle).toHaveAttribute("aria-expanded", "false");
  fireEvent.click(screen.getByTestId("trip-new"));
  expect(choose).toHaveBeenCalled();
  fireEvent.click(toggle);
  expect(toggle).toHaveAttribute("aria-expanded", "true");
});
