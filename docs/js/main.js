const find = (selector) => document.querySelector(selector);
const themeButton = find("#theme-toggle");
const menu = find("#menu-toggle");
const nav = find("#nav-links");
const header = find("header");
const topButton = find("#back-top");

const setTheme = (theme) => {
  document.documentElement.dataset.theme = theme;
  themeButton.setAttribute("aria-pressed", String(theme === "dark"));
  try { localStorage.setItem("doji-theme", theme); } catch { /* Storage can be disabled. */ }
};

try {
  const saved = localStorage.getItem("doji-theme");
  if (saved === "light" || saved === "dark") setTheme(saved);
} catch { /* The default theme is already applied. */ }
themeButton.addEventListener("click", () => setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark"));

const toggleMenu = (open) => {
  nav.classList.toggle("open", open);
  menu.setAttribute("aria-expanded", String(open));
};
menu.addEventListener("click", () => toggleMenu(!nav.classList.contains("open")));
nav.querySelectorAll("a").forEach((link) => link.addEventListener("click", () => toggleMenu(false)));

const syncScroll = () => {
  header.classList.toggle("scrolled", window.scrollY >= 60);
  topButton.hidden = window.scrollY < 300;
};
window.addEventListener("scroll", syncScroll, { passive: true });
topButton.addEventListener("click", () => window.scrollTo({ top: 0 }));
syncScroll();

if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(({ target, isIntersecting }) => {
      if (isIntersecting) {
        target.classList.add("visible");
        observer.unobserve(target);
      }
    });
  }, { threshold: 0.2 });
  document.querySelectorAll("[data-reveal]").forEach((section) => {
    section.classList.add("reveal");
    observer.observe(section);
  });
}

const grid = find("#project-grid");
const status = find("#project-status");
const retry = find("#retry");
const escape = (value = "") => String(value).replace(/[&<>"']/g, (char) => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
})[char]);

const renderProjects = ({ state, projects = [] }) => {
  retry.hidden = state !== "error";
  grid.setAttribute("aria-busy", String(state === "loading"));
  grid.replaceChildren();
  status.textContent = {
    loading: "프로젝트를 불러오는 중입니다…",
    success: "",
    error: "프로젝트를 불러올 수 없습니다.",
    empty: "표시할 프로젝트가 없습니다.",
  }[state];
  if (state === "success") {
    grid.innerHTML = projects.map(({ name, description, language }) => `
      <article>
        <h3><a href="https://github.com/doji-kr/${encodeURIComponent(name)}">${escape(name)}</a></h3>
        ${description ? `<p>${escape(description)}</p>` : ""}
        ${language ? `<small>${escape(language)}</small>` : ""}
      </article>`).join("");
  }
};

const loadProjects = async () => {
  renderProjects({ state: "loading" });
  try {
    const result = await fetch("https://api.github.com/users/doji-kr/repos?sort=updated&per_page=30");
    if (!result.ok) throw new Error(String(result.status));
    const entries = await result.json();
    const projects = entries.filter(({ fork, archived }) => !fork && !archived).slice(0, 6);
    renderProjects({ state: projects.length ? "success" : "empty", projects });
  } catch {
    renderProjects({ state: "error" });
  }
};
retry.addEventListener("click", loadProjects);
void loadProjects();

const form = find("#contact-form");
const validate = (field) => {
  const detail = !field.value.trim() ? "내용을 입력해 주세요."
    : field.validity.typeMismatch ? "이메일 주소 형식을 확인해 주세요." : "";
  field.setAttribute("aria-invalid", String(Boolean(detail)));
  find(`#${field.id}-error`).textContent = detail;
  return !detail;
};
const inputs = [...form.querySelectorAll("input, textarea")];
inputs.forEach((field) => field.addEventListener("input", () => {
  validate(field);
  find("#contact-status").textContent = "";
}));
form.addEventListener("submit", (event) => {
  event.preventDefault();
  const invalid = inputs.filter((field) => !validate(field));
  if (invalid.length) {
    invalid[0].focus();
    return;
  }
  find("#contact-status").textContent = "입력을 확인했습니다. 공개 문의는 GitHub에서 남겨 주세요.";
});
