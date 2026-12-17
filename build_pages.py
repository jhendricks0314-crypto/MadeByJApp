#!/usr/bin/env python3
"""Generate the Made by J Woodworking site.

The gallery is built from whatever images sit in public/catalog/ — there is no
list to maintain. Informational site: gallery + about + contact. No cart.
Run:  python3 build_pages.py
"""
import os, json, html, hashlib, re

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
GTM_ID      = "GTM-WS7ZCL9J"      # Google tag container — change here, applies site-wide
ADSENSE_ID  = "ca-pub-1601869133057136"   # AdSense publisher; also drives ads.txt

# ---------------------------------------------------------------- LOCAL SEO
# Where the shop sells. Listed once in visible copy (Contact) and once in the
# structured data — that is what local search actually reads. Repeating town
# names all over the pages is keyword stuffing and works against you.
REGION      = "Northwest Arkansas"
REGION_ABBR = "NWA"
# Washington County, then Benton County, then nearby.
TOWNS = [
    "Fayetteville", "Springdale", "Johnson", "Farmington", "Prairie Grove",
    "Elkins", "Greenland", "Goshen", "Tontitown", "West Fork", "Winslow",
    "Lincoln", "Elm Springs",
    "Rogers", "Bentonville", "Bella Vista", "Centerton", "Lowell",
    "Cave Springs", "Pea Ridge", "Siloam Springs", "Gravette", "Gentry",
    "Highfill", "Decatur",
    "Huntsville", "Eureka Springs",
]
# What the shop actually makes — the words customers type into a search box.
PRODUCTS = [
    "custom cutting boards", "charcuterie boards", "serving and cheese boards",
    "end-grain butcher blocks", "live-edge slabs and tables",
    "laser-engraved and personalized boards", "planter boxes",
    "loft beds and built-ins", "wedding, housewarming and Father's Day gifts",
    "corporate and closing gifts",
]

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

def img_size(rel_path):
    """Real pixel size of an image in public/, for width/height attrs (prevents layout shift)."""
    try:
        from PIL import Image
        with Image.open(os.path.join(OUT, rel_path.lstrip("/"))) as im:
            return im.size
    except Exception:
        return None

CSS_URL = asset_url("/css/styles.css")
JS_URL = asset_url("/js/site.js")

