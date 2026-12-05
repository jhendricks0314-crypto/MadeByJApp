#!/usr/bin/env python3
"""Generate the Made by J Woodworking site.

The gallery is built from whatever images sit in public/catalog/ — there is no
list to maintain. Informational site: gallery + about + contact. No cart.
Run:  python3 build_pages.py
"""
import os, json, html, hashlib, re, struct, subprocess
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "public")

# ---------------------------------------------------------------- SITE CONSTANTS
SITE        = "https://madebyj-woodworking.com"
BRAND       = "Made by J Woodworking"
EMAIL       = "madebyj.woodworking@gmail.com"
PHONE_TEXT  = "630-290-5689"
PHONE_TEL   = "+16302905689"
FACEBOOK    = "https://www.facebook.com/share/1FU1TnjQFk/"
INSTAGRAM   = "https://www.instagram.com/madebyj1923/"
OG_IMAGE    = SITE + "/assets/og-image.png"
TAGLINE     = "Handmade wood-burned boards, made one at a time."

# Local SEO. Where the shop is, shown in page titles, descriptions, the contact
# page and the structured data, so Google can tie the site to an area
# ("cutting boards Farmington AR", "custom cutting board near me").
# Set LOCALITY = "" to make the whole site location-neutral again.
LOCALITY     = "Farmington"
REGION       = "AR"
REGION_NAME  = "Arkansas"
AREA_SERVED  = "Northwest Arkansas"
PLACE        = f"{LOCALITY}, {REGION}" if LOCALITY else ""
IN_PLACE     = f" in {PLACE}" if PLACE else ""

# Search-engine ownership checks. Leave blank when verifying by DNS (the better
# option with Cloudflare). If you pick the "HTML tag" method in Google Search
# Console or Bing Webmaster Tools, paste ONLY the content="..." value here.
GOOGLE_SITE_VERIFICATION = ""
BING_SITE_VERIFICATION   = ""

def esc(s):
    return html.escape(str(s), quote=True)

def asset_url(rel_path):
    """Append a content hash, e.g. /css/styles.css?v=1a2b3c4d.

    Browsers (and Netlify's CDN) cache CSS and JS for a day. Without this, a
    visitor who has been to the site before keeps the OLD stylesheet after a
    deploy and sees a half-broken page. The hash changes whenever the file
    changes, so the browser is forced to fetch the new one immediately.
    """
    try:
        with open(os.path.join(OUT, rel_path.lstrip("/")), "rb") as fh:
            return f"{rel_path}?v={hashlib.md5(fh.read()).hexdigest()[:8]}"
    except OSError:
        return rel_path

_SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}

def _exif_rotated(app1):
    """True if a JPEG's EXIF orientation turns the picture 90 degrees (values 5-8)."""
    if app1[:6] != b"Exif\x00\x00":
        return False
    tiff = app1[6:]
    endian = {b"II": "<", b"MM": ">"}.get(tiff[:2])
    if not endian or len(tiff) < 8:
        return False
    ifd = struct.unpack(endian + "I", tiff[4:8])[0]
    if ifd + 2 > len(tiff):
        return False
    for i in range(struct.unpack(endian + "H", tiff[ifd:ifd + 2])[0]):
        entry = tiff[ifd + 2 + i * 12: ifd + 14 + i * 12]
        if len(entry) < 12:
            break
        if struct.unpack(endian + "H", entry[:2])[0] == 0x0112:
            return struct.unpack(endian + "H", entry[8:10])[0] in (5, 6, 7, 8)
    return False

