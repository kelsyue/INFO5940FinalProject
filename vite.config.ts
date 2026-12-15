import { defineConfig } from "vitest/config";
export default defineConfig({
  root: "src/frontend",
  build: { outDir: "../../dist", emptyOutDir: true },
  test: {
    root: process.cwd(),
    environment: "jsdom",
    setupFiles: ["tests/frontend/setup.ts"],
    globals: true,
    include: ["tests/frontend/*.test.ts*"],
  },
});