# ---------------------------------------------------------------- STRUCTURED DATA
ORG_LD = {
    "@context": "https://schema.org",
    # LocalBusiness tells search engines this serves a place, not the whole web.
    "@type": ["Organization", "LocalBusiness"],
    "@id": SITE + "/#organization",
    "name": BRAND,
    "alternateName": ["Made by J", "Made By J Woodworking"],
    "url": SITE + "/",
    "logo": {"@type": "ImageObject", "url": SITE + "/assets/logo-large.webp"},
    "image": OG_IMAGE,
    "description": f"Handmade custom cutting boards, charcuterie boards, butcher blocks "
                   f"and laser-engraved wood gifts, made one at a time in {REGION}.",
    "slogan": TAGLINE,
    "email": EMAIL,
    "telephone": PHONE_TEL,
    "priceRange": "$$",
    "sameAs": [FACEBOOK, INSTAGRAM],
    "address": {"@type": "PostalAddress", "addressRegion": "AR", "addressCountry": "US"},
    # Service-area business: no storefront, but a clear patch it covers.
    "areaServed": (
        [{"@type": "AdministrativeArea", "name": REGION}] +
        [{"@type": "City", "name": f"{t}, AR"} for t in TOWNS]
    ),
    "knowsAbout": PRODUCTS + ["woodworking", "hardwood", "maple", "walnut", "cherry",
                              "end grain", "live edge", "laser engraving"],
    "hasOfferCatalog": {
        "@type": "OfferCatalog",
        "name": "Handmade woodwork",
        "itemListElement": [
            {"@type": "Offer",
             "itemOffered": {"@type": "Product", "name": p.capitalize()}}
            for p in PRODUCTS
        ],
    },
    "contactPoint": {
        "@type": "ContactPoint",
        "contactType": "customer service",
        "email": EMAIL,
        "telephone": PHONE_TEL,
        "areaServed": "US",
        "availableLanguage": "English",
    },
}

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

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">

  <!-- Google tag ({GTM_ID}) — exactly one per page, kept as high in the head as
       the character-encoding declaration allows. Pasted as Google supplied it. -->
  <script async src="https://www.googletagmanager.com/gtm.js?id={GTM_ID}"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){{dataLayer.push(arguments);}}
    gtag('js', new Date());
  </script>

  <!-- Google AdSense ({ADSENSE_ID}) — pasted as Google supplied it. -->
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADSENSE_ID}"
     crossorigin="anonymous"></script>

  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}">
  <link rel="canonical" href="{esc(canonical)}">
  <meta name="robots" content="{robots}">
  <meta name="theme-color" content="#2B1D12">
  <meta name="author" content="{esc(BRAND)}">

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
          <p class="footer-blurb">Handmade cutting boards, charcuterie boards and custom woodwork from the shop in {REGION}. One board, one story, burned to last.</p>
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
    with open(os.path.join(OUT, name), "w") as f:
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
        <div class="feature"><div class="icn" aria-hidden="true">&#128293;</div><h3>Burned in, not printed on</h3><p>Designs are laser engraved into the wood itself, so the grain shows through and the marks stay for good.</p></div>
        <div class="feature"><div class="icn" aria-hidden="true">&#129717;</div><h3>Solid hardwood</h3><p>Maple, walnut, cherry and more &mdash; every board chosen by hand for its color, contrast and grain.</p></div>
        <div class="feature"><div class="icn" aria-hidden="true">&#9997;&#65039;</div><h3>Personalized to order</h3><p>Wedding and housewarming gifts, Father&rsquo;s Day, closing gifts, or a board with your own name on it.</p></div>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <h2 class="center" style="margin:0 0 6px;">What comes out of the shop</h2>
      <p class="lede center" style="margin:0 auto 26px;">Most of it starts as a conversation. If you don&rsquo;t see it here, ask &mdash; odds are it can be built.</p>
      <ul class="make-list">
        <li>Custom cutting boards</li>
        <li>Charcuterie &amp; grazing boards</li>
        <li>Cheese &amp; serving boards</li>
        <li>End-grain butcher blocks</li>
        <li>Live-edge slabs &amp; tables</li>
        <li>Laser-engraved &amp; personalized boards</li>
        <li>Wedding &amp; housewarming gifts</li>
        <li>Corporate &amp; closing gifts</li>
        <li>Planter boxes</li>
        <li>Loft beds &amp; built-ins</li>
      </ul>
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
    "Custom Cutting & Charcuterie Boards NWA | Made by J",
    f"Handmade cutting boards, charcuterie boards and butcher blocks, laser engraved to order "
    f"in NW Arkansas — Fayetteville, Springdale, Rogers, Bentonville.",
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
      <p class="eyebrow">A {REGION} woodshop</p>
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
    "About the Shop | Northwest Arkansas Woodworker | Made by J",
    f"The story behind Made by J Woodworking, a {REGION} shop making custom cutting boards, "
    f"charcuterie boards and laser-engraved gifts one piece at a time.",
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
WEB_DIR = os.path.join(CATALOG_DIR, "_web")      # generated, git-ignored
GRID_W, FULL_W = 800, 1600                       # thumbnail / full-screen widths

try:
    from PIL import Image as _PILImage
except Exception:                                 # Pillow missing: fall back to originals
    _PILImage = None

def web_copy(rel_path, max_w, tag):
    """A resized JPEG copy of a photo, so phones don't download the original.

    Straight-from-the-camera photos run to several megabytes each; a gallery of
    them is unusable on cell data. Returns the URL of the copy, or None if
    Pillow isn't available (the build then just uses the original).
    """
    if _PILImage is None:
        return None
    src = os.path.join(CATALOG_DIR, rel_path)
    flat = rel_path.replace("/", "__").rsplit(".", 1)[0]
    out_name = f"{flat}-{tag}.jpg"
    out_path = os.path.join(WEB_DIR, out_name)
    try:
        if (os.path.exists(out_path)
                and os.path.getmtime(out_path) >= os.path.getmtime(src)):
            return "/catalog/_web/" + out_name          # already up to date
        os.makedirs(WEB_DIR, exist_ok=True)
        with _PILImage.open(src) as im:
            im = im.convert("RGB")
            if im.width > max_w:
                im = im.resize((max_w, round(im.height * max_w / im.width)), _PILImage.LANCZOS)
            im.save(out_path, "JPEG", quality=78, optimize=True, progressive=True)
        return "/catalog/_web/" + out_name
    except Exception:
        return None

def natural_key(s):
    """Sort so photo2 comes before photo10."""
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", s)]