def _header_size(path):
    """Width/height read straight from the file header: JPEG, PNG, GIF, WebP.

    Standard library only, because Netlify's build image has no Pillow. Without
    these numbers every gallery <img> ships with no width/height, the page jumps
    as photos load, and that layout shift counts against the site in Google's
    Core Web Vitals.
    """
    with open(path, "rb") as f:
        head = f.read(30)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        if head[:6] in (b"GIF87a", b"GIF89a"):
            return struct.unpack("<HH", head[6:10])
        if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
            kind = head[12:16]
            if kind == b"VP8 ":
                w, h = struct.unpack("<HH", head[26:30])
                return (w & 0x3FFF, h & 0x3FFF)
            if kind == b"VP8L":
                bits = int.from_bytes(head[21:25], "little")
                return ((bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1)
            if kind == b"VP8X":
                return (int.from_bytes(head[24:27], "little") + 1,
                        int.from_bytes(head[27:30], "little") + 1)
            return None
        if head[:2] != b"\xff\xd8":
            return None
        rotated = False
        f.seek(2)
        while True:
            b = f.read(1)
            while b and b != b"\xff":
                b = f.read(1)
            while b == b"\xff":
                b = f.read(1)
            if not b:
                return None
            marker = b[0]
            if marker == 0x01 or 0xD0 <= marker <= 0xD9:
                continue                      # markers with no length field
            raw = f.read(2)
            if len(raw) < 2:
                return None
            seg_len = struct.unpack(">H", raw)[0]
            if marker in _SOF_MARKERS:
                h, w = struct.unpack(">xHH", f.read(5))
                return (h, w) if rotated else (w, h)
            if marker == 0xE1:
                rotated = rotated or _exif_rotated(f.read(seg_len - 2))
            else:
                f.seek(seg_len - 2, 1)

def img_size(rel_path):
    """Displayed pixel size of an image in public/, for width/height attrs (prevents layout shift)."""
    path = os.path.join(OUT, rel_path.lstrip("/"))
    try:
        size = _header_size(path)
        if size and size[0] > 0 and size[1] > 0:
            return size
    except Exception:
        pass
    try:                                       # other formats (AVIF), if Pillow happens to be there
        from PIL import Image, ImageOps
        with Image.open(path) as im:
            return ImageOps.exif_transpose(im).size
    except Exception:
        return None

CSS_URL = asset_url("/css/styles.css")
JS_URL = asset_url("/js/site.js")

# ---------------------------------------------------------------- STRUCTURED DATA
ORG_LD = {
    "@context": "https://schema.org",
    "@type": "Organization",
    "@id": SITE + "/#organization",
    "name": BRAND,
    "alternateName": "Made by J",
    "url": SITE + "/",
    "logo": {"@type": "ImageObject", "url": SITE + "/assets/logo-large.webp"},
    "image": OG_IMAGE,
    "description": "Handmade, wood-burned cutting boards, butcher blocks, and tables, "
                   "made one at a time by Made by J Woodworking.",
    "email": EMAIL,
    "telephone": PHONE_TEL,
    "sameAs": [FACEBOOK, INSTAGRAM],
    "contactPoint": {
        "@type": "ContactPoint",
        "contactType": "customer service",
        "email": EMAIL,
        "telephone": PHONE_TEL,
        "availableLanguage": "English",
    },
}
if LOCALITY:
    # City and state only: a home workshop has no public street address.
    ORG_LD["address"] = {"@type": "PostalAddress", "addressLocality": LOCALITY,
                         "addressRegion": REGION, "addressCountry": "US"}
    ORG_LD["areaServed"] = [{"@type": "City", "name": f"{LOCALITY}, {REGION_NAME}"},
                            {"@type": "Place", "name": AREA_SERVED}]
    ORG_LD["description"] = ("Handmade, wood-burned cutting boards, butcher blocks, and tables, "
                             f"made one at a time by Made by J Woodworking in {LOCALITY}, {REGION_NAME}.")

def breadcrumbs(items):
    """items = [(name, url_path), ...] — url_path '' means the home page."""
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": SITE + "/" + path}
            for i, (name, path) in enumerate(items)
        ],
    }

def ld(obj):
    return ('<script type="application/ld+json">'
            + json.dumps(obj, separators=(",", ":"))
            + "</script>")

# ---------------------------------------------------------------- PAGE SHELL
NAV = [("Home", "/"), ("About", "/about.html"),
       ("Gallery", "/gallery.html"), ("Contact", "/contact.html")]

