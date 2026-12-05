#!/usr/bin/env python3
"""Generate the Made by J Woodworking site from public/catalog.json.

Informational site: gallery + about + contact. No cart, no checkout.
Run:  python3 build_pages.py
"""
import os, json, html, hashlib

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "public")
CATALOG = json.load(open(os.path.join(OUT, "catalog.json")))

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
          <p class="footer-blurb">Handmade wood-burned boards from the workshop. One board, one story, burned to last.</p>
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
    "Made by J Woodworking | Handmade Wood-Burned Boards",
    "Handmade, wood-burned cutting boards, butcher blocks, and tables from the workshop of Made by J. "
    "Browse the gallery or ask about a custom commission.",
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
      <p class="lede">Sawdust, patience, and a wood-burner.</p>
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
        <p>Made by J started the way most good things do &mdash; with a single board, a borrowed wood-burner, and the stubborn idea that something handmade beats something mass-produced every time.</p>
        <p>What began as gifts for family turned into commissions for friends, and then for strangers who'd seen one on a wall and wanted their own. Every piece is still made the same way: chosen by hand, sanded smooth, and burned line by line.</p>
        <p>No two boards are the same, and that's the point. The grain decides part of it, the design decides the rest, and your story ties it together.</p>
      </div>
    </div>
  </section>
  <section class="section band-pine center">
    <div class="wrap">
      {flame()}
      <p class="eyebrow">How a board comes together</p>
      <h2 style="margin:0 0 30px;">From log to legacy</h2>
      <div class="features" style="text-align:left;">
        <div class="feature"><div class="icn" aria-hidden="true">&#9312;</div><h3>Choose the wood</h3><p>A solid board is picked for its grain and character &mdash; knots and rings welcome.</p></div>
        <div class="feature"><div class="icn" aria-hidden="true">&#9313;</div><h3>Burn the design</h3><p>Your monogram, motif, or motto is wood-burned by hand, freehand and slow.</p></div>
        <div class="feature"><div class="icn" aria-hidden="true">&#9314;</div><h3>Finish &amp; seal</h3><p>Sanded, sealed, and ready to hang or serve &mdash; built to hold up for years.</p></div>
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
    "About the Shop | Made by J Woodworking",
    "The story behind Made by J Woodworking — handmade, wood-burned boards made one at a time, "
    "from choosing the wood to sealing the finished piece.",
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
def board_card(path, info, eager=False):
    """One gallery tile: the photo and nothing else.

    No title, price or dimensions are shown — the piece's name lives only in
    the alt text and the aria-label, where screen readers and search engines
    can use it but nothing is drawn on screen.
    """
    img = "/catalog/" + path
    title = esc(info["title"])
    size = img_size(img)
    dim_attrs = f' width="{size[0]}" height="{size[1]}"' if size else ""
    load_attr = ' loading="eager" fetchpriority="high"' if eager else ' loading="lazy"'

    return f"""        <button class="tile" type="button" data-image="{img}" data-title="{title}" aria-label="View {title} larger">
          <img class="photo" src="{img}"{dim_attrs}{load_attr} decoding="async" alt="{title} — handmade wood-burned board by Made by J Woodworking">
        </button>"""

sections_html, ld_items, card_n = [], [], 0
products = CATALOG["products"]
for sec in CATALOG["sections"]:
    sid, stitle = sec["id"], sec["title"]
    items = [(p, products[p]) for p in products if p.startswith(sid + "/")]
    if not items:
        continue
    cards = []
    for p, info in items:
        cards.append(board_card(p, info, eager=(card_n < 2)))
        card_n += 1
        ld_items.append({
            "@type": "ListItem", "position": len(ld_items) + 1,
            "item": {"@type": "ImageObject",
                     "name": info["title"],
                     "contentUrl": SITE + "/catalog/" + p,
                     "description": (info.get("dimensions") or "").strip()
                                    or f"{info['title']} by {BRAND}"},
        })
    sections_html.append(f"""
    <section class="grid-section" aria-labelledby="sec-{esc(sid)}">
      <div class="grid-head">
        <h2 id="sec-{esc(sid)}">{esc(stitle)}</h2>
        <span class="count">{len(items)} {'piece' if len(items) == 1 else 'pieces'}</span>
      </div>
      <div class="photo-grid">
{chr(10).join(cards)}
      </div>
    </section>""")

