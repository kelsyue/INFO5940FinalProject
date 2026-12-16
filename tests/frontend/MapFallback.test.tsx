import { render, screen } from "@testing-library/react";
import { it, expect, vi } from "vitest";
import { MapCanvas, watchMapLoad } from "../../src/frontend/components/MapCanvas";

it("keeps the map usable with OpenStreetMap when WebGL is unavailable", () => {
  const { container, unmount } = render(<MapCanvas places={[]} routes={[]} select={() => {}} areaSearch={() => {}} origin="Cornell University" />);
  expect(screen.getByText("Light map unavailable; showing the OpenStreetMap fallback.")).toBeTruthy();
  expect(container.querySelector(".leaflet-tile-pane .leaflet-layer")).toBeTruthy();
  expect(screen.getByRole("button", { name: "Zoom in" })).toBeTruthy();
  unmount();
});

it("keeps waiting for a delayed light map and cancels the fallback on load", () => {
  vi.useFakeTimers();
  try {
    let loaded = () => {};
    const map = { once: (_: "load", fn: () => void) => { loaded = fn; }, off: vi.fn() };
    const fallback = vi.fn(), ready = vi.fn();
    const stop = watchMapLoad(map, fallback, ready);
    vi.advanceTimersByTime(11000);
    expect(fallback).not.toHaveBeenCalled();
    loaded();
    vi.advanceTimersByTime(2000);
    expect(ready).toHaveBeenCalledOnce();
    expect(fallback).not.toHaveBeenCalled();
    stop();
  } finally { vi.useRealTimers(); }
});

it("falls back if the light map never loads, and accepts a later recovery", () => {
  vi.useFakeTimers();
  try {
    let loaded = () => {};
    const map = { once: (_: "load", fn: () => void) => { loaded = fn; }, off: vi.fn() };
    const fallback = vi.fn(), ready = vi.fn();
    const stop = watchMapLoad(map, fallback, ready);
    vi.advanceTimersByTime(12000);
    expect(fallback).toHaveBeenCalledOnce();
    loaded();
    expect(ready).toHaveBeenCalledOnce();
    stop();
  } finally { vi.useRealTimers(); }
});