def head_and_header(active, title, desc, canonical_path, robots="index, follow",
                    structured=None, extra_head=""):
    canonical = SITE + "/" + canonical_path.lstrip("/")
    links = []
    for label, href in NAV:
        is_active = (label.lower() == active)
        cls = ' class="active"' if is_active else ""
        cur = ' aria-current="page"' if is_active else ""
        links.append(f'          <li><a href="{href}"{cls}{cur}>{label}</a></li>')
    nav_links = "\n".join(links)

    ld_blocks = "\n  ".join(ld(o) for o in (structured or []))

    verify_meta = ""
    if GOOGLE_SITE_VERIFICATION:
        verify_meta += f'\n  <meta name="google-site-verification" content="{esc(GOOGLE_SITE_VERIFICATION)}">'
    if BING_SITE_VERIFICATION:
        verify_meta += f'\n  <meta name="msvalidate.01" content="{esc(BING_SITE_VERIFICATION)}">'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="canonical" href="{esc(canonical)}">
  <meta name="robots" content="{robots}">
  <meta name="theme-color" content="#2B1D12">
  <meta name="author" content="{esc(BRAND)}">{verify_meta}

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{esc(BRAND)}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(desc)}">
  <meta property="og:url" content="{esc(canonical)}">
  <meta property="og:image" content="{esc(OG_IMAGE)}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Made by J Woodworking — handmade wood-burned boards">
  <meta property="og:locale" content="en_US">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(desc)}">
  <meta name="twitter:image" content="{esc(OG_IMAGE)}">

  <link rel="icon" href="/assets/favicon.png" sizes="any">
  <link rel="apple-touch-icon" href="/assets/favicon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=Caveat:wght@500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{CSS_URL}">
  <noscript><style>
    /* Without JS the hamburger can't open, so show the links as a wrapped
       row instead and hide the button. Keeps the site navigable everywhere. */
    @media (max-width:860px){{
      .nav-links{{display:flex!important;position:static;flex-direction:row;flex-wrap:wrap;
        justify-content:flex-end;border:0;padding:0;gap:2px;}}
      .nav-toggle{{display:none!important;}}
      .nav{{flex-wrap:wrap;}}
    }}
  </style></noscript>
  {ld_blocks}{extra_head}
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <nav class="nav" aria-label="Primary">
      <a class="brand" href="/" aria-label="{esc(BRAND)} — home">
        <img src="/assets/logo-small.webp" width="46" height="46" alt="Made by J logo: a wood-burned flaming heart crossed by a hammer and wrench">
        <span class="brand-name">Made by J<small>Woodworking</small></span>
      </a>
      <div class="nav-right">
        <ul class="nav-links" id="navlinks">
{nav_links}
        </ul>
        <button class="nav-toggle" type="button" aria-label="Menu" aria-expanded="false" aria-controls="navlinks"><span></span></button>
      </div>
    </nav>
  </header>
  <main id="main">
"""

FOOTER = f"""  </main>
  <footer class="site-footer">
    <div class="wrap">
      <div class="footer-grid">

        <div class="footer-col footer-about">
          <div class="footer-brand">
            <img src="/assets/logo-small.webp" width="48" height="48" alt="">
            <span class="brand-name">Made by J<small>Woodworking</small></span>
          </div>
          <p class="footer-blurb">Handmade wood-burned boards from {"a workshop in " + LOCALITY + ", " + REGION_NAME if LOCALITY else "the workshop"}. One board, one story, burned to last.</p>
        </div>

        <nav class="footer-col" aria-label="Footer">
          <h2>Explore</h2>
          <ul class="footer-links">
            <li><a href="/">Home</a></li>
            <li><a href="/about.html">About</a></li>
            <li><a href="/gallery.html">Gallery</a></li>
            <li><a href="/contact.html">Contact</a></li>
          </ul>
        </nav>

        <div class="footer-col">
          <h2>Get in touch</h2>
          <ul class="footer-links">
            <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
            <li><a href="tel:{PHONE_TEL}">{PHONE_TEXT}</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h2>Follow along</h2>
          <div class="social-row">
            <a class="social" href="{FACEBOOK}" target="_blank" rel="noopener">Facebook</a>
            <a class="social" href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram</a>
          </div>
        </div>

      </div>
      <div class="footer-bottom">
        <span>&copy; <span data-year>2026</span> {BRAND}. All rights reserved.</span>
        <span>Built &amp; burned by hand.</span>
      </div>
    </div>
  </footer>
  <script src="{JS_URL}" defer></script>
