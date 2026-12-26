import { translations } from "./data/translations.js";
import { pricingCategories } from "./data/pricing-data.js";

const categorySelect = document.getElementById("pricingCategory");
const taskSelect = document.getElementById("pricingTask");
const result = document.getElementById("pricingResult");

if (categorySelect && taskSelect && result) {
  const language = document.documentElement.lang === "en" ? "en" : "hu";
  const t = (key) => translations[language][`pricing.calculator.${key}`];
  const format = new Intl.NumberFormat(language === "hu" ? "hu-HU" : "en-US");
  const money = (value) => format.format(value).replace(/[\u00a0\u202f]/g, " ");

  function showTask() {
    const category = pricingCategories.find((item) => item.id === categorySelect.value);
    const task = category.tasks.find((item) => item.id === taskSelect.value);
    const heading = document.createElement("h3");
    const description = document.createElement("p");
    const note = document.createElement("p");
    note.className = "estimate-note";

    if (!task) {
      heading.textContent = t("consultation");
      description.textContent = t(`reason.${category.id}`);
      note.textContent = t("consultationNote");
      result.replaceChildren(heading, description, note);
      return;
    }

    const fee = document.createElement("p");
    fee.className = "eyebrow";
    fee.textContent = t("fee");
    heading.textContent = task.amounts
      ? `${task.amounts.map(money).join(t("or"))} Ft ${t("timeBudget")}`
      : `${money(task.min)} – ${money(task.max)} Ft`;
    description.textContent = t(`includes.${task.id}`);
    note.textContent = t("estimateNote");
    result.replaceChildren(fee, heading, description, note);
  }

  function showCategory(preferredTask) {
    const category = pricingCategories.find((item) => item.id === categorySelect.value);
    taskSelect.replaceChildren(
      ...category.tasks.map(({ id }) => new Option(t(`task.${id}`), id)),
      new Option(t("task.complex"), "complex")
    );
    taskSelect.disabled = false;
    if (preferredTask && category.tasks.some(({ id }) => id === preferredTask)) {
      taskSelect.value = preferredTask;
    }
    showTask();
  }

  categorySelect.replaceChildren(
    ...pricingCategories.map(({ id }) => new Option(t(`category.${id}`), id))
  );
  categorySelect.addEventListener("change", () => showCategory());
  taskSelect.addEventListener("change", showTask);
  categorySelect.value = "website";
  showCategory("business-site");
}