def scan_photos():
    """Every image under public/catalog/, including sub-folders, as one flat list."""
    found = []
    for dirpath, dirnames, filenames in os.walk(CATALOG_DIR):
        # skip generated/working folders (anything starting with "_")
        dirnames[:] = sorted([d for d in dirnames if not d.startswith("_")], key=natural_key)
        for fn in filenames:
            if fn.lower().endswith(PHOTO_EXTS) and not fn.startswith("."):
                rel = os.path.relpath(os.path.join(dirpath, fn), CATALOG_DIR)
                found.append(rel.replace(os.sep, "/"))
    found.sort(key=natural_key)
    return found

# Camera file names ("IMG_4821", "DSC00012", "PXL_20261204_193355") say nothing
# useful, so they get a generic description rather than a garbled one.
CAMERA_NAME = re.compile(
    r"^(img|dsc|dscn|dcim|pxl|photo|image|gopr|mvimg|screenshot)[\W_]*[\d_\-]+$|^[\d\W_]+$",
    re.I)

def title_from_filename(rel_path):
    """A readable name from the file name, or None if the name is just camera noise."""
    base = os.path.splitext(os.path.basename(rel_path))[0]
    if CAMERA_NAME.match(base):
        return None
    # a leading "01-" / "02_" is an ordering prefix, not part of the name
    base = re.sub(r"^\d+\s*[-_. ]\s*", "", base)
    words = re.sub(r"\s+", " ", re.sub(r"[-_]+", " ", base)).strip()
    return words.title() if words else None