</body>
</html>"""

def flame():
    return '<div data-flame aria-hidden="true" style="margin:10px 0;"></div>'

def write(name, html_head, body):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
        f.write(html_head + body + FOOTER)
    print("wrote", name)

# ---------------------------------------------------------------- HOME
hero_logo = img_size("/assets/logo-large.webp") or (600, 600)
home_body = f"""
  <section class="hero">
    <div class="hero-grid">
      <div>
        <p class="eyebrow">Wood-burned, one at a time</p>
        <h1>Boards with a <span class="em">story</span> burned in.</h1>
        <p class="lede">From the workshop of Made by J — solid wood boards, hand-burned with the marks, monograms, and motifs that mean something to you. No two alike, because yours is yours.</p>
        <div class="hero-cta">
          <a class="btn" href="/gallery.html">See the boards</a>
          <a class="btn btn--ghost" href="/contact.html">Ask about a commission</a>
        </div>
      </div>
      <div class="hero-medallion">
        <img src="/assets/logo-large.webp" width="{hero_logo[0]}" height="{hero_logo[1]}" fetchpriority="high" decoding="async"
             alt="A round pine board wood-burned with a flaming heart, a crossed hammer and wrench, and a J J H monogram">
      </div>
    </div>
  </section>

  <section class="section band">
    <div class="wrap">
      <h2 class="sr-only">What makes these boards different</h2>
      <div class="features">
        <div class="feature"><div class="icn" aria-hidden="true">&#128293;</div><h3>Burned, not printed</h3><p>Every line is wood-burned by hand. The grain shows through, and the marks stay for good.</p></div>
        <div class="feature"><div class="icn" aria-hidden="true">&#129717;</div><h3>Solid hardwood</h3><p>Real wood with real character &mdash; maple, walnut, cherry, and pine, chosen and finished by hand.</p></div>
        <div class="feature"><div class="icn" aria-hidden="true">&#9997;&#65039;</div><h3>Made yours</h3><p>Browse the gallery for finished pieces, or get in touch about a custom board of your own.</p></div>
      </div>
    </div>
  </section>

  <section class="section center">
    <div class="wrap">
      {flame()}
      <h2 style="margin:0 0 12px;">Have something in mind?</h2>
      <p class="lede center" style="margin:0 auto 28px;">Have a look at the gallery, then tell the shop what you're after &mdash; size, wording, the occasion.</p>
      <div class="btn-row">
        <a class="btn" href="/gallery.html">Browse the gallery</a>
        <a class="btn btn--ghost" href="/contact.html">Get in touch</a>
      </div>
    </div>
  </section>
"""
write("index.html", head_and_header(
    "home",
    (f"Custom Cutting Boards{IN_PLACE} | {BRAND}" if PLACE
     else f"{BRAND} | Handmade Wood-Burned Boards"),
    (f"Handmade, wood-burned cutting boards, butcher blocks and custom pieces from {BRAND}"
     f"{IN_PLACE}. See the gallery or ask about a commission." if PLACE else
     "Handmade, wood-burned cutting boards, butcher blocks, and tables from the workshop of Made by J. "
     "Browse the gallery or ask about a custom commission."),
    "", structured=[ORG_LD, {
        "@context": "https://schema.org", "@type": "WebSite",
        "@id": SITE + "/#website", "url": SITE + "/", "name": BRAND,
        "description": TAGLINE,
        "publisher": {"@id": SITE + "/#organization"},
        "inLanguage": "en-US",
    }],
    extra_head='\n  <link rel="preload" as="image" href="/assets/logo-large.webp" fetchpriority="high">'
), home_body)

# ---------------------------------------------------------------- ABOUT
about_body = f"""
  <section class="page-hero">
    <div class="wrap">
      <p class="eyebrow">The shop behind the boards</p>
      <h1>About Made by J</h1>
      <p class="lede">Sawdust, patience, and a laser engraver.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap about-grid">
      <figure class="about-photo">
        <picture>
          <source type="image/webp"
                  srcset="/assets/about-booth-800.webp 800w, /assets/about-booth-1400.webp 1400w"
                  sizes="(max-width:800px) 92vw, 46vw">
          <img src="/assets/about-booth-1400.jpg"
               srcset="/assets/about-booth-800.jpg 800w, /assets/about-booth-1400.jpg 1400w"
               sizes="(max-width:800px) 92vw, 46vw"
               width="1400" height="1050" decoding="async"
               alt="The Made by J Woodworking stand at an outdoor market, with handmade cutting boards, butcher blocks and end-grain boards laid out on draped tables under a stars-and-stripes canopy.">
        </picture>
        <figcaption>Out at the market</figcaption>
      </figure>
      <div class="prose">
        <h2>Where it starts</h2>
        <p>Made By J started the way most good things do &mdash; with an idea, a laser engraver, and the stubborn idea that something handmade beats something mass-produced every time.</p>
        <p>It began with watching videos of people making boards and thinking, <em>I could do that too</em>. I started making unique patterns and trying new wood types, and fell in love with the contrast of colors, textures and grain patterns. I started small, selling to friends and gifting boards to family. Then I started getting inquiries about commission work, everything from planter boxes to loft beds to specialized Father's Day gifts.</p>
        <p>Every piece I make uses pieces I chose by hand, cut, routed, sanded, lasered and oiled. No two boards will ever be the same, and I like it that way. The design, grain patterns, colors and contrasts make each board unique to you and your story.</p>
      </div>
    </div>
  </section>
  <section class="section band-pine center">
    <div class="wrap">
      {flame()}
      <p class="eyebrow">How a board comes together</p>
      <h2 style="margin:0 0 30px;">From log to legacy</h2>
      <div class="features" style="text-align:left;">
        <div class="feature"><div class="icn" aria-hidden="true">&#9312;</div><h3>Choose the wood</h3><p>Every piece starts with boards chosen by hand for their color, contrast and grain.</p></div>
        <div class="feature"><div class="icn" aria-hidden="true">&#9313;</div><h3>Cut, route &amp; sand</h3><p>Cut to size, edges routed, then sanded until the pattern and texture come through.</p></div>
        <div class="feature"><div class="icn" aria-hidden="true">&#9314;</div><h3>Laser &amp; oil</h3><p>The design is lasered in, then the whole board is oiled and finished to last.</p></div>
      </div>
    </div>
  </section>
  <section class="section center">
    <div class="wrap">
      <h2 style="margin:0 0 12px;">Want one of your own?</h2>
      <p class="lede center" style="margin:0 auto 26px;">Tell the shop about it &mdash; custom work is most of what comes off the bench.</p>
      <div class="btn-row">
        <a class="btn" href="/contact.html">Start a conversation</a>
        <a class="btn btn--ghost" href="/gallery.html">See past work</a>
      </div>
    </div>
  </section>
