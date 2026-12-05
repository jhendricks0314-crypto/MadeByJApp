/* ============================================================
   Made by J Woodworking — shared site behavior
   Informational site: nav, carousels, photo lightbox.
   Loaded with `defer`, so the DOM is ready when this runs.
   ============================================================ */

/* ---- Mobile nav ---- */
(function () {
  const t = document.querySelector(".nav-toggle");
  const l = document.querySelector(".nav-links");
  if (!t || !l) return;
  function setOpen(open) {
    l.classList.toggle("open", open);
    t.setAttribute("aria-expanded", open ? "true" : "false");
  }
  t.addEventListener("click", function (e) {
    e.stopPropagation();
    setOpen(!l.classList.contains("open"));
  });
  // Close after tapping a link, on Escape, or when tapping outside.
  l.addEventListener("click", function (e) { if (e.target.closest("a")) setOpen(false); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") setOpen(false); });
  document.addEventListener("click", function (e) {
    if (l.classList.contains("open") && !l.contains(e.target) && e.target !== t) setOpen(false);
  });
})();

/* ---- Hand-drawn flame divider ---- */
function flameSVG() {
  return '<svg class="flame-divider" viewBox="0 0 460 40" aria-hidden="true" focusable="false"><path d="M0 32 C 18 30 26 22 34 14 C 40 22 46 28 56 30 C 64 24 68 16 74 8 C 82 18 88 26 100 28 C 110 22 114 14 120 6 C 128 18 136 26 148 28 C 158 22 162 12 170 4 C 178 16 186 26 200 28 C 212 22 218 10 226 2 C 234 12 242 24 256 28 C 268 22 274 12 282 4 C 290 16 298 26 312 28 C 322 22 328 14 334 6 C 342 18 350 26 360 28 C 370 22 374 14 386 8 C 392 22 400 28 410 30 C 418 24 426 22 442 26 C 450 28 456 30 460 32 L 460 40 L 0 40 Z"/></svg>';
}
document.querySelectorAll("[data-flame]").forEach(function (el) { el.innerHTML = flameSVG(); });

/* ---- Footer year ---- */
document.querySelectorAll("[data-year]").forEach(function (el) {
  el.textContent = String(new Date().getFullYear());
});

/* ---- Helpers ---- */
var SHOP_EMAIL = "madebyj.woodworking@gmail.com";
function escapeHTML(s) {
  return String(s).replace(/[&<>"']/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
  });
}
function money(n) { return "$" + Number(n).toLocaleString("en-US"); }
function askHref(title) {
  return "mailto:" + SHOP_EMAIL + "?subject=" + encodeURIComponent("Question about " + title);
}

/* ============================================================
   Carousels — arrow buttons scroll the row
   ============================================================ */
function initCarousels() {
  document.querySelectorAll("[data-carousel]").forEach(function (wrap) {
    if (wrap.dataset.carInit) return;            // don't double-wire
    var track = wrap.querySelector(".carousel");
    var prev = wrap.querySelector(".carousel-btn.prev");
    var next = wrap.querySelector(".carousel-btn.next");
    if (!track) return;
    wrap.dataset.carInit = "1";
    var step = function () { return Math.max(track.clientWidth * 0.8, 260); };
    function update() {
      if (!prev || !next) return;
      var maxScroll = track.scrollWidth - track.clientWidth;
      prev.disabled = track.scrollLeft <= 4;
      next.disabled = track.scrollLeft >= maxScroll - 4;
    }
    if (prev) prev.addEventListener("click", function () { track.scrollBy({ left: -step(), behavior: "smooth" }); });
    if (next) next.addEventListener("click", function () { track.scrollBy({ left: step(), behavior: "smooth" }); });
    track.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    // Images can change scrollWidth as they load.
    track.querySelectorAll("img").forEach(function (im) {
      if (!im.complete) im.addEventListener("load", update, { once: true });
    });
    update();
  });
}
initCarousels();

/* ============================================================
   Local live preview: on localhost, read catalog.json in the
   browser and rebuild the gallery from it — so you can edit
   public/catalog.json, refresh, and see the change with no
   rebuild. On the live site this does nothing; the gallery stays
   the static, pre-built version (faster + search-friendly).
   ============================================================ */
function isLocalPreview() {
  var h = location.hostname;
  return h === "localhost" || h === "127.0.0.1" || h === "::1" || h === "0.0.0.0" ||
    h.endsWith(".local") ||
    /^(192\.168\.|10\.|172\.(1[6-9]|2\d|3[01])\.)/.test(h);
}
function liveRefreshGallery() {
  var host = document.getElementById("gallerySections");
  if (!host || !isLocalPreview()) return Promise.resolve();
  return fetch("/catalog.json", { cache: "no-store" })
    .then(function (res) { return res.ok ? res.json() : null; })
    .then(function (cat) {
      if (!cat || !cat.sections || !cat.products) return;

      var card = function (key, info) {
        var img = "/catalog/" + key;
        var t = escapeHTML(info.title);
        var dims = (info.dimensions || "").trim();
        var dimsHtml = dims ? '<span class="dims">' + escapeHTML(dims) + "</span>" : "";
        var priceHtml = info.price ? '<span class="price">' + money(info.price) + "</span>" : "";
        var ask = '<a class="btn btn--sm btn--ghost" href="' + escapeHTML(askHref(info.title)) + '">Ask about this</a>';
        return '<article class="board-card" data-image="' + img + '" data-title="' + t +
          '" data-price="' + (info.price || "") + '" data-dimensions="' + escapeHTML(dims) + '">' +
          '<img class="photo" src="' + img + '" loading="lazy" decoding="async" alt="' + t +
          ' — handmade wood-burned board by Made by J Woodworking">' +
          '<div class="body"><h3 class="title">' + t + "</h3>" + dimsHtml +
          '<div class="row">' + priceHtml + ask + "</div></div></article>";
      };

      var html = "";
      cat.sections.forEach(function (sec) {
        var items = Object.keys(cat.products).filter(function (k) { return k.indexOf(sec.id + "/") === 0; });
        if (!items.length) return;
        var cards = items.map(function (k) { return card(k, cat.products[k]); }).join("");
        var noun = items.length === 1 ? "piece" : "pieces";
        html += '<section class="carousel-section" aria-labelledby="sec-' + escapeHTML(sec.id) + '">' +
          '<div class="carousel-head"><h2 id="sec-' + escapeHTML(sec.id) + '">' + escapeHTML(sec.title) +
          '</h2><span class="count">' + items.length + " " + noun + "</span></div>" +
          '<div class="carousel-wrap" data-carousel>' +
          '<button class="carousel-btn prev" type="button" aria-label="Scroll left">&#8249;</button>' +
          '<div class="carousel" tabindex="0" role="group" aria-label="' + escapeHTML(sec.title) + ' photos">' + cards + "</div>" +
          '<button class="carousel-btn next" type="button" aria-label="Scroll right">&#8250;</button>' +
          "</div></section>";
      });
      host.innerHTML = html;
      initCarousels();
    })
    .catch(function () { /* file:// or not served — keep the static cards */ });
}
liveRefreshGallery();

/* ============================================================
   Lightbox — click a board photo to view it full screen, move
   left/right through the pieces, with the name, size and price
   in a caption at the bottom. Blank fields stay hidden.
   ============================================================ */
(function () {
  var lb, lbImg, lbTitle, lbDims, lbPrice, lbAsk, lbPrev, lbNext, lbClose;
  var items = [], idx = 0, lastFocus = null;

  function build() {
    if (lb) return;
    lb = document.createElement("div");
    lb.className = "lightbox";
    lb.id = "lightbox";
    lb.setAttribute("role", "dialog");
    lb.setAttribute("aria-modal", "true");
    lb.setAttribute("aria-label", "Photo viewer");
    lb.hidden = true;
    lb.innerHTML =
      '<button class="lb-close" type="button" aria-label="Close viewer">&times;</button>' +
      '<button class="lb-nav lb-prev" type="button" aria-label="Previous piece">&#8249;</button>' +
      '<button class="lb-nav lb-next" type="button" aria-label="Next piece">&#8250;</button>' +
      '<figure class="lb-figure">' +
      '<img class="lb-img" alt="">' +
      '<figcaption class="lb-caption">' +
      '<h2 class="lb-title"></h2>' +
      '<p class="lb-dims"></p>' +
      '<div class="lb-meta"><span class="lb-price"></span>' +
      '<a class="lb-ask btn btn--sm" href="#">Ask about this</a></div>' +
      "</figcaption></figure>";
    document.body.appendChild(lb);
    lbImg = lb.querySelector(".lb-img");
    lbTitle = lb.querySelector(".lb-title");
    lbDims = lb.querySelector(".lb-dims");
    lbPrice = lb.querySelector(".lb-price");
    lbAsk = lb.querySelector(".lb-ask");
    lbPrev = lb.querySelector(".lb-prev");
    lbNext = lb.querySelector(".lb-next");
    lbClose = lb.querySelector(".lb-close");

    lbClose.addEventListener("click", close);
    lbPrev.addEventListener("click", function (e) { e.stopPropagation(); show(idx - 1); });
    lbNext.addEventListener("click", function (e) { e.stopPropagation(); show(idx + 1); });
    lb.addEventListener("click", function (e) {
      if (e.target === lb || e.target === lbImg || e.target.classList.contains("lb-figure")) close();
    });

    // Swipe on touch devices
    var sx = null, sy = null;
    lb.addEventListener("touchstart", function (e) {
      sx = e.touches[0].clientX; sy = e.touches[0].clientY;
    }, { passive: true });
    lb.addEventListener("touchend", function (e) {
      if (sx === null) return;
      var dx = e.changedTouches[0].clientX - sx;
      var dy = e.changedTouches[0].clientY - sy;
      sx = sy = null;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy)) show(dx < 0 ? idx + 1 : idx - 1);
    }, { passive: true });
  }

  function gather() {
    items = Array.prototype.slice.call(document.querySelectorAll(".board-card")).map(function (c) {
      var photo = c.querySelector(".photo");
      return {
        image: c.dataset.image || (photo ? photo.getAttribute("src") : ""),
        title: c.dataset.title || "",
        price: c.dataset.price ? Number(c.dataset.price) : 0,
        dims: c.dataset.dimensions || "",
        el: c
      };
    });
  }

  function show(i) {
    if (!items.length) return;
    idx = (i + items.length) % items.length;      // wrap around
    var it = items[idx];
    lbImg.src = it.image;
    lbImg.alt = it.title + " — handmade wood-burned board by Made by J Woodworking";
    lbTitle.textContent = it.title;
    if (it.dims) { lbDims.textContent = it.dims; lbDims.hidden = false; }
    else { lbDims.textContent = ""; lbDims.hidden = true; }
    if (it.price) { lbPrice.textContent = money(it.price); lbPrice.hidden = false; }
    else { lbPrice.textContent = ""; lbPrice.hidden = true; }
    lbAsk.href = askHref(it.title);
    var multi = items.length > 1;
    lbPrev.hidden = !multi;
    lbNext.hidden = !multi;
  }

  function openAt(card) {
    build();
    gather();
    var i = -1;
    for (var n = 0; n < items.length; n++) { if (items[n].el === card) { i = n; break; } }
    show(i < 0 ? 0 : i);
    lastFocus = document.activeElement;
    lb.hidden = false;
    lb.classList.add("open");
    document.documentElement.classList.add("lb-locked");
    lbClose.focus();
  }

  function close() {
    if (!lb || lb.hidden) return;
    lb.classList.remove("open");
    lb.hidden = true;
    document.documentElement.classList.remove("lb-locked");
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  // Delegated, so it covers the pre-built gallery and the live-refreshed one.
  document.addEventListener("click", function (e) {
    var photo = e.target.closest ? e.target.closest(".photo") : null;
    if (!photo) return;
    var card = photo.closest(".board-card");
    if (!card) return;
    e.preventDefault();
    openAt(card);
  });

  document.addEventListener("keydown", function (e) {
    if (!lb || lb.hidden) return;
    if (e.key === "Escape") { e.stopPropagation(); close(); }
    else if (e.key === "ArrowLeft") show(idx - 1);
    else if (e.key === "ArrowRight") show(idx + 1);
    else if (e.key === "Tab") {
      // keep focus inside the viewer
      var f = Array.prototype.slice.call(
        lb.querySelectorAll("button:not([hidden]), a[href]:not([hidden])")
      ).filter(function (el) { return el.offsetParent !== null; });
      if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });
})();
