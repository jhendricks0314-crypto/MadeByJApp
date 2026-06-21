#!/usr/bin/env python3
"""Generate the Made by J site from catalog.json (sections, products, boards, decals)."""
import os, json, html

ROOT = os.path.dirname(__file__)
OUT = os.path.join(ROOT, "public")
CATALOG = json.load(open(os.path.join(OUT, "catalog.json")))

def esc(s): return html.escape(str(s), quote=True)

def header(active):
    def cls(name): return ' class="active"' if name == active else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{{title}}</title>
  <meta name="description" content="{{desc}}">
  <link rel="icon" href="/assets/favicon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=Caveat:wght@500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/css/styles.css">
</head>
<body>
  <header class="site-header">
    <nav class="nav" aria-label="Primary">
      <a class="brand" href="/index.html">
        <img src="/assets/logo-small.webp" alt="Made by J logo — a flaming heart crossed by a hammer and wrench, monogrammed J J H">
        <span class="brand-name">Made by J<small>Woodworking</small></span>
      </a>
      <div class="nav-right">
        <ul class="nav-links" id="navlinks">
          <li><a href="/index.html"{cls('home')}>Home</a></li>
          <li><a href="/about.html"{cls('about')}>About</a></li>
          <li><a href="/gallery.html"{cls('gallery')}>Gallery</a></li>
          <li><a href="/contact.html"{cls('contact')}>Contact</a></li>
          <li><a class="cta" href="/customize.html"{cls('customize')}>Customize</a></li>
        </ul>
        <button class="cart-btn" data-open-cart aria-label="Open cart">Cart <span class="cart-count" data-cart-count style="display:none;">0</span></button>
        <button class="nav-toggle" aria-label="Menu" aria-expanded="false" aria-controls="navlinks"><span></span></button>
      </div>
    </nav>
  </header>
"""

FOOTER = """
  <footer class="site-footer">
    <div class="wrap footer-grid">
      <div>
        <div class="footer-brand">
          <img src="/assets/logo-small.webp" alt="Made by J logo">
          <span class="brand-name">Made by J<small style="display:block;font-family:var(--hand);color:var(--ember);font-size:1.05rem;">Woodworking</small></span>
        </div>
        <p style="color:var(--pine);max-width:34ch;">Handmade wood-burned boards from the workshop. One board, one story, burned to last.</p>
      </div>
      <div>
        <h4>Explore</h4>
        <a href="/index.html">Home</a>
        <a href="/about.html">About</a>
        <a href="/gallery.html">Gallery</a>
        <a href="/customize.html">Customize</a>
        <a href="/contact.html">Contact</a>
      </div>
      <div>
        <h4>Get in touch</h4>
        <a href="mailto:hello@madebyj-woodworking.com">hello@madebyj-woodworking.com</a>
        <a href="/contact.html">Commission a board</a>
      </div>
    </div>
    <div class="wrap footer-bottom">
      <span>&copy; <span data-year></span> Made by J Woodworking. All rights reserved.</span>
      <span>Built &amp; burned by hand.</span>
    </div>
  </footer>
  <script src="/js/site.js"></script>
</body>
</html>"""

def flame():
    return '<div data-flame aria-hidden="true" style="margin:10px 0;"></div>'

def write(name, title, desc, body, extra_head=""):
    h = header_for[name].replace("{title}", esc(title)).replace("{desc}", esc(desc))
    if extra_head:
        h = h.replace("</head>", extra_head + "\n</head>")
    with open(os.path.join(OUT, name), "w") as f:
        f.write(h + body + FOOTER)
    print("wrote", name)

header_for = {n: header(a) for n, a in [
    ("index.html","home"),("about.html","about"),("gallery.html","gallery"),
    ("contact.html","contact"),("customize.html","customize"),
]}

# ---------------------------------------------------------------- HOME
home = f"""
  <section class="hero">
    <div class="hero-grid">
      <div>
        <p class="eyebrow">Wood-burned, one at a time</p>
        <h1>Boards with a <span class="em">story</span> burned in.</h1>
        <p class="lede">From the workshop of Made by J — solid wood boards, hand-burned with the marks, monograms, and motifs that mean something to you. No two alike, because yours is yours.</p>
        <div class="hero-cta">
          <a class="btn" href="/gallery.html">Shop the boards</a>
          <a class="btn btn--ghost" href="/customize.html">Customize your own</a>
        </div>
      </div>
      <div class="hero-medallion">
        <img src="/assets/logo-large.webp" alt="A round pine board wood-burned with a flaming heart, crossed hammer and wrench, and a J J H monogram">
      </div>
    </div>
  </section>

  <section class="section band">
    <div class="wrap">
      <div class="features">
        <div class="feature"><div class="icn">🔥</div><h3>Burned, not printed</h3><p>Every line is wood-burned by hand. The grain shows through, and the marks stay for good.</p></div>
        <div class="feature"><div class="icn">🪵</div><h3>Solid hardwood</h3><p>Real wood with real character — maple, walnut, cherry, and pine, chosen and finished by hand.</p></div>
        <div class="feature"><div class="icn">✍️</div><h3>Made yours</h3><p>Browse the gallery or design your own in the Customize studio — pick a board, add a motif, make it yours.</p></div>
      </div>
    </div>
  </section>

  <section class="section center">
    <div class="wrap">
      {flame()}
      <h2 style="margin:0 0 12px;">Ready to make one yours?</h2>
      <p class="lede center" style="margin:0 auto 28px;">Shop ready-to-burn boards in the gallery, or start from scratch in the studio.</p>
      <div style="display:flex;gap:14px;justify-content:center;flex-wrap:wrap;">
        <a class="btn" href="/gallery.html">Browse the gallery</a>
        <a class="btn btn--ghost" href="/customize.html">Customize a board</a>
      </div>
    </div>
  </section>
