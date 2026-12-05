import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const UNIT = "certifications/ccar-f/domains/01-agentic-architecture/ts-1-1-agentic-loops/";
const PAGES = ["", "01-foundations.html", "02-loop-mechanics.html", "03-implementation.html", "04-production.html", "05-practice.html"];
const SECTIONS = ["foundations", "mechanics", "implementation", "production", "practice"];
const WIDTHS = [375, 768, 1024, 1440, 1920];

async function ready(page) {
  await page.waitForSelector("html[data-cch-ready='1']", { timeout: 15000 });
}

test.describe("TS 1.1 unit rendering", () => {
  for (const lang of ["en", "es"]) {
    test(`mermaid diagrams render without syntax errors (${lang})`, async ({ page }) => {
      // Quarto replaces each mermaid code block with an <svg id="mermaid-N"> at runtime.
      for (const [p, expected] of [["02-loop-mechanics.html", 2], ["03-implementation.html", 1]]) {
        await page.goto(`${lang}/${UNIT}${p}`);
        await ready(page);
        await expect(page.locator("svg[id^='mermaid-']")).toHaveCount(expected, { timeout: 15000 });
        await expect(page.locator("svg[id^='mermaid-']").first()).toBeVisible();
        await expect(page.getByText(/Syntax error|Parse error/)).toHaveCount(0);
      }
    });
  }

  test("language switch keeps the subpage and the section anchor", async ({ page }) => {
    await page.goto(`en/${UNIT}02-loop-mechanics.html#history`);
    await ready(page);
    await page.locator(".cch-lang-switch a[data-lang='es']").click();
    await expect(page).toHaveURL(new RegExp(`/es/${UNIT}02-loop-mechanics\\.html#history$`));
    await expect(page.locator("h2#history, section#history h2").first()).toContainText("Historial");
  });
});

test.describe("practice set", () => {
  test("single answer: feedback, persistence and cross-language history", async ({ page }) => {
    await page.goto(`en/${UNIT}05-practice.html`);
    await ready(page);
    const card = page.locator("[data-qid='q-0001']");
    const check = card.getByRole("button", { name: "Check answer" });
    await expect(check).toBeDisabled();
    await card.locator("input[value='b']").check();
    await expect(check).toBeEnabled();
    await check.click();
    await expect(card.locator(".cch-result-ok")).toHaveText("Correct.");
    await expect(card.locator(".cch-why")).toHaveCount(3); // one explanation per distractor
    await page.locator(".cch-lang-switch a[data-lang='es']").click();
    await ready(page);
    await expect(page.locator("[data-qid='q-0001'] .cch-pill-ok")).toHaveText("Último intento: correcto");
    await expect(page.locator(".cch-practice-summary")).toContainText("1 de 14");
  });

  test("multiple response needs exactly the stated number of selections", async ({ page }) => {
    await page.goto(`es/${UNIT}05-practice.html`);
    await ready(page);
    const card = page.locator("[data-qid='q-0003']");
    const check = card.getByRole("button", { name: "Comprobar respuesta" });
    await expect(card).toContainText("Selecciona 2 respuestas.");
    // q-0003 key is b + e (stable option ids; display order is shuffled)
    await card.locator("input[value='b']").check();
    await expect(check).toBeDisabled();
    await card.locator("input[value='a']").check();
    await check.click();
    await expect(card.locator(".cch-result-bad")).toBeVisible();
    await card.getByRole("button", { name: /Intentar de nuevo/ }).click();
    await card.locator("input[value='b']").check();
    await card.locator("input[value='e']").check();
    await card.getByRole("button", { name: "Comprobar respuesta" }).click();
    await expect(card.locator(".cch-result-ok")).toHaveText("Correcto.");
    const rec = await page.evaluate(() => JSON.parse(localStorage.getItem("cch.v1")).questions["q-0003"]);
    expect(rec.attempts).toBe(2);
    expect(rec.correct).toBe(true);
  });

  test("bilingual learning mode shows the other language on demand", async ({ page }) => {
    await page.goto(`es/${UNIT}05-practice.html`);
    await ready(page);
    const card = page.locator("[data-qid='q-0002']");
    await expect(card.locator(".cch-other-lang")).toHaveCount(0);
    await card.getByRole("button", { name: "Ver en inglés" }).click();
    await expect(card.locator(".cch-other-lang[lang='en']").first()).toContainText("research agent");
  });
});

