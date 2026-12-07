// Native replaceChildren()/append() turn null, undefined and false into visible text nodes
// ("null"). Optional children must be filtered first; 0 and "" are legitimate content.
export const present = (child) => child !== null && child !== undefined && child !== false;

export function setChildren(el, ...children) {
  el.replaceChildren(...children.filter(present));
}
