// Google Analytics on llmvega.com and docs.llmvega.com, loaded only after the visitor accepts.
// The choice is a cookie on .llmvega.com, so one answer covers both sites. A browser sending
// Global Privacy Control counts as a decline and is never asked.
(function () {
  var ID = "G-5KGEYWGVW4";
  var NAME = "lv_consent";
  var DAYS = 180;
  var root = location.hostname.endsWith("llmvega.com") ? "; domain=.llmvega.com" : "";

  function read() {
    var m = document.cookie.match(/(?:^|; )lv_consent=(yes|no)/);
    return m ? m[1] : null;
  }
  function save(v) {
    document.cookie = NAME + "=" + v + "; max-age=" + DAYS * 86400 + "; path=/; SameSite=Lax; Secure" + root;
  }
  function load() {
    if (window.__lvGa) return;
    window.__lvGa = true;
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + ID;
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", ID);
  }
  function clearGa() {
    document.cookie.split("; ").forEach(function (c) {
      var n = c.split("=")[0];
      if (n === "_ga" || n.indexOf("_ga_") === 0) {
        ["", "; domain=.llmvega.com", "; domain=" + location.hostname].forEach(function (d) {
          document.cookie = n + "=; max-age=0; path=/" + d;
        });
      }
    });
  }

  var box;
  function ask() {
    if (box) return;
    box = document.createElement("div");
    box.setAttribute("role", "dialog");
    box.setAttribute("aria-label", "Cookies");
    box.style.cssText = "position:fixed;left:16px;right:16px;bottom:16px;z-index:50;max-width:560px;margin:0 auto;" +
      "padding:16px 18px;border-radius:12px;border:1px solid rgba(128,138,160,.35);background:Canvas;color:CanvasText;" +
      "box-shadow:0 10px 30px rgba(10,20,50,.2);font:15px/1.5 ui-sans-serif,system-ui,-apple-system,'Segoe UI',sans-serif;" +
      "color-scheme:light dark";
    box.innerHTML = '<p style="margin:0 0 12px">May we use Google Analytics cookies to count visits and see which pages are read? ' +
      'Nothing is shared for advertising. <a href="https://llmvega.com/privacy.html" style="color:inherit">Privacy</a></p>' +
      '<div style="display:flex;gap:10px;justify-content:flex-end">' +
      '<button type="button" data-v="no" style="padding:8px 16px;border-radius:8px;border:1px solid rgba(128,138,160,.5);background:transparent;color:inherit;font:inherit;cursor:pointer">Decline</button>' +
      '<button type="button" data-v="yes" style="padding:8px 16px;border-radius:8px;border:0;background:#3b4cca;color:#fff;font:inherit;font-weight:600;cursor:pointer">Accept</button></div>';
    box.addEventListener("click", function (e) {
      var v = e.target.getAttribute && e.target.getAttribute("data-v");
      if (!v) return;
      save(v);
      box.remove();
      box = null;
      if (v === "yes") load(); else clearGa();
    });
    document.body.appendChild(box);
  }

  // A "Cookie settings" link anywhere on the page reopens the question.
  window.lvCookieSettings = function () {
    document.cookie = NAME + "=; max-age=0; path=/" + root;
    ask();
    return false;
  };

  function start() {
    var choice = read();
    if (choice === "yes") load();
    else if (choice === null && !navigator.globalPrivacyControl) ask();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