"""
write("about.html", head_and_header(
    "about",
    f"About the Shop | {BRAND}{IN_PLACE}",
    f"The story behind {BRAND}" + (f" in {LOCALITY}, {REGION_NAME}" if LOCALITY else "")
    + ": handmade boards and custom commissions, from choosing the wood to the final coat of oil.",
    "about.html",
    structured=[ORG_LD, breadcrumbs([("Home", ""), ("About", "about.html")]),
                {"@context": "https://schema.org", "@type": "AboutPage",
                 "name": "About Made by J Woodworking", "url": SITE + "/about.html",
                 "publisher": {"@id": SITE + "/#organization"},
                 "primaryImageOfPage": {
                     "@type": "ImageObject",
                     "contentUrl": SITE + "/assets/about-booth-1400.jpg",
                     "caption": "The Made by J Woodworking stand at an outdoor market"}}]
), about_body)

# ---------------------------------------------------------------- GALLERY
# The gallery is built straight from whatever is sitting in public/catalog/.
# There is no list to maintain: drop photos in the folder and they show up on
# the next build (Netlify builds on every deploy, so pushing is enough).
PHOTO_EXTS = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif")
CATALOG_DIR = os.path.join(OUT, "catalog")

def natural_key(s):
    """Sort so photo2 comes before photo10."""
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", s)]

def scan_photos():
    """Every image under public/catalog/, including sub-folders, as one flat list."""
    found = []
    for dirpath, dirnames, filenames in os.walk(CATALOG_DIR):
        dirnames.sort(key=natural_key)
        for fn in filenames:
            if fn.lower().endswith(PHOTO_EXTS) and not fn.startswith("."):
                rel = os.path.relpath(os.path.join(dirpath, fn), CATALOG_DIR)
                found.append(rel.replace(os.sep, "/"))
    found.sort(key=natural_key)
    return found

# File names that say nothing useful get a generic description rather than a
# garbled one, because the name becomes the photo's alt text and image-search
# name. That covers camera names ("IMG_4821", "DSC00012", "PXL_20261204_193355"),
# Facebook/Instagram downloads ("574123496_1220964051991_99950419_n"), and short
# random IDs from download tools ("5B0bP9m3", "aynEQzeA", "87S-dMxK").
CAMERA_NAME = re.compile(
    r"^(img|dsc|dscn|dcim|pxl|photo|image|gopr|mvimg|screenshot)[\W_]*[\d_\-]+$|^[\d\W_]+$",
    re.I)
SOCIAL_NAME = re.compile(r"^\d{5,}(?:_\d{5,})+(?:_[a-z])?$", re.I)
CAMEL_PIECE = re.compile(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])")

def is_noise_name(base):
    if CAMERA_NAME.match(base) or SOCIAL_NAME.match(base):
        return True
    if not re.fullmatch(r"[A-Za-z0-9_-]{6,12}", base):
        return False                     # long or spaced names are written by people
    for tok in filter(None, re.split(r"[-_]+", base)):
        if re.search(r"\d", tok) and re.search(r"[A-Za-z]", tok):
            return True                  # "5B0bP9m3": letters and digits jumbled together
        pieces = CAMEL_PIECE.findall(tok)
        if len(pieces) > 1 and any(len(p) < 3 for p in pieces):
            return True                  # "aynEQzeA": random case, not CamelCase words
    return False

def title_from_filename(rel_path):
    """A readable name from the file name, or None if the name is just noise."""
    base = os.path.splitext(os.path.basename(rel_path))[0]
    if is_noise_name(base):
        return None
    # a leading "01-" / "02_" is an ordering prefix, not part of the name
    base = re.sub(r"^\d+\s*[-_. ]\s*", "", base)
    base = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", base)       # "OakTray" -> "Oak Tray"
    words = re.sub(r"\s+", " ", re.sub(r"[-_]+", " ", base)).strip()
    return words.title() if words else None

def category_from_path(rel_path):
    """'benches/x.jpg' -> 'bench', 'decorative-pieces/x.jpg' -> 'decorative piece'."""
    folder = os.path.dirname(rel_path).split("/")[-1] if "/" in rel_path else ""
    words = re.sub(r"[-_]+", " ", folder).strip().lower()
    if not words or is_noise_name(folder):
        return None
    if words.endswith(("ches", "shes", "sses", "xes")):
        return words[:-2]
    if words.endswith("s") and not words.endswith("ss"):
        return words[:-1]
    return words

def photo_text(rel_path):
    """(name, alt text) for a gallery photo."""
    name = title_from_filename(rel_path)
    if name:
        return name, f"{name} — handmade wood-burned board by {BRAND}"
    cat = category_from_path(rel_path)
    if cat:
        return None, f"Handmade {cat} by {BRAND}"
    return None, f"Handmade wood-burned board by {BRAND}"

def catalog_url(rel_path):
    """URL-safe path for a catalog photo (spaces, '&', '#' in file names)."""
    return "/catalog/" + quote(rel_path)

def board_card(rel_path, eager=False):
    """One gallery tile: the photo and nothing else."""
    img = catalog_url(rel_path)
    name, desc = photo_text(rel_path)
    label = f"View {name} larger" if name else "View this photo larger"
    size = img_size("/catalog/" + rel_path)
    dim_attrs = f' width="{size[0]}" height="{size[1]}"' if size else ""
    load_attr = ' loading="eager" fetchpriority="high"' if eager else ' loading="lazy"'
    return f"""        <button class="tile" type="button" data-image="{esc(img)}" aria-label="{esc(label)}">
          <img class="photo" src="{esc(img)}"{dim_attrs}{load_attr} decoding="async" alt="{esc(desc)}">
        </button>"""

EMPTY_GALLERY = """
    <div class="gallery-empty">
      <p class="eyebrow">Photos on the way</p>
      <p>New pieces are being photographed for the gallery. In the meantime, the latest
      work goes up on <a href="%s" target="_blank" rel="noopener">Facebook</a> and
      <a href="%s" target="_blank" rel="noopener">Instagram</a> &mdash; or
      <a href="/contact.html">send a message</a> and the shop will share photos directly.</p>
    </div>""" % (FACEBOOK, INSTAGRAM)

photos = scan_photos()
ld_items = []
for i, rel in enumerate(photos):
    nm, alt = photo_text(rel)
    ld_items.append({
        "@type": "ListItem", "position": i + 1,
        "item": {"@type": "ImageObject",
                 "name": nm or alt,
                 "contentUrl": SITE + catalog_url(rel),
                 "description": (f"{nm} by {BRAND}" if nm else alt),
                 "creator": {"@type": "Organization", "name": BRAND, "url": SITE + "/"},
                 "creditText": BRAND,
                 "copyrightNotice": f"© {BRAND}"},
    })

grid_html = ""
if photos:
    tiles = "\n".join(board_card(rel, eager=(i < 4)) for i, rel in enumerate(photos))
    grid_html = f"""
    <div class="photo-grid">
{tiles}
    </div>"""
print(f"gallery: {len(photos)} photo(s) found in public/catalog/")

gallery_body = f"""
  <section class="page-hero">
    <div class="wrap">
      <p class="eyebrow">Off the workbench</p>
      <h1>The Gallery</h1>
      <p class="lede">{"A look at what's come off the workbench. Tap any photo to open it full screen and zoom in &mdash; and if one catches your eye, the shop is a message away." if photos else "A look at what's come off the workbench &mdash; new photos are going up here soon."}</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap">
      <div id="gallerySections">{grid_html if photos else EMPTY_GALLERY}</div>
      <p class="note">Looking for something you don't see here? <a href="/contact.html">Ask about a commission</a> &mdash; most pieces start as a conversation.</p>
    </div>
  </section>
