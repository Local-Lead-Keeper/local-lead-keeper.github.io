// Local Lead Keeper site script. No frameworks, no cookies, no storage.
// Settings come from assets/config.js (window.LLK_CONFIG). Nothing here uses innerHTML.
(function () {
  "use strict";

  // Don't let other sites show this page inside a frame.
  if (window.top !== window.self) {
    try { window.top.location = window.location.href; } catch (e) { document.documentElement.hidden = true; }
  }
  document.documentElement.classList.add("js");

  var cfg = window.LLK_CONFIG || {};
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function httpsUrl(v) {
    v = String(v || "").trim();
    return /^https:\/\/[^\s"'<>]+$/i.test(v) ? v : "";
  }

  // ---------- mobile menu ----------
  var menuBtn = $(".menu-btn");
  var nav = document.getElementById("site-nav");
  if (menuBtn && nav) {
    var setOpen = function (open) {
      nav.classList.toggle("open", open);
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
      menuBtn.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    };
    menuBtn.addEventListener("click", function () { setOpen(menuBtn.getAttribute("aria-expanded") !== "true"); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) setOpen(false); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && menuBtn.getAttribute("aria-expanded") === "true") { setOpen(false); menuBtn.focus(); }
    });
    window.addEventListener("resize", function () { if (window.innerWidth >= 960) setOpen(false); });
  }

  // ---------- config: Get started / booking / demo number ----------
  var stripe = httpsUrl(cfg.STRIPE_LINK);
  var booking = httpsUrl(cfg.BOOKING_URL);

  $all("[data-start]").forEach(function (a) {
    if (stripe) {
      a.href = stripe;
      a.textContent = a.getAttribute("data-label-stripe") || "Get started";
      a.setAttribute("data-goatcounter-click", "start-stripe");
    } else if (booking) {
      a.href = booking;
      a.textContent = a.getAttribute("data-label-book") || "Get started - book a 10-minute call";
      a.setAttribute("data-goatcounter-click", "start-booking");
    }
    if (stripe || booking) { a.target = "_blank"; a.rel = "noopener"; }
  });
  if (stripe) $all("[data-start-note]").forEach(function (el) { el.hidden = false; });
  if (!stripe && !booking) $all("[data-email-note]").forEach(function (el) { el.hidden = false; });

  if (booking) {
    $all("[data-booking-link]").forEach(function (a) { a.href = booking; a.target = "_blank"; a.rel = "noopener"; });
    $all("[data-booking]").forEach(function (el) { el.hidden = false; });
  }

  var demoNum = String(cfg.DEMO_NUMBER || "").replace(/[^\d+]/g, "");
  if (/^\+1[2-9]\d{9}$/.test(demoNum)) {
    var d = demoNum.slice(2);
    var pretty = "(" + d.slice(0, 3) + ") " + d.slice(3, 6) + "-" + d.slice(6);
    $all("[data-demo-tel]").forEach(function (a) {
      a.href = "tel:" + demoNum;
      a.textContent = "Call " + pretty;
    });
    $all("[data-demo-number]").forEach(function (el) { el.textContent = pretty; });
    $all("[data-demo-call]").forEach(function (el) { el.hidden = false; });
    $all("[data-demo-fallback]").forEach(function (el) { el.textContent = "Or watch how it works first:"; });
  }

  // ---------- plain characters (what the phone companies send cleanly) ----------
  function plain(s) {
    s = String(s || "");
    if (s.normalize) s = s.normalize("NFKD").replace(/[̀-ͯ]/g, "");
    s = s.replace(/[‘’‚‛′]/g, "'")
      .replace(/[“”„″]/g, '"')
      .replace(/[‐-―−]/g, "-")
      .replace(/…/g, "...")
      .replace(/[^A-Za-z0-9 .,!?'"&()\/:#+@;-]/g, "")
      .replace(/\s+/g, " ")
      .trim();
    return s;
  }

  // ---------- live preview of the text ----------
  var bizInput = document.getElementById("biz-name");
  var firstInput = document.getElementById("first-name");
  var previewOut = document.getElementById("preview-text");
  var countOut = document.getElementById("preview-count");
  var fitOut = document.getElementById("preview-fit");
  var noteOut = document.getElementById("preview-note");
  var firstWrap = document.getElementById("first-wrap");
  var bizTargets = $all("[data-biz]");
  var defaultBiz = bizTargets.length ? (bizTargets[0].getAttribute("data-biz") || bizTargets[0].textContent) : "Your Business";

  function message(style, biz, first) {
    if (style === "me") {
      return "Hey, it's " + first + " with " + biz + " - sorry I missed your call! How can I help? Reply STOP to opt out.";
    }
    return "Hi, this is " + biz + " - sorry we missed your call! How can we help? Reply STOP to opt out.";
  }

  function currentStyle() {
    var r = $("input[name='text-style']:checked");
    return r ? r.value : "we";
  }

  function updatePreview() {
    if (!bizInput || !previewOut) return;
    var rawBiz = bizInput.value;
    var rawFirst = firstInput ? firstInput.value : "";
    var biz = plain(rawBiz);
    var first = plain(rawFirst);
    var style = currentStyle();
    var changed = (rawBiz.trim() && biz !== rawBiz.replace(/\s+/g, " ").trim()) ||
      (style === "me" && rawFirst.trim() && first !== rawFirst.replace(/\s+/g, " ").trim());
    var shownBiz = biz || defaultBiz;
    var shownFirst = first || "Your Name";
    var msg = message(style, shownBiz, shownFirst);
    previewOut.textContent = msg;
    if (firstWrap) firstWrap.hidden = style !== "me";
    var n = msg.length;
    if (countOut) countOut.textContent = n + " of 160 characters";
    if (fitOut) {
      fitOut.textContent = n <= 160 ? "Fits in one text" : "Too long for one text - try a shorter business name";
      fitOut.className = n <= 160 ? "ok" : "bad";
    }
    if (noteOut) {
      noteOut.textContent = changed
        ? "We changed a few characters to plain ones (no curly quotes, accents or emoji), so the text looks right on every phone."
        : "";
    }
    bizTargets.forEach(function (el) { el.textContent = shownBiz; });
  }

  if (bizInput) {
    [bizInput, firstInput].forEach(function (el) { if (el) el.addEventListener("input", updatePreview); });
    $all("input[name='text-style']").forEach(function (r) { r.addEventListener("change", updatePreview); });
    updatePreview();
  }

  // ---------- missed-call cost calculator ----------
  var calls = document.getElementById("calc-calls");
  var job = document.getElementById("calc-job");
  var share = document.getElementById("calc-share");
  var money = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
  var WEEKS = 52 / 12;
  var PRICE = 120;

  function num(el, max) {
    var v = parseFloat(String(el.value).replace(/[$,%\s]/g, ""));
    if (!isFinite(v) || v < 0) v = 0;
    return Math.min(v, max);
  }

  function updateCalc() {
    if (!calls || !job || !share) return;
    var c = num(calls, 1000);
    var j = num(job, 1000000);
    var s = num(share, 100);
    var jobs = c * WEEKS * (s / 100);
    var lost = jobs * j;
    $("#calc-money").textContent = money.format(lost);
    $("#calc-math").textContent =
      c + " missed calls a week × 4.33 weeks × " + s + "% who call someone else = about " +
      (Math.round(jobs * 10) / 10) + " jobs a month, × " + money.format(j) + " each.";
    var cover;
    if (j <= 0) cover = "Put in your average job value to compare.";
    else if (j >= PRICE) cover = "One job a month that you'd otherwise lose, at your average of " + money.format(j) + ", is more than the $120.";
    else cover = "At " + money.format(j) + " a job, about " + Math.ceil(PRICE / j) + " jobs a month that you'd otherwise lose add up to the $120.";
    $("#calc-cover").textContent = cover;
  }

  if (calls && job && share) {
    [calls, job, share].forEach(function (el) { el.addEventListener("input", updateCalc); });
    updateCalc();
  }

  // ---------- animated demo ----------
  $all("[data-demo]").forEach(function (box) {
    var items = $all("[data-step]", box);
    var steps = $all(".demo-steps li", box);
    var caption = $(".demo-caption", box);
    var playBtn = $(".dbtn-play", box);
    var pauseBtn = $(".dbtn-pause", box);
    var last = steps.length;
    var cur = last;
    var timer = null;
    var playing = false;

    function show(n) {
      cur = n;
      items.forEach(function (el) {
        var at = parseInt(el.getAttribute("data-step"), 10) || 0;
        var until = parseInt(el.getAttribute("data-until"), 10) || 0;
        var on = at <= n && (!until || n < until);
        el.hidden = until ? !on : false;
        el.classList.toggle("is-off", !on);
      });
      steps.forEach(function (li, i) {
        if (i + 1 === n) li.className = "now";
        else li.className = "";
        if (i + 1 === n) li.setAttribute("aria-current", "step");
        else li.removeAttribute("aria-current");
      });
      if (caption) caption.textContent = n > 0 && steps[n - 1] ? "Step " + n + " of " + last + ": " + steps[n - 1].textContent : (caption.getAttribute("data-intro") || "");
    }

    function stop(finished) {
      playing = false;
      clearTimeout(timer);
      if (playBtn) playBtn.textContent = finished ? "Replay" : "Play";
      if (pauseBtn) pauseBtn.disabled = true;
    }

    function tick() {
      if (!playing) return;
      if (cur >= last) { stop(true); return; }
      show(cur + 1);
      var li = steps[cur - 1];
      timer = setTimeout(tick, (li && parseInt(li.getAttribute("data-ms"), 10)) || 2600);
    }

    function play() {
      if (cur >= last) show(0);
      playing = true;
      if (playBtn) playBtn.textContent = "Playing...";
      if (pauseBtn) pauseBtn.disabled = false;
      timer = setTimeout(tick, cur === 0 ? 600 : 50);
    }

    // Step captions are read out only after someone presses Play themselves (not during the silent auto-play).
    if (playBtn) playBtn.addEventListener("click", function () {
      if (caption) caption.setAttribute("aria-live", "polite");
      if (!playing) play();
    });
    if (pauseBtn) pauseBtn.addEventListener("click", function () { stop(false); });

    if (reduceMotion) {
      show(last); // calm, complete picture; Play still steps through it without movement
      if (caption) caption.textContent = "The whole conversation is shown. Press Play to go step by step.";
      stop(true);
      return;
    }
    box.classList.add("demo-live");
    show(0);
    stop(false);
    if ("IntersectionObserver" in window) {
      var seen = false;
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting && !seen) { seen = true; io.disconnect(); play(); }
        });
      }, { threshold: 0.35 });
      io.observe(box);
    }
  });

  // ---------- GoatCounter (free, no cookies) - only when a code is set ----------
  var gcCode = String(cfg.GOATCOUNTER_CODE || "").trim().toLowerCase();
  var onLocal = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
  if (/^[a-z0-9][a-z0-9-]{0,62}$/.test(gcCode) && !onLocal) {
    var GC_SRC = "https://gc.zgo.at/count.js";
    var cleanPath = function () {
      var p = location.pathname.replace(/index\.html$/, "");
      return p || "/";
    };
    // Paths only (each trade page counts on its own). GoatCounter reads utm_campaign / utm_source from the
    // address by itself; utm_content is counted as a separate event so we can see which email line was clicked.
    window.goatcounter = { path: cleanPath, endpoint: "https://" + gcCode + ".goatcounter.com/count" };
    var src = GC_SRC;
    if (window.trustedTypes && window.trustedTypes.createPolicy) {
      try {
        var pol = window.trustedTypes.createPolicy("llk-goatcounter", {
          createScriptURL: function (u) { if (u === GC_SRC) return u; throw new Error("blocked script"); }
        });
        src = pol.createScriptURL(GC_SRC);
      } catch (e) { src = null; }
    }
    if (src) {
      var sc = document.createElement("script");
      sc.async = true;
      sc.src = src;
      sc.addEventListener("load", function () {
        try {
          var m = /[?&]utm_content=([^&#]*)/.exec(location.search);
          var v = m ? decodeURIComponent(m[1].replace(/\+/g, " ")).replace(/[^A-Za-z0-9 _.-]/g, "").slice(0, 60) : "";
          if (v && window.goatcounter && window.goatcounter.count) {
            window.goatcounter.count({ path: "utm_content: " + v + " (" + cleanPath() + ")", title: v, event: true });
          }
        } catch (e) { /* counting is optional */ }
      });
      document.head.appendChild(sc);
    }
  }
})();
