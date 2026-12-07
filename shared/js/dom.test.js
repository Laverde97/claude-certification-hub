import { test } from "node:test";
import assert from "node:assert/strict";
import { present, setChildren } from "./dom.js";

test("only null, undefined and false are absent children", () => {
  for (const absent of [null, undefined, false]) assert.equal(present(absent), false);
  for (const kept of [0, "", "null", "undefined", true, {}]) assert.equal(present(kept), true);
});

test("setChildren passes on the present children in order", () => {
  let got;
  setChildren({ replaceChildren: (...c) => { got = c; } }, "a", null, 0, undefined, "", false, "null");
  assert.deepEqual(got, ["a", 0, "", "null"]);
});
