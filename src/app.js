// Work filter: a button hides or shows cards by category; #category in the URL is honoured.
(function () {
  var btns = document.querySelectorAll(".f");
  if (!btns.length) return;
  var cards = document.querySelectorAll(".grid .card");
  function apply(f) {
    btns.forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.f === f ? "true" : "false"); });
    cards.forEach(function (c) { c.hidden = f !== "all" && c.dataset.cat !== f; });
  }
  btns.forEach(function (b) {
    b.addEventListener("click", function () {
      apply(b.dataset.f);
      history.replaceState(null, "", b.dataset.f === "all" ? location.pathname : "#" + b.dataset.f);
    });
  });
  var h = location.hash.slice(1);
  apply(Array.prototype.some.call(btns, function (b) { return b.dataset.f === h; }) ? h : "all");
})();
