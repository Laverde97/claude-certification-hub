// Question pools. The official-format simulator may only draw from exam-core questions that
// are explicitly simulator_eligible and whose latest scope classification has passed its
// eligibility checks. Complementary questions stay available in study mode.

function eligibilityConfirmed(q) {
  const last = q.metadata_log?.[q.metadata_log.length - 1];
  return Boolean(last) && last.checks?.automated === "pass";
}

/** Pool for the official-format simulator (not built yet). Never contains complementary items. */
export function officialPool(questions) {
  return questions.filter((q) => q.scope === "exam-core" && q.simulator_eligible === true && eligibilityConfirmed(q));
}

/** Pool for study modes; `includeComplementary` enables the advanced study mode. */
export function studyPool(questions, { includeComplementary = false } = {}) {
  return questions.filter((q) => includeComplementary || q.scope === "exam-core");
}
