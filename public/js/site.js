/* ============================================================
   Made by J Woodworking — shared site behavior
   Informational site: navigation and a full-screen photo viewer.
   Loaded with `defer`, so the DOM is ready when this runs.
   ============================================================ */

/* ---- Mobile nav ---- */
(function () {
  var t = document.querySelector(".nav-toggle");
  var l = document.querySelector(".nav-links");
  if (!t || !l) return;
  function setOpen(open) {
    l.classList.toggle("open", open);
    t.setAttribute("aria-expanded", open ? "true" : "false");
  }
  t.addEventListener("click", function (e) {
    e.stopPropagation();
    setOpen(!l.classList.contains("open"));
  });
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

/* ---- Helper ---- */
function escapeHTML(s) {
  return String(s).replace(/[&<>"']/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
  });
}

/* ============================================================
   Local live preview: when you're looking at the site on your own
   computer, read the photo folder directly and rebuild the grid from
   it — so dropping a new photo into public/catalog/ shows up on a
   refresh, with no rebuild. Needs a dev server that lists folders
   (python -m http.server does). On the live site this does nothing:
   visitors get the pre-built grid, which is faster and search-friendly.
   ============================================================ */
function isLocalPreview() {
  var h = location.hostname;
  return h === "localhost" || h === "127.0.0.1" || h === "::1" || h === "0.0.0.0" ||
    h.endsWith(".local") ||
    /^(192\.168\.|10\.|172\.(1[6-9]|2\d|3[01])\.)/.test(h);
}
function naturalKey(s) {
  return s.replace(/\d+/g, function (n) { return n.padStart(10, "0"); }).toLowerCase();
}
function titleFromFilename(name) {
  var base = name.replace(/\.[^.]+$/, "");
  if (/^(img|dsc|dscn|dcim|pxl|photo|image|gopr|mvimg|screenshot)[\W_]*[\d_-]+$/i.test(base) ||
      /^[\d\W_]+$/.test(base)) return null;        // camera noise, not a name
  base = base.replace(/^\d+\s*[-_. ]\s*/, "");   // drop an "01-" ordering prefix
  var words = base.replace(/[-_]+/g, " ").replace(/\s+/g, " ").trim();
  if (!words) return null;
  return words.replace(/\w\S*/g, function (w) {
    return w.charAt(0).toUpperCase() + w.slice(1).toLowerCase();
  });
}
function liveRefreshGallery() {
  var host = document.getElementById("gallerySections");
  if (!host || !isLocalPreview()) return;
  fetch("/catalog/", { cache: "no-store" })
    .then(function (r) { return r.ok ? r.text() : null; })
    .then(function (listing) {
      if (!listing) return;                         // no folder listing available
      var doc = new DOMParser().parseFromString(listing, "text/html");
      var files = [];
      Array.prototype.forEach.call(doc.querySelectorAll("a[href]"), function (a) {
        var href = a.getAttribute("href").split("?")[0].split("#")[0];
        if (/\.(jpe?g|png|webp|gif|avif)$/i.test(href)) {
          files.push(decodeURIComponent(href.replace(/^.*\//, "")));
        }
      });
      if (!files.length) return;                    // nothing there — keep what's rendered
      files.sort(function (a, b) { return naturalKey(a) < naturalKey(b) ? -1 : 1; });
      var tiles = files.map(function (f) {
        var src = "/catalog/" + encodeURIComponent(f);
        var name = titleFromFilename(f);
        var desc = name ? name + " \u2014 handmade wood-burned board by Made by J Woodworking"
                        : "Handmade wood-burned board by Made by J Woodworking";
        var label = name ? "View " + name + " larger" : "View this photo larger";
        return '<button class="tile" type="button" data-image="' + escapeHTML(src) +
          '" aria-label="' + escapeHTML(label) + '">' +
          '<img class="photo" src="' + escapeHTML(src) + '" loading="lazy" decoding="async" alt="' +
          escapeHTML(desc) + '"></button>';
      }).join("");
      host.innerHTML = '<div class="photo-grid">' + tiles + "</div>";
    })
    .catch(function () { /* file:// or no listing — keep the pre-built grid */ });
}
liveRefreshGallery();

/* ============================================================
   Photo viewer — click a photo to open it full screen.
   Picture only: no names, no prices. Click (or tap) the photo to
   zoom in and drag to look around; close with the X button, the
   Escape key, or by clicking the dark area around the photo.
   ============================================================ */
(function () {
  var ZOOM = 2.5;
  var lb, lbImg, lbPrev, lbNext, lbClose, lbCount;
  var items = [], idx = 0, lastFocus = null;
  var zoom = 1, tx = 0, ty = 0;
  var dragging = false, moved = false, startX = 0, startY = 0, baseTx = 0, baseTy = 0;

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
      '<button class="lb-close" type="button" aria-label="Close photo viewer" title="Close (Esc)">&times;</button>' +
      '<button class="lb-nav lb-prev" type="button" aria-label="Previous photo">&#8249;</button>' +
      '<button class="lb-nav lb-next" type="button" aria-label="Next photo">&#8250;</button>' +
      '<p class="lb-hint">Click the photo to zoom in &middot; Esc to close</p>' +
      '<figure class="lb-figure"><img class="lb-img" alt=""></figure>' +
      '<p class="lb-count" aria-live="polite"></p>';
    document.body.appendChild(lb);
    lbImg = lb.querySelector(".lb-img");
    lbPrev = lb.querySelector(".lb-prev");
    lbNext = lb.querySelector(".lb-next");
    lbClose = lb.querySelector(".lb-close");
    lbCount = lb.querySelector(".lb-count");

    lbClose.addEventListener("click", function (e) { e.stopPropagation(); close(); });
    lbPrev.addEventListener("click", function (e) { e.stopPropagation(); show(idx - 1); });
    lbNext.addEventListener("click", function (e) { e.stopPropagation(); show(idx + 1); });

    // Clicking the dark area around the photo closes the viewer.
    lb.addEventListener("click", function (e) {
      if (e.target === lb || e.target.classList.contains("lb-figure")) close();
    });

    /* ---- zoom + pan ---- */
    lbImg.addEventListener("click", function (e) {
      e.stopPropagation();                 // don't let it reach the backdrop
      if (moved) { moved = false; return; } // that was a drag, not a click
      if (zoom === 1) zoomInAt(e.clientX, e.clientY); else resetZoom();
    });
    lbImg.addEventListener("pointerdown", function (e) {
      if (zoom === 1) return;
      dragging = true; moved = false;
      startX = e.clientX; startY = e.clientY; baseTx = tx; baseTy = ty;
      lb.classList.add("panning");
      if (lbImg.setPointerCapture) { try { lbImg.setPointerCapture(e.pointerId); } catch (err) {} }
    });
    lbImg.addEventListener("pointermove", function (e) {
      if (!dragging) return;
      var dx = e.clientX - startX, dy = e.clientY - startY;
      if (Math.abs(dx) > 4 || Math.abs(dy) > 4) moved = true;
      tx = baseTx + dx; ty = baseTy + dy;
      clampPan(); applyTransform();
    });
    function endDrag() { dragging = false; lb.classList.remove("panning"); }
    lbImg.addEventListener("pointerup", endDrag);
    lbImg.addEventListener("pointercancel", endDrag);
    // Don't let the browser drag the image as a file
    lbImg.addEventListener("dragstart", function (e) { e.preventDefault(); });

    /* ---- swipe between photos (only when not zoomed in) ---- */
    var sx = null, sy = null;
    lb.addEventListener("touchstart", function (e) {
      if (zoom !== 1) { sx = null; return; }
      sx = e.touches[0].clientX; sy = e.touches[0].clientY;
    }, { passive: true });
    lb.addEventListener("touchend", function (e) {
      if (sx === null || zoom !== 1) return;
      var dx = e.changedTouches[0].clientX - sx;
      var dy = e.changedTouches[0].clientY - sy;
      sx = sy = null;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy)) show(dx < 0 ? idx + 1 : idx - 1);
    }, { passive: true });
  }

  function applyTransform() {
    lbImg.style.transform = "translate(" + tx + "px," + ty + "px) scale(" + zoom + ")";
  }
  function clampPan() {
    // keep the picture from being dragged off the screen
    var w = lbImg.offsetWidth * zoom, h = lbImg.offsetHeight * zoom;
    var maxX = Math.max(0, (w - window.innerWidth) / 2 + 20);
    var maxY = Math.max(0, (h - window.innerHeight) / 2 + 20);
    tx = Math.max(-maxX, Math.min(maxX, tx));
    ty = Math.max(-maxY, Math.min(maxY, ty));
  }
  function zoomInAt(clientX, clientY) {
    var r = lbImg.getBoundingClientRect();
    var dx = clientX - (r.left + r.width / 2);
    var dy = clientY - (r.top + r.height / 2);
    zoom = ZOOM;
    tx = -dx * ZOOM; ty = -dy * ZOOM;      // bring the clicked spot to the middle
    clampPan(); applyTransform();
    lb.classList.add("zoomed");
  }
  function resetZoom() {
    zoom = 1; tx = 0; ty = 0;
    lb.classList.remove("zoomed", "panning");
    applyTransform();
  }

  function gather() {
    items = Array.prototype.slice.call(document.querySelectorAll(".tile")).map(function (c) {
      var photo = c.querySelector(".photo");
      return {
        image: c.dataset.image || (photo ? photo.getAttribute("src") : ""),
        title: c.dataset.title || "",
        alt: photo ? photo.getAttribute("alt") || "" : "",
        el: c
      };
    });
  }

  function show(i) {
    if (!items.length) return;
    idx = (i + items.length) % items.length;      // wrap around
    resetZoom();
    var it = items[idx];
    lbImg.src = it.image;
    lbImg.alt = it.alt || (it.title ? it.title + " — handmade wood-burned board by Made by J Woodworking"
                                    : "Handmade wood-burned board by Made by J Woodworking");
    lbCount.textContent = (idx + 1) + " / " + items.length;
    var multi = items.length > 1;
    lbPrev.hidden = !multi;
    lbNext.hidden = !multi;
  }

  function openAt(tile) {
    build();
    gather();
    var i = -1;
    for (var n = 0; n < items.length; n++) { if (items[n].el === tile) { i = n; break; } }
    show(i < 0 ? 0 : i);
    lastFocus = document.activeElement;
    lb.hidden = false;
    lb.classList.add("open");
    document.documentElement.classList.add("lb-locked");
    lbClose.focus();
  }

  function close() {
    if (!lb || lb.hidden) return;
    resetZoom();
    lb.classList.remove("open");
    lb.hidden = true;
    document.documentElement.classList.remove("lb-locked");
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  // Delegated, so it covers the pre-built grid and the live-refreshed one.
  document.addEventListener("click", function (e) {
    var tile = e.target.closest ? e.target.closest(".tile") : null;
    if (!tile) return;
    e.preventDefault();
    openAt(tile);
  });

  document.addEventListener("keydown", function (e) {
    if (!lb || lb.hidden) return;
    if (e.key === "Escape") { e.stopPropagation(); close(); }
    else if (e.key === "ArrowLeft") show(idx - 1);
    else if (e.key === "ArrowRight") show(idx + 1);
    else if (e.key === "Tab") {
      var f = Array.prototype.slice.call(
        lb.querySelectorAll("button:not([hidden])")
      ).filter(function (el) { return el.offsetParent !== null; });
      if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });

  window.addEventListener("resize", function () { if (lb && !lb.hidden && zoom !== 1) resetZoom(); });
})();

/* ============================================================
   Contact form.
   The form is submitted in the background to Netlify Forms, which
   emails the shop — the visitor's own email app is never involved.
   If the host isn't accepting the form (for example form detection
   is switched off in Netlify), we catch that and show the shop's
   address with the message ready to go, instead of dumping the
   visitor on a 404 page.
   ============================================================ */
(function () {
  var f = document.getElementById("contactForm");
  if (!f) return;
  var btn = document.getElementById("contactSubmit");
  var status = document.getElementById("formStatus");
  var fallbackTo = f.getAttribute("data-fallback-email") || "";

  function val(id) {
    var el = document.getElementById(id);
    return el && el.value ? el.value.trim() : "";
  }
  function say(html, kind) {
    if (!status) return;
    status.hidden = false;
    status.className = "form-status " + (kind || "");
    status.innerHTML = html;
  }
  function encodeForm(form) {
    var parts = [], els = form.elements;
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (!el.name || el.disabled) continue;
      if (el.type === "submit" || el.type === "button") continue;
      parts.push(encodeURIComponent(el.name) + "=" + encodeURIComponent(el.value || ""));
    }
    return parts.join("&");
  }
  function mailtoFallback() {
    var name = val("name"), email = val("email"), phone = val("phone");
    var subject = val("subject"), message = val("message");
    var subjectLine = (subject || "Website enquiry") + (name ? " \u2014 " + name : "");
    var lines = [];
    if (name) lines.push("Name: " + name);
    if (email) lines.push("Email: " + email);
    if (phone) lines.push("Phone: " + phone);
    if (subject) lines.push("About: " + subject);
    lines.push("", message);
    return "mailto:" + fallbackTo +
      "?subject=" + encodeURIComponent(subjectLine) +
      "&body=" + encodeURIComponent(lines.join("\n"));
  }
  function failed() {
    if (btn) { btn.disabled = false; btn.textContent = "Send message"; }
    say('Sorry &mdash; the message couldn\'t be sent automatically just now. ' +
        'Please email <a href="mailto:' + fallbackTo + '">' + fallbackTo + '</a>, ' +
        'or <a href="' + mailtoFallback() + '">open it in your email app</a> with ' +
        'everything already filled in.', "is-error");
  }

  f.addEventListener("submit", function (e) {
    if (typeof fetch !== "function") return;     // very old browser: let it post normally
    e.preventDefault();
    if (btn) { btn.disabled = true; btn.textContent = "Sending\u2026"; }
    say("Sending\u2026", "");

    fetch("/", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: encodeForm(f)
    }).then(function (res) {
      if (!res.ok) { failed(); return; }
      f.reset();
      if (btn) { btn.disabled = false; btn.textContent = "Send message"; }
      say("Thanks &mdash; your message has been sent to the workshop. " +
          "You'll get a reply at the address you gave.", "is-ok");
    }).catch(function () { failed(); });
  });
})();
