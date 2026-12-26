// The translated HTML and links work without JavaScript. Only dynamic labels
// (forms, the estimator and buttons) need the client-side dictionaries.
export function initI18n({ translations }) {
  const language = document.documentElement.lang === "en" ? "en" : "hu";
  try { localStorage.setItem("language", language); } catch { /* Optional preference */ }
  return {
    t: key => translations[language][key] ?? translations.en[key] ?? key
  };
}
