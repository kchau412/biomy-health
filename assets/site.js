/* Everything shared by all pages: menu, tracking, Ask Flora, waitlist form, dish search. */
(function () {
  "use strict";
  var ROOT = document.documentElement.getAttribute("data-root") || "/", INDEX = document.documentElement.getAttribute("data-index") || "";
  var TEST = document.documentElement.hasAttribute("data-test");
  var FLORA_URL = "https://flora-api.karanchaudhri.workers.dev";
  window.siteUrl = function (path, hash) { return ROOT + path + INDEX + (hash ? "#" + hash : ""); };

  /* Counts what people do. Never pass anything a person typed. */
  window.track = function (name, params) { if (typeof window.gtag === "function") window.gtag("event", name, params || {}); };
  document.addEventListener("click", function (e) {
    var t = e.target.closest && e.target.closest("[data-track]"); if (!t) return;
    var p = {}; if (t.dataset.k) p[t.dataset.k] = t.dataset.v; window.track(t.dataset.track, p);
  });

  /* Phone menu */
  var burger = document.querySelector(".burger"), nav = document.getElementById("nav");
  if (burger) {
    var setMenu = function (open) { burger.setAttribute("aria-expanded", String(open)); nav.classList.toggle("open", open); };
    burger.addEventListener("click", function () { setMenu(burger.getAttribute("aria-expanded") !== "true"); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) setMenu(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("open")) { setMenu(false); burger.focus(); } });
  }
  document.querySelectorAll("[data-cookies]").forEach(function (b) { b.addEventListener("click", function () { if (window.biomyCookieChoices) window.biomyCookieChoices(); }); });

  /* Ask Flora */
  var panel = document.getElementById("flora-panel"), stream = document.getElementById("flora-stream"), form = document.getElementById("flora-form"), box = document.getElementById("flora-q");
  var starters = document.getElementById("flora-starters"), pill = document.querySelector(".pill"), pillText = pill && pill.querySelector("span");
  var messages = [], busy = false, from = null, inline = !!panel && panel.classList.contains("inline");
  function openFlora(open, opener) {
    if (inline) { if (open) { panel.scrollIntoView({ block: "center" }); box.focus({ preventScroll: true }); } return; }
    if (open && panel.hidden) window.track("flora_open", { page: location.pathname });
    panel.hidden = !open; if (pillText) pillText.textContent = open ? "Close" : "Ask Flora"; if (pill) pill.setAttribute("aria-expanded", String(open));
    if (open) { from = opener || document.activeElement; box.focus({ preventScroll: true }); } else if (from && from.focus) from.focus({ preventScroll: true });
  }
  function say(who, text) { var p = document.createElement("p"); p.className = who; p.textContent = text; stream.appendChild(p); var q = who === "flora" && p.previousElementSibling || p; stream.scrollTop += q.getBoundingClientRect().top - stream.getBoundingClientRect().top; return p; }
  function ask(text) {
    text = (text || "").trim(); if (!text || busy) return;
    starters.hidden = true; say("me", text); messages.push({ role: "user", content: text }); busy = true; form.querySelector("button").disabled = true;
    var wait = say("flora", "Flora is thinking"); window.track("flora_message_sent");
    fetch(FLORA_URL, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ messages: messages }) })
      .then(function (r) { return r.json().catch(function () { return {}; }); })
      .then(function (d) {
        wait.remove();
        if (d.reply) { say("flora", d.reply); messages.push({ role: "assistant", content: d.reply }); window.track("flora_reply", { result: "ok" }); }
        else { messages.pop(); say("flora", d.error || "Something went wrong. Please try again in a moment."); window.track("flora_reply", { result: d.error ? "limit" : "error" }); }
      })
      .catch(function () { wait.remove(); messages.pop(); say("flora", TEST ? "I can't answer in this private test copy. I'll work on the real site." : "I couldn't connect just now. Please check your connection and try again."); window.track("flora_reply", { result: "error" }); })
      .then(function () { busy = false; form.querySelector("button").disabled = false; });
  }
  window.askFlora = function (text, opener) { openFlora(true, opener); if (text) ask(text); };
  if (panel) {
    if (inline) {
      /* The Ask Flora page: the chat sits on the page. Someone who came for a dish sees the dish first. */
      if (document.body.classList.contains("has-dish")) document.getElementById("page").after(document.getElementById("ask"));
      window.track("flora_open", { page: location.pathname });
    } else {
      pill.addEventListener("click", function () { openFlora(panel.hidden, pill); });
      document.getElementById("flora-close").addEventListener("click", function () { openFlora(false); });
      panel.addEventListener("keydown", function (e) { if (e.key === "Escape") openFlora(false); });
    }
    form.addEventListener("submit", function (e) { e.preventDefault(); var t = box.value; box.value = ""; ask(t); });
    starters.addEventListener("click", function (e) { var b = e.target.closest("button"); if (b) ask(b.textContent); });
    document.addEventListener("click", function (e) { var b = e.target.closest("[data-ask]"); if (b) { e.preventDefault(); window.askFlora("", b); } });
    document.addEventListener("submit", function (e) {
      if (e.target.id === "home-ask") { e.preventDefault(); var i = e.target.querySelector("input"); var t = i.value; i.value = ""; window.askFlora(t, i); }
      if (e.target.id === "home-dish") {
        e.preventDefault(); var v = e.target.querySelector("input").value.trim(); if (!v) { e.target.querySelector("input").focus(); return; }
        window.track("dish_search", { source: "typed" });
        var q = v.toLowerCase(), D = window.DISHES || [], hit = D.find(function (d) { return d[0].toLowerCase() === q; }) || (q.length > 3 && D.find(function (d) { return d[0].toLowerCase().indexOf(q) > -1 || q.indexOf(d[0].toLowerCase()) > -1; }));
        if (hit) location.href = hit[2] ? window.siteUrl("flora/", hit[1]) : window.siteUrl("recipes/" + hit[1] + "/");
        else window.askFlora("I miss eating " + v + ". How can I make it low-FODMAP?", e.target.querySelector("input"));
      }
    });
  }

  /* Waitlist */
  var w = document.getElementById("waitlist");
  if (w && "IntersectionObserver" in window) { var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { window.track("waitlist_view", { position: "bottom" }); io.disconnect(); } }, { threshold: 0.3 }); io.observe(w); }
})();
