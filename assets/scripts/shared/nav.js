export function initMobileNav({ getToggleLabel }) {
  const toggle = document.getElementById("navToggle");
  const menu = document.getElementById("mobileNavOverlay");
  const close = document.getElementById("mobileNavClose");
  if (!menu || !toggle) return;

  function syncToggleLabel() {
    toggle.setAttribute("aria-expanded", String(menu.open));
    toggle.setAttribute("aria-label", getToggleLabel(menu.open));
  }

  toggle.addEventListener("click", () => {
    menu.showModal();
    syncToggleLabel();
  });
  menu.addEventListener("close", syncToggleLabel);
  close.addEventListener("click", () => menu.close());
  menu.querySelectorAll("a").forEach(a => a.addEventListener("click", () => menu.close()));
  window.matchMedia("(min-width: 1025px)").addEventListener("change", e => {
    if (e.matches && menu.open) menu.close();
  });
  syncToggleLabel();
  return { syncToggleLabel };
}