"""
write("gallery.html", head_and_header(
    "gallery",
    f"Gallery of Handmade Cutting Boards | {BRAND}",
    f"Photos of handmade wood-burned cutting boards, butcher blocks and custom pieces from {BRAND}"
    f"{IN_PLACE}. Commissions welcome.",
    "gallery.html",
    structured=[ORG_LD, breadcrumbs([("Home", ""), ("Gallery", "gallery.html")]),
                {"@context": "https://schema.org", "@type": "CollectionPage",
                 "name": "Gallery — " + BRAND, "url": SITE + "/gallery.html",
                 "description": "Handmade wood-burned boards by Made by J Woodworking.",
                 "publisher": {"@id": SITE + "/#organization"},
                 **({"mainEntity": {"@type": "ItemList", "numberOfItems": len(ld_items),
                                    "itemListElement": ld_items}} if ld_items else {})}]
), gallery_body)

# ---------------------------------------------------------------- CONTACT
LOCATION_DETAIL = (
    '<div class="contact-detail"><div class="icn" aria-hidden="true">&#128205;</div><div>'
    f'<strong>Location</strong><br>{esc(LOCALITY)}, {esc(REGION_NAME)} &mdash; serving {esc(AREA_SERVED)}'
    '</div></div>\n        ') if LOCALITY else ""

contact_body = f"""
  <section class="page-hero">
    <div class="wrap">
      <p class="eyebrow">Let's talk boards</p>
      <h1>Get in touch</h1>
      <p class="lede">Questions, commissions, or just want to say hello &mdash; the workshop reads every message.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap contact-grid">
      <div>
        <h2 style="margin-top:0;">Send a message</h2>
        <p class="lede" style="font-size:1.05rem;">Tell the shop what you're after. For custom work, a few details about size, wording, and the occasion go a long way.</p>
        <form id="contactForm" name="contact" method="POST" data-netlify="true"
              netlify-honeypot="bot-field" action="/contact-success.html" data-fallback-email="{EMAIL}">
          <input type="hidden" name="form-name" value="contact">
          <p class="hidden"><label>Leave this empty: <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
          <div class="field"><label for="name">Your name</label><input id="name" name="name" type="text" autocomplete="name" required></div>
          <div class="field"><label for="email">Email</label><input id="email" name="email" type="email" autocomplete="email" required></div>
          <div class="field"><label for="phone">Phone <span class="opt-tag">(optional)</span></label><input id="phone" name="phone" type="tel" autocomplete="tel"></div>
          <div class="field"><label for="subject">What's this about?</label>
            <select id="subject" name="subject">
              <option>A custom commission</option>
              <option>A question about a piece</option>
              <option>Pricing &amp; availability</option>
              <option>Wholesale / bulk order</option>
              <option>Something else</option>
            </select>
          </div>
          <div class="field"><label for="message">Message</label><textarea id="message" name="message" rows="6" required></textarea></div>
          <button class="btn" id="contactSubmit" type="submit">Send message</button>
          <p class="form-note">Your message goes straight to the workshop's inbox. Prefer to write
            yourself? <a href="mailto:{EMAIL}">{EMAIL}</a> &middot;
            <a href="tel:{PHONE_TEL}">{PHONE_TEXT}</a>.</p>
          <p class="form-status" id="formStatus" role="status" hidden></p>
        </form>
      </div>
      <div>
        <h2 style="margin-top:0;">The workshop</h2>
        <div class="contact-detail"><div class="icn" aria-hidden="true">&#9993;&#65039;</div><div><strong>Email</strong><br><a href="mailto:{EMAIL}">{EMAIL}</a></div></div>
        <div class="contact-detail"><div class="icn" aria-hidden="true">&#128222;</div><div><strong>Phone</strong><br><a href="tel:{PHONE_TEL}">{PHONE_TEXT}</a></div></div>
        <div class="contact-detail"><div class="icn" aria-hidden="true">&#128241;</div><div><strong>Social</strong><br>
          <a href="{FACEBOOK}" target="_blank" rel="noopener">Facebook</a> &middot;
          <a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram</a></div></div>
        {LOCATION_DETAIL}<div class="contact-detail"><div class="icn" aria-hidden="true">&#128230;</div><div><strong>Custom work</strong><br>Most custom boards take about 2&ndash;3 weeks, depending on the queue. Shipping and local pickup can both be arranged.</div></div>
        {flame()}
        <p class="note" style="margin-top:18px;">Prefer to message on social? The shop is active on <a href="{FACEBOOK}" target="_blank" rel="noopener">Facebook</a> and <a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram</a> &mdash; photos of recent work go up there first.</p>
      </div>
    </div>
  </section>
