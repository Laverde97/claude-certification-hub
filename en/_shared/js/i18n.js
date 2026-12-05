// Interface strings live in shared/data/i18n/{en,es}.json — one key set, two languages.
// Components call t("key", {var}) and never hard-code user-facing text.

export function createTranslator(dict, fallback = {}) {
  return function t(key, vars = {}) {
    const template = dict[key] ?? fallback[key];
    if (template === undefined) {
      console.warn(`[cch] missing i18n key: ${key}`);
      return key;
    }
    return template.replace(/\{(\w+)\}/g, (_, name) => (name in vars ? String(vars[name]) : `{${name}}`));
  };
}

export function formatDate(iso, lang) {
  if (!iso) return "";
  const d = new Date(`${iso}T00:00:00`);
  return new Intl.DateTimeFormat(lang === "es" ? "es-CO" : "en-US", { year: "numeric", month: "short", day: "numeric" }).format(d);
}

export function formatPercent(fraction, lang) {
  return new Intl.NumberFormat(lang === "es" ? "es-CO" : "en-US", { style: "percent", maximumFractionDigits: 0 }).format(fraction);
}

/** "2026-11" → "November 2026" / "noviembre de 2026". */
export function formatMonth(yyyymm, lang) {
  const [y, m] = yyyymm.split("-").map(Number);
  return new Intl.DateTimeFormat(lang === "es" ? "es-CO" : "en-US", { year: "numeric", month: "long", timeZone: "UTC" }).format(new Date(Date.UTC(y, m - 1, 1)));
}
