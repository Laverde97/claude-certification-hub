import { test } from "node:test";
import assert from "node:assert/strict";
import { splitLocation, switchTarget, nearestExisting } from "./paths.js";

const PAGES = {
  en: ["index.html", "certifications/index.html", "certifications/ccar-f/index.html", "about/index.html"],
  es: ["index.html", "certifications/index.html", "certifications/ccar-f/index.html", "about/index.html"],
};

test("splitLocation under the GitHub Pages subpath", () => {
  const r = splitLocation("https://laverde97.github.io/claude-certification-hub/en/certifications/ccar-f/#exam", "https://laverde97.github.io/claude-certification-hub/en/");
  assert.equal(r.sitePath, "/claude-certification-hub/");
  assert.equal(r.lang, "en");
  assert.equal(r.rel, "certifications/ccar-f/index.html");
  assert.equal(r.hash, "#exam");
});

test("switchTarget keeps the page and anchor (subpath)", () => {
  const url = switchTarget("https://laverde97.github.io/claude-certification-hub/en/certifications/ccar-f/index.html#blueprint", "https://laverde97.github.io/claude-certification-hub/en/", "es", PAGES);
  assert.equal(url, "https://laverde97.github.io/claude-certification-hub/es/certifications/ccar-f/#blueprint");
});

test("switchTarget works on localhost root", () => {
  const url = switchTarget("http://localhost:4321/es/about/", "http://localhost:4321/es/", "en", PAGES);
  assert.equal(url, "http://localhost:4321/en/about/");
});

test("switchTarget without a page map maps directly", () => {
  const url = switchTarget("http://localhost:4321/en/x/y.html#z", "http://localhost:4321/en/", "es");
  assert.equal(url, "http://localhost:4321/es/x/y.html#z");
});

test("missing page falls back to nearest ancestor, not home, and drops the anchor", () => {
  const url = switchTarget("http://localhost/en/certifications/ccar-f/missing.html#a", "http://localhost/en/", "es", PAGES);
  assert.equal(url, "http://localhost/es/certifications/ccar-f/");
});

test("nearestExisting walks up to the root only when nothing else exists", () => {
  assert.equal(nearestExisting("nope/deeper/page.html", new Set(["index.html"])), "index.html");
});

test("rejects unknown languages and foreign roots", () => {
  assert.throws(() => switchTarget("http://l/en/", "http://l/en/", "fr"));
  assert.throws(() => splitLocation("http://l/en/", "http://l/xx/"));
});

import { formatMonth } from "./i18n.js";
test("guide month is formatted per language", () => {
  assert.equal(formatMonth("2026-11", "en"), "November 2026");
  assert.equal(formatMonth("2026-11", "es"), "noviembre de 2026");
});
