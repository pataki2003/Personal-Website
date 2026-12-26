// The selectors are ordinary case-study links until this module enhances them.
const stage = document.querySelector(".feature-stage");
const panels = Array.from(stage.querySelectorAll(".feature"));
const announce = document.querySelector("[data-project-announcement]");
let current = 0;
const choices = Array.from(document.querySelectorAll("[data-show]"), (link, index) => {
  const button = document.createElement("button");
  button.type = "button";
  button.className = link.className;
  button.setAttribute("aria-controls", panels[index].id);
  button.setAttribute("aria-pressed", String(current === index));
  button.append(...link.childNodes);
  link.replaceWith(button);
  button.addEventListener("click", () => select(index));
  button.addEventListener("keydown", event => {
    const next = {
      ArrowRight: index + 1,
      ArrowLeft: index - 1,
      Home: 0,
      End: panels.length - 1
    }[event.key];
    if (typeof next !== "number") return;
    event.preventDefault();
    select(next);
    choices[current].focus({preventScroll:true});
  });
  return button;
});

function select(index) {
  const next = (index + panels.length) % panels.length;
  if (next === current) return;
  stage.style.setProperty("--direction", index < current ? "-1" : "1");
  current = next;
  panels.forEach((panel, i) => {
    const active = i === current;
    panel.classList.toggle("is-active", active);
    panel.inert = !active;
    panel.setAttribute("aria-hidden", String(!active));
    choices[i].classList.toggle("is-active", active);
    choices[i].setAttribute("aria-pressed", String(active));
  });
  const caption = panels[current].querySelector(".feature-description");
  announce.textContent = Array.from(caption.firstElementChild.children, el => el.textContent).join(". ");
}

let start = null;
let swipeTime = -Infinity;
stage.addEventListener("pointerdown", event => {
  start = event.isPrimary && event.pointerType !== "mouse" ? event : null;
});
stage.addEventListener("pointercancel", () => { start = null; });
stage.addEventListener("pointerup", event => {
  if (start?.pointerId !== event.pointerId) return;
  const dx = event.clientX - start.clientX;
  const dy = event.clientY - start.clientY;
  start = null;
  if (Math.abs(dx) < 44 || Math.abs(dx) < Math.abs(dy) * 1.4) return;
  swipeTime = event.timeStamp;
  select(current + (dx < 0 ? 1 : -1));
});
// Touch browsers may dispatch a synthetic tap after the horizontal gesture.
stage.addEventListener("click", event => {
  if (event.detail && event.timeStamp - swipeTime < 350) event.preventDefault();
});
