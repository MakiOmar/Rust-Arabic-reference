/* مرجع Rust بالعربية — site.js
   No dependencies. Everything here is progressive: with JavaScript off the
   pages still read, print and copy by hand. */
(function () {
  "use strict";

  var root = document.documentElement;
  var LS_THEME = "rust-ar-theme";

  /* ---------- theme ---------- */
  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    var btn = document.querySelector("[data-theme-toggle]");
    if (btn) {
      btn.setAttribute("aria-label", theme === "dark" ? "الوضع النهاري" : "الوضع الليلي");
      btn.innerHTML = theme === "dark" ? sunIcon() : moonIcon();
    }
  }
  function moonIcon() {
    return '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>';
  }
  function sunIcon() {
    return '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
  }
  function initTheme() {
    var saved = null;
    try { saved = localStorage.getItem(LS_THEME); } catch (e) {}
    var theme = saved || (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    applyTheme(theme);
    var btn = document.querySelector("[data-theme-toggle]");
    if (btn) {
      btn.addEventListener("click", function () {
        var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
        applyTheme(next);
        try { localStorage.setItem(LS_THEME, next); } catch (e) {}
      });
    }
  }

  /* ---------- code blocks: line numbers + copy ---------- */
  function decorateCode() {
    var blocks = document.querySelectorAll(".code pre > code");
    Array.prototype.forEach.call(blocks, function (code) {
      if (code.dataset.decorated) return;
      code.dataset.decorated = "1";
      var text = code.textContent.replace(/\n$/, "");
      var lines = text.split("\n");
      var frag = document.createDocumentFragment();
      lines.forEach(function (line, i) {
        var span = document.createElement("span");
        span.className = "ln";
        span.setAttribute("data-n", String(i + 1));
        if (line === "") span.appendChild(document.createTextNode("\u00a0"));
        else span.appendChild(document.createTextNode(line));
        frag.appendChild(span);
      });
      code.textContent = "";
      code.appendChild(frag);
    });

    Array.prototype.forEach.call(document.querySelectorAll(".code__copy"), function (btn) {
      btn.addEventListener("click", function () {
        var block = btn.closest(".code");
        var code = block && block.querySelector("pre > code");
        if (!code) return;
        var raw = Array.prototype.map.call(code.querySelectorAll(".ln"), function (l) {
          return l.textContent.replace(/\u00a0/g, "");
        }).join("\n");
        copy(raw, btn);
      });
    });
  }

  function copy(text, btn) {
    var settled = false;
    var original = btn.innerHTML;
    function flash(label, cls) {
      if (settled) return;
      settled = true;
      btn.classList.add(cls);
      btn.textContent = label;
      setTimeout(function () {
        btn.classList.remove(cls);
        btn.innerHTML = original;
      }, 1800);
    }
    function ok() { flash("تم النسخ", "is-done"); }
    function fail() { flash("تعذّر النسخ", "is-fail"); }

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(ok, function () {
        if (legacyCopy(text)) ok(); else fail();
      });
      // some browsers leave the promise pending until the user answers a
      // permission prompt; fall back rather than hang
      setTimeout(function () {
        if (!settled) { if (legacyCopy(text)) ok(); else fail(); }
      }, 700);
    } else if (legacyCopy(text)) {
      ok();
    } else {
      fail();
    }
  }

  function legacyCopy(text) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.top = "0";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    var done = false;
    try { done = document.execCommand("copy"); } catch (e) { done = false; }
    document.body.removeChild(ta);
    return done;
  }

  /* ---------- rail: mark the section being read ---------- */
  function initRail() {
    var rail = document.querySelector(".rail");
    if (!rail) return;
    var links = Array.prototype.slice.call(rail.querySelectorAll('a[href^="#"]'));
    if (!links.length) return;
    var targets = links.map(function (a) {
      var id = decodeURIComponent(a.getAttribute("href").slice(1));
      return document.getElementById(id);
    }).filter(Boolean);
    if (!targets.length) return;

    var current = null;
    function onScroll() {
      var probe = window.innerHeight * 0.28;
      var best = targets[0];
      targets.forEach(function (t) {
        if (t.getBoundingClientRect().top <= probe) best = t;
      });
      if (best === current) return;
      current = best;
      links.forEach(function (a) {
        var isActive = a.getAttribute("href") === "#" + best.id;
        a.classList.toggle("is-active", isActive);
        if (isActive) a.setAttribute("aria-current", "true");
        else a.removeAttribute("aria-current");
      });
    }
    var ticking = false;
    window.addEventListener("scroll", function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () { onScroll(); ticking = false; });
    }, { passive: true });
    onScroll();
  }

  /* ---------- search ---------- */
  var indexPromise = null;
  function loadIndex(base) {
    if (!indexPromise) {
      indexPromise = fetch(base + "assets/search-index.json", { cache: "no-cache" })
        .then(function (r) { return r.ok ? r.json() : []; })
        .catch(function () { return []; });
    }
    return indexPromise;
  }

  function normalize(s) {
    return (s || "")
      .toLowerCase()
      .replace(/[\u064B-\u0652\u0670\u0640]/g, "")
      .replace(/[أإآٱ]/g, "ا")
      .replace(/ى/g, "ي")
      .replace(/ؤ/g, "و")
      .replace(/ئ/g, "ي")
      .replace(/ة/g, "ه");
  }

  function initSearch() {
    var dialog = document.querySelector("[data-search]");
    var opener = document.querySelector("[data-search-open]");
    if (!dialog || !opener) return;
    var input = dialog.querySelector("input");
    var list = dialog.querySelector(".search__results");
    var empty = dialog.querySelector(".search__empty");
    var base = dialog.getAttribute("data-base") || "";
    var items = [];
    var active = -1;

    function open() {
      dialog.classList.add("is-open");
      dialog.setAttribute("aria-hidden", "false");
      input.value = "";
      input.focus();
      render([]);
      loadIndex(base).then(function (data) {
        items = data.map(function (it) {
          return {
            title: it.t,
            url: base + it.u,
            path: it.p || it.u,
            section: it.s || "",
            text: it.x || "",
            hay: normalize(it.t + " " + (it.s || "") + " " + (it.k || "") + " " + (it.x || ""))
          };
        });
        // the index may arrive after the first keystroke: run the query again
        if (input.value.trim()) search(input.value);
      });
    }
    function close() {
      dialog.classList.remove("is-open");
      dialog.setAttribute("aria-hidden", "true");
      opener.focus();
    }
    function render(results, q) {
      list.innerHTML = "";
      active = -1;
      empty.hidden = results.length > 0;
      if (!results.length) {
        empty.textContent = q ? "لا نتائج لـ «" + q + "»." : "اكتب كلمة للبحث في الفصول وأخطاء المترجم.";
        return;
      }
      results.slice(0, 12).forEach(function (r) {
        var li = document.createElement("li");
        var a = document.createElement("a");
        a.href = r.url;
        var t = document.createElement("div");
        t.className = "r-title";
        t.textContent = r.section || r.title;
        var p = document.createElement("div");
        p.className = "r-path";
        p.textContent = r.path;
        var s = document.createElement("div");
        s.className = "r-snip";
        s.textContent = r.text.slice(0, 130);
        a.appendChild(t); a.appendChild(p); a.appendChild(s);
        li.appendChild(a);
        list.appendChild(li);
      });
    }
    function search(q) {
      var nq = normalize(q.trim());
      if (nq.length < 2) { render([]); return; }
      var terms = nq.split(/\s+/);
      var scored = [];
      items.forEach(function (it) {
        var score = 0;
        for (var i = 0; i < terms.length; i++) {
          if (it.hay.indexOf(terms[i]) === -1) return;
          score += it.hay.indexOf(terms[i]) < 40 ? 3 : 1;
        }
        scored.push({ it: it, score: score });
      });
      scored.sort(function (a, b) { return b.score - a.score; });
      render(scored.map(function (s) { return s.it; }), q.trim());
    }

    opener.addEventListener("click", open);
    input.addEventListener("input", function () { search(input.value); });
    dialog.addEventListener("click", function (e) { if (e.target === dialog) close(); });
    dialog.addEventListener("keydown", function (e) {
      var links = list.querySelectorAll("a");
      if (e.key === "Escape") { close(); }
      else if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        if (!links.length) return;
        active = (active + (e.key === "ArrowDown" ? 1 : -1) + links.length) % links.length;
        links.forEach(function (l, i) { l.classList.toggle("is-active", i === active); });
        links[active].scrollIntoView({ block: "nearest" });
      } else if (e.key === "Enter" && links.length) {
        (links[active] || links[0]).click();
      }
    });
    document.addEventListener("keydown", function (e) {
      var typing = /^(INPUT|TEXTAREA|SELECT)$/.test((e.target.tagName || "")) || e.target.isContentEditable;
      if (!typing && (e.key === "/" || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k"))) {
        e.preventDefault();
        if (!dialog.classList.contains("is-open")) open();
      }
    });
  }

  /* ---------- mobile rail ---------- */
  function initRailCollapse() {
    var rail = document.querySelector(".rail");
    if (!rail) return;
    if (window.matchMedia("(max-width: 62rem)").matches) {
      var details = document.createElement("details");
      details.open = false;
      var summary = document.createElement("summary");
      summary.textContent = rail.getAttribute("data-label") || "محتويات الصفحة";
      var ol = rail.querySelector("ol");
      if (!ol) return;
      rail.insertBefore(details, ol);
      details.appendChild(summary);
      details.appendChild(ol);
    }
  }

  /* ---------- boot ---------- */
  function boot() {
    initTheme();
    decorateCode();
    initRailCollapse();
    initRail();
    initSearch();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
