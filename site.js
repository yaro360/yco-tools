(function () {
  function fallbackCopy(text, done) {
    var area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "absolute";
    area.style.left = "-9999px";
    document.body.appendChild(area);
    area.select();
    try { document.execCommand("copy"); done(); } catch (e) {}
    document.body.removeChild(area);
  }

  document.addEventListener("click", function (event) {
    var button = event.target.closest("[data-copy-target]");
    if (!button) return;
    var source = document.getElementById(button.getAttribute("data-copy-target"));
    if (!source) return;
    var text = (source.innerText || source.textContent || "").trim();
    var original = button.getAttribute("data-label") || button.textContent;
    button.setAttribute("data-label", original);
    function done() {
      button.textContent = "Copied";
      button.setAttribute("aria-live", "polite");
      window.setTimeout(function () { button.textContent = original; }, 1600);
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(function () { fallbackCopy(text, done); });
    } else {
      fallbackCopy(text, done);
    }
  });

  function norm(value) {
    return (value || "").toLowerCase();
  }

  function bindFilterable(root) {
    if (!root) return;
    var search = root.querySelector("[data-search]");
    var pills = Array.prototype.slice.call(root.querySelectorAll("[data-filter]"));
    var items = Array.prototype.slice.call(root.querySelectorAll("[data-item]"));
    var count = root.querySelector("[data-count]");
    var empty = root.querySelector("[data-empty]");
    var current = "all";
    var params = new URLSearchParams(window.location.search);
    var initial = params.get("cat") || params.get("group");
    if (initial) current = initial;

    function apply() {
      var q = search ? norm(search.value) : "";
      var visible = 0;
      items.forEach(function (el) {
        var hay = norm(el.getAttribute("data-search") || el.textContent);
        var cat = el.getAttribute("data-category") || "all";
        var group = el.getAttribute("data-group") || "all";
        var okCat = current === "all" || current === cat || current === group;
        var okQ = !q || hay.indexOf(q) !== -1;
        var show = okCat && okQ;
        el.classList.toggle("is-hidden", !show);
        if (show) visible += 1;
      });
      if (count) {
        count.textContent = visible === items.length ? visible + " items" : visible + " of " + items.length + " items";
      }
      if (empty) empty.hidden = visible !== 0;
    }

    if (current !== "all") {
      pills.forEach(function (p) {
        var on = (p.getAttribute("data-filter") || "all") === current;
        p.classList.toggle("is-active", on);
        p.setAttribute("aria-pressed", on ? "true" : "false");
      });
    }
    pills.forEach(function (pill) {
      pill.addEventListener("click", function () {
        current = pill.getAttribute("data-filter") || "all";
        pills.forEach(function (p) {
          var on = p === pill;
          p.classList.toggle("is-active", on);
          p.setAttribute("aria-pressed", on ? "true" : "false");
        });
        apply();
      });
    });
    if (search) search.addEventListener("input", apply);
    apply();
  }

  document.querySelectorAll("[data-filterable]").forEach(bindFilterable);
})();
