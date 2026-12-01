import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "e2e",
  outputDir: "e2e/test-results",
  reporter: "list",
  use: { baseURL: "http://localhost:5174" },
  webServer: [
    {
      command: "uv run -m backend.tests.browser_server",
      url: "http://127.0.0.1:8010/api/health",
    },
    {
      command: "npx vite dashboard --port 5174 --strictPort --bypass-lock",
      url: "http://localhost:5174",
      env: { UNDERCOVER_API_URL: "http://127.0.0.1:8010" },
    },
  ],
});