"""
write("index.html", "Made by J Woodworking — handmade wood-burned boards",
      "Handmade, wood-burned boards from the workshop of Made by J. Shop cutting boards, tables, and butcher blocks, or customize your own.", home)

# ---------------------------------------------------------------- ABOUT
about = f"""
  <section class="page-hero">
    <div class="wrap">
      <p class="eyebrow">The shop behind the boards</p>
      <h1>About Made by J</h1>
      <p class="lede">Sawdust, patience, and a wood-burner.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap about-grid">
      <div class="about-portrait">at the workbench</div>
      <div class="prose">
        <h2>Where it starts</h2>
        <p>Made by J started the way most good things do — with a single board, a borrowed wood-burner, and the stubborn idea that something handmade beats something mass-produced every time.</p>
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
        <div class="feature"><div class="icn">①</div><h3>Choose the wood</h3><p>A solid board is picked for its grain and character — knots and rings welcome.</p></div>
        <div class="feature"><div class="icn">②</div><h3>Burn the design</h3><p>Your monogram, motif, or motto is wood-burned by hand, freehand and slow.</p></div>
        <div class="feature"><div class="icn">③</div><h3>Finish &amp; seal</h3><p>Sanded, sealed, and ready to hang or serve — built to hold up for years.</p></div>
      </div>
    </div>
  </section>
  <section class="section center">
    <div class="wrap">
      <h2 style="margin:0 0 12px;">Have something in mind?</h2>
      <p class="lede center" style="margin:0 auto 26px;">Tell the shop about it, or design your own in the studio.</p>
      <div style="display:flex;gap:14px;justify-content:center;flex-wrap:wrap;">
        <a class="btn" href="/contact.html">Start a conversation</a>
        <a class="btn btn--ghost" href="/customize.html">Customize a board</a>
      </div>
    </div>
  </section>
"""
write("about.html", "About — Made by J Woodworking",
      "The story behind Made by J Woodworking: handmade, wood-burned boards made one at a time.", about)

# ---------------------------------------------------------------- GALLERY (carousels)
def board_card(path, info):
    img = "/catalog/" + path
    title = esc(info["title"])
    price = info.get("price")
    dims = (info.get("dimensions") or "").strip()
    # Conditional pieces — blank price or blank dimensions are not shown.
    dims_html = f'<span class="dims">{esc(dims)}</span>' if dims else ""
    if price:  # non-zero / non-empty price → show price + buy button
        row_html = (f'<div class="row">'
                    f'<span class="price">{"$"+format(price, ",")}</span>'
                    f'<button class="btn btn--sm" data-add="{esc(path)}" data-title="{title}" data-price="{price}" data-image="{img}">Add to cart</button>'
                    f'</div>')
    else:
        row_html = ""
    return f"""        <article class="board-card" data-image="{img}" data-title="{title}" data-price="{price if price else ''}" data-dimensions="{esc(dims)}">
          <img class="photo" src="{img}" alt="{title}" loading="lazy">
          <div class="body">
            <span class="title">{title}</span>
            {dims_html}
            {row_html}
          </div>
        </article>"""

sections_html = []
products = CATALOG["products"]
for sec in CATALOG["sections"]:
    sid, stitle = sec["id"], sec["title"]
    items = [(p, products[p]) for p in products if p.startswith(sid + "/")]
    if not items:
        continue
    cards = "\n".join(board_card(p, info) for p, info in items)
    sections_html.append(f"""
    <div class="carousel-section">
      <div class="carousel-head">
        <h2>{esc(stitle)}</h2>
        <span class="count">{len(items)} {'board' if len(items)==1 else 'boards'}</span>
      </div>
      <div class="carousel-wrap" data-carousel>
        <button class="carousel-btn prev" aria-label="Scroll left">&#8249;</button>
        <div class="carousel">
{cards}
        </div>
        <button class="carousel-btn next" aria-label="Scroll right">&#8250;</button>
      </div>
    </div>""")

gallery = f"""
  <section class="page-hero">
    <div class="wrap">
      <p class="eyebrow">Off the workbench</p>
      <h1>The Gallery</h1>
      <p class="lede">Browse by category and scroll through each row. Found one you love? Add it to your cart — or design your own in the studio.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap">
      <div id="gallerySections">{''.join(sections_html)}</div>
      <div class="note">Want something different? <a href="/customize.html">Design your own board</a> or <a href="/contact.html">ask about a commission</a>.</div>
    </div>
  </section>
