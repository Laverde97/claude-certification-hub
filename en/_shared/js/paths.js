// Pure URL helpers for the bilingual /en/ ↔ /es/ architecture.
// No DOM access here so the logic is unit-testable with `node --test`.

export const LANGS = ["en", "es"];
export const DEFAULT_LANG = "en";

/**
 * Split a page URL into site root, language and page path relative to the language root.
 * `langRootHref` is the absolute URL of the current language root (computed in the
 * browser from Quarto's `quarto:offset` meta tag), so it works on localhost and under
 * the GitHub Pages repository subpath alike.
 */
export function splitLocation(pageHref, langRootHref) {
  const page = new URL(pageHref);
  const langRoot = new URL(langRootHref);
  const m = langRoot.pathname.match(/^(.*\/)(en|es)\/$/);
  if (!m) throw new Error(`Language root must end with /en/ or /es/: ${langRoot.pathname}`);
  const [, sitePath, lang] = m;
  if (!page.pathname.startsWith(langRoot.pathname)) {
    throw new Error(`Page ${page.pathname} is outside language root ${langRoot.pathname}`);
  }
  let rel = page.pathname.slice(langRoot.pathname.length);
  if (rel === "" || rel.endsWith("/")) rel += "index.html";
  return { origin: page.origin, sitePath, lang, rel, hash: page.hash, search: page.search };
}

/** Nearest existing page for `rel` in `pages` (a Set of relative paths): itself, then ancestor index pages. */
export function nearestExisting(rel, pages) {
  if (!pages || pages.has(rel)) return rel;
  const parts = rel.split("/");
  parts.pop();
  while (parts.length > 0) {
    const candidate = [...parts, "index.html"].join("/");
    if (pages.has(candidate)) return candidate;
    parts.pop();
  }
  return "index.html";
}

/**
 * URL of the equivalent page in `targetLang`. Keeps the anchor (section IDs are identical
 * in both trees) unless we had to fall back to an ancestor page.
 */
export function switchTarget(pageHref, langRootHref, targetLang, pagesByLang = null) {
  if (!LANGS.includes(targetLang)) throw new Error(`Unknown language ${targetLang}`);
  const loc = splitLocation(pageHref, langRootHref);
  const pages = pagesByLang ? new Set(pagesByLang[targetLang] || []) : null;
  const rel = nearestExisting(loc.rel, pages);
  const keepHash = rel === loc.rel;
  const relUrl = rel === "index.html" ? "" : rel.replace(/(^|\/)index\.html$/, "$1");
  return `${loc.origin}${loc.sitePath}${targetLang}/${relUrl}${keepHash ? loc.search + loc.hash : ""}`;
}
