// Search and category filters work on generated HTML without a framework.
const search = document.querySelector("#search");
const cards = [...document.querySelectorAll(".card[data-category]")];
const tags = [...document.querySelectorAll("[data-filter]")];
let category = "";
function filterCards() {
  const q = (search?.value || "").trim().toLowerCase();
  let count = 0;
  cards.forEach(card => {
    const visible = (!category || card.dataset.category === category) && card.textContent.toLowerCase().includes(q);
    card.hidden = !visible;
    if (visible) count++;
  });
  const empty = document.querySelector("#empty");
  if (empty) empty.hidden = count > 0;
  tags.forEach(tag => {
    const active = tag.dataset.filter === category;
    tag.classList.toggle("active", active);
    tag.setAttribute("aria-pressed", String(active));
  });
}
search?.addEventListener("input", filterCards);
tags.forEach(tag => tag.addEventListener("click", () => {
  category = tag.dataset.filter;
  filterCards();
}));
filterCards();
const calculator = document.querySelector("#compound");
calculator?.addEventListener("input", () => {
  const form = new FormData(calculator);
  const principal = Number(form.get("principal"));
  const rate = Number(form.get("rate"));
  const years = Number(form.get("years"));
  const output = calculator.querySelector("output");
  if (!calculator.checkValidity() || !Number.isFinite(principal * (1 + rate / 100) ** years)) {
    output.textContent = "请输入有效数值。";
    return;
  }
  output.textContent = "期末估算 " + (principal * (1 + rate / 100) ** years).toLocaleString("zh-CN", {maximumFractionDigits: 2});
});
document.querySelector("#compound")?.dispatchEvent(new Event("input"));
document.querySelectorAll("[data-checklist]").forEach(box => {
  const key = "journal-checklist:" + box.dataset.checklist;
  const inputs = [...box.querySelectorAll("input[type=checkbox]")];
  try {
    const saved = JSON.parse(localStorage.getItem(key) || "[]");
    inputs.forEach(input => { input.checked = saved.includes(input.value); });
  } catch (_) {}
  box.addEventListener("change", () => {
    try { localStorage.setItem(key, JSON.stringify(inputs.filter(i => i.checked).map(i => i.value))); } catch (_) {}
  });
});
