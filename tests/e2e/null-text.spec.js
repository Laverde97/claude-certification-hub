// Regression: optional children must never be rendered as the text "null" / "undefined".
import { readFileSync, readdirSync } from "node:fs";
import { test, expect } from "@playwright/test";
import { seedFrom, shuffle } from "../../shared/js/exam/grader.js";

const data = (f) => JSON.parse(readFileSync(new URL(`../../shared/data/ccar-f/${f}`, import.meta.url), "utf8"));
const units = readdirSync(new URL("../../shared/data/ccar-f/units/", import.meta.url)).sort().map((f) => data(`units/${f}`));
const bank = data("questions.json").questions;
const pick = (multi) => bank.find((q) => q.task_statement_ids[0] === "ts-1.1" && (q.selection_count > 1) === multi);
const practice = (unit) => unit.path + unit.sections.find((s) => s.id === "practice").page;

const ready = (page) => page.waitForSelector("html[data-cch-ready='1']", { timeout: 15000 });
/** Text nodes inside script-rendered components that are exactly "null" or "undefined". */
const strays = (page) => page.evaluate(() => {
  const found = [];
  for (const host of document.querySelectorAll("[data-cch]")) {
    const walker = document.createTreeWalker(host, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      if ((n.data === "null" || n.data === "undefined") && !n.parentElement.closest("code, pre")) {
        found.push(`${host.dataset.cch} > ${n.parentElement.tagName}.${n.parentElement.className}`);
      }
    }
  }
  return found;
});

for (const lang of ["en", "es"]) {
  test(`no stray null text in any unit overview or practice page (${lang})`, async ({ page }) => {
    test.setTimeout(240000);
    expect(units.length).toBe(30);
    for (const unit of units) {
      for (const url of [unit.path, practice(unit)]) {
        await page.goto(`${lang}/${url}`);
        await ready(page);
        expect(await strays(page), url).toEqual([]);
      }
    }
  });

  for (const multi of [false, true]) {
    test(`feedback, other language, retry, grading and saved result (${lang}, ${multi ? "multiple" : "single"} response)`, async ({ page }) => {
      const q = pick(multi);
      const url = `${lang}/${practice(units.find((u) => u.id === "ts-1.1"))}`;
      await page.goto(url);
      await ready(page);
      const card = page.locator(`[data-qid='${q.question_id}']`);
      const order = () => card.locator("fieldset input").evaluateAll((els) => els.map((e) => e.value));
      const ids = q.options.map((o) => o.id);
      expect(await order()).toEqual(shuffle(ids, seedFrom(`${q.question_id}:0`)));
      await expect(card.locator(".cch-other-lang")).toHaveCount(0);
      expect(await strays(page)).toEqual([]);

      const answer = async (chosen) => {
        for (const id of chosen) await card.locator(`input[value='${id}']`).check();
        await card.locator("fieldset + button").click();
      };
      await answer(q.correct_option_ids);
      await expect(card.locator(".cch-result-ok")).toBeVisible();
      await expect(card.locator(".cch-option-review li")).toHaveCount(ids.length);
      expect(await strays(page)).toEqual([]);

      // Optional elements present: the other-language text before and after answering.
      await card.locator("button.btn-link").click();
      await expect(card.locator("p.cch-stem + p.cch-other-lang")).toHaveCount(1);
      expect(await order()).toEqual(shuffle(ids, seedFrom(`${q.question_id}:1`)));
      const wrong = ids.filter((id) => !q.correct_option_ids.includes(id)).slice(0, q.selection_count);
      await answer(wrong);
      await expect(card.locator(".cch-result-bad")).toBeVisible();
      await expect(card.locator(".cch-feedback > p.cch-other-lang")).toHaveCount(1);
      expect(await strays(page)).toEqual([]);

      await card.locator(".cch-feedback > button").click();
      await expect(card.locator(".cch-option-review")).toHaveCount(0);
      expect(await strays(page)).toEqual([]);

      await page.reload();
      await ready(page);
      await expect(card.locator(".cch-pill-bad")).toBeVisible();
      const saved = await page.evaluate((id) => JSON.parse(localStorage.getItem("cch.v1")).questions[id], q.question_id);
      expect(saved).toMatchObject({ attempts: 2, correct: false });
      expect([...saved.lastAnswer].sort()).toEqual([...wrong].sort());
      expect(await strays(page)).toEqual([]);
    });
  }

  test(`unit progress with and without the completion line (${lang})`, async ({ page }) => {
    const unit = units.find((u) => u.id === "ts-1.1");
    await page.goto(`${lang}/${unit.path}`);
    await ready(page);
    await expect(page.locator(".cch-unit-complete")).toHaveCount(0);
    expect(await strays(page)).toEqual([]);
    const keys = [...unit.sections.map((s) => `${unit.id}:sec:${s.id}`), ...unit.objectives.map((o) => `${unit.id}:obj:${o.id}`)];
    await page.evaluate((all) => {
      const state = JSON.parse(localStorage.getItem("cch.v1") || "{}");
      state.objectives = { ...(state.objectives || {}), ...Object.fromEntries(all.map((k) => [k, { done: true }])) };
      localStorage.setItem("cch.v1", JSON.stringify(state));
    }, keys);
    await page.reload();
    await ready(page);
    await expect(page.locator(".cch-unit-complete")).toHaveCount(1);
    expect(await strays(page)).toEqual([]);
  });
}
