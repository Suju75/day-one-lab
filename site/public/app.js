(function () {
  "use strict";

  var DATA_URL = "https://d202ep2rjaz9ph.cloudfront.net/cards.json";
  var STATUS = {
    works:  "Works",
    snag:   "Works with a snag",
    gated:  "Gated",
    no_api: "No API yet",
    broken: "Broken"
  };
  var ORDER = { broken: 0, snag: 1, works: 2, gated: 3, no_api: 4 };

  var statusEl = document.getElementById("status");
  var cardsEl = document.getElementById("cards");
  var noteEl = document.getElementById("account-note");
  var genEl = document.getElementById("generated");

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function parseDate(s) {
    var d = s ? new Date(s) : null;
    return d && !isNaN(d) ? d : null;
  }

  function ago(d) {
    if (!d) return "unknown";
    var mins = Math.max(0, Math.round((Date.now() - d.getTime()) / 60000));
    if (mins < 1) return "just now";
    if (mins < 60) return mins + (mins === 1 ? " minute ago" : " minutes ago");
    var hrs = Math.round(mins / 60);
    if (hrs < 48) return hrs + (hrs === 1 ? " hour ago" : " hours ago");
    var days = Math.round(hrs / 24);
    return days + " days ago";
  }

  var dateFmt = new Intl.DateTimeFormat(undefined, { year: "numeric", month: "short", day: "numeric" });
  var fullFmt = new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" });

  function prettyName(slug) {
    return String(slug || "Unnamed launch")
      .split(/[-_]/)
      .map(function (w) { return w ? w.charAt(0).toUpperCase() + w.slice(1) : w; })
      .join(" ");
  }

  function timeEl(d, text) {
    var t = el("time", null, text);
    if (d) { t.dateTime = d.toISOString(); t.title = fullFmt.format(d); }
    return t;
  }

  function addRow(dl, label, valueNode) {
    dl.appendChild(el("dt", null, label));
    var dd = el("dd");
    dd.appendChild(valueNode);
    dl.appendChild(dd);
  }

  function renderCard(c) {
    var key = Object.prototype.hasOwnProperty.call(STATUS, c.status) ? c.status : "unknown";
    var li = el("li");
    var article = el("article", "card");

    var head = el("div", "card-head");
    var h = el("h3", null, prettyName(c.launch));
    h.title = c.launch || "";
    var badge = el("span", "badge " + key, STATUS[key] || "Unknown");
    badge.setAttribute("aria-label", "Status: " + (STATUS[key] || "Unknown"));
    head.appendChild(h);
    head.appendChild(badge);
    article.appendChild(head);

    article.appendChild(el("p", "explain", c.explanation || "No details yet."));

    var dl = el("dl");
    var tested = parseDate(c.tested_at);
    var since = parseDate(c.status_since);
    addRow(dl, "Last tested", timeEl(tested, ago(tested)));
    addRow(dl, "Status since", timeEl(since, since ? dateFmt.format(since) : "unknown"));
    if (typeof c.latency_ms === "number") {
      addRow(dl, "Latency", document.createTextNode(c.latency_ms.toLocaleString() + " ms"));
    }
    article.appendChild(dl);
    li.appendChild(article);
    return li;
  }

  function showError() {
    statusEl.className = "status error";
    statusEl.textContent = "";
    statusEl.appendChild(el("p", null, "Sorry — we couldn't load the latest test results right now. The lab may be mid-update, or your connection dropped."));
    var btn = el("button", null, "Try again");
    btn.type = "button";
    btn.addEventListener("click", load);
    statusEl.appendChild(btn);
  }

  function render(data) {
    if (!data || !Array.isArray(data.cards)) throw new Error("bad data");

    if (data.account_note) { noteEl.textContent = data.account_note; noteEl.hidden = false; }
    var gen = parseDate(data.generated_at);
    genEl.textContent = gen ? "Results updated " + ago(gen) + " (" + fullFmt.format(gen) + ")." : "";

    cardsEl.textContent = "";
    if (!data.cards.length) {
      statusEl.className = "status";
      statusEl.textContent = "No launches tested yet — check back soon.";
      return;
    }
    var cards = data.cards.slice().sort(function (a, b) {
      var oa = a.status in ORDER ? ORDER[a.status] : 9;
      var ob = b.status in ORDER ? ORDER[b.status] : 9;
      return oa - ob || String(a.launch).localeCompare(String(b.launch));
    });
    var frag = document.createDocumentFragment();
    cards.forEach(function (c) { frag.appendChild(renderCard(c)); });
    cardsEl.appendChild(frag);
    statusEl.className = "status";
    statusEl.textContent = "";
  }

  function load() {
    statusEl.className = "status";
    statusEl.textContent = "Loading the latest test results…";
    var ctrl = "AbortController" in window ? new AbortController() : null;
    var timer = ctrl ? setTimeout(function () { ctrl.abort(); }, 10000) : null;
    fetch(DATA_URL, { cache: "no-cache", signal: ctrl ? ctrl.signal : undefined })
      .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); })
      .then(render)
      .catch(showError)
      .then(function () { if (timer) clearTimeout(timer); });
  }

  load();
})();
