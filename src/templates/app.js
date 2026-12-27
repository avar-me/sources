// sources.avar.me — minimal client-side behavior.

(function () {
  // Auto-collapse page-ToC after navigation on small screens to keep entries
  // visible immediately.
  function autoCloseTocOnNav() {
    var toc = document.querySelector(".toc");
    if (!toc) return;
    document.querySelectorAll(".toc-list a").forEach(function (a) {
      a.addEventListener("click", function () {
        if (window.matchMedia("(max-width: 38rem)").matches) {
          toc.removeAttribute("open");
        }
      });
    });
  }

  // If we navigated to a #anchor pointing at a <details> (or inside one),
  // open it so the target is actually visible.
  function openDetailsForHash() {
    if (!location.hash) return;
    var id;
    try {
      id = decodeURIComponent(location.hash.slice(1));
    } catch (e) {
      id = location.hash.slice(1);
    }
    var el = document.getElementById(id);
    if (!el) return;
    var d = el.closest ? el.closest("details") : null;
    if (d) d.open = true;
    if (el.tagName && el.tagName.toLowerCase() === "details") el.open = true;
    setTimeout(function () {
      el.scrollIntoView({ block: "start", behavior: "smooth" });
    }, 30);
  }

  document.addEventListener("DOMContentLoaded", function () {
    autoCloseTocOnNav();
    openDetailsForHash();
    var topicSearch = document.querySelector("[data-cefr-topic-search]");
    if (topicSearch) {
      var topics = Array.from(document.querySelectorAll("[data-cefr-topic]"));
      var counter = document.querySelector("[data-cefr-topic-count]");
      var empty = document.querySelector("[data-cefr-empty]");
      var status = document.querySelector("[data-cefr-search-status]");
      var normalize = function (text) { return text.toLocaleLowerCase("ru").replace(/ё/g, "е").trim(); };
      topicSearch.addEventListener("input", function () {
        var query = normalize(topicSearch.value);
        var count = 0;
        topics.forEach(function (topic) {
          topic.hidden = !normalize(topic.dataset.cefrTopic).includes(query);
          if (!topic.hidden) count++;
        });
        counter.textContent = query ? count + " из " + topics.length : topics.length + " тем";
        empty.hidden = count !== 0;
        status.textContent = query ? "Найдено тем: " + count : "Показаны все темы";
      });
    }
  });
  window.addEventListener("hashchange", openDetailsForHash);
})();