gallery_body = f"""
  <section class="page-hero">
    <div class="wrap">
      <p class="eyebrow">Off the workbench</p>
      <h1>The Gallery</h1>
      <p class="lede">A look at what's come off the workbench. Tap any photo to open it full screen and zoom in &mdash; and if one catches your eye, the shop is a message away.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap">
      <div id="gallerySections">{''.join(sections_html)}</div>
      <p class="note">Looking for something you don't see here? <a href="/contact.html">Ask about a commission</a> &mdash; most pieces start as a conversation.</p>
    </div>
  </section>
"""
write("gallery.html", head_and_header(
    "gallery",
    "Gallery of Handmade Boards | Made by J Woodworking",
    "Photo gallery of handmade wood-burned cutting boards, butcher blocks, and live-edge tables "
    "from Made by J Woodworking. Sizes listed; commissions welcome.",
    "gallery.html",
    structured=[ORG_LD, breadcrumbs([("Home", ""), ("Gallery", "gallery.html")]),
                {"@context": "https://schema.org", "@type": "CollectionPage",
                 "name": "Gallery — " + BRAND, "url": SITE + "/gallery.html",
                 "description": "Handmade wood-burned boards by Made by J Woodworking.",
                 "publisher": {"@id": SITE + "/#organization"},
                 "mainEntity": {"@type": "ItemList", "numberOfItems": len(ld_items),
                                "itemListElement": ld_items}}]
), gallery_body)

# ---------------------------------------------------------------- CONTACT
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
        <form name="contact" method="POST" data-netlify="true" netlify-honeypot="bot-field" action="/contact-success.html">
          <input type="hidden" name="form-name" value="contact">
          <p class="hidden"><label>Don't fill this out: <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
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
          <button class="btn" type="submit">Send message</button>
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
"""
write("contact.html", head_and_header(
    "contact",
    "Contact the Shop | Made by J Woodworking",
    f"Contact Made by J Woodworking about custom wood-burned boards. Email {EMAIL}, "
    f"call {PHONE_TEXT}, or find the shop on Facebook and Instagram.",
    "contact.html",
    structured=[ORG_LD, breadcrumbs([("Home", ""), ("Contact", "contact.html")]),
                {"@context": "https://schema.org", "@type": "ContactPage",
                 "name": "Contact " + BRAND, "url": SITE + "/contact.html",
                 "publisher": {"@id": SITE + "/#organization"}}]
), contact_body)

# ---------------------------------------------------------------- CONTACT SUCCESS
success_body = f"""
  <section class="section center" style="min-height:55vh;display:flex;align-items:center;">
    <div class="wrap">
      <div data-flame aria-hidden="true" style="margin:0 auto 18px;max-width:300px;"></div>
      <h1 style="font-size:clamp(2rem,5vw,3rem);">Message sent &mdash; thank you.</h1>
      <p class="lede center" style="margin:10px auto 28px;">The workshop will get back to you soon. In the meantime, have a look around.</p>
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
pages = [("", "1.0"), ("about.html", "0.8"), ("gallery.html", "0.9"), ("contact.html", "0.8")]
sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for path, prio in pages:
    sitemap.append(f"  <url><loc>{SITE}/{path}</loc>"
                   f"<changefreq>monthly</changefreq><priority>{prio}</priority></url>")
sitemap.append("</urlset>")
open(os.path.join(OUT, "sitemap.xml"), "w").write("\n".join(sitemap) + "\n")
print("wrote sitemap.xml")

open(os.path.join(OUT, "robots.txt"), "w").write(
    "User-agent: *\n"
    "Allow: /\n"
    "Disallow: /contact-success.html\n\n"
    f"Sitemap: {SITE}/sitemap.xml\n"
)
print("wrote robots.txt")

print("\nAll pages generated.")
