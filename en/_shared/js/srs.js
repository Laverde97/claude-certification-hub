// Simple spaced repetition (Leitner boxes). Deliberately transparent rather than optimal:
// box 1 = review today, then 1, 3, 7 and 14 days. "Again" returns a card to box 1,
// "Good" moves it up one box, "Easy" moves it up two.

export const INTERVAL_DAYS = [0, 1, 3, 7, 14]; // index = box - 1
export const RATINGS = ["again", "good", "easy"];

export function addDays(isoDate, days) {
  const d = new Date(`${isoDate}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + days);
  return d.toISOString().slice(0, 10);
}

export function newCard() {
  return { box: 1, due: null, reviews: 0, lapses: 0 };
}

/** Pure: returns the next state of a card after a rating on `today` (YYYY-MM-DD). */
export function review(card, rating, today) {
  if (!RATINGS.includes(rating)) throw new Error(`Unknown rating ${rating}`);
  const prev = { ...newCard(), ...(card || {}) };
  const max = INTERVAL_DAYS.length;
  const box = rating === "again" ? 1 : Math.min(max, prev.box + (rating === "easy" ? 2 : 1));
  return {
    box,
    due: addDays(today, INTERVAL_DAYS[box - 1]),
    reviews: prev.reviews + 1,
    lapses: prev.lapses + (rating === "again" ? 1 : 0),
    last: today,
  };
}

/** A card with no state, or whose due date has arrived, is due. */
export function isDue(card, today) {
  return !card || !card.due || card.due <= today;
}

export function todayISO(now = new Date()) {
  return new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
}
