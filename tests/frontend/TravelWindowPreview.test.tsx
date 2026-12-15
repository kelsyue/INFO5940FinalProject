import { render, screen } from "@testing-library/react";
import { TravelWindowPreview } from "../../src/frontend/components/TravelWindowPreview";
import { initial } from "../../src/frontend/state/trip";

it("shows the intersection after time-zone conversion and travel buffers", () => {
  const t = { ...initial(), start: "2026-12-15", days: 1, first: ["09:00", "18:00"] as [string,string], last: ["09:00", "18:00"] as [string,string], arrival_instant: "2026-12-15T09:00:00-08:00", departure_instant: "2026-12-15T22:00:00+00:00" };
  render(<TravelWindowPreview t={t} />);
  expect(screen.getByText(/13:00–15:30/)).toBeInTheDocument();
});
