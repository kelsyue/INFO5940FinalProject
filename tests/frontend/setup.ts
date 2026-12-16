import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
afterEach(cleanup);
// jsdom has no layout observer; real-browser layout is verified separately.
globalThis.ResizeObserver = class {
  observe() {}
  unobserve() {}
  disconnect() {}
};
