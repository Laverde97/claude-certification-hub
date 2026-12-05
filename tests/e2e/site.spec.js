import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const PAGES = ["", "certifications/", "certifications/ccar-f/", "certifications/ccar-f/domains/", "dashboard/", "about/"];
const WIDTHS = [375, 768, 1024, 1440, 1920];

async function ready(page) {
  await page.waitForSelector("html[data-cch-ready='1']", { timeout: 10000 });
}

test.describe("language routing", () => {
  test("first visit defaults to English", async ({ page }) => {
    await page.goto("./");
    await expect(page).toHaveURL(/\/claude-certification-hub\/en\/$/);
    await expect(page.locator("html")).toHaveAttribute("lang", "en");
  });

  test("switcher keeps the page and the section anchor, and the choice persists", async ({ page }) => {
    await page.goto("en/certifications/ccar-f/#scenarios");
    await ready(page);
    await page.locator(".cch-lang-switch a[data-lang='es']").click();
    await expect(page).toHaveURL(/\/claude-certification-hub\/es\/certifications\/ccar-f\/#scenarios$/);
    await expect(page.locator("html")).toHaveAttribute("lang", "es");
    await ready(page);
    await expect(page.locator(".cch-lang-switch a[data-lang='es']")).toHaveAttribute("aria-current", "true");
    // The stored preference sends the reader to Spanish from the root.
    await page.goto("./");
    await expect(page).toHaveURL(/\/es\/$/);
    // …and back to English the same way.
    await ready(page);
    await page.locator(".cch-lang-switch a[data-lang='en']").click();
    await expect(page).toHaveURL(/\/en\/$/);
  });

  for (const path of PAGES) {
    test(`every page has an equivalent: ${path || "home"}`, async ({ page }) => {
      await page.goto(`en/${path}`);
      await ready(page);
      const href = await page.locator(".cch-lang-switch a[data-lang='es']").getAttribute("href");
      expect(href).toContain(`/claude-certification-hub/es/${path}`);
      const res = await page.request.get(href);
      expect(res.status()).toBe(200);
    });
  }

  test("unknown pages get the bilingual 404 with working links", async ({ page }) => {
    const res = await page.goto("en/does-not-exist/");
    expect(res.status()).toBe(404);
    await expect(page.locator("#es")).toHaveAttribute("href", "/claude-certification-hub/es/");
  });
});

test.describe("shared progress", () => {
  test("certification status recorded in English appears in Spanish", async ({ page }) => {
    await page.goto("en/certifications/");
    await ready(page);
    await page.locator(".cch-cert-card select[name='status']").selectOption("in-progress");
    await page.locator(".cch-cert-card input[name='targetDate']").fill("2027-02-15");
    await page.locator(".cch-cert-card input[name='targetDate']").dispatchEvent("change");
    await page.locator(".cch-lang-switch a[data-lang='es']").click();
    await ready(page);
    await expect(page.locator(".cch-cert-card select[name='status']")).toHaveValue("in-progress");
    await expect(page.locator(".cch-cert-card select[name='status'] option:checked")).toHaveText("En curso");
    await expect(page.locator(".cch-cert-card input[name='targetDate']")).toHaveValue("2027-02-15");
  });

  test("a unit completed in one language counts in the other", async ({ page }) => {
    await page.goto("es/");
    await ready(page);
    await page.evaluate(() => {
      const s = JSON.parse(localStorage.getItem("cch.v1") || "null") || { schemaVersion: 1, prefs: {}, certifications: {}, units: {}, objectives: {}, labs: {}, questions: {}, flashcards: {}, bookmarks: {}, studyPlan: {}, attempts: {}, studyLog: [], updatedAt: null };
      s.units["ts-1.1"] = { done: true, at: new Date().toISOString() };
      localStorage.setItem("cch.v1", JSON.stringify(s));
    });
    await page.goto("en/");
    await ready(page);
    await expect(page.locator("[data-cch='progress-summary'] .cch-meta")).toHaveText("1 of 30 learning units");
    await expect(page.locator("[data-cch='progress-summary'] [role='progressbar']")).toHaveAttribute("aria-valuenow", "3");
  });

  test("invalid scaled score is rejected", async ({ page }) => {
    await page.goto("en/certifications/");
    await ready(page);
    const score = page.locator(".cch-cert-card input[name='score']");
    await score.fill("1500");
    await score.dispatchEvent("change");
    await expect(page.locator(".cch-save-status")).toHaveText("Enter an integer between 100 and 1000.");
    expect(await page.evaluate(() => JSON.parse(localStorage.getItem("cch.v1") || "{}")?.certifications?.["ccar-f"]?.score)).toBeUndefined();
  });

  test("export, reset and import round-trip", async ({ page }) => {
    await page.goto("en/certifications/");
    await ready(page);
    await page.locator(".cch-cert-card select[name='status']").selectOption("exam-scheduled");
    await page.goto("en/dashboard/");
    await ready(page);
    const [download] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Export progress (JSON)" }).click()]);
    const file = await download.path();
    page.once("dialog", (d) => d.accept());
    await page.getByRole("button", { name: "Reset progress" }).click();
    await expect(page.locator(".cch-save-status")).toHaveText("Progress reset.");
    expect(await page.evaluate(() => JSON.parse(localStorage.getItem("cch.v1")).certifications)).toEqual({});
    await page.locator("[data-testid='import-file']").setInputFiles(file);
    await expect(page.locator(".cch-save-status")).toHaveText("Progress imported.");
    expect(await page.evaluate(() => JSON.parse(localStorage.getItem("cch.v1")).certifications["ccar-f"].status)).toBe("exam-scheduled");
  });

  test("corrupted storage is reported and backed up", async ({ page }) => {
    await page.goto("en/");
    await page.evaluate(() => localStorage.setItem("cch.v1", "{broken"));
    await page.goto("en/dashboard/");
    await ready(page);
    await expect(page.locator(".cch-notice-warning")).toContainText("could not be read");
    const keys = await page.evaluate(() => Object.keys(localStorage));
    expect(keys.some((k) => k.startsWith("cch.v1.corrupt."))).toBe(true);
  });
});

test.describe("search", () => {
  for (const [lang, query] of [["en", "blueprint"], ["es", "escenarios"]]) {
    test(`search results stay in ${lang}`, async ({ page }) => {
      await page.goto(`${lang}/`);
      await ready(page);
      await page.locator("#quarto-search .aa-DetachedSearchButton, #quarto-search button").first().click();
      await page.locator(".aa-Input").fill(query);
      const items = page.locator(".aa-Item a");
      await expect(items.first()).toBeVisible();
      const hrefs = await items.evaluateAll((as) => as.map((a) => a.href));
      expect(hrefs.length).toBeGreaterThan(0);
      for (const h of hrefs) expect(h).toContain(`/claude-certification-hub/${lang}/`);
    });
  }
});

test.describe("responsive layout", () => {
  for (const width of WIDTHS) {
    test(`no horizontal overflow and visible switcher at ${width}px`, async ({ page }) => {
      await page.setViewportSize({ width, height: 900 });
      for (const lang of ["en", "es"]) {
        for (const path of PAGES) {
          await page.goto(`${lang}/${path}`);
          await ready(page);
          const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
          expect(overflow, `${lang}/${path}`).toBeLessThanOrEqual(0);
          await expect(page.locator(".cch-lang-switch")).toBeVisible();
        }
      }
    });
  }
});

test.describe("colour schemes and accessibility", () => {
  test("dark mode toggle persists across languages", async ({ page }) => {
    await page.goto("en/");
    await ready(page);
    const before = await page.evaluate(() => document.body.classList.contains("quarto-dark"));
    await page.locator(".quarto-color-scheme-toggle").first().click();
    await expect.poll(() => page.evaluate(() => document.body.classList.contains("quarto-dark"))).toBe(!before);
    await page.locator(".cch-lang-switch a[data-lang='es']").click();
    await ready(page);
    expect(await page.evaluate(() => document.body.classList.contains("quarto-dark"))).toBe(!before);
  });

  for (const scheme of ["light", "dark"]) {
    for (const lang of ["en", "es"]) {
      test(`no serious axe violations (${lang}, ${scheme})`, async ({ browser }) => {
        const context = await browser.newContext({ colorScheme: scheme });
        const page = await context.newPage();
        for (const path of PAGES) {
          await page.goto(`${lang}/${path}`);
          await ready(page);
          const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).analyze();
          const serious = results.violations.filter((v) => ["serious", "critical"].includes(v.impact));
          expect(serious.map((v) => `${path}: ${v.id} (${v.nodes.length}) ${v.nodes[0]?.target}`)).toEqual([]);
        }
        await context.close();
      });
    }
  }
});

test.describe("navigation state", () => {
  for (const [path, label] of [["certifications/ccar-f/", "Certifications"], ["certifications/ccar-f/labs/", "Labs"], ["dashboard/", "Progress"], ["", "Home"]]) {
    test(`navbar highlights "${label}" on /${path}`, async ({ page }) => {
      await page.setViewportSize({ width: 1440, height: 900 });
      await page.goto(`en/${path}`);
      await ready(page);
      await expect(page.locator("#quarto-header .navbar-nav .nav-link.active")).toHaveCount(1);
      await expect(page.locator("#quarto-header .navbar-nav .nav-link.active")).toHaveText(label);
    });
  }
});
