// Entry point loaded on every page of both language trees (see _loader.html).
// Responsibilities: language switcher, shared progress store, and the small
// data-driven components declared in pages with data-cch="…".

import { switchTarget, LANGS } from "./paths.js";
import { createStore, safeStorage } from "./store.js";
import { createTranslator } from "./i18n.js";
import { mountCertHub, mountProgressSummary, mountBlueprintBars, mountProgressTools } from "./components.js";
import { mountSectionStatus, mountObjectives, mountUnitProgress, mountPracticeSet, mountGlossary, mountFlashcards, mountExerciseStatus, mountCompetence } from "./learning.js";

const lang = document.documentElement.lang === "es" ? "es" : "en";
const offset = document.querySelector('meta[name="quarto:offset"]')?.content ?? "./";
const langRoot = new URL(offset, window.location.href).href;
const siteRoot = new URL("../", langRoot).href;
const sharedBase = new URL("_shared/", langRoot).href;

const { storage, persistent } = safeStorage();
const store = createStore({ storage });

async function loadJSON(rel) {
  const res = await fetch(new URL(rel, sharedBase));
  if (!res.ok) throw new Error(`${res.status} ${rel}`);
  return res.json();
}

async function loadPageMap() {
  try {
    const res = await fetch(new URL("page-map.json", siteRoot));
    return res.ok ? await res.json() : null;
  } catch {
    return null; // e.g. `quarto preview` of a single language: fall back to direct mapping
  }
}

function buildSwitcher(t, pageMap) {
  const wrap = document.createElement("div");
  wrap.className = "cch-lang-switch";
  wrap.setAttribute("role", "group");
  wrap.setAttribute("aria-label", t("lang.switch.label"));
  for (const target of LANGS) {
    const a = document.createElement("a");
    a.textContent = target.toUpperCase();
    a.lang = target;
    a.hreflang = target;
    a.title = t(`lang.switch.${target}`);
    a.dataset.lang = target;
    if (target === lang) {
      a.setAttribute("aria-current", "true");
      a.href = window.location.href;
    } else {
      a.href = switchTarget(window.location.href, langRoot, target, pageMap?.pages);
    }
    a.addEventListener("click", (ev) => {
      // Persist the choice and recompute with the live hash (the reader may have scrolled to a section).
      try { store.setPref("lang", target); } catch { /* storage blocked: still navigate */ }
      if (target !== lang) {
        ev.preventDefault();
        window.location.assign(switchTarget(window.location.href, langRoot, target, pageMap?.pages));
      }
    });
    wrap.append(a);
  }
  return wrap;
}

function placeSwitcher(el) {
  // Keep the switcher visible at every width: next to the brand, outside the collapsible menu.
  const container = document.querySelector("#quarto-header .navbar-container") || document.querySelector("#quarto-header nav");
  const toggler = container?.querySelector(".navbar-toggler");
  if (toggler) toggler.before(el);
  else if (container) container.append(el);
  else document.body.prepend(el);
}

function showNotice(text, kind = "info") {
  const main = document.querySelector("main") || document.body;
  const n = document.createElement("div");
  n.className = `cch-notice cch-notice-${kind}`;
  n.setAttribute("role", kind === "warning" ? "alert" : "status");
  n.textContent = text;
  main.prepend(n);
}

/**
 * Quarto marks as active the first navbar item whose page shares the current sidebar,
 * so every CCAR-F page highlighted "Study Plan". Recompute: the active item is the one
 * whose directory is the longest prefix of the current page.
 */
function fixNavbarActive() {
  const here = new URL(window.location.href).pathname.replace(/index\.html$/, "");
  let best = null;
  let bestLen = -1;
  const links = [...document.querySelectorAll("#quarto-header .navbar-nav .nav-link[href]")];
  for (const a of links) {
    const dir = new URL(a.href).pathname.replace(/index\.html$/, "");
    if (here.startsWith(dir) && dir.length > bestLen) { best = a; bestLen = dir.length; }
  }
  for (const a of links) {
    const on = a === best;
    a.classList.toggle("active", on);
    if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
  }
}

/**
 * Quarto's collapsible callouts put aria-expanded on a plain <div> header, which has no role
 * and cannot be reached with the keyboard. Give it button semantics and key handling.
 */
function fixCollapsibleCallouts() {
  for (const header of document.querySelectorAll(".callout-header[data-bs-toggle='collapse']")) {
    header.setAttribute("role", "button");
    header.setAttribute("tabindex", "0");
    header.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); header.click(); }
    });
  }
}

/** A table wrapper that scrolls sideways must be reachable with the keyboard. */
function fixScrollableTables() {
  for (const box of document.querySelectorAll(".table-responsive")) {
    if (box.scrollWidth > box.clientWidth) box.tabIndex = 0;
  }
}

async function init() {
  fixScrollableTables();
  fixNavbarActive();
  fixCollapsibleCallouts();
  const [dict, pageMap] = await Promise.all([loadJSON(`data/i18n/${lang}.json`), loadPageMap()]);
  const t = createTranslator(dict);
  placeSwitcher(buildSwitcher(t, pageMap));

  if (!persistent) showNotice(t("progress.nostorage"), "warning");
  const rec = store.recovered();
  if (rec) showNotice(t("progress.recovered", { key: rec.backupKey }), "warning");

  // Another tab (possibly in the other language) changed progress: refresh.
  window.addEventListener("storage", (e) => { if (e.key === "cch.v1") store.reload(); });

  const ctx = { lang, t, store, loadJSON, langRoot };
  const mounts = {
    "cert-hub": mountCertHub, "progress-summary": mountProgressSummary, "blueprint-bars": mountBlueprintBars, "progress-tools": mountProgressTools,
    "section-status": mountSectionStatus, "objectives": mountObjectives, "unit-progress": mountUnitProgress,
    "practice-set": mountPracticeSet, "glossary": mountGlossary, "flashcards": mountFlashcards,
    "exercise-status": mountExerciseStatus, "competence": mountCompetence,
  };
  for (const el of document.querySelectorAll("[data-cch]")) {
    const mount = mounts[el.dataset.cch];
    if (!mount) continue;
    try {
      await mount(el, ctx);
    } catch (err) {
      console.error("[cch]", el.dataset.cch, err);
      el.textContent = t("common.error");
    }
  }
  document.documentElement.dataset.cchReady = "1";
}

init();
