/* theme.js — the one theme bootstrap and toggle for every page on this domain.

   Loaded synchronously in <head> before the stylesheet so the first paint
   already has data-theme; the same localStorage key is shared by the index and
   every project site, so switching on one page switches all of them. */
(function () {
  var root = document.documentElement;
  var KEY = "theme";
  var strings = {
    en: {
      light: "Light",
      dark: "Dark",
      toLight: "Switch to light mode",
      toDark: "Switch to dark mode"
    },
    ru: {
      light: "Светлая",
      dark: "Тёмная",
      toLight: "Переключить на светлую тему",
      toDark: "Переключить на тёмную тему"
    },
    "zh-hant": {
      light: "淺色",
      dark: "深色",
      toLight: "切換到淺色模式",
      toDark: "切換到深色模式"
    }
  };
  var lang = (root.lang || "en").toLowerCase();
  var t = strings[lang] || strings[lang.split("-")[0]] || strings.en;
  var labels = { light: t.light, dark: t.dark };
  var aria = { toLight: t.toLight, toDark: t.toDark };

  function prefersDark() {
    try {
      return window.matchMedia("(prefers-color-scheme: dark)").matches;
    } catch (e) {
      return false;
    }
  }

  function stored() {
    try {
      return localStorage.getItem(KEY);
    } catch (e) {
      return null;
    }
  }

  function current() {
    return root.dataset.theme === "dark" ? "dark" : "light";
  }

  /* The button shows the mode it switches to, so its label is always the
     destination and aria-pressed describes the present state. */
  function render() {
    var dark = current() === "dark";
    var buttons = document.querySelectorAll(".theme-toggle");
    for (var i = 0; i < buttons.length; i++) {
      var btn = buttons[i];
      btn.textContent = dark ? labels.light : labels.dark;
      btn.setAttribute("aria-label", dark ? aria.toLight : aria.toDark);
      btn.setAttribute("aria-pressed", dark ? "true" : "false");
    }
  }

  function set(theme) {
    root.dataset.theme = theme;
    render();
  }

  /* Boot: a stored choice beats the system setting; the system setting is the
     fallback when storage is unavailable. */
  set(stored() || (prefersDark() ? "dark" : "light"));

  document.addEventListener("DOMContentLoaded", function () {
    var buttons = document.querySelectorAll(".theme-toggle");
    for (var i = 0; i < buttons.length; i++) {
      buttons[i].addEventListener("click", function () {
        var next = current() === "dark" ? "light" : "dark";
        try {
          localStorage.setItem(KEY, next);
        } catch (e) {}
        set(next);
      });
    }
    render();
  });

  window.addEventListener("storage", function (event) {
    if (event.key === KEY && (event.newValue === "dark" || event.newValue === "light")) {
      set(event.newValue);
    }
  });
})();
