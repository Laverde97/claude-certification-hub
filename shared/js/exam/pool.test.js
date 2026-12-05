import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { officialPool, studyPool } from "./pool.js";

const bank = JSON.parse(readFileSync(new URL("../../data/ccar-f/questions.json", import.meta.url))).questions;

test("no complementary question can reach the official-format simulator", () => {
  const pool = officialPool(bank);
  assert.ok(pool.length > 0);
  assert.equal(pool.filter((q) => q.scope !== "exam-core" || !q.simulator_eligible).length, 0);
  assert.ok(!pool.some((q) => q.question_id === "q-0010"));
});

test("even a mislabelled complementary item is excluded", () => {
  const forged = { ...bank[0], scope: "complementary", simulator_eligible: true };
  assert.equal(officialPool([forged]).length, 0);
});

test("items without a passed eligibility check are excluded", () => {
  const unchecked = { ...bank[0], metadata_log: [{ checks: { automated: "pending", agent: "pending" } }] };
  assert.equal(officialPool([unchecked]).length, 0);
});

test("advanced study mode can include complementary questions", () => {
  assert.ok(studyPool(bank, { includeComplementary: true }).some((q) => q.scope === "complementary"));
  assert.ok(!studyPool(bank).some((q) => q.scope === "complementary"));
});
