import { render, screen, fireEvent } from "@testing-library/react";
import { vi } from "vitest";
import userEvent from "@testing-library/user-event";
import { ConfirmationDialog } from "../../src/frontend/components/ConfirmationDialog";
it("focuses cancel first and supports keyboard", async () => {
  const done = vi.fn();
  Object.assign(HTMLDialogElement.prototype, {
    showModal(this: HTMLDialogElement) {
      this.open = true;
    },
    close(this: HTMLDialogElement) {
      this.open = false;
    },
  });
  render(<ConfirmationDialog label="Delete?" done={done} />);
  expect(screen.getByText("Cancel")).toHaveFocus();
  await userEvent.tab();
  expect(screen.getByText("Confirm")).toHaveFocus();
  fireEvent(
    screen.getByRole("dialog"),
    new Event("cancel", { cancelable: true }),
  );
  expect(done).toHaveBeenCalledWith(false);
});
