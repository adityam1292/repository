// Draft 6 — builds every page from data/2026/site.js and data/2026/works.js
// (the content the artist put together in his "MY WEB- 2026" folder).
(function () {
  var S = D.S, W = D.W, el = D.el, $ = D.$;
  document.querySelectorAll("[data-artist]").forEach(function (n) { n.textContent = S.artist; });
  var G = S.gallery || {};
  $("v-enter").style.backgroundImage = "url('" + D.src(G.entrance) + "')";
  if (G.entranceFocus) $("v-enter").style.backgroundPosition = G.entranceFocus;
  if (G.entranceTitle) $("enter-cap").textContent = G.entranceTitle;

  // ----- Captions: "Title, year. Medium | size" (title and size only when known)
  function workCaption(node, w) {
    node.textContent = "";
    if (w.title) { node.appendChild(el("i", null, w.title)); node.appendChild(document.createTextNode(", ")); }
    node.appendChild(document.createTextNode(w.year + "." + (w.medium ? " " + w.medium : "") + (w.size ? " | " + w.size : "")));
  }
  function workAlt(w) { return (w.title || w.category) + ", " + w.year; }
  function textCaption(t) { return function (n) { n.textContent = t; }; }
  function paras(root, list, cls) { (list || []).forEach(function (t) { root.appendChild(el("p", cls || null, t)); }); }

  // ----- Viewer
  var lb = $("lb"), items = [], at = 0;
  function show() { var it = items[at]; $("lb-img").src = D.src(it.src); $("lb-img").alt = it.alt; it.cap($("lb-cap")); $("lb-count").textContent = items.length > 1 ? (at + 1) + " / " + items.length : ""; $("lb-prev").hidden = $("lb-next").hidden = items.length < 2; }
  function open(list, i) { items = list; at = i; show(); if (lb.showModal) lb.showModal(); else lb.setAttribute("open", ""); }
  function step(d) { at = (at + d + items.length) % items.length; show(); }
  $("lb-prev").onclick = function () { step(-1); }; $("lb-next").onclick = function () { step(1); }; $("lb-close").onclick = function () { lb.close(); };
  lb.addEventListener("keydown", function (e) { if (e.key === "ArrowLeft") step(-1); if (e.key === "ArrowRight") step(1); });
  function workItem(w) { return { src: w.src, alt: workAlt(w), cap: function (n) { workCaption(n, w); } }; }

  // ----- Exhibitions drop-down
  var panel = $("dd-panel"), btn = $("dd-btn");
  var all = el("a"); all.href = "#exhibitions"; all.appendChild(el("span", null, "All exhibitions")); panel.appendChild(all);
  S.exhibitions.forEach(function (x) { var a = el("a"); a.href = "#exhibition/" + x.id; a.appendChild(el("span", null, x.title)); a.appendChild(el("span", "y", String(x.year))); panel.appendChild(a); });
  function setDD(o) { panel.hidden = !o; btn.setAttribute("aria-expanded", o ? "true" : "false"); }
  btn.onclick = function (e) { e.stopPropagation(); setDD(panel.hidden); };
  document.addEventListener("click", function (e) { if (!panel.hidden && !panel.contains(e.target)) setDD(false); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") setDD(false); });

  function quoteEl(q) {
    var b = el("blockquote", "q"); b.appendChild(el("p", "q-text", "“" + q.quote + "”"));
    var f = el("footer", "q-by"); f.appendChild(el("b", null, q.by)); f.appendChild(el("span", null, q.source)); b.appendChild(f);
    return b;
  }

  // ----- About: the artist's essay, critics, biography
  if (G.aboutBanner) { $("a-banner").src = D.src(G.aboutBanner); $("a-banner").alt = ""; } else $("a-banner").hidden = true;
  var ab = $("about");
  ab.appendChild(el("p", "kicker", "About"));
  ab.appendChild(el("h1", null, S.essay.title));
  paras(ab, S.essay.text);
  ab.appendChild(el("p", "sig", "— " + S.artist));
  var lead = (S.critics || []).filter(function (q) { return q.lead; });
  if (lead.length) { ab.appendChild(el("h2", null, "What critics have said")); var qg = el("div", "q-grid"); lead.forEach(function (q) { qg.appendChild(quoteEl(q)); }); ab.appendChild(qg); }
  var B = S.bio;
  ab.appendChild(el("h2", null, "Biography"));
  if (B.title) ab.appendChild(el("p", "sub", B.title));
  paras(ab, B.intro);
  var cv = el("div", "cv");
  B.sections.forEach(function (s) {
    var g = el("div", "cv-group"); g.appendChild(el("h3", null, s.heading));
    if (s.intro) g.appendChild(el("p", "cv-intro", s.intro));
    var ul = el("ul"); s.items.forEach(function (it) { var li = el("li"); li.appendChild(el("span", "y", it[0])); li.appendChild(el("span", null, it[1])); ul.appendChild(li); });
    g.appendChild(ul); cv.appendChild(g);
  });
  ab.appendChild(cv);

  // ----- Exhibitions index and pages
  function place(x) { return [x.venue, x.city].filter(Boolean).join(", "); }
  S.exhibitions.forEach(function (x) {
    var li = el("li"), a = el("a"); a.href = "#exhibition/" + x.id;
    a.appendChild(el("span", "y", String(x.year))); a.appendChild(el("span", "t", x.title)); a.appendChild(el("span", "v", place(x)));
    li.appendChild(a); $("ex-index").appendChild(li);
  });
  var GROUPS = [["view", "Installation views"], ["work", "Works in the exhibition"], ["people", "At the exhibition"], ["print", "Invitations and pages"], ["press", "Press"]];
  function renderExhibition(id) {
    var i = S.exhibitions.findIndex(function (x) { return x.id === id; }); if (i < 0) { location.hash = "#exhibitions"; return; }
    var x = S.exhibitions[i], pg = $("ex-page"); pg.textContent = "";
    var h = el("div", "ex-head");
    h.appendChild(el("p", "meta", x.kind + " · " + x.year));
    h.appendChild(el("h1", null, x.title));
    if (x.subtitle) h.appendChild(el("p", "lede", x.subtitle));
    if (x.with) h.appendChild(el("p", "lede", "With " + x.with));
    h.appendChild(el("p", "meta", [x.venue, x.address, x.city].filter(Boolean).join(", ") + (x.dates ? " · " + x.dates : "")));
    if (x.credit) h.appendChild(el("p", "credit", x.credit));
    if (x.also) h.appendChild(el("p", "meta", x.also));
    pg.appendChild(h);
    if (x.text && x.text.length) { var t = el("div", "ex-text"); paras(t, x.text); if (x.source) t.appendChild(el("p", "src", x.source)); pg.appendChild(t); }
    var qs = (S.critics || []).filter(function (q) { return q.show === x.id; });
    if (qs.length) { var qg = el("div", "q-grid"); qs.forEach(function (q) { qg.appendChild(quoteEl(q)); }); pg.appendChild(qg); }
    if (x.essay) {
      var d = el("details", "essay"), s = el("summary"); s.appendChild(el("span", null, "Read the essay: " + x.essay.title)); s.appendChild(el("span", "by", x.essay.by + ", " + x.essay.place)); d.appendChild(s);
      var body = el("div", "essay-body"); paras(body, x.essay.text); d.appendChild(body); pg.appendChild(d);
    }
    var place_ = [x.title, x.venue, x.city, x.year].filter(Boolean).join(", ");
    var list = [], blocks = [];
    GROUPS.forEach(function (gk) {
      var imgs = (x.images || []).filter(function (m) { return m.kind === gk[0]; }); if (!imgs.length) return;
      var start = list.length;
      imgs.forEach(function (m) {
        var cap = m.cap || (m.kind === "view" ? "Installation view, " + place_ : m.kind === "people" ? "At the exhibition, " + place_ : place_);
        list.push({ src: m.src, alt: cap, cap: textCaption(cap) });
      });
      blocks.push({ label: gk[1], kind: gk[0], imgs: imgs, start: start });
    });
    blocks.forEach(function (b) {
      pg.appendChild(el("h2", "ex-label", b.label));
      var g = el("div", "ex-imgs ex-" + b.kind);
      b.imgs.forEach(function (m, k) {
        var bt = el("button"); bt.type = "button"; if (b.kind === "view" && k === 0) bt.className = "wide";
        bt.setAttribute("aria-label", list[b.start + k].alt); bt.appendChild(D.img(m.src, list[b.start + k].alt, m.w, m.h));
        bt.onclick = function () { open(list, b.start + k); }; g.appendChild(bt);
      });
      pg.appendChild(g);
    });
    if (!blocks.length) pg.appendChild(el("p", "meta", "Photographs of this exhibition will be added."));
    if (x.catalogue) { var c = el("p", "cat"), a = el("a", null, "Download the exhibition catalogue (PDF)"); a.href = D.src(x.catalogue); a.target = "_blank"; a.rel = "noopener"; c.appendChild(a); pg.appendChild(c); }
    var nav = el("nav", "ex-pn"), p = S.exhibitions[i - 1], n = S.exhibitions[i + 1];
    var pa = el("a", null, p ? "← " + p.title + " (" + p.year + ")" : ""); pa.href = p ? "#exhibition/" + p.id : "#exhibitions";
    var na = el("a", null, n ? n.title + " (" + n.year + ") →" : ""); na.href = n ? "#exhibition/" + n.id : "#exhibitions";
    nav.appendChild(pa); nav.appendChild(na); pg.appendChild(nav);
  }

  // ----- Works: one section per period, a filmstrip per group, with the artist's statement
  var jump = el("nav", "jump"); jump.setAttribute("aria-label", "Jump to a period"); $("strips").appendChild(jump);
  S.periods.forEach(function (p) {
    var sec = el("section", "period"); sec.id = "p-" + p.id;
    var jb = el("button", null, p.label); jb.type = "button"; jb.onclick = function () { sec.scrollIntoView({ behavior: "smooth", block: "start" }); }; jump.appendChild(jb);
    sec.appendChild(el("h2", "p-year", p.label));
    p.groups.forEach(function (g) {
      var ws = W.filter(function (w) { return w.group === g.id; }); if (!ws.length) return;
      var row = el("div", "grp"), info = el("div", "strip-info");
      if (g.label) info.appendChild(el("h3", null, g.label));
      info.appendChild(el("p", "y", ws.length + (ws.length === 1 ? " work" : " works")));
      var st = g.statement;
      if (st) { info.appendChild(el("p", "st-t", st.title)); info.appendChild(el("p", "i", st.text[0])); }
      var strip = el("div", "strip"); strip.setAttribute("aria-label", (g.label || p.label) + " works"); strip.tabIndex = 0; var list = ws.map(workItem);
      ws.forEach(function (w, k) { var b = el("button"); b.type = "button"; b.setAttribute("aria-label", workAlt(w)); b.appendChild(D.img(w.src, workAlt(w), Math.round(260 * w.w / w.h), 260)); b.onclick = function () { open(list, k); }; strip.appendChild(b); });
      row.appendChild(info); row.appendChild(strip);
      if (st && st.text.length > 1) {
        var d = el("details", "st"), s = el("summary", null, "Read the full statement: " + st.title); d.appendChild(s);
        var body = el("div", "st-body"); if (st.subtitle) body.appendChild(el("p", "sub", st.subtitle)); paras(body, st.text); d.appendChild(body); row.appendChild(d);
      }
      sec.appendChild(row);
    });
    $("strips").appendChild(sec);
  });

  $("c-email").textContent = S.contact.email; $("c-loc").textContent = S.contact.location;

  // ----- Pages
  var noop = function () {};
  D.router({ enter: noop, about: noop, exhibitions: noop, exhibition: renderExhibition, works: noop, contact: noop }, "enter", function (page) {
    $("v-enter").hidden = page !== "enter"; $("site").hidden = page === "enter"; setDD(false);
    var cur = page === "exhibition" ? "exhibitions" : page;
    document.querySelectorAll(".menu > a").forEach(function (a) { if (a.getAttribute("href") === "#" + cur) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
    if (cur === "exhibitions") btn.setAttribute("aria-current", "page"); else btn.removeAttribute("aria-current");
  });
})();
