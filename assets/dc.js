/* Small page engine: draws a page's <template> from its Component's values and
   updates only what changed. Pages arrive already drawn, so they read without it. */
(function () {
  "use strict";
  var EV = ["onclick", "onchange", "oninput", "onpointerdown", "onpointerup"];
  function look(expr, scope) {
    expr = expr.trim();
    if (expr === "true") return true;
    if (expr === "false") return false;
    return expr.split(".").reduce(function (o, k) { return o == null ? undefined : o[k]; }, scope);
  }
  var HOLE = /\{\{([^}]+)\}\}/g, ONE = /^\s*\{\{([^}]+)\}\}\s*$/;
  function fill(s, scope) { return s.replace(HOLE, function (_, e) { var v = look(e, scope); return v == null ? "" : String(v); }); }
  function draw(node, scope, out) {
    if (node.nodeType === 3) { out.appendChild(document.createTextNode(fill(node.data, scope))); return; }
    if (node.nodeType !== 1) return;
    var tag = node.localName, m;
    if (tag === "sc-if") { m = ONE.exec(node.getAttribute("value")); if (look(m[1], scope)) kids(node, scope, out); return; }
    if (tag === "sc-for") {
      var as = node.getAttribute("as"); m = ONE.exec(node.getAttribute("list"));
      (look(m[1], scope) || []).forEach(function (it) { var s = Object.create(scope); s[as] = it; kids(node, s, out); });
      return;
    }
    var el = document.createElementNS(node.namespaceURI, tag); el.__ev = {};
    for (var i = 0; i < node.attributes.length; i++) {
      var a = node.attributes[i], n = a.name; m = ONE.exec(a.value);
      if (EV.indexOf(n) > -1) { el.__ev[n === "onchange" && tag === "input" ? "oninput" : n] = m && look(m[1], scope); continue; }
      if (m && look(m[1], scope) === null) continue;
      el.setAttribute(n, fill(a.value, scope));
    }
    kids(node, scope, el); out.appendChild(el);
  }
  function kids(node, scope, out) { for (var c = node.firstChild; c; c = c.nextSibling) draw(c, scope, out); }
  function sync(old, neu) {
    var o = old.firstChild, n = neu.firstChild;
    while (n) {
      var next = n.nextSibling;
      if (!o) old.appendChild(n), bind(n);
      else if (o.nodeType !== n.nodeType || o.nodeName !== n.nodeName) { var on = o.nextSibling; old.replaceChild(n, o); bind(n); o = on; }
      else {
        if (o.nodeType === 3) { if (o.data !== n.data) o.data = n.data; }
        else if (o.nodeType === 1) { attrs(o, n); sync(o, n); }
        o = o.nextSibling;
      }
      n = next;
    }
    while (o) { var x = o.nextSibling; old.removeChild(o); o = x; }
  }
  function attrs(o, n) {
    var i, a;
    for (i = o.attributes.length - 1; i >= 0; i--) if (!n.hasAttribute(o.attributes[i].name)) o.removeAttribute(o.attributes[i].name);
    for (i = 0; i < n.attributes.length; i++) { a = n.attributes[i]; if (o.getAttribute(a.name) !== a.value) o.setAttribute(a.name, a.value); }
    if (o.localName === "input" && n.hasAttribute("value") && o.value !== n.getAttribute("value")) o.value = n.getAttribute("value");
    hook(o, n.__ev);
  }
  function hook(el, ev) { if (ev) EV.forEach(function (k) { if (ev[k] || el[k]) el[k] = ev[k] || null; }); }
  function bind(el) { if (el.nodeType !== 1) return; hook(el, el.__ev); for (var c = el.firstChild; c; c = c.nextSibling) bind(c); }

  window.DCLogic = class { setState(p) { this.state = Object.assign({}, this.state, p); if (this.__draw) this.__draw(); } };
  window.mountPage = function (comp) {
    var host = document.getElementById("page"), tpl = document.getElementById("page-tpl").content;
    comp.__draw = function () { var f = document.createElement("div"); kids(tpl, comp.renderVals(), f); sync(host, f); document.dispatchEvent(new Event("page:draw")); };
    comp.__draw(); host.setAttribute("data-ready", ""); return comp;
  };
})();
