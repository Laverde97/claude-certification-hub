// Browser-local, language-independent progress store (localStorage key `cch.v1`).
// Every record is keyed by canonical identifiers (ccar-f, ts-1.1, lab-01, q-0001 …),
// never by URL or language, so progress made in Spanish is the same progress in English.
// Mirrors schemas/progress.schema.json.

export const STORAGE_KEY = "cch.v1";
export const SCHEMA_VERSION = 1;
export const CERT_STATUSES = ["not-started", "in-progress", "ready-for-review", "exam-scheduled", "passed", "not-passed"];
const COLLECTIONS = ["units", "objectives", "labs", "questions", "flashcards", "bookmarks", "studyPlan", "attempts"];
const DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
// Keys that must never be stored (defence in depth: the UI never asks for them).
const FORBIDDEN_KEY_RE = /(api[_-]?key|token|secret|password|credential)/i;

export function emptyState() {
  const s = { schemaVersion: SCHEMA_VERSION, updatedAt: null, prefs: {}, certifications: {}, studyLog: [] };
  for (const c of COLLECTIONS) s[c] = {};
  return s;
}

function isPlainObject(v) {
  return v !== null && typeof v === "object" && !Array.isArray(v);
}

function findForbiddenKeys(value, path = "") {
  const hits = [];
  if (isPlainObject(value)) {
    for (const [k, v] of Object.entries(value)) {
      const p = path ? `${path}.${k}` : k;
      if (FORBIDDEN_KEY_RE.test(k)) hits.push(p);
      hits.push(...findForbiddenKeys(v, p));
    }
  } else if (Array.isArray(value)) {
    value.forEach((v, i) => hits.push(...findForbiddenKeys(v, `${path}[${i}]`)));
  }
  return hits;
}

/** Returns a list of human-readable validation errors (empty list = valid). */
export function validateState(s) {
  const errors = [];
  if (!isPlainObject(s)) return ["state must be an object"];
  if (s.schemaVersion !== SCHEMA_VERSION) errors.push(`schemaVersion must be ${SCHEMA_VERSION}`);
  if (!isPlainObject(s.prefs)) errors.push("prefs must be an object");
  else {
    if (s.prefs.lang !== undefined && !["en", "es"].includes(s.prefs.lang)) errors.push("prefs.lang must be en or es");
  }
  if (!isPlainObject(s.certifications)) errors.push("certifications must be an object");
  else {
    for (const [id, c] of Object.entries(s.certifications)) {
      if (!isPlainObject(c)) { errors.push(`certifications.${id} must be an object`); continue; }
      if (c.status !== undefined && !CERT_STATUSES.includes(c.status)) errors.push(`certifications.${id}.status invalid`);
      for (const f of ["targetDate", "examDate"]) {
        if (c[f] != null && !DATE_RE.test(c[f])) errors.push(`certifications.${id}.${f} must be YYYY-MM-DD`);
      }
      if (c.result != null && !["passed", "not-passed"].includes(c.result)) errors.push(`certifications.${id}.result invalid`);
      if (c.score != null && !(Number.isInteger(c.score) && c.score >= 100 && c.score <= 1000)) {
        errors.push(`certifications.${id}.score must be an integer between 100 and 1000`);
      }
    }
  }
  for (const c of COLLECTIONS) if (!isPlainObject(s[c])) errors.push(`${c} must be an object`);
  if (!Array.isArray(s.studyLog)) errors.push("studyLog must be an array");
  for (const p of findForbiddenKeys(s)) errors.push(`forbidden sensitive key: ${p}`);
  return errors;
}

/** Upgrade older or partial snapshots to the current schema (no-op for v1). */
export function migrate(raw) {
  if (!isPlainObject(raw)) return emptyState();
  const base = emptyState();
  if (raw.schemaVersion === undefined || raw.schemaVersion === SCHEMA_VERSION) {
    const merged = { ...base, ...raw, schemaVersion: SCHEMA_VERSION };
    merged.prefs = { ...base.prefs, ...(isPlainObject(raw.prefs) ? raw.prefs : {}) };
    return merged;
  }
  throw new Error(`Unsupported progress schema version ${raw.schemaVersion}`);
}

