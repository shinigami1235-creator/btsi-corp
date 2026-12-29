(function () {
  "use strict";

  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* --- header: hides on the way down, returns on the way up ------------- */
  var head = document.querySelector(".site-head"), lastY = window.scrollY;
  function headState() {
    if (!head) return;
    var y = window.scrollY, d = y - lastY;
    head.classList.toggle("stuck", y > 40);
    if (y < 80) head.classList.remove("away");
    else if (d > 6) head.classList.add("away");
    else if (d < -6) head.classList.remove("away");
    if (Math.abs(d) > 6 || y < 80) lastY = y;
  }
  headState();
  window.addEventListener("scroll", headState, { passive: true });

  /* --- mobile menu ------------------------------------------------------ */
  var burger = document.querySelector(".burger");
  var nav = document.getElementById("sitenav");

  if (burger && nav) {
    burger.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      burger.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (ev) {
      if (ev.target.tagName === "A" && window.innerWidth <= 1080) {
        nav.classList.remove("open");
        burger.setAttribute("aria-expanded", "false");
      }
    });
  }

  document.querySelectorAll(".has-menu").forEach(function (menu) {
    var btn = menu.querySelector(".nav-top");
    if (!btn) return;
    btn.addEventListener("click", function (ev) {
      ev.stopPropagation();
      var open = menu.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });

  document.addEventListener("click", function (ev) {
    document.querySelectorAll(".has-menu.open").forEach(function (menu) {
      if (!menu.contains(ev.target)) {
        menu.classList.remove("open");
        var b = menu.querySelector(".nav-top");
        if (b) b.setAttribute("aria-expanded", "false");
      }
    });
  });

  document.addEventListener("keydown", function (ev) {
    if (ev.key !== "Escape") return;
    document.querySelectorAll(".has-menu.open").forEach(function (m) { m.classList.remove("open"); });
    if (nav) nav.classList.remove("open");
    if (burger) burger.setAttribute("aria-expanded", "false");
  });

  /* --- scroll reveal ---------------------------------------------------- */
  var reveal = document.querySelectorAll(".r");
  if (reveal.length) {
    if (reduce || !("IntersectionObserver" in window)) {
      reveal.forEach(function (el) { el.classList.add("in"); });
    } else {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (!en.isIntersecting) return;
          en.target.classList.add("in");
          io.unobserve(en.target);
        });
      }, { rootMargin: "0px 0px -8% 0px", threshold: 0.06 });
      reveal.forEach(function (el) { io.observe(el); });
    }
  }

  /* --- brand honeycomb -------------------------------------------------- */
  var comb = document.querySelector(".comb"), info = document.querySelector(".comb-info");
  if (comb && info) {
    var facts = JSON.parse(document.getElementById("brand-facts").textContent);
    var pickBrand = function (a) {
      var k = a.dataset.b, f = facts[k], im = info.querySelector("img"), l = info.querySelector("a");
      if (!f || a.classList.contains("on")) return;
      var old = comb.querySelector(".hex.on"); if (old) old.classList.remove("on");
      a.classList.add("on");
      im.style.visibility = f[3] ? "" : "hidden";
      if (f[3]) { im.src = f[3]; im.alt = f[4]; }
      info.querySelector("h3").textContent = f[0];
      info.querySelector("p").textContent = f[1];
      l.href = a.href; l.textContent = "View " + f[0] + (f[2] ? " products" : "");
    };
    ["pointerover", "focusin"].forEach(function (ev) {
      comb.addEventListener(ev, function (x) { var a = x.target.closest(".hex"); if (a && x.pointerType !== "touch") pickBrand(a); });
    });
    var start = comb.querySelector('[data-b="telos"]'); if (start) start.classList.add("on");
  }

  /* --- equipment groups ------------------------------------------------- */
  var groups = [].slice.call(document.querySelectorAll(".groups-row .group-list a")), gp = document.querySelectorAll(".group-pics img");
  groups.forEach(function (a, i) {
    var go = function () { groups.forEach(function (b, k) { b.classList.toggle("on", k === i); if (gp[k]) gp[k].classList.toggle("on", k === i); }); };
    a.addEventListener("pointerenter", go); a.addEventListener("focus", go);
  });

  /* --- services: the photograph follows the text ------------------------- */
  var srv = [].slice.call(document.querySelectorAll(".srv")), sp = [].slice.call(document.querySelectorAll(".srv-pics img")), sNow = 0;
  if (srv.length && "IntersectionObserver" in window) {
    var sio = new IntersectionObserver(function (es) {
      es.forEach(function (en) {
        var n = +en.target.dataset.n; if (!en.isIntersecting || n === sNow) return;
        sp.forEach(function (im, k) { im.classList.toggle("was", k === sNow); im.classList.toggle("on", k === n); }); sNow = n;
      });
    }, { rootMargin: "-48% 0px -48% 0px" });
    srv.forEach(function (el) { sio.observe(el); });
  }

  /* --- customers -------------------------------------------------------- */
  var who = [].slice.call(document.querySelectorAll(".say-who button")), says = document.querySelectorAll(".say");
  var pickSay = function (i) {
    who.forEach(function (b, k) { b.setAttribute("aria-selected", k === i ? "true" : "false"); b.tabIndex = k === i ? 0 : -1; says[k].classList.toggle("on", k === i); });
  };
  who.forEach(function (b, i) {
    b.addEventListener("click", function () { pickSay(i); });
    b.addEventListener("keydown", function (ev) {
      var d = /Down|Right/.test(ev.key) ? 1 : /Up|Left/.test(ev.key) ? -1 : 0; if (!d || !/^Arrow/.test(ev.key)) return;
      ev.preventDefault(); var n = (i + d + who.length) % who.length; pickSay(n); who[n].focus();
    });
  });
  if (who.length) pickSay(0);

  /* --- emergency: the signal drops out and comes back with the scroll ---- */
  var storm = document.querySelector(".storm");
  if (storm) {
    var cv = storm.querySelector("canvas"), x = cv.getContext("2d"), st = [].slice.call(storm.querySelectorAll(".storm-steps li"));
    var w = 0, h = 0, dpr = 1, seen = false, p = 0, sT = 0, live = document.documentElement.classList.contains("live");
    var size = function () { dpr = Math.min(window.devicePixelRatio || 1, 1.5); w = cv.clientWidth; h = cv.clientHeight; cv.width = w * dpr; cv.height = h * dpr; x.setTransform(dpr, 0, 0, dpr, 0, 0); if (!live) paint(0); };
    var sm = function (a, b, v) { v = Math.min(1, Math.max(0, (v - a) / (b - a))); return v * v * (3 - 2 * v); };
    var paint = function (t) {
      var out = live ? sm(.1, .2, p) * (1 - sm(.74, .9, p)) : 0, mid = h * (w < 800 ? .56 : .55), amp = Math.min(h * (w < 800 ? .085 : .15), 130);
      x.clearRect(0, 0, w, h);
      if (out > .01) {
        x.strokeStyle = "rgba(147,165,207," + (.2 * out).toFixed(3) + ")"; x.lineWidth = 1; x.beginPath();
        for (var i = 0; i < w / 7; i++) { var sp2 = 900 + (i * 37 % 500), rx = (i * 97.3 % (w + 200)), ry = ((t * sp2 + i * 211) % (h + 80)) - 60; x.moveTo(rx - ry * .16, ry); x.lineTo(rx - ry * .16 - 4, ry + 26); }
        x.stroke();
      }
      /* the live signal comes in from the left again once the station is restored */
      var head2 = live && p > .7 ? sm(.74, .92, p) * (w + 60) : 0, cut = live && p < .5 ? sm(.08, .2, p) * (w + 60) : 0;
      x.fillStyle = "#93a5cf";
      for (var k = 0, n = Math.ceil(w / 9); k < n; k++) {
        var px = k * 9 + 3, on = p < .5 ? px > cut : px < head2; if (!live) on = true;
        var a = on ? Math.abs(.5 * Math.sin(k * .31 - t * 3.1) + .3 * Math.sin(k * .83 + t * 5.3) + .28 * Math.sin(k * 1.7 - t * 2.1)) * (.55 + .45 * Math.sin(k * .061 + t * .7)) * amp + 3 : 1;
        x.globalAlpha = on ? .85 : .5; x.fillRect(px, mid - a, on ? 4 : 9, a * 2);
      }
      x.globalAlpha = 1;
    };
    var loop = function (now) {
      if (!seen || document.hidden) { sT = 0; return; }
      sT = now; var r = storm.getBoundingClientRect(); p = Math.min(1, Math.max(0, -r.top / Math.max(1, r.height - window.innerHeight)));
      storm.classList.toggle("off", p > .16 && p < .82);
      st.forEach(function (li, i) { li.classList.toggle("on", p > .24 + i * .2); });
      paint(now / 1000); requestAnimationFrame(loop);
    };
    size(); window.addEventListener("resize", size);
    if (live) {
      new IntersectionObserver(function (es) { seen = es[0].isIntersecting; if (seen && !sT) requestAnimationFrame(loop); }).observe(storm);
      document.addEventListener("visibilitychange", function () { if (!document.hidden && seen) requestAnimationFrame(loop); });
    }
  }

  /* --- products: the light follows the pointer and the product turns to it */
  if (!reduce && window.matchMedia("(hover: hover)").matches) {
    document.addEventListener("pointermove", function (ev) {
      var st = ev.target.closest && ev.target.closest(".card, .hero-in");
      if (!st || st.classList.contains("unit")) return;
      var box = (st.querySelector(".stage") || st).getBoundingClientRect(), shot = st.querySelector(".shot");
      var x = Math.min(1, Math.max(0, (ev.clientX - box.left) / box.width)), y = Math.min(1, Math.max(0, (ev.clientY - box.top) / box.height)), k = st.classList.contains("card") ? 22 : 10;
      if (st.classList.contains("card")) { st.firstElementChild.style.setProperty("--mx", x * 100 + "%"); st.firstElementChild.style.setProperty("--my", y * 100 + "%"); }
      shot.style.setProperty("--ry", (x - .5) * k + "deg"); shot.style.setProperty("--rx", (.5 - y) * k * .7 + "deg");
    }, { passive: true });
    document.addEventListener("pointerout", function (ev) {
      var c = ev.target.closest && ev.target.closest(".card:not(.unit)");
      if (!c || c.contains(ev.relatedTarget)) return;
      ["--mx", "--my"].forEach(function (n) { c.firstElementChild.style.removeProperty(n); });
      ["--rx", "--ry"].forEach(function (n) { c.querySelector(".shot").style.removeProperty(n); });
    });
  }

  /* the picture you press travels to the product page, where the browser can */
  document.addEventListener("click", function (ev) {
    var c = ev.target.closest && ev.target.closest('.card[href*="/products/"]');
    if (c && !reduce) { var h = document.querySelector(".hero-shot .shot"); if (h) h.style.viewTransitionName = "none"; c.querySelector(".shot").style.viewTransitionName = "product"; }
  });
  window.addEventListener("pageshow", function (ev) { if (ev.persisted) document.querySelectorAll(".card .shot, .hero-shot .shot").forEach(function (x) { x.style.viewTransitionName = ""; }); });

  /* gear drops into the rack once, as it comes into view */
  var racks = document.querySelectorAll(".rack");
  racks.forEach(function (r) { [].forEach.call(r.children, function (u, i) { u.style.setProperty("--i", Math.min(i, 9)); }); });
  if (racks.length && "IntersectionObserver" in window && !reduce) {
    var rio = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add("in"); rio.unobserve(x.target); } }); }, { rootMargin: "0px 0px -18% 0px" });
    racks.forEach(function (r) { rio.observe(r); });
  } else racks.forEach(function (r) { r.classList.add("in"); });

  /* the product scene: scrolling opens the name, turns the product, brings the facts */
  var pin = document.querySelector(".hero.pin"), fl = pin ? pin.querySelectorAll(".facts li") : [];
  if (pin && !reduce) {
    var scene = function () {
      var run = pin.offsetHeight - window.innerHeight, on = run > 80 && window.innerWidth > 900;
      var p = on ? Math.min(1, Math.max(0, -pin.getBoundingClientRect().top / run)) : 0;
      pin.style.setProperty("--p", p.toFixed(4));
      fl.forEach(function (li, i) { li.classList.toggle("on", !on || p > .12 + i * .24); });
    };
    scene(); window.addEventListener("scroll", scene, { passive: true }); window.addEventListener("resize", scene);
  }

  /* --- find ------------------------------------------------------------- */
  var find = document.querySelector(".find");
  if (find) {
    var input = find.querySelector("input");
    var clear = find.querySelector(".find-clear");
    var countEl = find.querySelector(".find-count");
    var out = find.querySelector(".find-results");
    var scope = find.dataset.scope;
    var root = find.dataset.root || "/";
    var NONE = find.dataset.none || "";
    var cards = [].slice.call(document.querySelectorAll(".card[data-find]"));
    var blocks = [].slice.call(document.querySelectorAll(".cat-block"));
    var index = null, loading = false, pending = "";

    var terms = function (q) {
      return q.toLowerCase().split(/\s+/).filter(Boolean);
    };
    var hits = function (hay, ts) {
      for (var i = 0; i < ts.length; i++) if (hay.indexOf(ts[i]) === -1) return false;
      return true;
    };
    var plural = function (n) { return n === 1 ? "1 product" : n + " products"; };

    /* scope "page": hide the cards that do not match, and any category block
       left with nothing in it. */
    function filterPage(q) {
      var ts = terms(q), shown = 0;
      cards.forEach(function (c) {
        var ok = !ts.length || hits(c.dataset.find, ts);
        c.classList.toggle("is-out", !ok);
        if (ok) shown++;
      });
      blocks.forEach(function (b) {
        var any = b.querySelector(".card:not(.is-out)");
        b.classList.toggle("is-empty", !any);
      });
      countEl.textContent = ts.length ? (shown ? plural(shown) : NONE) : "";
    }

    /* scope "all": one fetch of the index, then render matches as cards. */
    function render(rows, ts) {
      out.innerHTML = "";
      rows.forEach(function (r) {
        var a = document.createElement("a");
        a.className = "card";
        a.href = root + "products/" + r.s + "/";
        var media = document.createElement("span"), hold = document.createElement("span");
        media.className = "card-media stage"; hold.className = "shot is-" + r.k;
        var img = document.createElement("img");
        img.src = root + r.i; img.alt = ""; img.loading = "lazy";
        hold.appendChild(img); media.appendChild(hold);
        var body = document.createElement("span");
        body.className = "card-body";
        if (r.b) {
          var chip = document.createElement("span");
          chip.className = "chip"; chip.textContent = r.b;
          body.appendChild(chip);
        }
        var t = document.createElement("span");
        t.className = "card-title"; t.textContent = r.t;
        var l = document.createElement("span");
        l.className = "card-line"; l.textContent = r.l;
        body.appendChild(t); body.appendChild(l);
        a.appendChild(media); a.appendChild(body);
        out.appendChild(a);
      });
      out.hidden = !rows.length;
      countEl.textContent = ts.length ? (rows.length ? plural(rows.length) : NONE) : "";
    }

    function searchAll(q) {
      var ts = terms(q);
      if (!ts.length) { out.hidden = true; out.innerHTML = ""; countEl.textContent = ""; return; }
      if (!index) {
        pending = q;
        if (loading) return;
        loading = true;
        countEl.textContent = "";
        fetch(find.dataset.index).then(function (r) { return r.json(); }).then(function (rows) {
          index = rows; loading = false;
          if (pending) searchAll(pending);
        }).catch(function () {
          loading = false;
          countEl.textContent = NONE;
        });
        return;
      }
      var ts2 = terms(q);
      render(index.filter(function (r) {
        return hits((r.t + " " + r.b + " " + r.c.join(" ")).toLowerCase(), ts2);
      }).slice(0, 60), ts2);
    }

    var run = function () {
      var q = input.value.trim();
      clear.hidden = !q;
      if (scope === "all") searchAll(q); else filterPage(q);
    };
    var timer = null;
    input.addEventListener("input", function () {
      clearTimeout(timer);
      timer = setTimeout(run, 110);
    });
    input.addEventListener("search", run);
    clear.addEventListener("click", function () { input.value = ""; run(); input.focus(); });
    find.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && input.value) { input.value = ""; run(); }
    });
  }

})();
