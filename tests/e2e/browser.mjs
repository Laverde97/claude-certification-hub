// Locate a Chromium executable for Playwright without downloading anything.
// Order: PW_CHROMIUM_PATH env var → newest headless shell already in the user's Playwright
// cache (read-only use) → Playwright's own default (undefined).
import { existsSync, readdirSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

export function chromiumExecutable() {
  if (process.env.PW_CHROMIUM_PATH) return process.env.PW_CHROMIUM_PATH;
  const cache = join(homedir(), ".cache", "ms-playwright");
  if (!existsSync(cache)) return undefined;
  const candidates = readdirSync(cache)
    .filter((d) => /^chromium_headless_shell-\d+$/.test(d))
    .sort((a, b) => Number(b.split("-")[1]) - Number(a.split("-")[1]))
    .map((d) => join(cache, d, "chrome-headless-shell-linux64", "chrome-headless-shell"))
    .filter(existsSync);
  return candidates[0];
}
