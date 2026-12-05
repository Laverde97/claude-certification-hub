import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const UNIT = "certifications/ccar-f/domains/04-prompt-engineering/ts-4-4-validation-retry/";
const PAGES = ["", "01-retry-with-feedback.html", "02-self-correction-and-feedback.html", "03-implementation.html", "04-practice.html"];
const DOMAIN = "certifications/ccar-f/domains/04-prompt-engineering/";

async function ready(page) {
  await page.waitForSelector("html[data-cch-ready='1']", { timeout: 15000 });
}

test.describe("TS 4.4 unit", () => {
  for (const lang of ["en", "es"]) {
    for (const scheme of ["light", "dark"]) {
      test(`no serious axe violations (${lang}, ${scheme})`, async ({ browser }) => {
        const context = await browser.newContext({ colorScheme: scheme });
        const page = await context.newPage();
        for (const p of [DOMAIN + "index.html", ...PAGES.map((x) => UNIT + x)]) {
          await page.goto(`${lang}/${p}`);
          await ready(page);
          const r = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).analyze();
          expect(r.violations.filter((v) => ["serious", "critical"].includes(v.impact)).map((v) => `${p}: ${v.id} ${v.nodes[0]?.target}`)).toEqual([]);
        }
        await context.close();
      });
    }
  }

  for (const width of [375, 768, 1024, 1440, 1920]) {
    test(`no horizontal overflow at ${width}px`, async ({ page }) => {
      await page.setViewportSize({ width, height: 900 });
      for (const lang of ["en", "es"]) {
        for (const p of [DOMAIN + "index.html", ...PAGES.map((x) => UNIT + x)]) {
          await page.goto(`${lang}/${p}`);
          await ready(page);
          expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth), `${lang}/${p}`).toBeLessThanOrEqual(0);
        }
      }
    });
  }

  test("practice, progress and glossary work for TS 4.4", async ({ page }) => {
    await page.goto(`es/${UNIT}04-practice.html`);
    await ready(page);
    await expect(page.locator(".cch-practice-summary")).toContainText("0 de 12");
    const card = page.locator("[data-qid='q-0236']");
    await card.locator("input[value='a']").check();
    await card.getByRole("button", { name: "Comprobar respuesta" }).click();
    await expect(card.locator(".cch-result-ok")).toHaveText("Correcto.");
    await expect(page.locator("[data-cch='glossary']")).toContainText("5 de 5 términos");
    await expect(page.locator("[data-cch='flashcards']")).toContainText("12 de 12 tarjetas");
    await page.locator("[data-exercise='ex-basic-1'] .cch-exercise-toggle").click();
    await page.goto(`en/${UNIT}`);
    await ready(page);
    await expect(page.locator(".cch-dimensions [role='progressbar']")).toHaveCount(4);
    const rec = await page.evaluate(() => JSON.parse(localStorage.getItem("cch.v1")));
    expect(rec.objectives["ts-4.4:ex:ex-basic-1"].done).toBe(true);
    expect(rec.questions["q-0236"].correct).toBe(true);
  });

  test("the domain 4 index lists the six task statements and the unit link", async ({ page }) => {
    for (const lang of ["en", "es"]) {
      await page.goto(`${lang}/${DOMAIN}index.html`);
      await ready(page);
      await expect(page.locator("main table tbody tr")).toHaveCount(6);
      await expect(page.locator("main table a[href*='ts-4-4-validation-retry']")).toHaveCount(1);
    }
  });
});
