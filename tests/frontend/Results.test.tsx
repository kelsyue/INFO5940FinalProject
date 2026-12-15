import { render, screen } from "@testing-library/react";
import { DayCards } from "../../src/frontend/components/DayCards";
import { SaveStatus } from "../../src/frontend/components/SaveStatus";
import { SourceDetails } from "../../src/frontend/components/SourceDetails";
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


it("links consecutive stops to labeled transit and walking directions", () => {
  const source = { url: "https://example.com", checked: "2026-12-14", status: "reference-link" };
  const venue = (id: string, name: string) => ({ id, name, tags: ["art"], zone: "Midtown", duration: 60, fee: 0, hours: null, source });
  const visit = (id: string, name: string, start: number) => ({ venue: venue(id, name), start, end: start + 60, travel: 15, evidence: "estimate" });
  const plan = { trip: { city: "NYC", adults: 1, food: 0 }, days: [{ date: "2026-12-15", visits: [visit("a", "First museum", 600), visit("b", "Second museum", 700)], known: 0, group: 0, complete: true, issues: [] }], issues: [] } as unknown as import("../../src/frontend/contracts").Plan;
  render(<DayCards p={plan} />);
  const travel = screen.getByRole("region", { name: "Travel between places" });
  expect(travel).toHaveTextContent("First museum → Second museum");
  const transit = screen.getByRole("link", { name: "Transit in Google Maps" });
  const target = new URL(transit.getAttribute("href")!);
  expect(target.searchParams.get("origin")).toContain("First museum");
  expect(target.searchParams.get("destination")).toContain("Second museum");
  expect(target.searchParams.get("travelmode")).toBe("transit");
  expect(screen.getByRole("link", { name: "Walking in Google Maps" })).toBeInTheDocument();
  expect(screen.getByText(/Route availability and travel times are not verified/)).toBeInTheDocument();
});
