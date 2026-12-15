import { fireEvent, render, screen } from "@testing-library/react";
import { AssistantRevision } from "../../src/frontend/components/AssistantRevision";
import { Plan } from "../../src/frontend/contracts";

const plan = { days: [{ date: "2026-12-15" }, { date: "2026-12-16" }] } as Plan;

it("submits a day-specific request for a preview", () => {
  const run = vi.fn();
  render(<AssistantRevision plan={plan} ready run={run} />);
  fireEvent.change(screen.getByLabelText("Day to revise with Qwen"), { target: { value: "2" } });
  fireEvent.change(screen.getByLabelText("What would you like to change?"), { target: { value: "Add an art museum" } });
  fireEvent.click(screen.getByRole("button", { name: "Ask Qwen to preview" }));
  expect(run).toHaveBeenCalledWith({ day: 2, text: "Add an art museum" });
});

it("shows an unavailable local model without submitting", () => {
  render(<AssistantRevision plan={plan} ready={false} run={() => {}} />);
  expect(screen.getByText("Local model offline")).toBeVisible();
  expect(screen.getByRole("button", { name: "Ask Qwen to preview" })).toBeDisabled();
});