"""
write("contact.html", head_and_header(
    "contact",
    f"Contact the Shop | {BRAND}{IN_PLACE}",
    f"Contact {BRAND}{IN_PLACE} about a custom wood-burned board. "
    f"Email {EMAIL} or call {PHONE_TEXT}.",
    "contact.html",
    structured=[ORG_LD, breadcrumbs([("Home", ""), ("Contact", "contact.html")]),
                {"@context": "https://schema.org", "@type": "ContactPage",
                 "name": "Contact " + BRAND, "url": SITE + "/contact.html",
                 "publisher": {"@id": SITE + "/#organization"}}]
), contact_body)

# ------------------------------------------------- CONTACT SUCCESS (no-JS path)
# With JavaScript on, the form submits in the background and shows an inline
# confirmation. With it off, Netlify redirects here after accepting the post.
success_body = f"""
  <section class="section center" style="min-height:55vh;display:flex;align-items:center;">
    <div class="wrap">
      <div data-flame aria-hidden="true" style="margin:0 auto 18px;max-width:300px;"></div>
      <h1 style="font-size:clamp(2rem,5vw,3rem);">Message sent &mdash; thank you.</h1>
      <p class="lede center" style="margin:10px auto 28px;">It's on its way to the workshop and you'll get a reply soon. In the meantime, have a look around.</p>
      <div class="btn-row">
        <a class="btn" href="/gallery.html">Browse the gallery</a>
        <a class="btn btn--ghost" href="/">Back home</a>
      </div>
    </div>
  </section>
