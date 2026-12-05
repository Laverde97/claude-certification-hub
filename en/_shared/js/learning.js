// Learning-unit components: section status, objectives, unit progress, practice set,
// glossary and flashcards. All progress is stored by canonical id (shared across languages).

import { progressBar } from "./components.js";
import { grade, shuffle, seedFrom } from "./exam/grader.js";
import { review, isDue, todayISO } from "./srs.js";
import { unitStatus, syncUnitCompletion, sectionKey, objectiveKey, exerciseKey, competenceKey } from "./unit.js";
import { formatDate } from "./i18n.js";

function h(tag, attrs = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "class") el.className = v;
    else if (k === "text") el.textContent = v;
    else if (k === "html") el.innerHTML = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  el.append(...children.filter((c) => c !== null && c !== undefined && c !== false));
  return el;
}

const escapeHtml = (s) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
/** Escape, then render `code` spans only. */
const inline = (s) => escapeHtml(s).replace(/`([^`]+)`/g, "<code>$1</code>");

const unitCache = new Map();
async function loadUnit(loadJSON, id) {
  if (!unitCache.has(id)) unitCache.set(id, loadJSON(`data/ccar-f/units/${id}.json`));
  return unitCache.get(id);
}

const qidCache = new Map();
async function unitQuestionIds(loadJSON, unitId) {
  if (!qidCache.has(unitId)) {
    qidCache.set(unitId, loadJSON("data/ccar-f/questions.json")
      .then((b) => b.questions.filter((q) => q.task_statement_ids[0] === unitId).map((q) => q.question_id)));
  }
  return qidCache.get(unitId);
}

async function sync(store, unit, loadJSON) {
  syncUnitCompletion(store, unit, await unitQuestionIds(loadJSON, unit.id));
}

function toggle(store, key) {
  const done = Boolean(store.get().objectives[key]?.done);
  store.setDone("objectives", key, !done);
}

/** "Mark this section as studied" button. */
export async function mountSectionStatus(el, { t, store, loadJSON }) {
  const unit = await loadUnit(loadJSON, el.dataset.unit);
  const key = sectionKey(unit.id, el.dataset.section);
  const btn = h("button", { type: "button", class: "btn cch-section-toggle", "aria-pressed": "false" });
  const note = h("span", { class: "cch-meta", "aria-live": "polite" });
  btn.addEventListener("click", async () => {
    toggle(store, key);
    await sync(store, unit, loadJSON);
  });
  const render = (s) => {
    const done = Boolean(s.objectives[key]?.done);
    btn.setAttribute("aria-pressed", String(done));
    btn.classList.toggle("btn-primary", done);
    btn.classList.toggle("btn-outline-primary", !done);
    btn.textContent = done ? t("unit.section.done") : t("unit.section.mark");
    note.textContent = s.units[unit.id]?.done ? t("unit.complete") : "";
  };
  el.replaceChildren(h("div", { class: "cch-section-status" }, btn, note));
  render(store.get());
  store.subscribe(render);
}

/** Learning objectives checklist (self-assessment). */
export async function mountObjectives(el, { lang, t, store, loadJSON }) {
  const unit = await loadUnit(loadJSON, el.dataset.unit);
  const list = h("ul", { class: "cch-objectives" });
  const render = (s) => {
    list.replaceChildren(...unit.objectives.map((o, i) => {
      const key = objectiveKey(unit.id, o.id);
      const id = `cch-obj-${unit.id.replace(".", "-")}-${o.id}`;
      const box = h("input", { type: "checkbox", id, checked: Boolean(s.objectives[key]?.done) });
      box.addEventListener("change", async () => { toggle(store, key); await sync(store, unit, loadJSON); });
      return h("li", {}, box, h("label", { for: id }, h("strong", { text: `${t("unit.objective")} ${i + 1}. ` }), lang === "es" ? o.es : o.en));
    }));
  };
  el.replaceChildren(h("p", { class: "cch-meta", text: t("unit.objectives.hint") }), list);
  render(store.get());
  store.subscribe(render);
}

/** Unit progress: four separate dimensions, plus the section checklist with links. */
export async function mountUnitProgress(el, { lang, t, store, loadJSON, langRoot }) {
  const unit = await loadUnit(loadJSON, el.dataset.unit);
  const qids = await unitQuestionIds(loadJSON, unit.id);
  const base = new URL(unit.path, langRoot).href;
  const render = (s) => {
    const st = unitStatus(s, unit, qids);
    const items = unit.sections.map((sec, i) => {
      const done = st.sections[i].done;
      return h("li", { class: done ? "is-done" : "" },
        h("span", { class: "cch-check", "aria-hidden": "true", text: done ? "✓" : String(i + 1) }),
        h("a", { href: new URL(sec.page, base).href, text: lang === "es" ? sec.title_es : sec.title_en }),
        h("span", { class: "cch-meta", text: `${sec.minutes} min` }),
        h("span", { class: "visually-hidden", text: done ? t("unit.section.done") : t("unit.section.pending") }));
    });
    el.replaceChildren(
      h("div", { class: "cch-dimensions" },
        progressBar(st.studied.fraction, t("unit.dim.studied"), lang),
        progressBar(st.exercisesDim.fraction, t("unit.dim.exercises"), lang),
        progressBar(st.knowledge.fraction, t("unit.dim.knowledge", { pct: Math.round(st.knowledge.threshold * 100) }), lang),
        progressBar(st.competence.fraction, t("unit.dim.competence"), lang)),
      h("p", { class: "cch-meta", text: t("unit.dim.note") }),
      h("ol", { class: "cch-unit-sections" }, ...items),
      h("p", { class: "cch-meta", text: t("unit.objectives.count", { done: st.objectives.filter((o) => o.done).length, total: st.objectives.length }) }),
      st.mastered ? h("p", { class: "cch-unit-complete", text: t("unit.mastered") })
        : st.studied.complete ? h("p", { class: "cch-unit-complete", text: t("unit.complete") }) : null);
  };
  render(store.get());
  store.subscribe(render);
}

/** "Mark this exercise as completed" toggle. */
export async function mountExerciseStatus(el, { t, store, loadJSON }) {
  const unit = await loadUnit(loadJSON, el.dataset.unit);
  const key = exerciseKey(unit.id, el.dataset.exercise);
  const btn = h("button", { type: "button", class: "btn btn-sm cch-exercise-toggle", "aria-pressed": "false" });
  btn.addEventListener("click", async () => { toggle(store, key); await sync(store, unit, loadJSON); });
  const render = (s) => {
    const done = Boolean(s.objectives[key]?.done);
    btn.setAttribute("aria-pressed", String(done));
    btn.classList.toggle("btn-primary", done);
    btn.classList.toggle("btn-outline-primary", !done);
    btn.textContent = done ? t("unit.exercise.done") : t("unit.exercise.mark");
  };
  el.replaceChildren(btn);
  render(store.get());
  store.subscribe(render);
}

/** Competence self-assessment against the integrative-activity criteria. */
export async function mountCompetence(el, { lang, t, store, loadJSON }) {
  const unit = await loadUnit(loadJSON, el.dataset.unit);
  const list = h("ul", { class: "cch-objectives" });
  const render = (s) => {
    list.replaceChildren(...unit.competence.criteria.map((c) => {
      const key = competenceKey(unit.id, c.id);
      const id = `cch-comp-${unit.id.replace(".", "-")}-${c.id}`;
      const box = h("input", { type: "checkbox", id, checked: Boolean(s.objectives[key]?.done) });
      box.addEventListener("change", async () => { toggle(store, key); await sync(store, unit, loadJSON); });
      return h("li", {}, box, h("label", { for: id, text: lang === "es" ? c.es : c.en }));
    }));
  };
  el.replaceChildren(h("p", { class: "cch-meta", text: t("unit.competence.hint") }), list);
  render(store.get());
  store.subscribe(render);
}

/** Practice questions with immediate bilingual feedback. */
export async function mountPracticeSet(el, { lang, t, store, loadJSON }) {
  const [bank, bp] = await Promise.all([loadJSON("data/ccar-f/questions.json"), loadJSON("data/ccar-f/blueprint.json")]);
  const other = lang === "es" ? "en" : "es";
  const scenarios = Object.fromEntries(bp.scenarios.map((s) => [s.id, lang === "es" ? s.title_es : s.title_en]));
  const qs = bank.questions.filter((q) => q.task_statement_ids.includes(el.dataset.ts));
  const summary = h("p", { class: "cch-practice-summary", "aria-live": "polite" });
  const renderSummary = (s) => {
    const answered = qs.filter((q) => s.questions[q.question_id]);
    const correct = answered.filter((q) => s.questions[q.question_id].correct).length;
    summary.textContent = t("practice.summary", { answered: answered.length, total: qs.length, correct });
  };

  const cards = qs.map((q, idx) => {
    const card = h("article", { class: "cch-question", id: `practice-${q.question_id}`, "data-qid": q.question_id });
    let showOther = false;
    const render = () => {
      const s = store.get();
      const rec = s.questions[q.question_id];
      const attempt = rec?.attempts || 0;
      const order = shuffle(q.options.map((o) => o.id), seedFrom(`${q.question_id}:${attempt}`));
      const byId = Object.fromEntries(q.options.map((o) => [o.id, o]));
      const multi = q.selection_count > 1;
      const name = `ans-${q.question_id}`;
      const check = h("button", { type: "button", class: "btn btn-primary", disabled: true, text: t("practice.check") });
      const fieldset = h("fieldset", { class: "cch-options" },
        h("legend", { class: "visually-hidden", text: t("practice.options") }),
        ...order.map((oid) => {
          const id = `${name}-${oid}`;
          const input = h("input", { type: multi ? "checkbox" : "radio", name, id, value: oid });
          return h("div", { class: "cch-option" }, input,
            h("label", { for: id }, h("span", { html: inline(byId[oid][`text_${lang}`]) }),
              showOther ? h("small", { class: "cch-other-lang", lang: other, html: inline(byId[oid][`text_${other}`]) }) : null));
        }));
      const selected = () => [...fieldset.querySelectorAll("input:checked")].map((i) => i.value);
      fieldset.addEventListener("change", () => { check.disabled = selected().length !== q.selection_count; });
      const feedback = h("div", { class: "cch-feedback", "aria-live": "polite" });
      check.addEventListener("click", () => {
        const answer = selected();
        const g = grade(q, answer);
        store.update((st) => {
          const prev = st.questions[q.question_id] || { attempts: 0 };
          st.questions[q.question_id] = { attempts: prev.attempts + 1, correct: g.correct, lastAnswer: answer, at: new Date().toISOString() };
        });
        loadUnit(loadJSON, q.task_statement_ids[0]).then((u) => sync(store, u, loadJSON)).catch(() => {});
        fieldset.querySelectorAll("input").forEach((i) => { i.disabled = true; });
        check.hidden = true;
        showFeedback(feedback, g, answer);
      });
      const showFeedback = (box, g, answer) => {
        const items = order.map((oid) => {
          const isCorrect = q.correct_option_ids.includes(oid);
          const chosen = answer.includes(oid);
          const why = isCorrect ? null : q.distractor_explanations[oid];
          return h("li", { class: isCorrect ? "is-correct" : chosen ? "is-wrong" : "" },
            h("strong", { text: `${isCorrect ? "✓" : "✗"} ` }),
            h("span", { html: inline(byId[oid][`text_${lang}`]) }),
            chosen ? h("em", { text: ` (${t("practice.yourChoice")})` }) : null,
            why ? h("div", { class: "cch-why" }, h("span", { html: inline(why[lang]) }),
              showOther ? h("small", { class: "cch-other-lang", lang: other, html: inline(why[other]) }) : null) : null);
        });
        const retry = h("button", { type: "button", class: "btn btn-outline-secondary", text: t("practice.retry") });
        retry.addEventListener("click", () => { render(); });
        box.replaceChildren(
          h("p", { class: g.correct ? "cch-result-ok" : "cch-result-bad", text: g.correct ? t("practice.correct") : t("practice.incorrect") }),
          h("p", { html: inline(q[`explanation_${lang}`]) }),
          showOther ? h("p", { class: "cch-other-lang", lang: other, html: inline(q[`explanation_${other}`]) }) : null,
          h("ul", { class: "cch-option-review" }, ...items),
          h("p", { class: "cch-meta" }, h("span", { text: `${t("practice.sources")}: ` }),
            ...q.source_references.map((r, i) => h("span", {}, i ? " · " : "",
              r.url ? h("a", { href: r.url, text: r.ref }) : h("span", { text: `${r.ref}${r.pages ? `, p. ${r.pages}` : ""}` })))),
          retry);
      };
      const bookmarked = Boolean(s.bookmarks[q.question_id]);
      const star = h("button", { type: "button", class: "btn btn-sm cch-bookmark", "aria-pressed": String(bookmarked),
        text: bookmarked ? `★ ${t("practice.bookmarked")}` : `☆ ${t("practice.bookmark")}` });
      star.addEventListener("click", () => { store.update((st) => { if (st.bookmarks[q.question_id]) delete st.bookmarks[q.question_id]; else st.bookmarks[q.question_id] = { at: new Date().toISOString() }; }); render(); });
      const langToggle = h("button", { type: "button", class: "btn btn-sm btn-link", "aria-pressed": String(showOther),
        text: showOther ? t("practice.hideOther") : t("practice.showOther") });
      langToggle.addEventListener("click", () => { showOther = !showOther; render(); });

      card.replaceChildren(
        h("header", { class: "cch-question-head" },
          h("span", { class: "cch-code", text: `${idx + 1}` }),
          h("span", { class: "cch-pill", text: t(`difficulty.${q.difficulty}`) }),
          h("span", { class: "cch-pill", text: scenarios[q.scenario_id] }),
          q.scope === "complementary" ? h("span", { class: "cch-badge", title: t("practice.complementary.hint"), text: t("practice.complementary") }) : null,
          rec ? h("span", { class: rec.correct ? "cch-pill cch-pill-ok" : "cch-pill cch-pill-bad", text: rec.correct ? t("practice.lastCorrect") : t("practice.lastIncorrect") }) : null,
          star, langToggle),
        h("p", { class: "cch-stem", html: inline(q[`question_${lang}`]) }),
        showOther ? h("p", { class: "cch-other-lang", lang: other, html: inline(q[`question_${other}`]) }) : null,
        h("p", { class: "cch-meta", text: multi ? t("practice.selectN", { n: q.selection_count }) : t("practice.selectOne") }),
        fieldset, check, feedback);
    };
    render();
    return card;
  });
  el.replaceChildren(summary, ...cards);
  renderSummary(store.get());
  store.subscribe(renderSummary);
}

async function glossaryTerms(loadJSON, ts) {
  const g = await loadJSON("data/ccar-f/glossary.json");
  return g.terms.filter((x) => !ts || x.ts_ids.includes(ts));
}

/** Searchable bilingual glossary (search matches both languages). */
export async function mountGlossary(el, { lang, t, loadJSON, langRoot }) {
  const terms = await glossaryTerms(loadJSON, el.dataset.ts);
  const unit = el.dataset.unit ? await loadUnit(loadJSON, el.dataset.unit) : null;
  const other = lang === "es" ? "en" : "es";
  const id = `cch-gl-${Math.random().toString(36).slice(2, 7)}`;
  const input = h("input", { type: "search", id, class: "form-control", placeholder: t("glossary.search") });
  const list = h("dl", { class: "cch-glossary" });
  const count = h("p", { class: "cch-meta", "aria-live": "polite" });
  const render = () => {
    const q = input.value.trim().toLowerCase();
    const shown = terms.filter((x) => !q || [x.term_en, x.term_es, x.definition_en, x.definition_es].some((v) => v.toLowerCase().includes(q)));
    count.textContent = t("glossary.count", { n: shown.length, total: terms.length });
    list.replaceChildren(...shown.flatMap((x) => [
      h("dt", { id: `term-${x.id}` }, x[`term_${lang}`], x[`term_${other}`] !== x[`term_${lang}`] ? h("small", { lang: other, text: ` · ${x[`term_${other}`]}` }) : null),
      h("dd", {}, h("p", { text: x[`definition_${lang}`] }),
        h("p", { class: "cch-meta" }, h("em", { text: `${t("glossary.example")}: ` }), h("code", { text: x[`example_${lang}`] })),
        unit ? h("a", { href: new URL(unit.path + x.unit_anchor, langRoot).href, text: t("glossary.studied") }) : null),
    ]));
  };
  input.addEventListener("input", render);
  el.replaceChildren(h("label", { for: id, class: "form-label", text: t("glossary.search") }), input, count, list);
  render();
}

/** Flashcards with Leitner spaced repetition. */
export async function mountFlashcards(el, { lang, t, store, loadJSON }) {
  const [meta, terms] = await Promise.all([loadJSON("data/ccar-f/flashcards.json"), glossaryTerms(loadJSON, null)]);
  const byTerm = Object.fromEntries(terms.map((x) => [x.id, x]));
  const cards = meta.cards.filter((c) => !el.dataset.ts || c.ts_ids.includes(el.dataset.ts));
  let reviewAll = false;
  let flipped = false;
  let current = null;
  const today = todayISO();
  const render = () => {
    const s = store.get();
    const due = cards.filter((c) => isDue(s.flashcards[c.id], today));
    const queue = reviewAll ? cards : due;
    if (!queue.some((c) => c.id === current)) { current = queue[0]?.id ?? null; flipped = false; }
    const head = h("p", { class: "cch-meta", "aria-live": "polite", text: t("flash.due", { due: due.length, total: cards.length }) });
    if (!current) {
      const next = cards.map((c) => s.flashcards[c.id]?.due).filter(Boolean).sort()[0];
      const again = h("button", { type: "button", class: "btn btn-outline-secondary", text: t("flash.reviewAll") });
      again.addEventListener("click", () => { reviewAll = true; render(); });
      el.replaceChildren(head, h("p", { text: next ? t("flash.doneUntil", { date: formatDate(next, lang) }) : t("flash.done") }), again);
      return;
    }
    const card = cards.find((c) => c.id === current);
    const term = card.term_id ? byTerm[card.term_id] : null;
    const box = s.flashcards[card.id]?.box ?? 1;
    const front = term ? term[`term_${lang}`] : card[`front_${lang}`];
    const back = term
      ? h("div", {}, h("p", { text: term[`definition_${lang}`] }), h("p", { class: "cch-meta" }, h("code", { text: term[`example_${lang}`] })))
      : h("div", {}, h("p", { text: card[`back_${lang}`] }));
    const face = h("div", { class: `cch-flashcard${flipped ? " is-flipped" : ""}${term ? "" : " is-scenario"}`, "data-card": card.id },
      h("p", { class: "cch-meta", text: `${t(term ? "flash.kind.term" : "flash.kind.scenario")} · ${t(`difficulty.${card.difficulty}`)} · ${t("flash.box", { box })}` }),
      h("p", { class: term ? "cch-flash-term" : "cch-flash-term cch-flash-scenario", text: front }),
      flipped ? back : null);
    const actions = flipped
      ? h("div", { class: "cch-actions", role: "group", "aria-label": t("flash.rate") },
        ...["again", "good", "easy"].map((r) => {
          const b = h("button", { type: "button", class: "btn btn-outline-primary", "data-rating": r, text: t(`flash.${r}`) });
          b.addEventListener("click", () => {
            store.update((st) => { st.flashcards[card.id] = review(st.flashcards[card.id], r, today); });
            const order = queue.map((c) => c.id);
            current = order[(order.indexOf(card.id) + 1) % order.length];
            if (current === card.id) current = null;
            flipped = false;
            render();
          });
          return b;
        }))
      : h("div", { class: "cch-actions" }, (() => {
        const b = h("button", { type: "button", class: "btn btn-primary", text: t("flash.show") });
        b.addEventListener("click", () => { flipped = true; render(); });
        return b;
      })());
    el.replaceChildren(head, face, actions);
  };
  render();
}
