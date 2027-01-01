/* lang.js — closes the language menu on Escape or a click outside it.
   The menu itself is a native <details> element and works without JavaScript. */
(function () {
  var menus = document.querySelectorAll(".lang-menu");

  function close(menu, restoreFocus) {
    if (!menu.open) return;
    menu.open = false;
    if (restoreFocus) {
      var summary = menu.querySelector("summary");
      if (summary) summary.focus();
    }
  }

  document.addEventListener("click", function (event) {
    for (var i = 0; i < menus.length; i++) {
      if (menus[i].open && !menus[i].contains(event.target)) close(menus[i], false);
    }
  });

  document.addEventListener("keydown", function (event) {
    if (event.key !== "Escape") return;
    for (var i = 0; i < menus.length; i++) {
      if (menus[i].open) close(menus[i], true);
    }
  });
})();