"""
write("gallery.html", "Gallery — Made by J Woodworking",
      "Shop handmade wood-burned cutting boards, tables, and butcher blocks from Made by J Woodworking.", gallery)

# ---------------------------------------------------------------- CONTACT
contact = f"""
  <section class="page-hero">
    <div class="wrap">
      <p class="eyebrow">Let's talk boards</p>
      <h1>Get in touch</h1>
      <p class="lede">Questions, commissions, or just want to say hello — the workshop reads every message.</p>
    </div>
  </section>
  <section class="section">
    <div class="wrap contact-grid">
      <div>
        <h2 style="margin-top:0;">Send a message</h2>
        <p class="lede" style="font-size:1.05rem;">Tell the shop what you're after. For custom work, a few details about size, wording, and the occasion go a long way.</p>
        <form name="contact" method="POST" data-netlify="true" netlify-honeypot="bot-field" action="/contact-success.html">
          <input type="hidden" name="form-name" value="contact">
          <p class="hidden"><label>Don't fill this out: <input name="bot-field"></label></p>
          <div class="field"><label for="name">Your name</label><input id="name" name="name" type="text" required></div>
          <div class="field"><label for="email">Email</label><input id="email" name="email" type="email" required></div>
          <div class="field"><label for="subject">What's this about?</label>
            <select id="subject" name="subject">
              <option>A custom commission</option>
              <option>A question about a board</option>
              <option>An order I placed</option>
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
        <div class="contact-detail"><div class="icn">✉️</div><div><strong>Email</strong><br><a href="mailto:hello@madebyj-woodworking.com">hello@madebyj-woodworking.com</a></div></div>
        <div class="contact-detail"><div class="icn">🕖</div><div><strong>Turnaround</strong><br>Most custom boards ship within 2–3 weeks, depending on the queue.</div></div>
        <div class="contact-detail"><div class="icn">📦</div><div><strong>Shipping</strong><br>Carefully packed and shipped nationwide. Local pickup can be arranged.</div></div>
        {flame()}
        <div class="note" style="margin-top:18px;">Prefer to design first? Head to the <a href="/customize.html">Customize studio</a> and build your board in a few clicks.</div>
      </div>
    </div>
  </section>
"""
write("contact.html", "Contact — Made by J Woodworking",
      "Get in touch with Made by J Woodworking about custom wood-burned boards and commissions.", contact)

# ---------------------------------------------------------------- CONTACT SUCCESS
success = """
  <section class="section center" style="min-height:55vh;display:flex;align-items:center;">
    <div class="wrap">
      <div data-flame style="margin:0 auto 18px;max-width:300px;"></div>
      <h1 style="font-size:clamp(2rem,5vw,3rem);">Message sent — thank you.</h1>
      <p class="lede center" style="margin:10px auto 28px;">The workshop will get back to you soon. In the meantime, have a look around.</p>
      <div style="display:flex;gap:14px;justify-content:center;flex-wrap:wrap;">
        <a class="btn" href="/gallery.html">Browse the gallery</a>
        <a class="btn btn--ghost" href="/customize.html">Customize a board</a>
      </div>
    </div>
  </section>
"""
header_for["contact-success.html"] = header("contact")
write("contact-success.html", "Thanks — Made by J Woodworking", "Your message has been sent to Made by J Woodworking.", success)

# ---------------------------------------------------------------- CHECKOUT SUCCESS / CANCEL
co_success = """
  <section class="section center" style="min-height:55vh;display:flex;align-items:center;">
    <div class="wrap">
      <div data-flame style="margin:0 auto 18px;max-width:300px;"></div>
      <h1 style="font-size:clamp(2rem,5vw,3rem);">Order received — thank you!</h1>
      <p class="lede center" style="margin:10px auto 28px;">Your payment went through and the workshop has your order. You'll get an email confirmation shortly.</p>
      <a class="btn" href="/gallery.html">Back to the shop</a>
    </div>
  </section>
  <script>try{localStorage.removeItem("mbj_cart_v1");}catch(e){}</script>