test.describe("flashcards and glossary", () => {
  test("rating a flashcard schedules it", async ({ page }) => {
    await page.goto(`en/${UNIT}05-practice.html`);
    await ready(page);
    const deck = page.locator("[data-cch='flashcards']");
    await expect(deck).toContainText("16 of 16 cards due today");
    await deck.getByRole("button", { name: "Show answer" }).click();
    await deck.getByRole("button", { name: "Good" }).click();
    await expect(deck).toContainText("15 of 16 cards due today");
    const cards = await page.evaluate(() => JSON.parse(localStorage.getItem("cch.v1")).flashcards);
    expect(Object.values(cards)[0].box).toBe(2);
  });

  test("glossary search works in both languages", async ({ page }) => {
    await page.goto(`es/${UNIT}05-practice.html`);
    await ready(page);
    const gl = page.locator("[data-cch='glossary']");
    await expect(gl).toContainText("12 de 12 términos");
    await gl.getByRole("searchbox").fill("salvaguarda");
    await expect(gl).toContainText("1 de 12 términos");
    await gl.getByRole("searchbox").fill("safeguard");
    await expect(gl).toContainText("1 de 12 términos");
  });
});

test.describe("unit progress", () => {
  test("sections and objectives complete the unit, visible from the other language", async ({ page }) => {
    for (const [i, p] of PAGES.slice(1).entries()) {
      await page.goto(`en/${UNIT}${p}`);
      await ready(page);
      const btn = page.locator(`[data-section='${SECTIONS[i]}'] .cch-section-toggle`);
      await btn.click();
      await expect(btn).toHaveAttribute("aria-pressed", "true");
    }
    await page.goto(`es/${UNIT}`);
    await ready(page);
    await expect(page.locator(".cch-unit-sections li.is-done")).toHaveCount(5);
    const boxes = page.locator("[data-cch='objectives'] input[type='checkbox']");
    await expect(boxes).toHaveCount(6);
    for (let i = 0; i < 6; i++) await boxes.nth(i).check();
    await expect(page.locator(".cch-unit-complete")).toBeVisible();
    await page.goto("en/certifications/");
    await ready(page);
    await expect(page.locator(".cch-cert-card")).toContainText("(1/30)");
  });
});

test.describe("unit accessibility and layout", () => {
  for (const scheme of ["light", "dark"]) {
    for (const lang of ["en", "es"]) {
      test(`no serious axe violations on unit pages (${lang}, ${scheme})`, async ({ browser }) => {
        const context = await browser.newContext({ colorScheme: scheme });
        const page = await context.newPage();
        for (const p of PAGES) {
          await page.goto(`${lang}/${UNIT}${p}`);
          await ready(page);
          const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).analyze();
          const serious = results.violations.filter((v) => ["serious", "critical"].includes(v.impact));
          expect(serious.map((v) => `${p}: ${v.id} (${v.nodes.length}) ${v.nodes[0]?.target}`)).toEqual([]);
        }
        await context.close();
      });
    }
  }

  for (const width of WIDTHS) {
    test(`unit pages have no horizontal overflow at ${width}px`, async ({ page }) => {
      await page.setViewportSize({ width, height: 900 });
      for (const lang of ["en", "es"]) {
        for (const p of PAGES) {
          await page.goto(`${lang}/${UNIT}${p}`);
          await ready(page);
          const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
          expect(overflow, `${lang}/${p}`).toBeLessThanOrEqual(0);
        }
      }
    });
  }
});


test.describe("learning dimensions", () => {
  test("studying alone does not master the unit; all four dimensions do", async ({ page }) => {
    await page.goto(`en/${UNIT}05-practice.html`);
    await ready(page);
    const btn = page.locator("[data-exercise='ex-basic-1'] .cch-exercise-toggle");
    await btn.click();
    await expect(btn).toHaveAttribute("aria-pressed", "true");
    await page.evaluate(() => {
      const s = JSON.parse(localStorage.getItem("cch.v1"));
      const u = "ts-1.1";
      for (const sec of ["foundations", "mechanics", "implementation", "production", "practice"]) s.objectives[`${u}:sec:${sec}`] = { done: true };
      for (let i = 1; i <= 6; i++) s.objectives[`${u}:obj:o${i}`] = { done: true };
      localStorage.setItem("cch.v1", JSON.stringify(s));
    });
    await page.goto(`es/${UNIT}`);
    await ready(page);
    await expect(page.locator(".cch-unit-complete")).toContainText("Contenido estudiado");
    await page.evaluate(() => {
      const s = JSON.parse(localStorage.getItem("cch.v1"));
      const u = "ts-1.1";
      for (const ex of ["ex-basic-1", "ex-basic-2", "ex-int-1", "ex-int-2", "ex-adv-1", "ex-adv-2"]) s.objectives[`${u}:ex:${ex}`] = { done: true };
      for (const c of ["c-control", "c-protocol", "c-robustness", "c-safeguards", "c-evidence"]) s.objectives[`${u}:comp:${c}`] = { done: true };
      for (let i = 1; i <= 12; i++) s.questions[`q-${String(i).padStart(4, "0")}`] = { attempts: 1, correct: true };
      localStorage.setItem("cch.v1", JSON.stringify(s));
    });
    await page.reload();
    await ready(page);
    await expect(page.locator(".cch-unit-complete")).toContainText("Unidad dominada");
    await expect(page.locator(".cch-dimensions [role='progressbar']")).toHaveCount(4);
  });
});
