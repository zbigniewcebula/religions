(function () {
  "use strict";

  var data = window.RELIGIONS_HISTORY;
  var svg = document.getElementById("tree");
  var details = document.getElementById("details");
  var list = document.getElementById("event-list");
  var search = document.getElementById("search");
  var region = document.getElementById("region");
  var influenceToggle = document.getElementById("influences");
  var rootNote = document.getElementById("root-note");

  if (!data) {
    details.innerHTML = "<h2>Event details</h2><p>No history data found. Run <code>python scripts/generate.py</code> to create preview/history-data.js.</p>";
    return;
  }

  rootNote.textContent = data.rootNote || "";

  var traditions = {};
  data.traditions.forEach(function (t) { traditions[t.id] = t; });
  var events = {};
  data.events.forEach(function (e) { events[e.id] = e; });

  var regions = [];
  data.traditions.forEach(function (t) {
    if (regions.indexOf(t.region) === -1) regions.push(t.region);
  });
  regions.sort().forEach(function (r) {
    var opt = document.createElement("option");
    opt.value = r;
    opt.textContent = r;
    region.appendChild(opt);
  });

  var palette = ["#6b8f3a", "#b07d2a", "#c2a21a", "#3d6ea8", "#b04a4a", "#2f7d6d", "#7a4ea3", "#4d6b7a"];
  function colorFor(traditionId) {
    var t = traditions[traditionId];
    var idx = regions.indexOf(t ? t.region : "");
    return palette[(idx < 0 ? 0 : idx) % palette.length];
  }

  // Column order: depth-first from the root, following splits in chronological order.
  var childrenOf = {};
  var startEvent = {};
  data.events.forEach(function (e) {
    var sameParent = (e.parents || []).some(function (p) {
      return events[p] && events[p].tradition === e.tradition;
    });
    if (!sameParent) startEvent[e.tradition] = e;
  });
  data.traditions.forEach(function (t) {
    var start = startEvent[t.id];
    if (!start) return;
    (start.parents || []).forEach(function (p) {
      var parentTradition = events[p] ? events[p].tradition : null;
      if (parentTradition && parentTradition !== t.id) {
        childrenOf[parentTradition] = childrenOf[parentTradition] || [];
        if (childrenOf[parentTradition].indexOf(t.id) === -1) childrenOf[parentTradition].push(t.id);
      }
    });
  });
  var columns = [];
  function place(tid) {
    if (columns.indexOf(tid) !== -1) return;
    columns.push(tid);
    (childrenOf[tid] || []).forEach(place);
  }
  place(data.rootTradition);
  data.traditions.forEach(function (t) { place(t.id); });

  var rowOf = {};
  data.events.forEach(function (e, i) { rowOf[e.id] = i; });

  var colW = 104;
  var rowH = 50;
  var nodeR = 17;
  var left = 150;
  var top = 300;
  var width = left + columns.length * colW + 40;
  var height = top + data.events.length * rowH + 40;

  function xOf(traditionId) { return left + columns.indexOf(traditionId) * colW + colW / 2; }
  function yOf(eventId) { return top + rowOf[eventId] * rowH; }

  var NS = "http://www.w3.org/2000/svg";
  function el(name, attrs, text) {
    var node = document.createElementNS(NS, name);
    Object.keys(attrs || {}).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    if (text !== undefined) node.textContent = text;
    return node;
  }

  var selected = null;

  function matches(e) {
    var q = search.value.trim().toLowerCase();
    var r = region.value;
    var t = traditions[e.tradition];
    if (r && t.region !== r) return false;
    if (!q) return true;
    var hay = [e.title, e.description, e.date.display, t.name, e.id].join(" ").toLowerCase();
    return hay.indexOf(q) !== -1;
  }

  function draw() {
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    svg.setAttribute("width", width);
    svg.setAttribute("height", height);
    svg.setAttribute("viewBox", "0 0 " + width + " " + height);

    // Date axis.
    data.events.forEach(function (e) {
      svg.appendChild(el("text", { x: 8, y: yOf(e.id) + 4, "class": "date-label" }, e.date.display));
    });

    // Lane labels, rotated.
    columns.forEach(function (tid) {
      var x = xOf(tid);
      var label = el("text", {
        x: x,
        y: top - 16,
        "class": "lane-label",
        transform: "rotate(-55 " + x + " " + (top - 16) + ")",
        "text-anchor": "start"
      }, traditions[tid].name);
      svg.appendChild(label);
    });

    // Parent links.
    data.events.forEach(function (e) {
      (e.parents || []).forEach(function (p) {
        var pe = events[p];
        if (!pe) return;
        var x1 = xOf(pe.tradition), y1 = yOf(pe.id);
        var x2 = xOf(e.tradition), y2 = yOf(e.id);
        var merge = (e.parents || []).length > 1;
        var d;
        if (x1 === x2) {
          d = "M" + x1 + " " + y1 + " L" + x2 + " " + y2;
        } else {
          var mid = (y1 + y2) / 2;
          d = "M" + x1 + " " + y1 + " C" + x1 + " " + mid + " " + x2 + " " + mid + " " + x2 + " " + y2;
        }
        svg.appendChild(el("path", { d: d, "class": "link" + (merge ? " merge" : "") }));
      });
    });

    // Influences.
    if (influenceToggle.checked) {
      (data.influences || []).forEach(function (inf) {
        if (!traditions[inf.from] || !traditions[inf.to]) return;
        var fromEvents = data.events.filter(function (e) { return e.tradition === inf.from; });
        var toEvents = data.events.filter(function (e) { return e.tradition === inf.to; });
        if (!fromEvents.length || !toEvents.length) return;
        var a = fromEvents[fromEvents.length - 1];
        var b = toEvents[0];
        var x1 = xOf(a.tradition), y1 = yOf(a.id);
        var x2 = xOf(b.tradition), y2 = yOf(b.id);
        var dx = (x2 - x1) * 0.35;
        var d = "M" + x1 + " " + y1 + " C" + (x1 + dx) + " " + y1 + " " + (x2 - dx) + " " + y2 + " " + x2 + " " + y2;
        var path = el("path", { d: d, "class": "influence" });
        var title = el("title", {}, inf.from + " -> " + inf.to + ": " + inf.note);
        path.appendChild(title);
        svg.appendChild(path);
      });
    }

    // Events.
    data.events.forEach(function (e) {
      var g = el("g", { "class": "event-node" + (matches(e) ? "" : " dim") + (selected === e.id ? " selected" : ""), tabindex: "0", role: "button" });
      var x = xOf(e.tradition), y = yOf(e.id);
      var color = colorFor(e.tradition);
      g.appendChild(el("circle", {
        cx: x, cy: y, r: nodeR,
        fill: "#fffdf8",
        stroke: e.disputed ? "#a32020" : color,
        "stroke-width": e.disputed ? 3 : 2.5,
        "stroke-dasharray": e.disputed ? "4 2.5" : "none"
      }));
      var symbol = (window.RELIGION_SYMBOLS || {})[e.tradition];
      if (symbol) {
        var size = nodeR * 1.45;
        var icon = el("g", {
          "class": "symbol",
          transform: "translate(" + (x - size / 2) + " " + (y - size / 2) + ") scale(" + (size / 24) + ")",
          "pointer-events": "none"
        });
        icon.innerHTML = symbol.svg;
        g.appendChild(icon);
      }
      g.appendChild(el("title", {}, e.date.display + ": " + e.title));
      g.addEventListener("click", function () { select(e.id); });
      g.addEventListener("keydown", function (ev) {
        if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); select(e.id); }
      });
      svg.appendChild(g);
    });
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function select(id) {
    selected = id;
    var e = events[id];
    var t = traditions[e.tradition];
    var html = "<h2>" + escapeHtml(e.title) + "</h2>";
    html += "<p class='meta'>" + escapeHtml(e.date.display) + " · " + escapeHtml(t.name) + " · " + escapeHtml(t.region) + "</p>";
    html += "<p>";
    html += "<span class='badge precision'>" + escapeHtml(e.date.precision) + "</span>";
    if (e.disputed) html += "<span class='badge disputed'>disputed</span>";
    if ((e.parents || []).length > 1) html += "<span class='badge merge'>merge</span>";
    html += "</p>";
    html += "<p>" + escapeHtml(e.description) + "</p>";
    if (e.disputeNote) html += "<p><strong>Dispute:</strong> " + escapeHtml(e.disputeNote) + "</p>";
    if (e.simplified) html += "<p><strong>Simplified:</strong> " + escapeHtml(e.simplified) + "</p>";
    var sym = (window.RELIGION_SYMBOLS || {})[e.tradition];
    if (sym) {
      html += "<div class='symbol-note'><svg viewBox='0 0 24 24' width='40' height='40' aria-hidden='true'>" + sym.svg + "</svg>";
      html += "<p><strong>Symbol:</strong> " + escapeHtml(sym.name) + " <span class='badge precision'>" + escapeHtml(sym.kind) + "</span><br>" + escapeHtml(sym.note) + "</p></div>";
    }
    html += "<p class='meta'>Branch: <code>" + escapeHtml(e.branch || t.branch) + "</code>";
    if (e.commit) html += "<br>Commit: <code>" + escapeHtml(e.commit.slice(0, 10)) + "</code>";
    html += "</p>";
    if (e.parents && e.parents.length) {
      html += "<p><strong>Follows:</strong> " + e.parents.map(function (p) {
        return events[p] ? escapeHtml(events[p].title) : escapeHtml(p);
      }).join("; ") + "</p>";
    }
    var related = (data.influences || []).filter(function (inf) { return inf.from === e.tradition || inf.to === e.tradition; });
    if (related.length) {
      html += "<p><strong>Influences:</strong></p><ul>";
      related.forEach(function (inf) {
        html += "<li>" + escapeHtml(inf.from) + " → " + escapeHtml(inf.to) + ": " + escapeHtml(inf.note) + (inf.disputed ? " (disputed)" : "") + "</li>";
      });
      html += "</ul>";
    }
    html += "<p><strong>Sources:</strong></p><ul>";
    (e.sources || []).forEach(function (s) {
      html += "<li><a href='" + escapeHtml(s.url) + "' target='_blank' rel='noopener'>" + escapeHtml(s.title) + "</a></li>";
    });
    html += "</ul>";
    details.innerHTML = html;
    draw();
  }

  function buildList() {
    list.innerHTML = "";
    data.events.forEach(function (e) {
      var li = document.createElement("li");
      var btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = e.date.display + " — " + e.title + " (" + traditions[e.tradition].name + ")";
      btn.addEventListener("click", function () { select(e.id); window.scrollTo(0, 0); });
      li.appendChild(btn);
      list.appendChild(li);
    });
  }

  search.addEventListener("input", draw);
  region.addEventListener("change", draw);
  influenceToggle.addEventListener("change", draw);
  buildList();
  draw();
  var root = data.events.filter(function (e) { return !(e.parents || []).length; })[0];
  if (root) select(root.id);
})();
