// Pure rules for learning-unit progress. Four separate dimensions — reading a unit is not
// mastering it:
//   studied    sections marked as studied + objectives self-assessed   objectives["<u>:sec:<id>"], ["<u>:obj:<id>"]
//   exercises  graded exercises marked as completed                     objectives["<u>:ex:<id>"]
//   knowledge  practice questions correct on the last attempt           questions["q-…"].correct
//   competence integrative-activity criteria self-assessed as met       objectives["<u>:comp:<id>"]
// units["<u>"] records { done: studied complete, mastered: all four dimensions met }.
// Keys are language-independent, so progress made in Spanish is the same progress in English.

export const sectionKey = (unitId, sectionId) => `${unitId}:sec:${sectionId}`;
export const objectiveKey = (unitId, objId) => `${unitId}:obj:${objId}`;
export const exerciseKey = (unitId, exId) => `${unitId}:ex:${exId}`;
export const competenceKey = (unitId, critId) => `${unitId}:comp:${critId}`;

function dim(done, total) {
  return { done, total, fraction: total ? done / total : 0, complete: total > 0 && done === total };
}

/**
 * @param state       store state
 * @param unit        unit definition (shared/data/ccar-f/units/<id>.json)
 * @param questionIds ids of the unit's practice questions (default: none known)
 */
export function unitStatus(state, unit, questionIds = []) {
  const done = (k) => Boolean(state.objectives?.[k]?.done);
  const sections = unit.sections.map((s) => ({ id: s.id, done: done(sectionKey(unit.id, s.id)) }));
  const objectives = unit.objectives.map((o) => ({ id: o.id, done: done(objectiveKey(unit.id, o.id)) }));
  const exercises = (unit.exercises || []).map((e) => ({ id: e.id, done: done(exerciseKey(unit.id, e.id)) }));
  const criteria = (unit.competence?.criteria || []).map((c) => ({ id: c.id, done: done(competenceKey(unit.id, c.id)) }));
  const answered = questionIds.filter((id) => state.questions?.[id]);
  const correct = questionIds.filter((id) => state.questions?.[id]?.correct).length;

  const studiedDone = sections.filter((s) => s.done).length + objectives.filter((o) => o.done).length;
  const studied = dim(studiedDone, sections.length + objectives.length);
  const exercisesDim = dim(exercises.filter((e) => e.done).length, exercises.length);
  const threshold = unit.mastery?.knowledge_threshold ?? 0.8;
  const knowledge = {
    ...dim(correct, questionIds.length),
    answered: answered.length,
    threshold,
    met: questionIds.length > 0 && correct / questionIds.length >= threshold,
  };
  const competence = dim(criteria.filter((c) => c.done).length, criteria.length);
  const mastered = studied.complete && exercisesDim.complete && knowledge.met && competence.complete;
  return {
    sections, objectives, exercises, criteria,
    studied, exercisesDim, knowledge, competence, mastered,
    // Back-compat aliases (Phase 1–2 callers): "complete" means content studied, not mastered.
    fraction: studied.fraction, complete: studied.complete,
  };
}

/** Keep units[unit.id] consistent with the four dimensions. Returns true if it changed. */
export function syncUnitCompletion(store, unit, questionIds = []) {
  const s = store.get();
  const st = unitStatus(s, unit, questionIds);
  const rec = s.units[unit.id];
  const want = st.studied.complete ? { done: true, mastered: st.mastered } : null;
  const have = rec?.done ? { done: true, mastered: Boolean(rec.mastered) } : null;
  if (JSON.stringify(want) === JSON.stringify(have)) return false;
  store.update((draft) => {
    if (want) draft.units[unit.id] = { ...(draft.units[unit.id] || {}), ...want, at: new Date().toISOString() };
    else delete draft.units[unit.id];
  });
  return true;
}