"""
write("contact-success.html", head_and_header(
    "contact", "Message sent | Made by J Woodworking",
    "Thanks for reaching out to Made by J Woodworking. Your message is on its way to the "
    "workshop, and you can expect a reply soon.",
    "contact-success.html", robots="noindex, follow", structured=[ORG_LD]
), success_body)

# ---------------------------------------------------------------- SITEMAP
def git_lastmod(*paths):
    """Date of the last commit touching any of these paths, for <lastmod>.

    Google uses lastmod only when it is honest, so it comes from git history
    rather than the build time (every deploy would otherwise claim every page
    changed). Returns None outside a git checkout; the tag is then left out.
    """
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", *paths],
                             cwd=ROOT, capture_output=True, text=True, timeout=15)
        day = out.stdout.strip()
        return day if re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) else None
    except Exception:
        return None

# (path, priority, sources whose commits change the page, images on the page)
pages = [
    ("",             "1.0", ["build_pages.py"], ["/assets/logo-large.webp"]),
    ("about.html",   "0.8", ["build_pages.py", "public/assets"], ["/assets/about-booth-1400.jpg"]),
    ("gallery.html", "0.9", ["build_pages.py", "public/catalog"], [catalog_url(p) for p in photos]),
    ("contact.html", "0.8", ["build_pages.py"], []),
]
sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
           '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
for path, prio, sources, images in pages:
    lastmod = git_lastmod(*sources)
    sitemap.append("  <url>")
    sitemap.append(f"    <loc>{esc(SITE + '/' + path)}</loc>")
    if lastmod:
        sitemap.append(f"    <lastmod>{lastmod}</lastmod>")
    sitemap.append(f"    <changefreq>monthly</changefreq><priority>{prio}</priority>")
    for img in images[:1000]:               # the image-sitemap limit per page
        sitemap.append(f"    <image:image><image:loc>{esc(SITE + img)}</image:loc></image:image>")
    sitemap.append("  </url>")
sitemap.append("</urlset>")
with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(sitemap) + "\n")
print("wrote sitemap.xml")

# The thank-you page is kept out of search by its noindex tag. It must NOT also
# be blocked here: a crawler that can't fetch the page never sees the noindex.
with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write("User-agent: *\n"
            "Allow: /\n\n"
            f"Sitemap: {SITE}/sitemap.xml\n")
print("wrote robots.txt")

print("\nAll pages generated.")
