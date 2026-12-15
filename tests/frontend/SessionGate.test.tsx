import { render, screen, waitFor } from "@testing-library/react";
import { vi } from "vitest";
import { SessionGate } from "../../src/frontend/components/SessionGate";

it("removes the launch fragment and exchanges its credential", async () => {
  history.replaceState(null, "", "/#launch=example");
  const open = vi.fn();
  const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue({
    ok: true, status: 200, json: async () => ({ csrf: "session-csrf" }),
  } as Response);
  render(<SessionGate open={open} />);
  await waitFor(() => expect(open).toHaveBeenCalledWith("session-csrf"));
  expect(location.hash).toBe("");
  expect(fetchMock).toHaveBeenCalledWith("/api/v1/session/bootstrap", expect.objectContaining({
    method: "POST", body: JSON.stringify({ code: "example" }),
  }));
  fetchMock.mockRestore();
});

it("restores an existing session without a launch credential", async () => {
  history.replaceState(null, "", "/");
  const open = vi.fn();
  const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue({
    ok: true, status: 200, json: async () => ({ csrf: "existing-csrf" }),
  } as Response);
  render(<SessionGate open={open} />);
  await waitFor(() => expect(open).toHaveBeenCalledWith("existing-csrf"));
  expect(fetchMock).toHaveBeenCalledWith("/api/v1/session", expect.objectContaining({ method: "GET" }));
  fetchMock.mockRestore();
});

it("explains how to recover when no session exists", async () => {
  history.replaceState(null, "", "/");
  const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue({
    ok: false, status: 401, json: async () => ({ detail: "No session" }),
  } as Response);
  render(<SessionGate open={vi.fn()} />);
  expect(await screen.findByRole("alert")).toHaveTextContent("Open BigRedRoutes from its launcher");
  fetchMock.mockRestore();
});
