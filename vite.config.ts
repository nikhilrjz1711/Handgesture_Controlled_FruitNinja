import { defineConfig } from "vitest/config";

export default defineConfig({
  server: { port: 5173 },
  // Without this, dependency scanning also crawls the old page under legacy/
  optimizeDeps: { entries: ["index.html"] },
  preview: { port: 4173 },
  test: {
    environment: "node",
    include: ["tests/**/*.test.ts"],
  },
});
