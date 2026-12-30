/* ============================================================
   Biomy cookie choice. Google Analytics and Google Ads load ONLY
   after the visitor says yes. Until then gtag() just queues in
   memory: nothing is sent and no cookie is set.

   Usage: <script src="/assets/consent.js"></script> in <head>,
   before any gtag('event', ...) call. Do not add the Google tag
   to pages directly.
   Reopen the choice from anywhere with window.biomyCookieChoices().
   ============================================================ */
(function () {
  "use strict";
  var GA = "G-25DX3B1E4C", ADS = "AW-977348193";
  var KEY = "biomy-cookie-choice", MAX_AGE = 182 * 24 * 60 * 60 * 1000; // ask again after ~6 months
  var loaded = false;
  var LIVE = /(^|\.)biomy\.health$/.test(location.hostname); // test copies never send to Google
  var ROOT = document.documentElement.getAttribute("data-root") || "/", INDEX = document.documentElement.getAttribute("data-index") || "";

  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  window.gtag("js", new Date());
  window.gtag("set", { allow_google_signals: false, allow_ad_personalization_signals: false });
  window.gtag("config", GA);

  function read() {
    try {
      var v = JSON.parse(localStorage.getItem(KEY));
      if (v && (v.choice === "yes" || v.choice === "no") && Date.now() - v.at < MAX_AGE) return v.choice;
    } catch (e) {}
    return null;
  }
  function save(choice) {
    try { localStorage.setItem(KEY, JSON.stringify({ choice: choice, at: Date.now() })); } catch (e) {}
  }
  function load() {
    if (loaded || !LIVE) return;
    loaded = true;
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + GA;
    document.head.appendChild(s);
  }
  function clearGoogleCookies() {
    window["ga-disable-" + GA] = true;
    window["ga-disable-" + ADS] = true;
    var host = location.hostname, root = host.split(".").slice(-2).join(".");
    document.cookie.split(";").forEach(function (c) {
      var name = c.split("=")[0].trim();
      if (!/^(_ga|_gid|_gat|_gcl|_gac)/.test(name)) return;
      ["", "; domain=" + host, "; domain=." + host, "; domain=." + root].forEach(function (d) {
        document.cookie = name + "=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/" + d;
      });
    });
  }

  function choose(choice) {
    save(choice);
    var box = document.getElementById("bm-cookies");
    if (box) box.remove();
    if (choice === "yes") { load(); return; }
    clearGoogleCookies();
    if (loaded) location.reload();
  }

  var CSS =
    "#bm-cookies{position:fixed;z-index:50;left:16px;right:16px;bottom:16px;max-width:600px;margin-left:auto;margin-right:auto;box-sizing:border-box;background:#fff;color:#14231C;border-radius:28px;padding:22px;box-shadow:0 10px 40px rgba(20,35,28,.3);font:17px/1.45 'DM Sans',system-ui,sans-serif}" +
    "#bm-cookies .t{display:flex;gap:18px;align-items:center}#bm-cookies svg{width:78px;height:78px;flex:none}" +
    "#bm-cookies h2{margin:0;font-weight:800;font-size:25px;line-height:1.15;color:#0C4A35}#bm-cookies p{margin:6px 0 0}" +
    "#bm-cookies .b{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:16px}" +
    "#bm-cookies button{min-height:52px;border:0;border-radius:16px;background:#0C4A35;color:#fff;font:700 17px 'DM Sans',system-ui,sans-serif;cursor:pointer;padding:8px 12px}" +
    "@media(max-width:520px){#bm-cookies svg{width:54px;height:54px}#bm-cookies h2{font-size:21px}#bm-cookies{padding:18px;font-size:16px;border-radius:24px}}";
  var COOKIE = '<svg aria-hidden="true" viewBox="0 0 100 100"><path d="M50 7a43 43 0 1 0 43 43c-6 3-13 1-16-5-8 2-15-4-14-12-8-1-13-9-10-16 1-4 1-7-3-10z" fill="#DDA05A"/><path d="M17 45c2-12 9-20 19-24" fill="none" stroke="#F0C48C" stroke-width="5" stroke-linecap="round"/><g fill="#7A4B2C"><circle cx="38" cy="38" r="6"/><circle cx="27" cy="61" r="5"/><circle cx="51" cy="56" r="6.5"/><circle cx="45" cy="79" r="5"/><circle cx="70" cy="70" r="6"/></g><circle cx="86" cy="18" r="4" fill="#DDA05A"/><circle cx="76" cy="9" r="3" fill="#DDA05A"/></svg>';

  function show(focus) {
    if (document.getElementById("bm-cookies")) return;
    if (!document.getElementById("bm-cookies-css")) {
      var st = document.createElement("style");
      st.id = "bm-cookies-css"; st.textContent = CSS;
      document.head.appendChild(st);
    }
    var box = document.createElement("section");
    box.id = "bm-cookies";
    box.setAttribute("aria-label", "Cookie choice");
    box.innerHTML = '<div class="t">' + COOKIE + "<div><h2>Cookies? The low-FODMAP kind.</h2><p>We'd like to use Google cookies to see which pages help and whether our ads work. Say no and everything still works.</p></div></div>" +
      '<div class="b"><button type="button" data-c="yes">Yes, that\'s fine</button><button type="button" data-c="no">No thanks</button></div>' +
      '<p style="font-size:15px">Change your mind any time under Cookie choices. <a href="' + ROOT + "privacy/" + INDEX + '">Read the privacy page</a></p>';
    box.addEventListener("click", function (e) {
      var c = e.target.getAttribute && e.target.getAttribute("data-c");
      if (c) choose(c);
    });
    document.body.appendChild(box);
    if (focus) box.querySelector("button").focus();
  }
  window.biomyCookieChoices = function () { show(true); };

  var choice = read();
  if (choice === "yes") load();
  else if (choice === null) {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", function () { show(false); });
    else show(false);
  }
})();
