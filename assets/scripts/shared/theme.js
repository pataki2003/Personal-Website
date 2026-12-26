export function initTheme() {
  const root = document.documentElement;
  const toggle = document.getElementById("themeToggle");
  const themeColor = document.querySelector('meta[name="theme-color"]');
  let label = null;
  const getTheme = () => root.dataset.theme === "dark" ? "dark" : "light";

  function refresh() {
    const theme = getTheme();
    if (label && toggle) toggle.setAttribute("aria-label", label(theme));
    if (themeColor) themeColor.content = theme === "dark" ? "#191817" : "#faf9f5";
  }

  toggle?.addEventListener("click", () => {
    root.dataset.theme = getTheme() === "dark" ? "light" : "dark";
    try { localStorage.setItem("theme", getTheme()); } catch { /* Private browsing. */ }
    refresh();
  });
  return { getTheme, setLabelResolver(fn) { label = fn; refresh(); } };
}
