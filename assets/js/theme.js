// Light/dark toggle. Dark is the default; a light choice is remembered in localStorage.
// The initial theme is applied by an inline script in <head> to avoid a flash.

const root = document.documentElement;
const toggle = document.getElementById("theme-toggle");
const label = toggle.querySelector(".theme-toggle-label");
const themeColor = document.querySelector('meta[name="theme-color"]');

function render() {
  const light = root.dataset.theme === "light";
  label.textContent = light ? "Dark mode" : "Light mode";
  toggle.setAttribute("aria-label", light ? "Switch to dark mode" : "Switch to light mode");
  themeColor?.setAttribute("content", light ? "#f2f3f4" : "#1b1e21");
}

toggle.addEventListener("click", () => {
  root.dataset.theme = root.dataset.theme === "light" ? "dark" : "light";
  try {
    localStorage.setItem("theme", root.dataset.theme);
  } catch {
    // Storage blocked (private mode etc.): the toggle still works for this page view.
  }
  render();
});

toggle.hidden = false;
render();
