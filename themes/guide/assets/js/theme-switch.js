// The colour theme switch: light, dark, or the system setting.
//
// The inline script in <head> sets data-theme ("light" or "dark") and
// data-theme-choice ("light", "dark" or "system") before the first paint.
// This file shows the switch, marks the current choice, stores a new one,
// and follows the system while the choice is "system". "system" is stored
// as no value, so the other Accent sites read the same key the same way.
(function () {
  "use strict";

  var KEY = "accent-theme";
  var root = document.documentElement;
  var media = window.matchMedia("(prefers-color-scheme: dark)");

  function resolved(choice) {
    if (choice === "light" || choice === "dark") return choice;
    return media.matches ? "dark" : "light";
  }

  function apply(choice) {
    root.dataset.themeChoice = choice;
    root.dataset.theme = resolved(choice);
    document.querySelectorAll("[data-theme-set]").forEach(function (btn) {
      btn.setAttribute("aria-pressed", btn.dataset.themeSet === choice ? "true" : "false");
    });
  }

  function store(choice) {
    try {
      if (choice === "system") localStorage.removeItem(KEY);
      else localStorage.setItem(KEY, choice);
    } catch (e) { /* private mode: the choice lasts for this page only */ }
  }

  document.addEventListener("DOMContentLoaded", function () {
    var group = document.querySelector(".theme-switch");
    if (!group) return;
    group.hidden = false;
    group.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-theme-set]");
      if (!btn) return;
      store(btn.dataset.themeSet);
      apply(btn.dataset.themeSet);
    });
    apply(root.dataset.themeChoice || "system");
  });

  media.addEventListener("change", function () {
    if ((root.dataset.themeChoice || "system") === "system") apply("system");
  });

  // A choice made in another tab.
  window.addEventListener("storage", function (e) {
    if (e.key !== KEY) return;
    apply(e.newValue === "light" || e.newValue === "dark" ? e.newValue : "system");
  });
})();
