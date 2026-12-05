import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const UNIT = "certifications/ccar-f/domains/01-agentic-architecture/ts-1-3-subagent-invocation/";
const MERMAID = [["01-configuration.html", 1], ["03-parallel-and-forks.html", 1]];
const PAGES = ["", "01-configuration.html", "02-context-passing.html", "03-parallel-and-forks.html", "04-implementation.html", "05-practice.html"];

async function ready(page) {
  await page.waitForSelector("html[data-cch-ready='1']", { timeout: 15000 });
}

test.describe("TS 1.3 unit", () => {
  for (const lang of ["en", "es"]) {
    test(`mermaid diagrams render (${lang})`, async ({ page }) => {
      for (const [p, n] of MERMAID) {
        await page.goto(`${lang}/${UNIT}${p}`);
        await ready(page);
        await expect(page.locator("svg[id^='mermaid-']")).toHaveCount(n, { timeout: 15000 });
        await expect(page.getByText(/Syntax error|Parse error/)).toHaveCount(0);
      }
    });
    for (const scheme of ["light", "dark"]) {
      test(`no serious axe violations (${lang}, ${scheme})`, async ({ browser }) => {
        const context = await browser.newContext({ colorScheme: scheme });
        const page = await context.newPage();
        for (const p of PAGES) {
          await page.goto(`${lang}/${UNIT}${p}`);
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
        for (const p of PAGES) {
          await page.goto(`${lang}/${UNIT}${p}`);
          await ready(page);
          expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth), `${lang}/${p}`).toBeLessThanOrEqual(0);
        }
      }
    });
  }

  test("practice, progress and glossary work for TS 1.3", async ({ page }) => {
    await page.goto(`es/${UNIT}05-practice.html`);
    await ready(page);
    await expect(page.locator(".cch-practice-summary")).toContainText("0 de 11");
    const card = page.locator("[data-qid='q-0027']");
    await card.locator("input[value='a']").check();
    await card.getByRole("button", { name: "Comprobar respuesta" }).click();
    await expect(card.locator(".cch-result-ok")).toHaveText("Correcto.");
    await expect(page.locator("[data-cch='glossary']")).toContainText("6 de 6 términos");
    await expect(page.locator("[data-cch='flashcards']")).toContainText("9 de 9 tarjetas");
    await page.locator("[data-exercise='ex-basic-1'] .cch-exercise-toggle").click();
    await page.goto(`en/${UNIT}`);
    await ready(page);
    await expect(page.locator(".cch-dimensions [role='progressbar']")).toHaveCount(4);
    const rec = await page.evaluate(() => JSON.parse(localStorage.getItem("cch.v1")));
    expect(rec.objectives["ts-1.3:ex:ex-basic-1"].done).toBe(true);
    expect(rec.questions["q-0027"].correct).toBe(true);
  });
});
