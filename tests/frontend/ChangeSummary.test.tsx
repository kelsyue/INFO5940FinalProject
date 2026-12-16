import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ChangeSummary, formatChange } from "../../src/frontend/components/ChangeSummary";
import { initial } from "../../src/frontend/state/trip";
import type { Plan, Venue } from "../../src/frontend/contracts";

const venue = (id: string, name: string): Venue => ({
  id, name, tags: ["history"], zone: "Mall", duration: 90, fee: 0, hours: null,
  source: { url: "https://example.com", checked: "2026-12-16", status: "reference-link" },
});
const makePlan = (trip: ReturnType<typeof initial>, visits: Venue[] = []): Plan => ({
  trip, days: [{ date: trip.start, visits: visits.map((v) => ({ venue: v, start: 600, end: 690, travel: 0, evidence: "estimate" })), known: 0, group: 0, complete: true, issues: [] }],
  issues: [], historical: false, version: "test", evidence: { events: [], links: [], connection: "" },
});

describe("readable proposed changes", () => {
  it("resolves an added must-see from the proposed itinerary without mutating either trip", () => {
    const before = initial();
    const after = makePlan({ ...before, must: ["natural"] }, [venue("natural", "National Museum of Natural History")]);
    const original = JSON.stringify({ before, after });
    render(<ChangeSummary changes={["must · [] → ['natural']"]} before={before} after={after} venues={[]} />);
    expect(screen.getByText("Must-see places: None → National Museum of Natural History")).toBeVisible();
    expect(JSON.stringify({ before, after })).toBe(original);
  });

  it("shows removals and unknown IDs without guessing", () => {
    const before = { ...initial(), must: ["natural", "unknown"] };
    const after = makePlan({ ...before, must: ["unknown"] });
    expect(formatChange("must · ['natural', 'unknown'] → ['unknown']", { before, after, venues: [venue("natural", "Museum")] }))
      .toBe("Must-see places: Museum, Place ID: unknown → Place ID: unknown");
  });

  it("does not guess names when sources disagree", () => {
    const before = initial();
    const after = makePlan({ ...before, must: ["natural"] }, [venue("natural", "Different name")]);
    expect(formatChange("must · [] → ['natural']", { before, after, venues: [venue("natural", "Museum")] }))
      .toBe("Must-see places: None → Place ID: natural");
  });

  it("labels preferences, currency and dated itinerary changes", () => {
    const before = initial();
    const after = makePlan({ ...before, pace: "Relaxed", budget: 5000 });
    const props = { before, after, venues: [] };
    expect(formatChange("pace · Balanced → Relaxed", props)).toBe("Pace: Balanced → Relaxed");
    expect(formatChange("budget · 7500 → 5000", props)).toBe("Daily budget per person: $75.00 → $50.00");
    expect(formatChange("2026-12-16 · Old → New", props)).toBe("Itinerary for 2026-12-16: Old → New");
  });

  it("preserves unknown or inconsistent details as escaped text", () => {
    const before = initial();
    const after = makePlan(before);
    render(<ChangeSummary changes={["odd_field · <script>alert(1)</script> → x"]} before={before} after={after} venues={[]} />);
    expect(screen.getByText("Other change: odd_field · <script>alert(1)</script> → x")).toBeVisible();
    expect(document.querySelector("script")).toBeNull();
    expect(formatChange("pace · Balanced → Relaxed", { before, after, venues: [] })).toBe("Other change: pace · Balanced → Relaxed");
  });
});