function memoryStorage() {
  const m = new Map();
  return { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)), removeItem: (k) => m.delete(k) };
}

export function safeStorage() {
  try {
    const ls = globalThis.localStorage;
    const probe = "__cch_probe__";
    ls.setItem(probe, "1");
    ls.removeItem(probe);
    return { storage: ls, persistent: true };
  } catch {
    return { storage: memoryStorage(), persistent: false };
  }
}

export function createStore({ storage = memoryStorage(), key = STORAGE_KEY, now = () => new Date().toISOString() } = {}) {
  const listeners = new Set();
  let recovered = null;

  function load() {
    const raw = storage.getItem(key);
    if (raw == null) return emptyState();
    try {
      const state = migrate(JSON.parse(raw));
      const errors = validateState(state);
      if (errors.length) throw new Error(errors.join("; "));
      return state;
    } catch (err) {
      // Never silently discard: keep the unreadable snapshot so it can be recovered manually.
      const backupKey = `${key}.corrupt.${Date.now()}`;
      try { storage.setItem(backupKey, raw); } catch { /* storage full: nothing else to do */ }
      recovered = { backupKey, reason: String(err.message || err) };
      return emptyState();
    }
  }

  let state = load();

  function persist() {
    state.updatedAt = now();
    storage.setItem(key, JSON.stringify(state));
    for (const fn of listeners) fn(state);
  }

  return {
    get: () => structuredClone(state),
    recovered: () => recovered,
    subscribe(fn) { listeners.add(fn); return () => listeners.delete(fn); },
    /** Re-read from storage (used when another tab or language page changed it). */
    reload() { state = load(); for (const fn of listeners) fn(state); },
    update(mutator) {
      const draft = structuredClone(state);
      mutator(draft);
      const errors = validateState(draft);
      if (errors.length) throw new Error(`Invalid progress update: ${errors.join("; ")}`);
      state = draft;
      persist();
      return structuredClone(state);
    },
    setPref(name, value) { return this.update((s) => { s.prefs[name] = value; }); },
    setCertField(certId, field, value) {
      return this.update((s) => {
        s.certifications[certId] = { ...(s.certifications[certId] || {}), [field]: value };
      });
    },
    setDone(collection, id, done = true) {
      if (!COLLECTIONS.includes(collection)) throw new Error(`Unknown collection ${collection}`);
      return this.update((s) => {
        if (done) s[collection][id] = { ...(s[collection][id] || {}), done: true, at: now() };
        else delete s[collection][id];
      });
    },
    exportJSON() {
      return JSON.stringify({ app: "claude-certification-hub", exportedAt: now(), data: state }, null, 2);
    },
    /** Import an export file. Returns { ok, errors }. The current state is untouched on failure. */
    importJSON(text) {
      let parsed;
      try { parsed = JSON.parse(text); } catch { return { ok: false, errors: ["file is not valid JSON"] }; }
      const payload = isPlainObject(parsed) && parsed.app === "claude-certification-hub" ? parsed.data : parsed;
      let candidate;
      try { candidate = migrate(payload); } catch (e) { return { ok: false, errors: [String(e.message)] }; }
      const errors = validateState(candidate);
      if (errors.length) return { ok: false, errors };
      state = candidate;
      persist();
      return { ok: true, errors: [] };
    },
    reset() {
      const prefs = state.prefs; // keep language/UI preferences; drop learning data
      state = emptyState();
      state.prefs = prefs;
      persist();
    },
  };
}

/** Share of `ids` marked done in `collection` (0–1). */
export function completion(state, collection, ids) {
  if (!ids.length) return 0;
  const done = ids.filter((id) => state[collection]?.[id]?.done).length;
  return done / ids.length;
}
