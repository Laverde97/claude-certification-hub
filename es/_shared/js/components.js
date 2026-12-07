// Small DOM components. All text comes from the translator `t`; all data from shared JSON.

import { present } from "./dom.js";
import { CERT_STATUSES, completion } from "./store.js";
import { formatPercent, formatMonth } from "./i18n.js";

function h(tag, attrs = {}, ...children) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === null || v === undefined || v === false) continue;
    if (k === "class") el.className = v;
    else if (k === "text") el.textContent = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? "" : v);
  }
  el.append(...children.filter(present));
  return el;
}

export function progressBar(fraction, label, lang) {
  const pct = Math.round(fraction * 100);
  return h("div", { class: "cch-progress" },
    h("div", { class: "cch-progress-label" }, h("span", { text: label }), h("span", { class: "cch-progress-value", text: formatPercent(fraction, lang) })),
    h("div", { class: "cch-progress-track", role: "progressbar", "aria-label": label, "aria-valuemin": "0", "aria-valuemax": "100", "aria-valuenow": String(pct) },
      h("div", { class: "cch-progress-fill", style: `width:${pct}%` })));
}

async function taskStatementIds(loadJSON, blueprintPath) {
  const bp = await loadJSON(`data/${blueprintPath}`);
  return bp.domains.flatMap((d) => d.task_statements.map((t) => t.id));
}

let uid = 0;
function field(labelText, control) {
  const id = `cch-f-${++uid}`;
  control.id = id;
  return h("div", { class: "cch-field" }, h("label", { for: id, text: labelText }), control);
}

/** Certification hub: one card per registry entry, with locally stored, user-declared fields. */
export async function mountCertHub(el, { lang, t, store, loadJSON, langRoot }) {
  const registry = await loadJSON("data/certifications/registry.json");
  el.replaceChildren();
  for (const cert of registry.certifications) {
    const ids = await taskStatementIds(loadJSON, cert.blueprint);
    const card = h("article", { class: "cch-cert-card", "data-cert": cert.id });
    const status = h("p", { class: "cch-save-status", "aria-live": "polite" });

    const render = () => {
      const s = store.get();
      const rec = s.certifications[cert.id] || {};
      const done = ids.filter((id) => s.units[id]?.done).length;
      const base = new URL(cert.path, langRoot).href;

      const sel = h("select", { name: "status" }, ...CERT_STATUSES.map((v) => h("option", { value: v, text: t(`status.${v}`), selected: (rec.status || "not-started") === v })));
      sel.addEventListener("change", () => save("status", sel.value));
      const target = h("input", { type: "date", name: "targetDate", value: rec.targetDate || "" });
      target.addEventListener("change", () => save("targetDate", target.value || null));
      const examDate = h("input", { type: "date", name: "examDate", value: rec.examDate || "" });
      examDate.addEventListener("change", () => save("examDate", examDate.value || null));
      const result = h("select", { name: "result" },
        h("option", { value: "", text: t("hub.result.none"), selected: !rec.result }),
        h("option", { value: "passed", text: t("hub.result.passed"), selected: rec.result === "passed" }),
        h("option", { value: "not-passed", text: t("hub.result.not-passed"), selected: rec.result === "not-passed" }));
      result.addEventListener("change", () => save("result", result.value || null));
      const score = h("input", { type: "number", name: "score", min: "100", max: "1000", step: "1", inputmode: "numeric", value: rec.score ?? "" });
      score.addEventListener("change", () => {
        if (score.value === "") return save("score", null);
        const n = Number(score.value);
        if (!Number.isInteger(n) || n < 100 || n > 1000) { status.textContent = t("hub.score.invalid"); return; }
        save("score", n);
      });

      card.replaceChildren(
        h("header", { class: "cch-cert-head" },
          h("span", { class: "cch-code", text: cert.code }),
          h("span", { class: "cch-badge", text: t(`hub.content.${cert.content_status}`) })),
        h("h3", { class: "cch-cert-name" }, h("a", { href: base, text: cert.name })),
        h("p", { class: "cch-cert-desc", text: lang === "es" ? cert.description_es : cert.description_en }),
        h("p", { class: "cch-meta" }, h("span", { text: `${t("hub.field.version")}: ` }), h("strong", { text: `${cert.guide_version} · ${formatMonth(cert.guide_effective, lang)}` })),
        progressBar(completion(s, "units", ids), `${t("hub.field.progress")} (${done}/${ids.length})`, lang),
        h("div", { class: "cch-fields" },
          field(t("hub.field.status"), sel), field(t("hub.field.target"), target), field(t("hub.field.examDate"), examDate),
          field(t("hub.field.result"), result), field(t("hub.field.score"), score)),
        status,
        h("nav", { class: "cch-cert-links", "aria-label": cert.code },
          ...cert.resources.map((r) => h("a", { href: new URL(r === "overview" ? "" : `${r}/`, base).href, text: t(`res.${r}`) }))));
    };

    const save = (fieldName, value) => {
      store.setCertField(cert.id, fieldName, value);
      status.textContent = t("hub.saved");
    };
    render();
    el.append(card);
  }
}

