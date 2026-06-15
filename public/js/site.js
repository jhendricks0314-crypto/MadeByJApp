/* Made by J — shared site behavior */

/* ---- Mobile nav toggle ---- */
(function () {
  const toggle = document.querySelector(".nav-toggle");
  const links = document.querySelector(".nav-links");
  if (toggle && links) {
    toggle.addEventListener("click", () => {
      const open = links.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }
})();

/* ---- Flame divider, redrawn from the logo's fire-licks ---- */
function flameDividerSVG() {
  return `
  <svg class="flame-divider" viewBox="0 0 460 40" role="presentation" aria-hidden="true">
    <path d="M0 32
      C 18 30 26 22 34 14 C 40 22 46 28 56 30 C 64 24 68 16 74 8
      C 82 18 88 26 100 28 C 110 22 114 14 120 6 C 128 18 136 26 148 28
      C 158 22 162 12 170 4 C 178 16 186 26 200 28 C 212 22 218 10 226 2
      C 234 12 242 24 256 28 C 268 22 274 12 282 4 C 290 16 298 26 312 28
      C 322 22 328 14 334 6 C 342 18 350 26 360 28 C 370 22 374 14 386 8
      C 392 22 400 28 410 30 C 418 24 426 22 442 26 C 450 28 456 30 460 32
      L 460 40 L 0 40 Z"></path>
  </svg>`;
}
document.querySelectorAll("[data-flame]").forEach((el) => {
  el.innerHTML = flameDividerSVG();
});

/* ---- Public content hydration ----
   Pulls admin-edited text + photos from the Netlify function.
   Falls back silently to the hard-coded defaults already in the HTML,
   so the site looks complete even before anything is published. */
async function hydrateContent() {
  const nodes = document.querySelectorAll("[data-content]");
  const galleries = document.querySelectorAll("[data-gallery]");
  if (!nodes.length && !galleries.length) return;

  let data = null;
  try {
    const res = await fetch("/.netlify/functions/content", { cache: "no-store" });
    if (res.ok) data = await res.json();
  } catch (e) {
    /* offline / local preview — keep defaults */
  }
  if (!data) return;

  nodes.forEach((node) => {
    const key = node.getAttribute("data-content");
    if (data.text && typeof data.text[key] === "string" && data.text[key].trim() !== "") {
      // preserve line breaks from the editor
      node.innerHTML = data.text[key]
        .split(/\n{2,}/)
        .map((p) => `<p>${escapeHTML(p).replace(/\n/g, "<br>")}</p>`)
        .join("");
    }
  });

  galleries.forEach((grid) => {
    const album = grid.getAttribute("data-gallery");
    const items = (data.galleries && data.galleries[album]) || [];
    if (!items.length) return;
    grid.innerHTML = items
      .map(
        (it) => `
      <figure class="card">
        <img src="${escapeAttr(it.url)}" alt="${escapeAttr(it.title || "Made by J board")}" loading="lazy">
        <figcaption class="card-body">
          <h3>${escapeHTML(it.title || "Custom board")}</h3>
          <p>${escapeHTML(it.caption || "")}</p>
        </figcaption>
      </figure>`
      )
      .join("");
  });
}

function escapeHTML(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
function escapeAttr(s) { return escapeHTML(s); }

hydrateContent();

/* ---- year in footer ---- */
document.querySelectorAll("[data-year]").forEach((el) => (el.textContent = new Date().getFullYear()));
