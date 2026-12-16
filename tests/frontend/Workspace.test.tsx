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


import AppShell from "../../src/frontend/AppShell";
// Map rendering is tested independently; jsdom has no WebGL context.
vi.mock("../../src/frontend/components/MapCanvas", () => ({ MapCanvas: () => <div data-testid="workspace-map" /> }));

it.each(["discard", "apply", "fallback"])("keeps new trip inputs provisional on %s", async (action) => {
  let submitted: any;
  vi.stubGlobal("fetch", async (url: string, opts: RequestInit) => {
    const path = url.split("/api/v1/")[1];
    if (path === "planning-jobs") submitted = JSON.parse(String(opts.body)).trip;
    const responses: Record<string, unknown> = {
      session: { csrf: "test" }, health: { model: true, alerts: [], queue: 0 },
      itineraries: { items: [] }, "planning-jobs": { job: "sample" },
      "jobs/sample": { state: "succeeded", result: {
        mode: action === "fallback" ? "structured fallback" : "Local Qwen",
        changes: ["Relaxed pace"], summary: "Preview", question: "Review", pending: true,
        instruction_review: { original: "Relax and avoid stairs", effects: ["Relaxed pace"], unverified: "Review each instruction", unverified_parts: ["Relax", "avoid stairs"] },
        plan: { issues: [], days: [], trip: { ...submitted, budget: 15000, pace: "Relaxed" },
                evidence: { links: [], events: [] } },
      }},
    };
    return new Response(JSON.stringify(responses[path] || []));
  });
  try {
    render(<AppShell />);
    const field = await screen.findByTestId("trip-text");
    fireEvent.change(field, { target: { value: "Make the pace relaxed." } });
    fireEvent.submit(field.closest("form")!);
    const discard = await screen.findByTestId("plan-discard");
    expect(screen.getByText("avoid stairs")).toBeVisible();
    expect(screen.getByText("Not verified as applied")).toBeVisible();
    expect(screen.getAllByText("Relaxed pace")).toHaveLength(1);
    expect(screen.getByTestId("trip-budget")).toHaveValue(75);
    expect(screen.getByTestId("trip-pace")).toHaveValue("Balanced");
    expect(screen.queryByTestId("plan-save")).toBeNull();
    const accept = screen.queryByText("Apply preferences to trip details");
    if (action === "fallback") expect(accept).toBeNull();
    fireEvent.click(action === "apply" ? accept! : discard);
    expect(screen.getByTestId("trip-pace")).toHaveValue(action === "apply" ? "Relaxed" : "Balanced");
    expect(screen.getByTestId("trip-budget")).toHaveValue(75);
    expect(screen.queryByTestId("plan-save")).toBeNull();
  } finally {
    vi.unstubAllGlobals();
  }
});

it.each(["queued", "running", "success", "failure"])("announces the truthful job state %s", async (state) => {
  const { JobProgress } = await import("../../src/frontend/components/JobProgress");
  render(<JobProgress state={state} cancel={() => {}} />);
  expect(screen.getByRole("status")).toHaveTextContent(state);
  expect(Boolean(screen.queryByTestId("job-cancel"))).toBe(state === "queued" || state === "running");
});