/** Overall progress for one certification (data-cert="ccar-f"). */
export async function mountProgressSummary(el, { lang, t, store, loadJSON }) {
  const registry = await loadJSON("data/certifications/registry.json");
  const cert = registry.certifications.find((c) => c.id === (el.dataset.cert || "ccar-f"));
  const ids = await taskStatementIds(loadJSON, cert.blueprint);
  const render = (s) => {
    const done = ids.filter((id) => s.units[id]?.done).length;
    el.replaceChildren(
      progressBar(completion(s, "units", ids), t("progress.overall"), lang),
      h("p", { class: "cch-meta", text: t("progress.units", { done, total: ids.length }) }));
  };
  render(store.get());
  store.subscribe(render);
}

/** Blueprint weight bars rendered from blueprint.json (single source of truth for weights). */
export async function mountBlueprintBars(el, { lang, t, loadJSON, langRoot }) {
  const bp = await loadJSON(`data/${el.dataset.cert || "ccar-f"}/blueprint.json`);
  const max = Math.max(...bp.domains.map((d) => d.weight));
  const linkBase = el.dataset.linkBase ? new URL(el.dataset.linkBase, langRoot).href : null;
  el.replaceChildren(h("ol", { class: "cch-weights" }, ...bp.domains.map((d) => {
    const title = lang === "es" ? d.title_es : d.title_en;
    const label = linkBase ? h("a", { href: new URL(`${d.slug}/`, linkBase).href, text: title }) : h("span", { text: title });
    return h("li", { class: "cch-weight", "data-domain": d.id },
      h("span", { class: "cch-weight-num", text: `D${d.number}` }),
      h("span", { class: "cch-weight-label" }, label, h("small", { text: t("blueprint.items", { n: Math.round((d.weight / 100) * bp.exam.items) }) })),
      h("span", { class: "cch-weight-track", "aria-hidden": "true" }, h("span", { class: "cch-weight-fill", style: `width:${(d.weight / max) * 100}%` })),
      h("span", { class: "cch-weight-pct", text: `${d.weight} %`, "aria-label": t("blueprint.weight", { pct: `${d.weight} %` }) }));
  })));
}

/** Export / import / reset controls (Progress page). */
export async function mountProgressTools(el, { t, store }) {
  const msg = h("p", { class: "cch-save-status", "aria-live": "polite" });
  const fileInput = h("input", { type: "file", accept: "application/json,.json", class: "visually-hidden", tabindex: "-1", "aria-label": t("data.import"), "data-testid": "import-file" });
  fileInput.addEventListener("change", async () => {
    const file = fileInput.files?.[0];
    if (!file) return;
    const res = store.importJSON(await file.text());
    msg.textContent = res.ok ? t("data.import.ok") : t("data.import.fail", { errors: res.errors.join("; ") });
    fileInput.value = "";
  });
  const exportBtn = h("button", { type: "button", class: "btn btn-primary", text: t("data.export") });
  exportBtn.addEventListener("click", () => {
    const blob = new Blob([store.exportJSON()], { type: "application/json" });
    const a = h("a", { href: URL.createObjectURL(blob), download: `cch-progress-${new Date().toISOString().slice(0, 10)}.json` });
    document.body.append(a); a.click(); a.remove();
    msg.textContent = t("data.export.done");
  });
  const importBtn = h("button", { type: "button", class: "btn btn-outline-secondary", text: t("data.import") });
  importBtn.addEventListener("click", () => fileInput.click());
  const resetBtn = h("button", { type: "button", class: "btn btn-outline-danger", text: t("data.reset") });
  resetBtn.addEventListener("click", () => {
    if (window.confirm(t("data.reset.confirm"))) { store.reset(); msg.textContent = t("data.reset.done"); }
  });
  el.replaceChildren(h("p", { class: "cch-meta", text: t("progress.local") }), h("div", { class: "cch-actions" }, exportBtn, importBtn, resetBtn, fileInput), msg);
}
