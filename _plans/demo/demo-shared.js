(function () {
  "use strict";

  document.documentElement.classList.add("has-js");

  // ?limpio = modo grabacion: sin boton de replay en cuadro.
  if (/[?&]limpio(&|=|$)/.test(location.search)) {
    document.documentElement.classList.add("modo-limpio");
  }

  function play(stage) {
    stage.classList.remove("is-playing");
    void stage.offsetWidth;
    stage.classList.add("is-playing");
  }

  document.querySelectorAll("[data-replay]").forEach(function (button) {
    var stage = document.getElementById(button.getAttribute("aria-controls"));
    if (!stage) return;

    button.addEventListener("click", function () {
      play(stage);
    });
  });

  window.requestAnimationFrame(function () {
    document.querySelectorAll("[data-animated]").forEach(play);
  });
})();
