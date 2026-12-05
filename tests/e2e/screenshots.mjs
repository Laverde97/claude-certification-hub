// Visual-review screenshots for approval gates.
//   node tests/e2e/screenshots.mjs [--base http://localhost:4321/claude-certification-hub/] [--quick]
// Output: tests/e2e/screenshots/<page>-<lang>-<scheme>-<width>.png (git-ignored)

import { chromium } from "@playwright/test";
import { mkdir } from "node:fs/promises";
import { chromiumExecutable } from "./browser.mjs";

const args = process.argv.slice(2);
const base = args.includes("--base") ? args[args.indexOf("--base") + 1] : "http://localhost:4321/claude-certification-hub/";
const quick = args.includes("--quick");
const outDir = new URL("./screenshots/", import.meta.url);
await mkdir(outDir, { recursive: true });

const widths = quick ? [375, 1440] : (args.includes("--widths") ? args[args.indexOf("--widths") + 1].split(",").map(Number) : [375, 768, 1024, 1440, 1920]);
const U = "certifications/ccar-f/domains/01-agentic-architecture/ts-1-1-agentic-loops/";
const sets = {
  site: [["home", ""], ["certifications", "certifications/"], ["ccar-f", "certifications/ccar-f/"], ["progress", "dashboard/"]],
  unit: [["ts11-hub", U], ["ts11-foundations", `${U}01-foundations.html`], ["ts11-mechanics", `${U}02-loop-mechanics.html`],
         ["ts11-implementation", `${U}03-implementation.html`], ["ts11-production", `${U}04-production.html`], ["ts11-practice", `${U}05-practice.html`]],
};
const setName = args.includes("--set") ? args[args.indexOf("--set") + 1] : "site";
const pages = quick ? [["home", ""]] : sets[setName];
const schemes = ["light", "dark"];

const browser = await chromium.launch({ executablePath: chromiumExecutable() });
let count = 0;
for (const scheme of schemes) {
  for (const width of widths) {
    const context = await browser.newContext({ viewport: { width, height: width < 768 ? 812 : 900 }, colorScheme: scheme, deviceScaleFactor: 1 });
    const page = await context.newPage();
    for (const lang of ["en", "es"]) {
      for (const [name, path] of pages) {
        await page.goto(`${base}${lang}/${path}`, { waitUntil: "networkidle" });
        await page.waitForSelector("html[data-cch-ready='1']", { timeout: 15000 });
        await page.waitForTimeout(400); // let mermaid finish laying out
        const file = new URL(`${name}-${lang}-${scheme}-${width}.png`, outDir);
        await page.screenshot({ path: file.pathname, fullPage: true });
        count++;
      }
    }
    await context.close();
  }
}
await browser.close();
console.log(`${count} screenshots written to ${outDir.pathname}`);
