// Pure grading and shuffling utilities shared by practice sets and (Phase 4) the simulator.
// Options are identified by stable ids, so display order never affects grading.

/** Exact-set grading: correct only if the selected ids equal the correct ids. */
export function grade(question, selectedIds) {
  const correct = new Set(question.correct_option_ids);
  const selected = new Set(selectedIds);
  const missed = [...correct].filter((id) => !selected.has(id));
  const extra = [...selected].filter((id) => !correct.has(id));
  return { correct: missed.length === 0 && extra.length === 0, missed, extra, expected: question.selection_count };
}

/** Deterministic 32-bit PRNG (mulberry32). */
export function prng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Stable numeric seed from a string (FNV-1a). */
export function seedFrom(text) {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h;
}

/** Fisher–Yates shuffle with a seed; returns a new array. */
export function shuffle(items, seed) {
  const out = [...items];
  const rand = prng(seed);
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}
