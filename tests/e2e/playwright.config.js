import { defineConfig } from "@playwright/test";
import { chromiumExecutable } from "./browser.mjs";

const PORT = Number(process.env.CCH_PORT || 4322);

export default defineConfig({
  testDir: ".",
  testMatch: /.*\.spec\.js/,
  fullyParallel: true,
  retries: 0,
  reporter: [["list"]],
  use: {
    // The site is served under the GitHub Pages repository subpath, exactly as in production.
    baseURL: `http://localhost:${PORT}/claude-certification-hub/`,
    launchOptions: { executablePath: chromiumExecutable() },
  },
  webServer: {
    command: `python3 scripts/serve.py --port ${PORT}`,
    cwd: "../..",
    url: `http://localhost:${PORT}/claude-certification-hub/en/`,
    reuseExistingServer: true,
    timeout: 30000,
  },
});