"""
header_for["order-success.html"] = header("home")
write("order-success.html", "Order received — Made by J Woodworking", "Thank you for your order.", co_success)

co_cancel = """
  <section class="section center" style="min-height:55vh;display:flex;align-items:center;">
    <div class="wrap">
      <h1 style="font-size:clamp(2rem,5vw,3rem);">Checkout canceled</h1>
      <p class="lede center" style="margin:10px auto 28px;">No worries — your cart is still saved. Pick up where you left off whenever you're ready.</p>
      <a class="btn" href="/gallery.html">Back to the shop</a>
    </div>
  </section>
"""
header_for["order-cancel.html"] = header("home")
write("order-cancel.html", "Checkout canceled — Made by J Woodworking", "Your checkout was canceled.", co_cancel)

# ---------------------------------------------------------------- CUSTOMIZE
boards = CATALOG["boards"]; decals = CATALOG["decals"]; fee = CATALOG.get("customizationFee", 0)

board_opts = "\n".join(
    f"""          <button class="opt" data-board-opt="{esc(bid)}">
            <img src="{esc(b['image'])}" alt="{esc(b['title'])}">
            <span class="lab">{esc(b['title'])}</span><span class="price-sm">{'$'+format(b['price'],',')}</span>
          </button>"""
    for bid, b in boards.items())

# inline each decal SVG into the swatch so the picker shows the actual shape
def decal_swatch(d):
    p = os.path.join(OUT, d["file"].lstrip("/"))
    svg = open(p).read() if os.path.exists(p) else ""
    return f"""          <button class="opt" data-decal-opt="{esc(d['id'])}">
            <span class="swatch">{svg}</span>
            <span class="lab">{esc(d['title'])}</span>
          </button>"""
decal_opts = "\n".join(decal_swatch(d) for d in decals)

# data for JS
cust_data = {
    "boards": [{"id": k, "title": v["title"], "price": v["price"], "image": v["image"]} for k, v in boards.items()],
    "decals": [{"id": d["id"], "title": d["title"], "file": d["file"]} for d in decals],
    "fee": fee,
}
cust_script = f'<script>window.__CUSTOMIZE__ = {json.dumps(cust_data)};</script>'

customize = f"""
  <section class="page-hero">
    <div class="wrap">
      <p class="eyebrow">Design your own</p>
      <h1>Customize a Board</h1>
      <p class="lede">Pick a board, drop on a design, then drag, resize, and rotate it like a decal. Add it to your cart when it looks right.</p>
    </div>
  </section>

  <section class="section--tight">
    <div class="wrap">
      <div class="customizer">
        <!-- Stage -->
        <div class="stage-wrap">
          <div class="stage" id="stage">
            <span class="empty-hint" id="stageHint">Pick a board below to get started</span>
            <img class="board-base" id="boardBase" alt="Your board" style="display:none;">
          </div>
          <div class="controls">
            <button data-ctl="smaller">– Smaller</button>
            <button data-ctl="bigger">+ Bigger</button>
            <button data-ctl="rotateL">⟲ Rotate</button>
            <button data-ctl="rotateR">⟳ Rotate</button>
            <button data-ctl="center">Center</button>
            <button data-ctl="remove">Remove design</button>
          </div>
          <p class="note">Tip: drag the design to move it. Use the corner dot to resize, the top dot to rotate — on the board itself.</p>
        </div>

        <!-- Panel -->
        <div class="panel">
          <p class="step">Step 1</p>
          <h3>Choose your board</h3>
          <div class="option-row">
{board_opts}
          </div>

          <p class="step" style="margin-top:22px;">Step 2</p>
          <h3>Add a design</h3>
          <div class="option-row">
{decal_opts}
          </div>
          <p style="color:var(--grain);font-size:.9rem;margin:.4rem 0 0;">Adds {'$'+format(fee,',')} for the wood-burned design. Want something custom? <a href="/contact.html">Ask the shop</a>.</p>

          <div class="summary" id="custSummary"></div>
          <button class="btn" id="custAdd" style="width:100%;margin-top:16px;" disabled>Add to cart</button>
        </div>
      </div>
    </div>
  </section>
"""
write("customize.html", "Customize a Board — Made by J Woodworking",
      "Design your own wood-burned board: pick a board, add a motif like the buck & doe, resize and place it, and add to cart.",
      customize, extra_head=cust_script)

print("\\nAll pages generated.")
