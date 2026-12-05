import { test } from "node:test";
import assert from "node:assert/strict";
import { grade, shuffle, seedFrom } from "./exam/grader.js";
import { review, isDue, addDays, newCard } from "./srs.js";
import { unitStatus, syncUnitCompletion, sectionKey, objectiveKey } from "./unit.js";
import { createStore } from "./store.js";

const single = { correct_option_ids: ["b"], selection_count: 1 };
const multi = { correct_option_ids: ["a", "c"], selection_count: 2 };

test("single-response grading", () => {
  assert.equal(grade(single, ["b"]).correct, true);
  assert.deepEqual(grade(single, ["a"]), { correct: false, missed: ["b"], extra: ["a"], expected: 1 });
});

test("multiple-response grading is exact-set and order independent", () => {
  assert.equal(grade(multi, ["c", "a"]).correct, true);
  assert.equal(grade(multi, ["a"]).correct, false);
  assert.equal(grade(multi, ["a", "c", "d"]).correct, false);
});

test("shuffle is deterministic per seed, a permutation, and does not change grading", () => {
  const ids = ["a", "b", "c", "d", "e"];
  const s1 = shuffle(ids, seedFrom("q-0003:0"));
  assert.deepEqual(s1, shuffle(ids, seedFrom("q-0003:0")));
  assert.deepEqual([...s1].sort(), ids);
  const perms = new Set([0, 1, 2, 3, 4, 5].map((n) => shuffle(ids, seedFrom(`q-0003:${n}`)).join("")));
  assert.ok(perms.size > 1, "different seeds should give different orders");
  assert.equal(grade(multi, s1.filter((x) => x === "a" || x === "c")).correct, true);
});

test("Leitner scheduling", () => {
  const today = "2026-11-25";
  let c = review(newCard(), "good", today);
  assert.deepEqual([c.box, c.due], [2, "2026-11-26"]);
  c = review(c, "easy", "2026-11-26");
  assert.deepEqual([c.box, c.due], [4, "2026-12-03"]);
  c = review(c, "again", "2026-12-03");
  assert.deepEqual([c.box, c.due, c.lapses], [1, "2026-12-03", 1]);
  c = review({ box: 5, due: today, reviews: 9, lapses: 0 }, "easy", today);
  assert.equal(c.box, 5);
  assert.equal(isDue(c, today), false);
  assert.equal(isDue(null, today), true);
  assert.equal(addDays("2026-12-31", 1), "2027-01-01");
  assert.throws(() => review(newCard(), "maybe", today));
});

test("unit completes only when every section and objective is done, in any language", () => {
  const unit = { id: "ts-1.1", sections: [{ id: "a" }, { id: "b" }], objectives: [{ id: "o1" }] };
  const store = createStore();
  store.setDone("objectives", sectionKey("ts-1.1", "a"));
  store.setDone("objectives", sectionKey("ts-1.1", "b"));
  assert.equal(syncUnitCompletion(store, unit), false);
  assert.equal(unitStatus(store.get(), unit).fraction, 2 / 3);
  store.setDone("objectives", objectiveKey("ts-1.1", "o1"));
  assert.equal(syncUnitCompletion(store, unit), true);
  assert.equal(store.get().units["ts-1.1"].done, true);
  store.setDone("objectives", sectionKey("ts-1.1", "a"), false);
  syncUnitCompletion(store, unit);
  assert.equal(store.get().units["ts-1.1"], undefined);
});

import { exerciseKey, competenceKey } from "./unit.js";

test("four learning dimensions: studying is not mastering", () => {
  const unit = {
    id: "ts-9.9", sections: [{ id: "a" }], objectives: [{ id: "o1" }],
    exercises: [{ id: "ex-basic-1" }], competence: { criteria: [{ id: "c-x" }] }, mastery: { knowledge_threshold: 0.8 },
  };
  const qids = ["q-1", "q-2", "q-3", "q-4", "q-5"];
  const store = createStore();
  store.setDone("objectives", sectionKey(unit.id, "a"));
  store.setDone("objectives", objectiveKey(unit.id, "o1"));
  syncUnitCompletion(store, unit, qids);
  let st = unitStatus(store.get(), unit, qids);
  assert.equal(st.studied.complete, true);
  assert.equal(st.mastered, false);
  assert.deepEqual(store.get().units[unit.id].mastered, false);
  store.setDone("objectives", exerciseKey(unit.id, "ex-basic-1"));
  store.setDone("objectives", competenceKey(unit.id, "c-x"));
  store.update((s) => { for (const q of qids.slice(0, 3)) s.questions[q] = { correct: true }; });
  st = unitStatus(store.get(), unit, qids);
  assert.equal(st.knowledge.met, false, "3/5 = 60 % is below the 80 % threshold");
  store.update((s) => { s.questions["q-4"] = { correct: true }; });
  st = unitStatus(store.get(), unit, qids);
  assert.equal(st.knowledge.met, true);
  assert.equal(st.mastered, true);
  syncUnitCompletion(store, unit, qids);
  assert.equal(store.get().units[unit.id].mastered, true);
});
