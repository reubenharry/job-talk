/* Restart GIFs when their fragment becomes visible (Reveal.js). */
(function () {
  function restartGif(img) {
    if (!img || !/\.gif(\?|$)/i.test(img.currentSrc || img.src || img.getAttribute("data-src") || "")) {
      return;
    }
    const raw = img.getAttribute("src") || img.getAttribute("data-src");
    if (!raw) return;
    const base = raw.split("?")[0];
    const next = base + "?restart=" + Date.now();
    if (img.hasAttribute("data-src")) img.setAttribute("data-src", next);
    img.src = next;
  }

  function onReady() {
    if (typeof Reveal === "undefined") return;
    Reveal.on("fragmentshown", (event) => {
      const root = event.fragment;
      if (!root) return;
      if (root.matches?.("img")) restartGif(root);
      root.querySelectorAll?.("img").forEach(restartGif);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", onReady);
  } else {
    onReady();
  }
})();
