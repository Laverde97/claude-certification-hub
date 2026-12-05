import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const PAGES = ["", "certifications/ccar-f/labs/", "certifications/ccar-f/exam-simulator/", "certifications/ccar-f/study-plan/",
  "certifications/ccar-f/resources/", "certifications/ccar-f/domains/"];

for (const scheme of ["light", "dark"]) {
  for (const lang of ["en", "es"]) {
    test(`preview banner is visible and accessible at 375px (${lang}, ${scheme})`, async ({ browser }) => {
      const context = await browser.newContext({ colorScheme: scheme, viewport: { width: 375, height: 800 } });
      const page = await context.newPage();
      for (const path of PAGES) {
        await page.goto(`${lang}/${path}`);
        await page.waitForSelector("html[data-cch-ready='1']");
        await expect(page.locator("#quarto-announcement")).toBeVisible();
        expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth), path).toBeLessThanOrEqual(0);
        const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).analyze();
        const serious = results.violations.filter((v) => ["serious", "critical"].includes(v.impact));
        expect(serious.map((v) => `${path}: ${v.id} ${v.nodes[0]?.target}`)).toEqual([]);
      }
      await context.close();
    });
  }
}