def board_card(rel_path, eager=False):
    """One gallery tile: the photo and nothing else."""
    original = "/catalog/" + rel_path
    thumb = web_copy(rel_path, GRID_W, "grid") or original
    full = web_copy(rel_path, FULL_W, "full") or original
    name = title_from_filename(rel_path)
    desc = (f"{name} — handmade wood-burned board by {BRAND}" if name
            else f"Handmade wood-burned board by {BRAND}")
    label = f"View {name} larger" if name else "View this photo larger"
    size = img_size(thumb)
    dim_attrs = f' width="{size[0]}" height="{size[1]}"' if size else ""
    load_attr = ' loading="eager" fetchpriority="high"' if eager else ' loading="lazy"'
    return f"""        <button class="tile" type="button" data-image="{esc(full)}" aria-label="{esc(label)}">
          <img class="photo" src="{esc(thumb)}"{dim_attrs}{load_attr} decoding="async" alt="{esc(desc)}">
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
    nm = title_from_filename(rel)
    ld_items.append({
        "@type": "ListItem", "position": i + 1,
        "item": {"@type": "ImageObject",
                 "name": nm or f"Handmade board by {BRAND}",
                 "contentUrl": SITE + "/catalog/" + rel,
                 "description": (f"{nm} by {BRAND}" if nm
                                 else f"Handmade wood-burned board by {BRAND}")},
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
      <h1>Handmade boards &amp; custom woodwork</h1>
      <p class="lede">{"Cutting boards, charcuterie boards, butcher blocks and one-off commissions from the shop in " + REGION + ". Tap any photo to open it full screen and zoom in &mdash; if one catches your eye, the shop is a message away." if photos else "Cutting boards, charcuterie boards and custom woodwork from the shop in " + REGION + " &mdash; new photos are going up here soon."}</p>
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
    "Gallery: Cutting & Charcuterie Boards | NW Arkansas",
    f"Photos of handmade cutting boards, charcuterie boards, end-grain butcher blocks and "
    f"live-edge pieces from Made by J Woodworking in {REGION}.",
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
towns_html = "\n        ".join(f"<li>{esc(town)}</li>" for town in TOWNS)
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
        <div class="contact-detail"><div class="icn" aria-hidden="true">&#128230;</div><div><strong>Custom work</strong><br>Most custom boards take about 2&ndash;3 weeks, depending on the queue. Shipping and local pickup can both be arranged.</div></div>
        {flame()}
        <p class="note" style="margin-top:18px;">Prefer to message on social? The shop is active on <a href="{FACEBOOK}" target="_blank" rel="noopener">Facebook</a> and <a href="{INSTAGRAM}" target="_blank" rel="noopener">Instagram</a> &mdash; photos of recent work go up there first.</p>
      </div>
    </div>
  </section>

  <section class="section band-pine">
    <div class="wrap center">
      <p class="eyebrow">Where the shop delivers</p>
      <h2 style="margin:0 0 8px;">Serving {REGION}</h2>
      <p class="lede center" style="margin:0 auto 22px;">Local pickup and delivery around the {REGION_ABBR} area, and shipping further afield when it makes sense.</p>
      <ul class="town-list">
        {towns_html}
      </ul>
    </div>
  </section>

  <section class="section">
    <div class="wrap faq-wrap">
      <h2 class="center" style="margin:0 0 26px;">Common questions</h2>
      <div class="faq">
        <h3>What kinds of boards do you make?</h3>
        <p>Custom cutting boards, charcuterie and grazing boards, cheese and serving boards, and end-grain butcher blocks &mdash; plus live-edge slabs, planter boxes, loft beds and one-off commissions.</p>
      </div>
      <div class="faq">
        <h3>What woods do you use?</h3>
        <p>Mostly hardwoods: maple, walnut and cherry, chosen by hand for colour, contrast and grain. Part of the fun is mixing species so no two boards look the same.</p>
      </div>
      <div class="faq">
        <h3>Can you engrave a name, date or logo?</h3>
        <p>Yes &mdash; designs are laser engraved straight into the wood, so they don&rsquo;t wear off. Names, dates, monograms, recipes and business logos all work.</p>
      </div>
      <div class="faq">
        <h3>How long does a custom piece take?</h3>
        <p>Most custom boards run about two to three weeks depending on the queue. Larger furniture and built-ins take longer &mdash; get in touch and the shop will give you a straight answer.</p>
      </div>
      <div class="faq">
        <h3>Do you ship, or is it local pickup?</h3>
        <p>Both. Pickup and local delivery are easy around {REGION_ABBR}; shipping can be arranged for anywhere else.</p>
      </div>
      <div class="faq">
        <h3>How do I look after a wooden cutting board?</h3>
        <p>Hand wash with warm soapy water, towel it dry, and never put it in the dishwasher or leave it soaking. Re-oil it with food-safe mineral oil every month or so and it will outlast you.</p>
      </div>
      <div class="faq">
        <h3>What does a custom board cost?</h3>
        <p>It depends on size, wood and how much engraving is involved. Send over what you have in mind and you&rsquo;ll get a price before anything is cut.</p>
      </div>
    </div>
  </section>
"""
write("contact.html", head_and_header(
    "contact",
    "Contact | Custom Woodwork in NW Arkansas | Made by J",
    f"Ask about a custom cutting board, charcuterie board or commission. Made by J serves "
    f"Fayetteville, Springdale, Rogers, Bentonville and all of NW Arkansas.",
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
# Built by reading back the pages that were just generated, rather than from a
# hand-kept list — so adding or removing a page can never leave the sitemap
# (or robots.txt) out of date. Pages marked noindex are left out of both.
PRIORITY = {"": "1.0", "gallery.html": "0.9", "about.html": "0.8", "contact.html": "0.8"}

listed, blocked = [], []
for fname in sorted(f for f in os.listdir(OUT) if f.endswith(".html")):
    head = open(os.path.join(OUT, fname)).read().split("</head>")[0]
    m_rob = re.search(r'<meta name="robots" content="([^"]*)"', head)
    m_can = re.search(r'<link rel="canonical" href="([^"]+)"', head)
    if m_rob and "noindex" in m_rob.group(1):
        blocked.append("/" + fname)
        continue
    if not m_can:
        continue
    url = m_can.group(1)                      # use the page's own canonical URL
    listed.append((url, PRIORITY.get(url.replace(SITE + "/", ""), "0.7")))

sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for url, prio in sorted(listed, key=lambda u: (u[1] != "1.0", u[0])):
    sitemap.append(f"  <url><loc>{url}</loc>"
                   f"<changefreq>monthly</changefreq><priority>{prio}</priority></url>")
sitemap.append("</urlset>")
open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sitemap) + "\n")
print(f"wrote sitemap.xml ({len(listed)} url(s); {len(blocked)} noindex page(s) left out)")

robots = ["User-agent: *", "Allow: /"]
for b in sorted(blocked):
    robots.append(f"Disallow: {b}")
robots += ["", f"Sitemap: {SITE}/sitemap.xml", ""]
open(os.path.join(OUT, "robots.txt"), "w").write("\n".join(robots))
print("wrote robots.txt")

# ---------------------------------------------------------------- ads.txt
# AdSense flags "Earnings at risk" until the domain publishes an ads.txt naming
# the publisher. Generated from ADSENSE_ID so the two can never disagree.
# f08c47fec0942fa0 is Google's own certification-authority id, the same for everyone.
open(os.path.join(OUT, "ads.txt"), "w").write(
    f"google.com, {ADSENSE_ID.replace('ca-', '')}, DIRECT, f08c47fec0942fa0\n")
print("wrote ads.txt")

print("\nAll pages generated.")
