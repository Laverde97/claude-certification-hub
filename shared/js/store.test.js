import { test } from "node:test";
import assert from "node:assert/strict";
import { createStore, emptyState, validateState, completion, STORAGE_KEY } from "./store.js";

function mem() {
  const m = new Map();
  return { getItem: (k) => (m.has(k) ? m.get(k) : null), setItem: (k, v) => m.set(k, String(v)), removeItem: (k) => m.delete(k), _m: m };
}

test("empty state is valid", () => {
  assert.deepEqual(validateState(emptyState()), []);
});

test("progress persists across store instances (e.g. EN page then ES page)", () => {
  const storage = mem();
  const en = createStore({ storage });
  en.setDone("units", "ts-1.1");
  en.setCertField("ccar-f", "status", "in-progress");
  const es = createStore({ storage });
  assert.equal(es.get().units["ts-1.1"].done, true);
  assert.equal(es.get().certifications["ccar-f"].status, "in-progress");
});

test("invalid updates are rejected and state is unchanged", () => {
  const s = createStore({ storage: mem() });
  assert.throws(() => s.setCertField("ccar-f", "score", 1200));
  assert.throws(() => s.setCertField("ccar-f", "status", "done"));
  assert.equal(s.get().certifications["ccar-f"], undefined);
});

test("export → import round trip", () => {
  const a = createStore({ storage: mem() });
  a.setDone("labs", "lab-01");
  const b = createStore({ storage: mem() });
  const res = b.importJSON(a.exportJSON());
  assert.equal(res.ok, true);
  assert.equal(b.get().labs["lab-01"].done, true);
});

test("import rejects malformed or sensitive payloads without touching state", () => {
  const s = createStore({ storage: mem() });
  s.setDone("units", "ts-2.1");
  assert.equal(s.importJSON("{not json").ok, false);
  const bad = emptyState();
  bad.prefs.apiKey = "sk-should-never-be-stored";
  const r = s.importJSON(JSON.stringify(bad));
  assert.equal(r.ok, false);
  assert.match(r.errors.join(), /forbidden sensitive key/);
  assert.equal(s.get().units["ts-2.1"].done, true);
});

test("corrupted storage is backed up, not silently discarded", () => {
  const storage = mem();
  storage.setItem(STORAGE_KEY, "{corrupt");
  const s = createStore({ storage });
  const rec = s.recovered();
  assert.ok(rec);
  assert.equal(storage.getItem(rec.backupKey), "{corrupt");
  assert.deepEqual(validateState(s.get()), []);
});

test("reset keeps preferences but clears learning data", () => {
  const s = createStore({ storage: mem() });
  s.setPref("lang", "es");
  s.setDone("units", "ts-1.1");
  s.reset();
  assert.equal(s.get().prefs.lang, "es");
  assert.deepEqual(s.get().units, {});
});

test("completion ratio", () => {
  const st = emptyState();
  st.units["ts-1.1"] = { done: true };
  assert.equal(completion(st, "units", ["ts-1.1", "ts-1.2"]), 0.5);
  assert.equal(completion(st, "units", []), 0);
});
