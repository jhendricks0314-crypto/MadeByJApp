/* ============================================================
   Made by J Woodworking — Customizer (v3)
   ------------------------------------------------------------
   What changed from v2:
     • MULTIPLE designs on one board (was: a single decal).
     • Customers can UPLOAD their own SVG and place it like a decal.
       Uploaded SVGs are SANITIZED in the browser before use.
     • The finished board is RENDERED TO A PNG so the order email
       can include exactly what the customer designed.
     • Uploaded artwork stays in the customer's browser until they
       check out — nobody else can see it. (Privacy by design.)

   This module is self-contained. It runs only on /customize.html
   (it bails immediately if there's no #stage on the page), so it is
   safe to load on every page alongside site.js.

   It expects window.__CUSTOMIZE__ = { boards:[...], decals:[...], fee }
   (injected by build_pages.py) and uses the cart helpers that
   site.js attaches to window: cartAdd() and toast().
   ============================================================ */
(function () {
  "use strict";

  const stage = document.getElementById("stage");
  if (!stage) return; // not the customize page

  const cfg = window.__CUSTOMIZE__ || { boards: [], decals: [], fee: 0 };
  const FEE = Number(cfg.fee || 0);
  const baseImg = document.getElementById("boardBase");
  const hint = document.getElementById("stageHint");

  // Cart helpers live on window (set by site.js). Fall back gracefully.
  const toast = (m) => (window.toast ? window.toast(m) : console.log(m));
  const cartAdd = (i) => (window.cartAdd ? window.cartAdd(i) : null);

  // ----------------------------------------------------------------
  // SECURITY: sanitize an uploaded SVG before we ever inject it.
  //
  // SVG is XSS-capable: <script>, onload=, <foreignObject>, external
  // references via href/xlink:href, etc. We parse the file as XML,
  // walk every node, and strip anything dangerous. Only after this
  // passes do we put the markup on the page. This matters now because
  // an uploaded file is untrusted input — and matters even more if a
  // design is ever shown to anyone other than its author.
  // ----------------------------------------------------------------
  const BANNED_TAGS = new Set([
    "script", "foreignobject", "iframe", "embed", "object",
    "audio", "video", "animate", "animatetransform", "animatemotion",
    "set", "handler", "listener", "use" // <use> can pull external refs; drop it
  ]);

  function sanitizeSVG(rawText) {
    let doc;
    try {
      doc = new DOMParser().parseFromString(rawText, "image/svg+xml");
    } catch (e) {
      return null;
    }
    // Parser error?
    if (doc.getElementsByTagName("parsererror").length) return null;

    const svg = doc.documentElement;
    if (!svg || svg.nodeName.toLowerCase() !== "svg") return null;

    // Scrub dangerous attributes off a single element (used for the root
    // <svg> and, recursively, every descendant).
    const scrubAttrs = (node) => {
      [...node.attributes].forEach((attr) => {
        const name = attr.name.toLowerCase();
        const val = (attr.value || "").trim().toLowerCase();
        const isEventHandler = name.startsWith("on");
        const isRef = name === "href" || name === "xlink:href" || name === "src";
        const hasScriptUri =
          val.startsWith("javascript:") ||
          val.startsWith("data:text/html") ||
          val.includes("</script");
        const isExternalRef = isRef && !val.startsWith("#");
        const styleHasUrl = name === "style" && val.includes("url(");
        if (isEventHandler || hasScriptUri || isExternalRef || styleHasUrl) {
          node.removeAttribute(attr.name);
        }
      });
    };

    // Clean the root element's own attributes.
    scrubAttrs(svg);

    const walk = (node) => {
      // Iterate a static copy because we mutate as we go.
      [...node.childNodes].forEach((child) => {
        if (child.nodeType === 1 /* element */) {
          const tag = child.nodeName.toLowerCase();
          if (BANNED_TAGS.has(tag)) {
            child.remove();
            return;
          }
          // Strip dangerous attributes.
          scrubAttrs(child);
          walk(child);
        } else if (child.nodeType === 8 /* comment */) {
          child.remove();
        }
      });
    };
    walk(svg);

    // Normalize: remove fixed width/height so CSS sizes it; make sure it
    // can be tinted like the built-in decals.
    svg.removeAttribute("width");
    svg.removeAttribute("height");

    const out = new XMLSerializer().serializeToString(svg);
    // Final guard: if somehow "<script" survived, reject outright.
    if (/<script/i.test(out)) return null;
    return out;
  }

  // ----------------------------------------------------------------
  // State: a board + an ARRAY of placed designs (was a single decal).
  // Each design: { uid, kind:'decal'|'upload', id, title, svg,
  //                x, y, scale, rot }
  // 'kind' matters at checkout: built-in decals are priced/looked up
  // on the server by id; uploads are flagged so the shop reviews them.
  // ----------------------------------------------------------------
  let state = { boardId: null, board: null, designs: [], selectedUid: null };
  let uidSeq = 0;
  const nextUid = () => "d" + (++uidSeq) + "_" + Date.now().toString(36);

  // ---- Board selection -------------------------------------------
  function selectBoard(b) {
    state.boardId = b.id;
    state.board = b;
    baseImg.src = b.image;
    baseImg.style.display = "block";
    if (hint) hint.style.display = "none";
    document.querySelectorAll("[data-board-opt]").forEach((o) =>
      o.classList.toggle("active", o.dataset.boardOpt === b.id)
    );
    updateSummary();
  }

  // ---- Add a built-in decal --------------------------------------
  async function addDecal(d) {
    let svg = "";
    try {
      const r = await fetch(d.file);
      svg = await r.text();
    } catch (e) {
      toast("Couldn't load that design");
      return;
    }
    // Built-in decals are trusted, but run them through the same
    // normalizer so sizing/tinting behaves identically to uploads.
    svg = svg.replace(/<svg([^>]*)>/i, (m, attrs) =>
      `<svg${attrs.replace(/\s(width|height)="[^"]*"/gi, "")}>`
    );
    placeDesign({ kind: "decal", id: d.id, title: d.title, svg });
  }

  // ---- Add an uploaded SVG ---------------------------------------
  function handleUpload(fileList) {
    const files = [...fileList];
    if (!files.length) return;
    files.forEach((file) => {
      // Accept only SVG, and cap size so a huge file can't wedge the page.
      const isSvg =
        file.type === "image/svg+xml" || /\.svg$/i.test(file.name || "");
      if (!isSvg) {
        toast(`"${file.name}" isn't an SVG — skipped`);
        return;
      }
      if (file.size > 1024 * 1024) {
        toast(`"${file.name}" is over 1 MB — skipped`);
        return;
      }
      const reader = new FileReader();
      reader.onload = () => {
        const clean = sanitizeSVG(String(reader.result || ""));
        if (!clean) {
          toast(`Couldn't read "${file.name}" as a safe SVG`);
          return;
        }
        placeDesign({
          kind: "upload",
          id: null,
          title: (file.name || "your design").replace(/\.svg$/i, ""),
          svg: clean,
        });
      };
      reader.onerror = () => toast(`Couldn't read "${file.name}"`);
      reader.readAsText(file);
    });
  }

  // ---- Place any design on the stage -----------------------------
  function placeDesign(partial) {
    const uid = nextUid();
    // Stagger new pieces a touch so stacked adds don't hide each other.
    const n = state.designs.length;
    const design = {
      uid,
      x: (n % 4) * 18 - 27,
      y: Math.floor(n / 4) * 18 - 9,
      scale: 1,
      rot: 0,
      ...partial,
    };
    state.designs.push(design);
    state.selectedUid = uid;
    renderDesigns();
    updateSummary();
  }

  // ---- Render all designs ----------------------------------------
  const els = new Map(); // uid -> DOM element

  function renderDesigns() {
    // Remove DOM for designs that no longer exist.
    [...els.keys()].forEach((uid) => {
      if (!state.designs.find((d) => d.uid === uid)) {
        els.get(uid).remove();
        els.delete(uid);
      }
    });
    // Create/update DOM for current designs.
    state.designs.forEach((d) => {
      let el = els.get(d.uid);
      if (!el) {
        el = document.createElement("div");
        el.className = "decal";
        el.dataset.uid = d.uid;
        el.innerHTML =
          '<div class="svg-host" data-svg></div>' +
          '<div class="rot" data-role="rot" title="Rotate">&#8635;</div>' +
          '<div class="handle" data-role="resize" title="Resize"></div>' +
          '<button class="decal-del" data-role="del" title="Remove">&times;</button>';
        stage.appendChild(el);
        attachInteractions(el, d.uid);
        els.set(d.uid, el);
      }
      el.querySelector("[data-svg]").innerHTML = d.svg;
      el.classList.toggle("selected", d.uid === state.selectedUid);
      applyTransform(d, el);
    });
  }

  function applyTransform(d, el) {
    el.style.transform =
      `translate(-50%,-50%) translate(${d.x}px,${d.y}px) rotate(${d.rot}deg) scale(${d.scale})`;
  }

  const findDesign = (uid) => state.designs.find((d) => d.uid === uid);

  // ---- Drag / resize / rotate / delete / select -----------------
  function attachInteractions(el, uid) {
    let mode = null,
      start = null;

    const onDown = (e) => {
      const d = findDesign(uid);
      if (!d) return;
      state.selectedUid = uid; // bring to front of attention
      els.forEach((node, u) => node.classList.toggle("selected", u === uid));

      const role = e.target.dataset.role;
      if (role === "del") {
        removeDesign(uid);
        e.preventDefault();
        e.stopPropagation();
        return;
      }
      mode = role || "move";
      const r = stage.getBoundingClientRect();
      const cx = r.left + r.width / 2 + d.x;
      const cy = r.top + r.height / 2 + d.y;
      start = {
        px: e.clientX,
        py: e.clientY,
        x: d.x,
        y: d.y,
        scale: d.scale,
        rot: d.rot,
        cx,
        cy,
        d0: Math.hypot(e.clientX - cx, e.clientY - cy),
        a0: Math.atan2(e.clientY - cy, e.clientX - cx),
      };
      try { el.setPointerCapture(e.pointerId); } catch (_) {}
      el.style.cursor = "grabbing";
      e.preventDefault();
      e.stopPropagation();
    };

    const onMove = (e) => {
      if (!mode || !start) return;
      const d = findDesign(uid);
      if (!d) return;
      if (mode === "move") {
        d.x = start.x + (e.clientX - start.px);
        d.y = start.y + (e.clientY - start.py);
      } else if (mode === "resize") {
        const dist = Math.hypot(e.clientX - start.cx, e.clientY - start.cy);
        d.scale = Math.max(0.25, Math.min(4, start.scale * (dist / (start.d0 || 1))));
      } else if (mode === "rot") {
        const ang = Math.atan2(e.clientY - start.cy, e.clientX - start.cx);
        d.rot = start.rot + ((ang - start.a0) * 180) / Math.PI;
      }
      applyTransform(d, el);
    };

    const onUp = (e) => {
      mode = null;
      start = null;
      el.style.cursor = "grab";
      try { el.releasePointerCapture(e.pointerId); } catch (_) {}
      updateSummary();
    };

    el.addEventListener("pointerdown", onDown);
    el.addEventListener("pointermove", onMove);
    el.addEventListener("pointerup", onUp);
    el.addEventListener("pointercancel", onUp);
  }

  function removeDesign(uid) {
    state.designs = state.designs.filter((d) => d.uid !== uid);
    if (state.selectedUid === uid) {
      state.selectedUid = state.designs.length
        ? state.designs[state.designs.length - 1].uid
        : null;
    }
    renderDesigns();
    updateSummary();
  }

  // ---- Toolbar buttons (act on the SELECTED design) --------------
  document.querySelectorAll("[data-ctl]").forEach((b) =>
    b.addEventListener("click", () => {
      const d = findDesign(state.selectedUid);
      if (!d) {
        toast("Add a design first");
        return;
      }
      const el = els.get(d.uid);
      const k = b.dataset.ctl;
      if (k === "bigger") d.scale = Math.min(4, d.scale * 1.12);
      if (k === "smaller") d.scale = Math.max(0.25, d.scale / 1.12);
      if (k === "rotateL") d.rot -= 15;
      if (k === "rotateR") d.rot += 15;
      if (k === "center") { d.x = 0; d.y = 0; }
      if (k === "remove") { removeDesign(d.uid); return; }
      if (k === "clear") { state.designs = []; state.selectedUid = null; renderDesigns(); updateSummary(); return; }
      if (el) applyTransform(d, el);
      updateSummary();
    })
  );

  // ---- Summary + price -------------------------------------------
  function customPrice() {
    if (!state.board) return 0;
    // Board price + one customization fee if ANY design is applied.
    // (Matches the server: the fee is per customized board, not per decal.)
    const hasDesign = state.designs.length > 0;
    return Number(state.board.price) + (hasDesign ? FEE : 0);
  }

  function money(n) {
    return "$" + Number(n).toLocaleString(undefined, { minimumFractionDigits: 0 });
  }

  function updateSummary() {
    const box = document.getElementById("custSummary");
    const addBtn = document.getElementById("custAdd");
    if (!box) return;
    if (!state.board) {
      box.innerHTML = '<div class="line"><span>Pick a board to begin</span><span></span></div>';
      if (addBtn) addBtn.disabled = true;
      return;
    }
    const hasDesign = state.designs.length > 0;
    const uploads = state.designs.filter((d) => d.kind === "upload").length;
    let rows = `<div class="line"><span>${state.board.title}</span><span>${money(state.board.price)}</span></div>`;
    if (hasDesign) {
      const label = state.designs.length === 1 ? "1 design" : `${state.designs.length} designs`;
      const extra = uploads ? ` (${uploads} uploaded)` : "";
      rows += `<div class="line"><span>Customization — ${label}${extra}</span><span>${money(FEE)}</span></div>`;
    }
    rows += `<div class="total"><span>Total</span><span>${money(customPrice())}</span></div>`;
    if (uploads) {
      rows += `<div class="line" style="font-size:.8rem;margin-top:8px;color:var(--grain);"><span>Uploaded artwork is reviewed by the shop before your card is charged.</span><span></span></div>`;
    }
    box.innerHTML = rows;
    if (addBtn) addBtn.disabled = false;
  }

  // ----------------------------------------------------------------
  // Render the finished board to a PNG (board image + all designs).
  // We rasterize each SVG to an <img>, composite onto a canvas at the
  // same relative positions/scales/rotations shown on screen, and
  // return a data URL. This is what gets stored (Netlify Blobs) and
  // linked in the order email so the shop sees exactly the design.
  // ----------------------------------------------------------------
  function svgToImage(svgMarkup, tint) {
    return new Promise((resolve) => {
      // Force a fill colour so the burned look matches the stage.
      let markup = svgMarkup;
      if (tint && !/fill=/.test(markup.slice(0, 200))) {
        markup = markup.replace(/<svg/i, `<svg fill="${tint}"`);
      }
      const blob = new Blob([markup], { type: "image/svg+xml;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const img = new Image();
      img.onload = () => { resolve(img); URL.revokeObjectURL(url); };
      img.onerror = () => { resolve(null); URL.revokeObjectURL(url); };
      img.src = url;
    });
  }

  function loadImg(src) {
    return new Promise((resolve) => {
      const img = new Image();
      img.crossOrigin = "anonymous";
      img.onload = () => resolve(img);
      img.onerror = () => resolve(null);
      img.src = src;
    });
  }

  async function renderPNG() {
    const SIZE = 900; // output px (square, matches the 1:1 stage)
    const canvas = document.createElement("canvas");
    canvas.width = SIZE;
    canvas.height = SIZE;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#efe6d6";
    ctx.fillRect(0, 0, SIZE, SIZE);

    // Map stage pixels -> canvas pixels.
    const stageRect = stage.getBoundingClientRect();
    const sx = SIZE / stageRect.width;

    // Board base (drawn at 88% like the CSS rule, centered).
    const board = await loadImg(baseImg.src);
    if (board) {
      const maxW = SIZE * 0.88;
      const maxH = SIZE * 0.88;
      const ratio = Math.min(maxW / board.width, maxH / board.height);
      const w = board.width * ratio;
      const h = board.height * ratio;
      ctx.drawImage(board, (SIZE - w) / 2, (SIZE - h) / 2, w, h);
    }

    // Each design. The on-screen base width of a .decal is 180px (CSS),
    // scaled by d.scale; positions are offsets from stage center.
    const BASE_DECAL_PX = 180;
    for (const d of state.designs) {
      const img = await svgToImage(d.svg, "#3b2415");
      if (!img) continue;
      const wScreen = BASE_DECAL_PX * d.scale;
      const aspect = img.height / img.width || 1;
      const wCanvas = wScreen * sx;
      const hCanvas = wCanvas * aspect;
      const cx = SIZE / 2 + d.x * sx;
      const cy = SIZE / 2 + d.y * sx;
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate((d.rot * Math.PI) / 180);
      ctx.drawImage(img, -wCanvas / 2, -hCanvas / 2, wCanvas, hCanvas);
      ctx.restore();
    }
    return canvas.toDataURL("image/png");
  }

  // ----------------------------------------------------------------
  // Add to cart. We attach a compact, server-verifiable descriptor
  // plus the rendered preview. site.js's checkout sends ids/qty to
  // the server; for customs it also sends the board id and the list
  // of design ids (built-ins) so the server can price + record them.
  // The PNG preview travels with the cart item for the order email.
  // ----------------------------------------------------------------
  async function addToCart() {
    if (!state.board) {
      toast("Pick a board first");
      return;
    }
    const addBtn = document.getElementById("custAdd");
    if (addBtn) { addBtn.disabled = true; addBtn.textContent = "Rendering preview…"; }

    let preview = "";
    try { preview = await renderPNG(); } catch (e) { preview = ""; }

    const hasUpload = state.designs.some((d) => d.kind === "upload");
    const designs = state.designs.map((d) => ({
      kind: d.kind,
      id: d.id,
      title: d.title,
    }));

    const title =
      state.board.title +
      (state.designs.length
        ? ` (customized — ${state.designs.length} design${state.designs.length > 1 ? "s" : ""})`
        : "");

    cartAdd({
      kind: "custom",
      boardId: state.boardId,
      title,
      price: customPrice(), // display only; server recomputes
      image: preview || state.board.image,
      qty: 1,
      designs, // [{kind,id,title}]
      hasUpload, // shop reviews uploads before capture
      preview, // PNG data URL for the order email/record
    });

    if (addBtn) { addBtn.disabled = false; addBtn.textContent = "Add to cart"; }
  }

  // ---- Wire board + decal option buttons -------------------------
  document.querySelectorAll("[data-board-opt]").forEach((btn) => {
    const b = cfg.boards.find((x) => x.id === btn.dataset.boardOpt);
    if (b) btn.addEventListener("click", () => selectBoard(b));
  });
  document.querySelectorAll("[data-decal-opt]").forEach((btn) => {
    const d = cfg.decals.find((x) => x.id === btn.dataset.decalOpt);
    if (d) btn.addEventListener("click", () => addDecal(d));
  });

  // ---- Wire the upload control -----------------------------------
  const uploadInput = document.getElementById("svgUpload");
  if (uploadInput) {
    uploadInput.addEventListener("change", (e) => {
      handleUpload(e.target.files);
      e.target.value = ""; // allow re-selecting the same file
    });
  }
  // Drag-and-drop onto the stage.
  ["dragover", "dragenter"].forEach((ev) =>
    stage.addEventListener(ev, (e) => { e.preventDefault(); stage.classList.add("drop-hot"); })
  );
  ["dragleave", "drop"].forEach((ev) =>
    stage.addEventListener(ev, (e) => { e.preventDefault(); stage.classList.remove("drop-hot"); })
  );
  stage.addEventListener("drop", (e) => {
    if (e.dataTransfer && e.dataTransfer.files.length) handleUpload(e.dataTransfer.files);
  });

  // Deselect when clicking empty stage.
  stage.addEventListener("pointerdown", (e) => {
    if (e.target === stage || e.target === baseImg || e.target === hint) {
      state.selectedUid = null;
      els.forEach((node) => node.classList.remove("selected"));
    }
  });

  const addBtn = document.getElementById("custAdd");
  if (addBtn) addBtn.addEventListener("click", addToCart);

  updateSummary();
})();
