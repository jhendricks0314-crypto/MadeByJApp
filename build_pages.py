#!/usr/bin/env python3
"""Generate the Made by J site pages with shared header/footer chrome."""
import os

OUT = os.path.join(os.path.dirname(__file__), "public")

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
      <button class="nav-toggle" aria-label="Menu" aria-expanded="false" aria-controls="navlinks"><span></span></button>
      <ul class="nav-links" id="navlinks">
        <li><a href="/index.html"{cls('home')}>Home</a></li>
        <li><a href="/about.html"{cls('about')}>About</a></li>
        <li><a href="/gallery.html"{cls('gallery')}>Gallery</a></li>
        <li><a href="/contact.html"{cls('contact')}>Contact</a></li>
        <li><a class="cta" href="/build.html"{cls('build')}>Build-A-Board</a></li>
      </ul>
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
        <a href="/build.html">Build-A-Board</a>
        <a href="/contact.html">Contact</a>
      </div>
      <div>
        <h4>Get in touch</h4>
        <a href="mailto:hello@madebyj-woodworking.com">hello@madebyj-woodworking.com</a>
        <a href="/contact.html">Commission a board</a>
        <a href="/admin.html">Workshop sign-in</a>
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

def write(name, title, desc, body):
    html = header_for[name].replace("{title}", title).replace("{desc}", desc) + body + FOOTER
    with open(os.path.join(OUT, name), "w") as f:
        f.write(html)
    print("wrote", name)

# pre-render headers keyed by active page
header_for = {
    "index.html": header("home"),
    "about.html": header("about"),
    "gallery.html": header("gallery"),
    "contact.html": header("contact"),
    "build.html": header("build"),
}

# ---------------------------------------------------------------- HOME
home = f"""
  <section class="hero">
    <div class="hero-grid">
      <div>
        <p class="eyebrow">Wood-burned, one at a time</p>
        <h1>Boards with a <span class="em">story</span> burned in.</h1>
        <p class="lede">From the workshop of Made by J — solid pine rounds, hand-burned with the marks, monograms, and motifs that mean something to you. No two alike, because yours is yours.</p>
        <div class="hero-cta">
          <a class="btn" href="/build.html">Build your board</a>
          <a class="btn btn--ghost" href="/gallery.html">See the work</a>
        </div>
      </div>
      <div class="hero-medallion">
        <img src="/assets/logo-large.webp" alt="A round pine board wood-burned with a flaming heart, crossed hammer and wrench, and a J J H monogram">
      </div>
    </div>
  </section>

  <section class="section center">
    <div class="wrap">
      {flame()}
      <p class="eyebrow">Recently off the bench</p>
      <h2 style="margin:0 0 8px;">A few boards already made</h2>
      <p class="lede center" style="margin:0 auto 36px;">A taste of what comes out of the shop. Your design can join them.</p>
      <div class="grid grid--3" data-gallery="featured">
        <!-- Default placeholders; replaced by admin-published photos when available -->
        <figure class="card"><div class="ph">Flaming heart round</div><figcaption class="card-body"><h3>The Heart &amp; Tools</h3><p>Monogrammed pine round, hand-burned.</p></figcaption></figure>
        <figure class="card"><div class="ph">Family name sign</div><figcaption class="card-body"><h3>Homestead Name Board</h3><p>Established-date keepsake.</p></figcaption></figure>
        <figure class="card"><div class="ph">Kitchen round</div><figcaption class="card-body"><h3>Cook's Round</h3><p>Burned border, custom center.</p></figcaption></figure>
      </div>
    </div>
  </section>

  <section class="section band">
    <div class="wrap">
      <div class="features">
        <div class="feature"><div class="icn">🔥</div><h3>Burned, not printed</h3><p>Every line is wood-burned by hand. The grain shows through, and the marks stay for good.</p></div>
        <div class="feature"><div class="icn">🪵</div><h3>Solid pine rounds</h3><p>Real wood with real character — knots, rings, and all. Each board is chosen, sanded, and finished.</p></div>
        <div class="feature"><div class="icn">✍️</div><h3>Made to mean something</h3><p>Initials, dates, a motif from your story. You bring the meaning; the shop burns it in.</p></div>
      </div>
    </div>
  </section>

  <section class="section center">
    <div class="wrap">
      <h2 style="margin:0 0 12px;">Ready to make one yours?</h2>
      <p class="lede center" style="margin:0 auto 28px;">Start in the Build-A-Board studio, or send a note about a custom commission.</p>
      <div style="display:flex;gap:14px;justify-content:center;flex-wrap:wrap;">
        <a class="btn" href="/build.html">Build-A-Board</a>
        <a class="btn btn--ghost" href="/contact.html">Ask about a commission</a>
      </div>
    </div>
  </section>
"""
write("index.html", "Made by J Woodworking — handmade wood-burned boards",
      "Handmade, wood-burned pine boards from the workshop of Made by J. Custom monograms, dates, and motifs. Build your own board.", home)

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
      <div class="prose" data-content="about_story">
        <!-- Default copy; the workshop owner can replace this from the admin panel -->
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
        <div class="feature"><div class="icn">①</div><h3>Choose the round</h3><p>A solid pine round is picked for its grain and character — knots and rings welcome.</p></div>
        <div class="feature"><div class="icn">②</div><h3>Burn the design</h3><p>Your monogram, motif, or motto is wood-burned by hand, freehand and slow.</p></div>
        <div class="feature"><div class="icn">③</div><h3>Finish &amp; seal</h3><p>Sanded, sealed, and ready to hang or serve — built to hold up for years.</p></div>
      </div>
    </div>
  </section>

  <section class="section center">
    <div class="wrap">
      <h2 style="margin:0 0 12px;">Have something in mind?</h2>
      <p class="lede center" style="margin:0 auto 26px;">Tell the shop about it, or start designing in the Build-A-Board studio.</p>
      <div style="display:flex;gap:14px;justify-content:center;flex-wrap:wrap;">
        <a class="btn" href="/contact.html">Start a conversation</a>
        <a class="btn btn--ghost" href="/build.html">Build-A-Board</a>
      </div>
    </div>
  </section>
"""
write("about.html", "About — Made by J Woodworking",
      "The story behind Made by J Woodworking: handmade, wood-burned pine boards made one at a time.", about)

# ---------------------------------------------------------------- GALLERY
gallery = f"""
  <section class="page-hero">
    <div class="wrap">
      <p class="eyebrow">Off the workbench</p>
      <h1>The Gallery</h1>
      <p class="lede" data-content="gallery_intro">A growing collection of boards that have left the shop. Browse for ideas, then build your own.</p>
    </div>
  </section>

  <section class="section">
    <div class="wrap">
      <div class="grid grid--3" data-gallery="main">
        <!-- Default placeholders; replaced by admin-published photos -->
        <figure class="card"><div class="ph">Flaming heart round</div><figcaption class="card-body"><h3>The Heart &amp; Tools</h3><p>The board that started it all.</p></figcaption></figure>
        <figure class="card"><div class="ph">Name &amp; date</div><figcaption class="card-body"><h3>Established Board</h3><p>Family name with a founding date.</p></figcaption></figure>
        <figure class="card"><div class="ph">Monogram round</div><figcaption class="card-body"><h3>Initial Monogram</h3><p>Single-letter centerpiece.</p></figcaption></figure>
        <figure class="card"><div class="ph">Kitchen round</div><figcaption class="card-body"><h3>Cook's Round</h3><p>Burned border, custom center.</p></figcaption></figure>
        <figure class="card"><div class="ph">Wedding gift</div><figcaption class="card-body"><h3>Two Hearts</h3><p>Anniversary keepsake.</p></figcaption></figure>
        <figure class="card"><div class="ph">Shop logo</div><figcaption class="card-body"><h3>Maker's Mark</h3><p>Custom workshop emblem.</p></figcaption></figure>
      </div>
    </div>
  </section>

  <section class="section band center">
    <div class="wrap">
      <h2 style="margin:0 0 12px;">See one you like?</h2>
      <p class="lede center" style="margin:0 auto 26px;">Yours doesn't have to look like any of these. Start fresh in the studio.</p>
      <a class="btn" href="/build.html" style="background:var(--ember-d);border-color:var(--ember-d);color:#fff;">Build your board</a>
    </div>
  </section>
"""
write("gallery.html", "Gallery — Made by J Woodworking",
      "A gallery of handmade, wood-burned boards from Made by J Woodworking.", gallery)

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
        <!-- Netlify Forms: the data-netlify attribute wires this up automatically on deploy -->
        <form name="contact" method="POST" data-netlify="true" netlify-honeypot="bot-field" action="/contact-success.html">
          <input type="hidden" name="form-name" value="contact">
          <p class="hidden"><label>Don't fill this out: <input name="bot-field"></label></p>
          <div class="field"><label for="name">Your name</label><input id="name" name="name" type="text" required></div>
          <div class="field"><label for="email">Email</label><input id="email" name="email" type="email" required></div>
          <div class="field"><label for="subject">What's this about?</label>
            <select id="subject" name="subject">
              <option>A custom commission</option>
              <option>A question about a board</option>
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
        <div class="note" style="margin-top:18px;">Prefer to design first? Head to the <a href="/build.html">Build-A-Board studio</a> and we'll follow up on the details.</div>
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
        <a class="btn btn--ghost" href="/build.html">Build-A-Board</a>
      </div>
    </div>
  </section>
"""
header_for["contact-success.html"] = header("contact")
write("contact-success.html", "Thanks — Made by J Woodworking", "Your message has been sent to Made by J Woodworking.", success)

# ---------------------------------------------------------------- BUILD
# The Build-A-Board studio: a self-contained browser-React app embedded directly
# in build.html (no build step). It loads React + Babel + Netlify Identity from CDN
# and talks to two Netlify Functions (board-config, board-upload) for persistence.

BAB_CSS = r"""
<style>
#bab-app .bab-root{--bg:#16120e;--bg2:#1d1813;--panel:#211b15;--line:#3a2f24;--line2:#4a3c2d;--ink:#f3ead9;--ink2:#bdae97;--ink3:#8a7c66;--amber:#e0a23a;--amber2:#b5731f;font-family:'Spline Sans',system-ui,sans-serif;color:var(--ink);background:radial-gradient(1200px 500px at 80% -10%,rgba(224,162,58,0.06),transparent 60%),var(--bg);border-radius:16px;overflow:hidden;border:1px solid var(--line)}
#bab-app .bab-root *{box-sizing:border-box}
#bab-app .bab-top{display:flex;align-items:center;justify-content:space-between;padding:14px 22px;border-bottom:1px solid var(--line);background:linear-gradient(180deg,rgba(0,0,0,0.25),transparent)}
#bab-app .bab-brand{display:flex;align-items:center;gap:12px}
#bab-app .bab-mark{font-size:26px;color:var(--amber);line-height:1}
#bab-app .bab-mark.big{font-size:44px;margin-bottom:8px}
#bab-app .bab-name{font-family:'Fraunces',serif;font-weight:900;letter-spacing:0.12em;font-size:17px}
#bab-app .bab-sub{font-size:11px;color:var(--ink3);letter-spacing:0.18em;text-transform:uppercase}
#bab-app .bab-tabs{display:flex;gap:4px;background:var(--bg2);padding:4px;border-radius:10px;border:1px solid var(--line)}
#bab-app .bab-tab{appearance:none;border:0;background:transparent;color:var(--ink2);padding:8px 18px;border-radius:7px;font:inherit;font-weight:500;cursor:pointer;font-size:14px;transition:.15s}
#bab-app .bab-tab:hover{color:var(--ink)}
#bab-app .bab-tab.on{background:var(--amber);color:#1a130a;font-weight:600}
#bab-app .bab-main{max-width:1180px;margin:0 auto;padding:34px 22px 60px}
#bab-app .bab-hero{padding:18px 0;max-width:680px}
#bab-app .bab-hero h1{font-family:'Fraunces',serif;font-weight:900;font-size:clamp(28px,4.5vw,46px);line-height:1.04;margin:0 0 14px;letter-spacing:-0.02em}
#bab-app .bab-hero p{color:var(--ink2);font-size:16px;line-height:1.55;margin:0 0 22px;max-width:540px}
#bab-app .bab-cta{appearance:none;border:0;cursor:pointer;font:inherit;font-weight:600;font-size:15px;background:var(--amber);color:#1a130a;padding:13px 24px;border-radius:10px;transition:.15s;box-shadow:0 6px 20px rgba(224,162,58,0.22)}
#bab-app .bab-cta:hover{transform:translateY(-1px);background:#eeb454}
#bab-app .bab-cta:disabled{background:var(--line2);color:var(--ink3);cursor:not-allowed;box-shadow:none;transform:none}
#bab-app .bab-cta.full{width:100%;margin-top:14px}
#bab-app .bab-seclabel{display:flex;align-items:baseline;gap:14px;margin:42px 0 18px;padding-bottom:10px;border-bottom:1px solid var(--line)}
#bab-app .bab-seclabel-n{font-family:'Spline Sans Mono',monospace;color:var(--amber);font-size:13px;letter-spacing:0.1em}
#bab-app .bab-seclabel-t{font-family:'Fraunces',serif;font-weight:600;font-size:22px}
#bab-app .bab-seclabel-note{margin-left:auto;font-size:12px;color:var(--ink3);letter-spacing:0.08em;text-transform:uppercase}
#bab-app .bab-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:18px}
#bab-app .bab-card{background:var(--panel);border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column;text-align:left}
#bab-app .bab-card-btn{appearance:none;font:inherit;color:inherit;cursor:pointer;padding:0;transition:.18s}
#bab-app .bab-card-btn:hover{border-color:var(--amber2);transform:translateY(-3px)}
#bab-app .bab-card-art{aspect-ratio:16/10;background:repeating-linear-gradient(135deg,#0e0c0a,#0e0c0a 8px,#121010 8px,#121010 16px);display:flex;align-items:center;justify-content:center;padding:18px;border-bottom:1px solid var(--line)}
#bab-app .bab-card-photo{width:100%;height:100%;object-fit:cover;border-radius:4px}
#bab-app .bab-mini-svg{width:100%;height:100%;filter:drop-shadow(0 8px 14px rgba(0,0,0,0.5))}
#bab-app .bab-card-body{padding:16px 18px 18px;display:flex;flex-direction:column;gap:8px;flex:1}
#bab-app .bab-card-name{font-family:'Fraunces',serif;font-weight:600;font-size:17px;line-height:1.2}
#bab-app .bab-card-recipe{color:var(--ink3);font-size:13px;line-height:1.5;flex:1}
#bab-app .bab-card-foot{display:flex;align-items:center;justify-content:space-between;margin-top:6px}
#bab-app .bab-price{font-family:'Spline Sans Mono',monospace;font-size:19px;color:var(--amber);font-weight:500}
#bab-app .bab-build-link{color:var(--amber);font-weight:600;font-size:14px}
#bab-app .bab-mini{appearance:none;border:1px solid var(--line2);background:transparent;color:var(--ink);font:inherit;font-size:13px;padding:7px 14px;border-radius:8px;cursor:pointer;transition:.15s}
#bab-app .bab-mini:hover{background:var(--amber);color:#1a130a;border-color:var(--amber)}
#bab-app .bab-build{display:grid;grid-template-columns:300px 1fr 280px;min-height:620px}
#bab-app .bab-steps{border-right:1px solid var(--line);padding:20px;overflow-y:auto;background:var(--bg2)}
#bab-app .bab-step{margin-bottom:26px}
#bab-app .bab-step.off{opacity:0.4;pointer-events:none}
#bab-app .bab-step-h{display:flex;align-items:center;gap:10px;font-family:'Fraunces',serif;font-weight:600;font-size:16px;margin-bottom:13px}
#bab-app .bab-step-n{width:22px;height:22px;border-radius:50%;background:var(--amber);color:#1a130a;display:grid;place-items:center;font-family:'Spline Sans Mono',monospace;font-size:12px;font-weight:500}
#bab-app .bab-chiplist{display:flex;flex-wrap:wrap;gap:7px}
#bab-app .bab-chip{appearance:none;border:1px solid var(--line2);background:var(--panel);color:var(--ink2);font:inherit;font-size:13px;padding:8px 12px;border-radius:8px;cursor:pointer;transition:.15s;text-align:left}
#bab-app .bab-chip:hover{border-color:var(--amber2);color:var(--ink)}
#bab-app .bab-chip.on{background:var(--amber);color:#1a130a;border-color:var(--amber);font-weight:600}
#bab-app .bab-select,#bab-app .bab-in{width:100%;background:var(--bg);border:1px solid var(--line2);color:var(--ink);font:inherit;font-size:14px;padding:10px 12px;border-radius:8px}
#bab-app .bab-select:focus,#bab-app .bab-in:focus{outline:2px solid var(--amber);border-color:var(--amber)}
#bab-app .bab-hint{color:var(--ink3);font-size:12.5px;line-height:1.5;margin:10px 0 0}
#bab-app .bab-swatches{display:flex;flex-direction:column;gap:6px;margin-bottom:14px}
#bab-app .bab-swatch{display:flex;align-items:center;gap:11px;appearance:none;border:1px solid transparent;background:var(--panel);color:var(--ink);font:inherit;padding:8px 10px;border-radius:9px;cursor:pointer;transition:.12s;text-align:left}
#bab-app .bab-swatch:hover{border-color:var(--line2)}
#bab-app .bab-swatch.on{border-color:var(--amber);background:rgba(224,162,58,0.08)}
#bab-app .bab-sw-chip{width:26px;height:26px;border-radius:6px;flex-shrink:0;box-shadow:inset 0 0 0 1px rgba(0,0,0,0.4),0 2px 4px rgba(0,0,0,0.4)}
#bab-app .bab-sw-chip.lg{width:34px;height:34px}
#bab-app .bab-sw-meta{display:flex;flex-direction:column;gap:1px;min-width:0}
#bab-app .bab-sw-name{font-size:13px;font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#bab-app .bab-sw-cost{font-family:'Spline Sans Mono',monospace;font-size:11px;color:var(--ink3)}
#bab-app .bab-actions{display:flex;flex-direction:column;gap:7px}
#bab-app .bab-ghost{appearance:none;border:1px solid var(--line2);background:transparent;color:var(--ink2);font:inherit;font-size:13px;padding:8px 12px;border-radius:8px;cursor:pointer;transition:.15s}
#bab-app .bab-ghost:hover{border-color:var(--amber2);color:var(--ink)}
#bab-app .bab-stage{display:flex;align-items:center;justify-content:center;padding:34px;overflow:auto;background:radial-gradient(800px 400px at 50% 30%,rgba(224,162,58,0.04),transparent 70%)}
#bab-app .bab-canvas-wrap{width:100%;max-width:760px;display:flex;flex-direction:column;gap:12px}
#bab-app .bab-canvas-meta{display:flex;justify-content:space-between;align-items:baseline;font-family:'Spline Sans Mono',monospace;font-size:13px;color:var(--ink2);padding:0 4px}
#bab-app .bab-dim{color:var(--amber)}
#bab-app .bab-canvas{width:100%;height:auto;display:block;border-radius:6px;filter:drop-shadow(0 20px 40px rgba(0,0,0,0.55))}
#bab-app .bab-cell{cursor:pointer;transition:stroke .1s}
#bab-app .bab-canvas-legend{display:flex;justify-content:space-between;font-size:11.5px;color:var(--ink3);font-family:'Spline Sans Mono',monospace;padding:0 4px}
#bab-app .bab-leg.empty{color:var(--ink2)}
#bab-app .bab-empty{text-align:center;color:var(--ink3)}
#bab-app .bab-empty-mark{font-size:60px;color:var(--line2);margin-bottom:14px}
#bab-app .bab-ticket{border-left:1px solid var(--line);padding:20px;overflow-y:auto;background:var(--bg2);display:flex;flex-direction:column}
#bab-app .bab-ticket-h{font-family:'Fraunces',serif;font-weight:600;font-size:16px;margin-bottom:16px;padding-bottom:12px;border-bottom:1px dashed var(--line2)}
#bab-app .bab-row{display:flex;justify-content:space-between;align-items:baseline;padding:5px 0;font-size:13.5px}
#bab-app .bab-row-k{color:var(--ink3)}
#bab-app .bab-row-v{color:var(--ink);font-weight:500;text-align:right}
#bab-app .bab-row-v.mono,#bab-app .bab-total-n{font-family:'Spline Sans Mono',monospace}
#bab-app .bab-divider{height:1px;background:var(--line);margin:12px 0}
#bab-app .bab-breakdown{display:flex;flex-direction:column;gap:6px}
#bab-app .bab-bd-row{display:grid;grid-template-columns:14px 1fr auto auto;gap:8px;align-items:center;font-size:12px}
#bab-app .bab-bd-chip{width:12px;height:12px;border-radius:3px;box-shadow:inset 0 0 0 1px rgba(0,0,0,0.4)}
#bab-app .bab-bd-name{color:var(--ink2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#bab-app .bab-bd-area{font-family:'Spline Sans Mono',monospace;color:var(--ink3);font-size:11px}
#bab-app .bab-bd-cost{font-family:'Spline Sans Mono',monospace;color:var(--ink);font-size:11.5px}
#bab-app .bab-total{display:flex;justify-content:space-between;align-items:baseline;margin-top:14px;padding-top:14px;border-top:2px solid var(--amber2)}
#bab-app .bab-total span:first-child{font-family:'Fraunces',serif;font-weight:600;font-size:17px}
#bab-app .bab-total-n{font-size:24px;color:var(--amber);font-weight:500}
#bab-app .bab-admin{display:grid;grid-template-columns:210px 1fr;min-height:620px}
#bab-app .bab-admin-rail{border-right:1px solid var(--line);padding:20px 14px;background:var(--bg2);display:flex;flex-direction:column;gap:5px}
#bab-app .bab-rail-btn{appearance:none;border:0;background:transparent;color:var(--ink2);font:inherit;font-size:14px;text-align:left;padding:11px 14px;border-radius:8px;cursor:pointer;transition:.13s}
#bab-app .bab-rail-btn:hover{background:var(--panel);color:var(--ink)}
#bab-app .bab-rail-btn.on{background:var(--amber);color:#1a130a;font-weight:600}
#bab-app .bab-rail-btn.ghost{color:var(--ink3);font-size:13px}
#bab-app .bab-rail-spacer{flex:1}
#bab-app .bab-rail-user{font-size:11.5px;color:var(--ink3);padding:8px 14px;word-break:break-all;border-top:1px solid var(--line);margin-top:8px}
#bab-app .bab-admin-body{padding:24px 28px 40px;overflow-x:auto}
#bab-app .bab-savebar{display:flex;align-items:center;justify-content:space-between;gap:14px;background:var(--bg2);border:1px solid var(--line);border-radius:10px;padding:12px 16px;margin-bottom:24px;flex-wrap:wrap}
#bab-app .bab-savebar-l{font-size:12.5px;color:var(--ink3)}
#bab-app .bab-savebar-r{display:flex;align-items:center;gap:12px}
#bab-app .bab-save-ok{color:#7ec98f;font-size:13px;font-weight:500}
#bab-app .bab-save-err{color:#e08a72;font-size:12.5px;max-width:280px}
#bab-app .bab-panel{max-width:920px}
#bab-app .bab-panel-h{display:flex;align-items:center;justify-content:space-between;margin-bottom:20px}
#bab-app .bab-panel-h h2{font-family:'Fraunces',serif;font-weight:600;font-size:24px;margin:0}
#bab-app .bab-add{appearance:none;border:1px solid var(--amber);background:var(--amber);color:#1a130a;font:inherit;font-weight:600;font-size:13px;padding:8px 16px;border-radius:8px;cursor:pointer}
#bab-app .bab-add.sm{padding:5px 11px;font-size:12px}
#bab-app .bab-add:hover{background:#eeb454}
#bab-app .bab-add:disabled{opacity:.6;cursor:default}
#bab-app .bab-table{display:flex;flex-direction:column;border:1px solid var(--line);border-radius:10px;overflow:hidden}
#bab-app .bab-tr{display:grid;grid-template-columns:60px 1.3fr 64px 64px 84px 2fr 40px;gap:10px;align-items:start;padding:12px 14px;border-bottom:1px solid var(--line)}
#bab-app .bab-tr.sz{grid-template-columns:2fr 1fr 1fr 40px;align-items:center}
#bab-app .bab-tr:last-child{border-bottom:0}
#bab-app .bab-th{background:var(--bg);font-size:11px;text-transform:uppercase;letter-spacing:0.08em;color:var(--ink3);font-weight:500;align-items:center}
#bab-app .bab-in.num{text-align:right;font-family:'Spline Sans Mono',monospace}
#bab-app .bab-in.color{padding:2px;height:38px;cursor:pointer}
#bab-app .bab-in.tiny{font-size:11px;padding:6px 8px}
#bab-app .bab-cellpv{display:flex;justify-content:center;padding-top:4px}
#bab-app .bab-texcell{display:flex;flex-direction:column;gap:6px}
#bab-app .bab-del{appearance:none;border:1px solid var(--line2);background:transparent;color:var(--ink3);width:28px;height:28px;border-radius:7px;cursor:pointer;font-size:12px;transition:.13s}
#bab-app .bab-del:hover{border-color:#a3402e;color:#e08a72;background:rgba(163,64,46,0.12)}
#bab-app .bab-del.wide{width:auto;height:auto;padding:8px 14px;font-size:12.5px;align-self:flex-start;margin-top:2px}
#bab-app .bab-note{color:var(--ink3);font-size:12.5px;line-height:1.6;margin:16px 0 0;max-width:640px}
#bab-app .bab-sizeblock{margin-bottom:26px}
#bab-app .bab-sizeblock-h{display:flex;align-items:center;justify-content:space-between;margin-bottom:10px;font-family:'Fraunces',serif;font-weight:600;font-size:17px}
#bab-app .bab-uploader{display:flex;flex-direction:column;gap:6px;width:100%}
#bab-app .bab-up-label{font-size:11px;text-transform:uppercase;letter-spacing:0.08em;color:var(--ink3);font-weight:500}
#bab-app .bab-dropzone{position:relative;width:100%;border:1.5px dashed var(--line2);border-radius:9px;background:var(--bg);overflow:hidden;cursor:pointer;transition:.15s;min-height:64px;display:flex}
#bab-app .bab-dropzone:hover{border-color:var(--amber2)}
#bab-app .bab-dropzone.drag{border-color:var(--amber);background:rgba(224,162,58,0.08)}
#bab-app .bab-dropzone.has{border-style:solid}
#bab-app .bab-up-img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
#bab-app .bab-up-overlay{position:relative;z-index:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;width:100%;padding:12px;text-align:center;color:var(--ink3)}
#bab-app .bab-up-overlay.onimg{opacity:0;background:rgba(10,8,6,0.72);transition:.15s}
#bab-app .bab-dropzone.has:hover .bab-up-overlay.onimg{opacity:1}
#bab-app .bab-up-icon{font-size:22px;color:var(--amber);line-height:1}
#bab-app .bab-up-text{font-size:13px;color:var(--ink2);font-weight:500}
#bab-app .bab-up-sub{font-size:11px;color:var(--ink3)}
#bab-app .bab-up-replace,#bab-app .bab-up-spin{font-size:12.5px;color:var(--ink);font-weight:500}
#bab-app .bab-up-spin{color:var(--amber)}
#bab-app .bab-up-remove{align-self:flex-start;appearance:none;background:none;border:0;color:var(--ink3);font:inherit;font-size:12px;cursor:pointer;text-decoration:underline;padding:0}
#bab-app .bab-up-remove:hover{color:#e08a72}
#bab-app .bab-up-error{font-size:12px;color:#e08a72;line-height:1.4}
#bab-app .bab-presetlist{display:flex;flex-direction:column;gap:16px}
#bab-app .bab-presetcard{display:grid;grid-template-columns:240px 1fr;gap:18px;background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px}
#bab-app .bab-presetcard-fields{display:flex;flex-direction:column;gap:11px}
#bab-app .bab-field{display:flex;flex-direction:column;gap:5px}
#bab-app .bab-field-l{font-size:11px;text-transform:uppercase;letter-spacing:0.08em;color:var(--ink3);font-weight:500}
#bab-app .bab-field-row{display:grid;grid-template-columns:1fr 120px;gap:12px}
#bab-app .bab-admin-gate{display:flex;align-items:center;justify-content:center;min-height:520px;padding:30px}
#bab-app .bab-gate-card{text-align:center;max-width:380px;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:40px 32px}
#bab-app .bab-gate-card h2{font-family:'Fraunces',serif;font-weight:600;font-size:24px;margin:0 0 10px}
#bab-app .bab-gate-card p{color:var(--ink2);font-size:14px;line-height:1.55;margin:0 0 20px}
#bab-app .bab-gate-note{color:var(--ink3);font-size:12px;margin:18px 0 0}
@media (max-width:1000px){
#bab-app .bab-build{grid-template-columns:1fr}
#bab-app .bab-steps,#bab-app .bab-ticket{border:0;border-bottom:1px solid var(--line)}
#bab-app .bab-stage{min-height:420px}
#bab-app .bab-admin{grid-template-columns:1fr}
#bab-app .bab-admin-rail{flex-direction:row;flex-wrap:wrap;overflow-x:auto;border-right:0;border-bottom:1px solid var(--line)}
#bab-app .bab-rail-spacer{display:none}
#bab-app .bab-rail-user{border-top:0;margin-top:0}
#bab-app .bab-tr,#bab-app .bab-tr.sz{grid-template-columns:1fr 1fr;gap:8px}
#bab-app .bab-th{display:none}
#bab-app .bab-presetcard{grid-template-columns:1fr}
#bab-app .bab-field-row{grid-template-columns:1fr}
}
</style>
"""

# Head additions for build.html: the module fonts + React/Babel/Identity CDNs.
BAB_HEAD = r"""
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,600;9..144,900&family=Spline+Sans:wght@400;500;600&family=Spline+Sans+Mono:wght@400;500&display=swap" rel="stylesheet">
  <script src="https://unpkg.com/react@18/umd/react.production.min.js" crossorigin></script>
  <script src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js" crossorigin></script>
  <script src="https://unpkg.com/@babel/standalone/babel.min.js" crossorigin></script>
  <script src="https://identity.netlify.com/v1/netlify-identity-widget.js"></script>
"""

# The page body: hero band (kept from the site) + the app mount + the app script.
BAB_APP_SRC = r"""/* global React, ReactDOM, netlifyIdentity */
const { useState, useMemo, useRef, useEffect } = React;

/* ============================================================================
   BUILD-A-BOARD  —  storefront module (browser React, no build step)
   Persists via Netlify Functions:
     GET  /.netlify/functions/board-config         -> saved config (public)
     POST /.netlify/functions/board-config         -> save (owner-gated)
     POST /.netlify/functions/board-upload         -> image upload (owner-gated)
     GET  /.netlify/functions/board-upload?id=...   -> serve image (public)
   Admin writes require a Netlify Identity owner login.
   ========================================================================== */

const CONFIG_URL = "/.netlify/functions/board-config";
const UPLOAD_URL = "/.netlify/functions/board-upload";

/* ---------- DEFAULT CONFIG (used until/unless admin saves an override) ----- */
const DEFAULT_WOODS = [
  { id: "maple",  name: "Hard Maple",   base: "#e8d4a8", accent: "#caa86f", costPerSqIn: 0.18, texture: "" },
  { id: "walnut", name: "Black Walnut", base: "#5a3d28", accent: "#3a2516", costPerSqIn: 0.32, texture: "" },
  { id: "cherry", name: "Cherry",       base: "#9c5a3c", accent: "#6f3a23", costPerSqIn: 0.26, texture: "" },
  { id: "padauk", name: "Padauk",       base: "#a8442a", accent: "#7a2e1b", costPerSqIn: 0.41, texture: "" },
  { id: "purple", name: "Purpleheart",  base: "#6a4a72", accent: "#4a2f52", costPerSqIn: 0.55, texture: "" },
  { id: "wenge",  name: "Wenge",        base: "#3d2f26", accent: "#241a14", costPerSqIn: 0.48, texture: "" },
  { id: "ash",    name: "White Ash",    base: "#e0d2b4", accent: "#bda87e", costPerSqIn: 0.16, texture: "" },
  { id: "mahog",  name: "Mahogany",     base: "#8a4632", accent: "#5e2c1d", costPerSqIn: 0.29, texture: "" },
];
const DEFAULT_RESINS = [
  { id: "ocean",   name: "Ocean Blue",  base: "#1f6f8b", accent: "#3aa6c2", costPerSqIn: 0.62, resin: true },
  { id: "emerald", name: "Emerald",     base: "#1f7a5a", accent: "#34b487", costPerSqIn: 0.62, resin: true },
  { id: "amber",   name: "Amber Glow",  base: "#b5731f", accent: "#e0a23a", costPerSqIn: 0.62, resin: true },
  { id: "onyx",    name: "Onyx Black",  base: "#1a1a1f", accent: "#3a3a44", costPerSqIn: 0.58, resin: true },
];
// Template SHAPES are code (geometry); only their editable SIZES come from config.
const DEFAULT_SIZES = {
  cutting:        [{ id: "c1", label: '12" x 8"', w: 12, h: 8 }, { id: "c2", label: '18" x 12"', w: 18, h: 12 }, { id: "c3", label: '24" x 12"', w: 24, h: 12 }],
  cutting_handle: [{ id: "h1", label: '16" x 10"', w: 16, h: 10 }, { id: "h2", label: '20" x 12"', w: 20, h: 12 }],
  coasters:       [{ id: "co1", label: '4" x 4" each', w: 4, h: 4 }, { id: "co2", label: '4.5" x 4.5" each', w: 4.5, h: 4.5 }],
  flag:           [{ id: "f1", label: '19" x 10"', w: 19, h: 10 }, { id: "f2", label: '38" x 20"', w: 38, h: 20 }],
  river_square:   [{ id: "rs1", label: '36" x 36"', w: 36, h: 36 }, { id: "rs2", label: '42" x 42"', w: 42, h: 42 }],
  river_long:     [{ id: "rl1", label: '72" x 36"', w: 72, h: 36 }, { id: "rl2", label: '84" x 40"', w: 84, h: 40 }],
};
const DEFAULT_PRESETS = [
  { id: "p1", name: "Classic Maple & Walnut Board", template: "cutting", price: 89, photo: "", recipe: "Alternating hard maple and black walnut, 18x12, food-safe finish." },
  { id: "p2", name: "Patriot Flag Wall Art", template: "flag", price: 240, photo: "", recipe: "Maple stars field, padauk & ash stripes, 38x20." },
  { id: "p3", name: "Ocean River Coffee Table", template: "river_square", price: 1150, photo: "", recipe: "Walnut slabs, ocean-blue resin river, 36x36." },
];

/* ---------- TEMPLATE GEOMETRY (fixed shapes) ------------------------------- */
const STRIP = (w, h, stripIn, kind = "wood") => {
  const cells = []; const n = Math.max(1, Math.round(h / stripIn)); const sh = h / n;
  for (let i = 0; i < n; i++) { const y = i * sh; cells.push({ id: "s" + i, kind, points: [[0, y], [w, y], [w, y + sh], [0, y + sh]] }); }
  return cells;
};
const TEMPLATES = [
  { id: "cutting", name: "Cutting Board", blurb: "End-to-end hardwood strips.", slabFactor: 1, build: (w, h) => STRIP(w, h, 1) },
  { id: "cutting_handle", name: "Cutting Board + Handle", blurb: "Strips with an integrated paddle handle.", slabFactor: 1.1,
    build: (w, h) => { const bodyW = w * 0.8; const cells = STRIP(bodyW, h, 1); const hy = h * 0.32;
      cells.push({ id: "handle", kind: "wood", points: [[bodyW, hy], [w, hy + h * 0.12], [w, h - hy - h * 0.12], [bodyW, h - hy]] }); return cells; } },
  { id: "coasters", name: "Coasters (set of 4)", blurb: "Four square coasters, each independently built.", slabFactor: 0.8,
    build: (w, h) => { const cells = []; const gap = w * 0.12; const cw = (w - gap) / 2; const ch = (h - gap) / 2;
      const origins = [[0, 0], [cw + gap, 0], [0, ch + gap], [cw + gap, ch + gap]];
      origins.forEach((o, ci) => { for (let i = 0; i < 4; i++) { const y = o[1] + (i * ch) / 4;
        cells.push({ id: "c" + ci + "_" + i, kind: "wood", points: [[o[0], y], [o[0] + cw, y], [o[0] + cw, y + ch / 4], [o[0], y + ch / 4]] }); } }); return cells; } },
  { id: "flag", name: "American Flag", blurb: "13 stripes and a star field — each plank selectable.", slabFactor: 1.25,
    build: (w, h) => { const cells = []; const stripes = 13; const sh = h / stripes;
      for (let i = 0; i < stripes; i++) { const y = i * sh; const unionH = sh * 7;
        if (y < unionH) { const ux = w * 0.4; cells.push({ id: "st" + i, kind: "wood", points: [[ux, y], [w, y], [w, y + sh], [ux, y + sh]] }); }
        else { cells.push({ id: "st" + i, kind: "wood", points: [[0, y], [w, y], [w, y + sh], [0, y + sh]] }); } }
      cells.push({ id: "union", kind: "wood", points: [[0, 0], [w * 0.4, 0], [w * 0.4, sh * 7], [0, sh * 7]] }); return cells; } },
  { id: "river_square", name: "Square River Table", blurb: "Two live-edge slabs flanking a resin river.", slabFactor: 2.4,
    build: (w, h) => { const riverW = w * 0.18; const leftW = (w - riverW) / 2; const rightX = leftW + riverW; const cells = [];
      [0, 1, 2].forEach((i) => { const y = (i * h) / 3;
        cells.push({ id: "L" + i, kind: "wood", points: [[0, y], [leftW, y], [leftW, y + h / 3], [0, y + h / 3]] });
        cells.push({ id: "R" + i, kind: "wood", points: [[rightX, y], [w, y], [w, y + h / 3], [rightX, y + h / 3]] }); });
      cells.push({ id: "river", kind: "resin", points: [[leftW, 0], [rightX, 0], [rightX, h], [leftW, h]] }); return cells; } },
  { id: "river_long", name: "Long River Table", blurb: "A dramatic resin river down a long dining slab.", slabFactor: 3.1,
    build: (w, h) => { const riverH = h * 0.16; const topH = (h - riverH) / 2; const botY = topH + riverH; const cells = [];
      [0, 1, 2, 3, 4].forEach((i) => { const x = (i * w) / 5;
        cells.push({ id: "T" + i, kind: "wood", points: [[x, 0], [x + w / 5, 0], [x + w / 5, topH], [x, topH]] });
        cells.push({ id: "B" + i, kind: "wood", points: [[x, botY], [x + w / 5, botY], [x + w / 5, h], [x, h]] }); });
      cells.push({ id: "river", kind: "resin", points: [[0, topH], [w, topH], [w, botY], [0, botY]] }); return cells; } },
];
const tplById = (id) => TEMPLATES.find((t) => t.id === id) || null;

/* ---------- PRICING -------------------------------------------------------- */
const BASE_LABOR = 25;
function polygonAreaSqIn(points) { let a = 0; for (let i = 0; i < points.length; i++) { const [x1, y1] = points[i]; const [x2, y2] = points[(i + 1) % points.length]; a += x1 * y2 - x2 * y1; } return Math.abs(a) / 2; }
function priceBuild({ template, size, assignments, woods, resins }) {
  if (!template || !size) return { total: 0, material: 0, labor: 0, filled: 0, totalCells: 0 };
  const cells = template.build(size.w, size.h); const lookup = {};
  [...woods, ...resins].forEach((m) => (lookup[m.id] = m));
  let material = 0, filled = 0;
  cells.forEach((c) => { const id = assignments[c.id]; if (!id) return; const mat = lookup[id]; if (!mat) return; filled++; material += polygonAreaSqIn(c.points) * mat.costPerSqIn; });
  const labor = BASE_LABOR * (template.slabFactor || 1);
  return { total: filled > 0 ? material + labor : 0, material, labor, filled, totalCells: cells.length };
}

/* ---------- color + grain helpers ------------------------------------------ */
function shade(hex, pct) { const { r, g, b } = hexToRgb(hex); const f = (c) => Math.max(0, Math.min(255, Math.round(c + (c * pct) / 100))); return rgbToHex(f(r), f(g), f(b)); }
function hexToRgb(hex) { const h = hex.replace("#", ""); return { r: parseInt(h.slice(0, 2), 16), g: parseInt(h.slice(2, 4), 16), b: parseInt(h.slice(4, 6), 16) }; }
function rgbToHex(r, g, b) { return "#" + [r, g, b].map((c) => c.toString(16).padStart(2, "0")).join(""); }
function hashSeed(s) { let h = 0; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 997; return h; }
const money = (n) => "$" + Number(n).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });

function GrainDefs({ woods, resins }) {
  return (
    <defs>
      {[...woods, ...resins].map((m) => m.texture ? (
        <pattern key={m.id} id={"pat-" + m.id} patternUnits="objectBoundingBox" width="1" height="1">
          <image href={m.texture} x="0" y="0" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" />
        </pattern>
      ) : (
        <React.Fragment key={m.id}>
          <linearGradient id={"base-" + m.id} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={m.base} /><stop offset="100%" stopColor={shade(m.base, -10)} />
          </linearGradient>
          <filter id={"grain-" + m.id} x="-20%" y="-20%" width="140%" height="140%">
            <feTurbulence type="fractalNoise" baseFrequency={m.resin ? "0.008 0.02" : "0.012 0.16"} numOctaves={m.resin ? 2 : 4} seed={hashSeed(m.id)} result="n" />
            <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.4 1.1" result="a" />
            <feFlood floodColor={m.accent} result="c" />
            <feComposite in="c" in2="a" operator="in" result="streak" />
            <feMerge><feMergeNode in="streak" /></feMerge>
          </filter>
        </React.Fragment>
      ))}
    </defs>
  );
}
function fillFor(matId, woods, resins) { const m = [...woods, ...resins].find((x) => x.id === matId); if (!m) return "transparent"; return m.texture ? "url(#pat-" + m.id + ")" : "url(#base-" + m.id + ")"; }
function materialHasTexture(id, woods, resins) { const m = [...woods, ...resins].find((x) => x.id === id); return !!(m && m.texture); }

/* ============================================================================ APP */
function App() {
  const [tab, setTab] = useState("shop");
  const [woods, setWoods] = useState(DEFAULT_WOODS);
  const [resins, setResins] = useState(DEFAULT_RESINS);
  const [sizes, setSizes] = useState(DEFAULT_SIZES);
  const [presets, setPresets] = useState(DEFAULT_PRESETS);
  const [loaded, setLoaded] = useState(false);

  // identity
  const [user, setUser] = useState(null);
  useEffect(() => {
    if (window.netlifyIdentity) {
      const id = window.netlifyIdentity;
      id.on("init", (u) => setUser(u));
      id.on("login", (u) => { setUser(u); id.close(); });
      id.on("logout", () => setUser(null));
      id.init();
    }
  }, []);

  // load saved config (public GET)
  useEffect(() => {
    fetch(CONFIG_URL).then((r) => r.json()).then((cfg) => {
      if (cfg && typeof cfg === "object") {
        if (Array.isArray(cfg.woods)) setWoods(cfg.woods);
        if (Array.isArray(cfg.resins)) setResins(cfg.resins);
        if (cfg.sizes && typeof cfg.sizes === "object") setSizes({ ...DEFAULT_SIZES, ...cfg.sizes });
        if (Array.isArray(cfg.presets)) setPresets(cfg.presets);
      }
    }).catch(() => {}).finally(() => setLoaded(true));
  }, []);

  // sizes-per-template merged into template objects for the builder
  const templates = useMemo(() => TEMPLATES.map((t) => ({ ...t, sizes: sizes[t.id] || [] })), [sizes]);

  // builder state
  const [tplId, setTplId] = useState(null);
  const [sizeId, setSizeId] = useState(null);
  const [assignments, setAssignments] = useState({});
  const [activeWood, setActiveWood] = useState(DEFAULT_WOODS[0].id);

  const template = templates.find((t) => t.id === tplId) || null;
  const size = template ? template.sizes.find((s) => s.id === sizeId) || null : null;
  const pricing = useMemo(() => priceBuild({ template, size, assignments, woods, resins }), [template, size, assignments, woods, resins]);

  function startCustom(fromTpl) { setTplId(fromTpl || null); setSizeId(null); setAssignments({}); setTab("build"); }

  return (
    <div className="bab-root">
      <header className="bab-top">
        <div className="bab-brand"><span className="bab-mark">▤</span>
          <div><div className="bab-name">BUILD-A-BOARD</div><div className="bab-sub">custom hardwood workshop</div></div>
        </div>
        <nav className="bab-tabs">
          {[["shop", "Shop"], ["build", "Build"], ["admin", "Admin"]].map(([k, label]) => (
            <button key={k} className={"bab-tab " + (tab === k ? "on" : "")} onClick={() => setTab(k)}>{label}</button>
          ))}
        </nav>
      </header>

      {tab === "shop" && <Shop presets={presets} templates={templates} onStartCustom={startCustom} />}
      {tab === "build" && (
        <Builder templates={templates} template={template} size={size}
          setTplId={(id) => { setTplId(id); setSizeId(null); setAssignments({}); }} setSizeId={setSizeId}
          assignments={assignments} setAssignments={setAssignments} woods={woods} resins={resins}
          activeWood={activeWood} setActiveWood={setActiveWood} pricing={pricing} />
      )}
      {tab === "admin" && (
        <Admin user={user} loaded={loaded}
          woods={woods} setWoods={setWoods} resins={resins} setResins={setResins}
          sizes={sizes} setSizes={setSizes} presets={presets} setPresets={setPresets} templates={templates} />
      )}
    </div>
  );
}

/* ---------- SHOP ----------------------------------------------------------- */
function Shop({ presets, templates, onStartCustom }) {
  return (
    <main className="bab-main">
      <div className="bab-hero">
        <h1>Order a board, or build your own.</h1>
        <p>Pick a finished piece below for a set price — or step into the workshop and design every plank yourself.</p>
        <button className="bab-cta" onClick={() => onStartCustom(null)}>Start a custom build →</button>
      </div>
      <SectionLabel n="01" title="Ready to order" note="set price · ships finished" />
      <div className="bab-grid">
        {presets.map((p) => { const tpl = tplById(p.template); return (
          <div key={p.id} className="bab-card">
            <div className="bab-card-art">{p.photo ? <img src={p.photo} alt={p.name} className="bab-card-photo" /> : <MiniPreview template={tpl} />}</div>
            <div className="bab-card-body">
              <div className="bab-card-name">{p.name}</div>
              <div className="bab-card-recipe">{p.recipe}</div>
              <div className="bab-card-foot"><span className="bab-price">{money(p.price)}</span><button className="bab-mini">Add to cart</button></div>
            </div>
          </div>
        ); })}
      </div>
      <SectionLabel n="02" title="Build from a template" note="you choose wood · live pricing" />
      <div className="bab-grid">
        {templates.map((t) => (
          <button key={t.id} className="bab-card bab-card-btn" onClick={() => onStartCustom(t.id)}>
            <div className="bab-card-art"><MiniPreview template={t} /></div>
            <div className="bab-card-body">
              <div className="bab-card-name">{t.name}</div>
              <div className="bab-card-recipe">{t.blurb}</div>
              <div className="bab-card-foot"><span className="bab-build-link">Build this →</span></div>
            </div>
          </button>
        ))}
      </div>
    </main>
  );
}

/* ---------- BUILDER -------------------------------------------------------- */
function Builder({ templates, template, size, setTplId, setSizeId, assignments, setAssignments, woods, resins, activeWood, setActiveWood, pricing }) {
  const palette = template && template.id.indexOf("river") === 0 ? [...woods, ...resins] : woods;
  useEffect(() => { if (!palette.find((w) => w.id === activeWood)) setActiveWood(palette[0].id); }, [template]); // eslint-disable-line
  const cells = template && size ? template.build(size.w, size.h) : [];

  function paint(cellId, cellKind) { const mat = palette.find((m) => m.id === activeWood); if (!mat) return;
    if (cellKind === "resin" && !mat.resin) return; if (cellKind === "wood" && mat.resin) return;
    setAssignments((a) => ({ ...a, [cellId]: activeWood })); }
  function clearCell(cellId) { setAssignments((a) => { const n = { ...a }; delete n[cellId]; return n; }); }
  function fillAll() { const mat = palette.find((m) => m.id === activeWood); if (!mat) return; const next = { ...assignments };
    cells.forEach((c) => { if (c.kind === "resin" && !mat.resin) return; if (c.kind === "wood" && mat.resin) return; next[c.id] = activeWood; }); setAssignments(next); }

  return (
    <main className="bab-build">
      <aside className="bab-steps">
        <Step n="1" title="Template">
          <div className="bab-chiplist">
            {templates.map((t) => <button key={t.id} className={"bab-chip " + (template && template.id === t.id ? "on" : "")} onClick={() => setTplId(t.id)}>{t.name}</button>)}
          </div>
        </Step>
        <Step n="2" title="Size" disabled={!template}>
          {template ? (
            <select className="bab-select" value={size ? size.id : ""} onChange={(e) => setSizeId(e.target.value)}>
              <option value="" disabled>Choose a size…</option>
              {template.sizes.map((s) => <option key={s.id} value={s.id}>{s.label}</option>)}
            </select>
          ) : <p className="bab-hint">Pick a template first.</p>}
        </Step>
        <Step n="3" title="Wood" disabled={!size}>
          {size ? (
            <>
              <div className="bab-swatches">
                {palette.map((m) => (
                  <button key={m.id} className={"bab-swatch " + (activeWood === m.id ? "on" : "")} onClick={() => setActiveWood(m.id)} title={m.name + " · " + money(m.costPerSqIn) + "/sq in"}>
                    <span className="bab-sw-chip" style={{ background: m.base }} />
                    <span className="bab-sw-meta"><span className="bab-sw-name">{m.name}{m.resin ? " (resin)" : ""}</span><span className="bab-sw-cost">{money(m.costPerSqIn)}/in²</span></span>
                  </button>
                ))}
              </div>
              <div className="bab-actions">
                <button className="bab-ghost" onClick={fillAll}>Fill all with selected</button>
                <button className="bab-ghost" onClick={() => setAssignments({})}>Clear board</button>
              </div>
              <p className="bab-hint">Click a polygon to apply the selected material. Right-click a polygon to clear it.</p>
            </>
          ) : <p className="bab-hint">Choose a size to unlock the wood palette.</p>}
        </Step>
      </aside>

      <section className="bab-stage">
        {template && size ? (
          <BoardCanvas template={template} size={size} cells={cells} assignments={assignments} woods={woods} resins={resins} onPaint={paint} onClear={clearCell} />
        ) : (
          <div className="bab-empty"><div className="bab-empty-mark">▤</div><p>Select a template and size to start laying wood.</p></div>
        )}
      </section>

      <aside className="bab-ticket">
        <div className="bab-ticket-h">Cut list</div>
        {template && size ? (
          <>
            <Row k="Template" v={template.name} /><Row k="Size" v={size.label} />
            <Row k="Polygons" v={pricing.filled + "/" + pricing.totalCells + " filled"} />
            <div className="bab-divider" />
            <Breakdown cells={cells} assignments={assignments} woods={woods} resins={resins} />
            <div className="bab-divider" />
            <Row k="Materials" v={money(pricing.material)} mono /><Row k="Bench fee" v={money(pricing.labor)} mono />
            <div className="bab-total"><span>Total</span><span className="bab-total-n">{money(pricing.total)}</span></div>
            <button className="bab-cta full" disabled={pricing.filled === 0}>{pricing.filled === 0 ? "Add wood to continue" : "Add custom board to cart"}</button>
          </>
        ) : <p className="bab-hint">Your running price appears here as you build.</p>}
      </aside>
    </main>
  );
}
function Breakdown({ cells, assignments, woods, resins }) {
  const lookup = {}; [...woods, ...resins].forEach((m) => (lookup[m.id] = m));
  const tally = {};
  cells.forEach((c) => { const id = assignments[c.id]; if (!id) return; const area = polygonAreaSqIn(c.points); if (!tally[id]) tally[id] = { area: 0, count: 0 }; tally[id].area += area; tally[id].count++; });
  const rows = Object.entries(tally);
  if (rows.length === 0) return <p className="bab-hint">No materials applied yet.</p>;
  return (
    <div className="bab-breakdown">
      {rows.map(([id, t]) => { const m = lookup[id]; return (
        <div key={id} className="bab-bd-row">
          <span className="bab-bd-chip" style={{ background: m.base }} /><span className="bab-bd-name">{m.name}</span>
          <span className="bab-bd-area">{t.area.toFixed(0)} in²</span><span className="bab-bd-cost">{money(t.area * m.costPerSqIn)}</span>
        </div>
      ); })}
    </div>
  );
}

/* ---------- BOARD CANVAS --------------------------------------------------- */
function BoardCanvas({ template, size, cells, assignments, woods, resins, onPaint, onClear }) {
  const PAD = 0.6; const vbW = size.w + PAD * 2; const vbH = size.h + PAD * 2; const [hover, setHover] = useState(null);
  return (
    <div className="bab-canvas-wrap">
      <div className="bab-canvas-meta"><span>{template.name}</span><span className="bab-dim">{size.w}″ × {size.h}″</span></div>
      <svg className="bab-canvas" viewBox={"0 0 " + vbW + " " + vbH} preserveAspectRatio="xMidYMid meet" style={{ aspectRatio: vbW + " / " + vbH }}>
        <GrainDefs woods={woods} resins={resins} />
        <defs><pattern id="hatch" width="0.5" height="0.5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="0.5" stroke="#2a2420" strokeWidth="0.12" /></pattern></defs>
        <rect x={PAD * 0.5} y={PAD * 0.5} width={size.w + PAD} height={size.h + PAD} rx={Math.min(size.w, size.h) * 0.02} fill="#0d0b09" opacity="0.5" />
        <g transform={"translate(" + PAD + " " + PAD + ")"}>
          {cells.map((c) => { const matId = assignments[c.id]; const pts = c.points.map((p) => p.join(",")).join(" "); const isHover = hover === c.id;
            return (
              <g key={c.id}>
                <polygon points={pts} fill={matId ? fillFor(matId, woods, resins) : (c.kind === "resin" ? "#11151a" : "#1c1814")}
                  stroke={isHover ? "#e0a23a" : "rgba(0,0,0,0.55)"} strokeWidth={isHover ? 0.18 : 0.08} className="bab-cell"
                  onClick={() => onPaint(c.id, c.kind)} onContextMenu={(e) => { e.preventDefault(); onClear(c.id); }}
                  onMouseEnter={() => setHover(c.id)} onMouseLeave={() => setHover(null)} />
                {matId && !materialHasTexture(matId, woods, resins) && <polygon points={pts} fill={"url(#grain-" + matId + ")"} pointerEvents="none" opacity="0.85" />}
                {!matId && <polygon points={pts} fill="url(#hatch)" pointerEvents="none" opacity="0.5" />}
              </g>
            ); })}
        </g>
      </svg>
      <div className="bab-canvas-legend"><span className="bab-leg empty">▦ empty polygon</span><span className="bab-leg">click = apply · right-click = clear</span></div>
    </div>
  );
}

/* ---------- MINI PREVIEW --------------------------------------------------- */
function MiniPreview({ template }) {
  if (!template) return null;
  const sz = (template.sizes && template.sizes[0]) || { w: 18, h: 12 };
  const cells = template.build(sz.w, sz.h); const PAD = 0.4; const vbW = sz.w + PAD * 2, vbH = sz.h + PAD * 2;
  const demo = ["#e8d4a8", "#5a3d28", "#9c5a3c", "#a8442a"];
  return (
    <svg viewBox={"0 0 " + vbW + " " + vbH} preserveAspectRatio="xMidYMid meet" className="bab-mini-svg">
      <g transform={"translate(" + PAD + " " + PAD + ")"}>
        {cells.map((c, i) => <polygon key={c.id} points={c.points.map((p) => p.join(",")).join(" ")} fill={c.kind === "resin" ? "#1f6f8b" : demo[i % demo.length]} stroke="rgba(0,0,0,0.4)" strokeWidth={Math.max(vbW, vbH) * 0.004} />)}
      </g>
    </svg>
  );
}

/* ---------- IMAGE UPLOADER (owner-gated; posts to board-upload) ------------ */
function ImageUploader({ value, onChange, label, aspect, token }) {
  const inputRef = useRef(null);
  const [state, setState] = useState("idle"); const [error, setError] = useState(""); const [drag, setDrag] = useState(false);
  async function handleFiles(files) {
    const file = files && files[0]; if (!file) return;
    if (!file.type.startsWith("image/")) { setState("error"); setError("That file isn't an image."); return; }
    if (file.size > 10 * 1024 * 1024) { setState("error"); setError("Image is over 10 MB — please use a smaller file."); return; }
    setState("uploading"); setError("");
    try {
      const form = new FormData(); form.append("file", file);
      const res = await fetch(UPLOAD_URL, { method: "POST", headers: token ? { Authorization: "Bearer " + token } : {}, body: form });
      if (!res.ok) { const j = await res.json().catch(() => ({})); throw new Error(j.error || ("Upload failed (" + res.status + ")")); }
      const j = await res.json(); if (!j.url) throw new Error("Upload returned no URL."); onChange(j.url); setState("idle");
    } catch (e) { setState("error"); setError(e.message || "Upload failed."); }
  }
  return (
    <div className="bab-uploader">
      {label && <div className="bab-up-label">{label}</div>}
      <div className={"bab-dropzone " + (drag ? "drag " : "") + (value ? "has" : "")} style={aspect ? { aspectRatio: aspect } : undefined}
        onClick={() => state !== "uploading" && inputRef.current && inputRef.current.click()}
        onDragOver={(e) => { e.preventDefault(); setDrag(true); }} onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); handleFiles(e.dataTransfer.files); }}
        role="button" tabIndex={0} onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); inputRef.current && inputRef.current.click(); } }}>
        {value && <img src={value} alt="" className="bab-up-img" />}
        <div className={"bab-up-overlay " + (value ? "onimg" : "")}>
          {state === "uploading" ? <span className="bab-up-spin">Uploading…</span>
            : value ? <span className="bab-up-replace">Click or drop to replace</span>
            : <><span className="bab-up-icon">⤓</span><span className="bab-up-text">Click or drop an image</span><span className="bab-up-sub">PNG / JPG · up to 10 MB</span></>}
        </div>
        <input ref={inputRef} type="file" accept="image/*" hidden onChange={(e) => handleFiles(e.target.files)} />
      </div>
      {value && state !== "uploading" && <button className="bab-up-remove" onClick={() => onChange("")}>Remove photo</button>}
      {state === "error" && <div className="bab-up-error">{error}</div>}
    </div>
  );
}

/* ---------- ADMIN ---------------------------------------------------------- */
function Admin({ user, loaded, woods, setWoods, resins, setResins, sizes, setSizes, presets, setPresets, templates }) {
  const [section, setSection] = useState("woods");
  const [saveState, setSaveState] = useState("idle"); // idle | saving | saved | error
  const [saveMsg, setSaveMsg] = useState("");
  const token = user && user.token && user.token.access_token;

  function login() { if (window.netlifyIdentity) window.netlifyIdentity.open("login"); }
  function logout() { if (window.netlifyIdentity) window.netlifyIdentity.logout(); }

  async function saveAll() {
    setSaveState("saving"); setSaveMsg("");
    try {
      const res = await fetch(CONFIG_URL, { method: "POST", headers: { "Content-Type": "application/json", ...(token ? { Authorization: "Bearer " + token } : {}) }, body: JSON.stringify({ woods, resins, sizes, presets }) });
      if (!res.ok) { const j = await res.json().catch(() => ({})); throw new Error(j.error || ("Save failed (" + res.status + ")")); }
      setSaveState("saved"); setTimeout(() => setSaveState("idle"), 2500);
    } catch (e) { setSaveState("error"); setSaveMsg(e.message || "Save failed."); }
  }

  if (!user) {
    return (
      <main className="bab-admin-gate">
        <div className="bab-gate-card">
          <div className="bab-mark big">▤</div>
          <h2>Workshop admin</h2>
          <p>Sign in with an owner account to edit wood costs, sizes, and presets, and to upload board photos.</p>
          <button className="bab-cta" onClick={login}>Sign in</button>
          <p className="bab-gate-note">Changes you make here save to the workshop and show on the live storefront.</p>
        </div>
      </main>
    );
  }

  return (
    <main className="bab-admin">
      <div className="bab-admin-rail">
        {[["woods", "Wood costs"], ["resins", "Resin costs"], ["sizes", "Template sizes"], ["presets", "Preset boards"]].map(([k, l]) => (
          <button key={k} className={"bab-rail-btn " + (section === k ? "on" : "")} onClick={() => setSection(k)}>{l}</button>
        ))}
        <div className="bab-rail-spacer" />
        <div className="bab-rail-user">{user.email}</div>
        <button className="bab-rail-btn ghost" onClick={logout}>Sign out</button>
      </div>
      <div className="bab-admin-body">
        <div className="bab-savebar">
          <div className="bab-savebar-l">Edits are local until you save them to the workshop.</div>
          <div className="bab-savebar-r">
            {saveState === "error" && <span className="bab-save-err">{saveMsg}</span>}
            {saveState === "saved" && <span className="bab-save-ok">Saved ✓</span>}
            <button className="bab-add" onClick={saveAll} disabled={saveState === "saving"}>{saveState === "saving" ? "Saving…" : "Save to workshop"}</button>
          </div>
        </div>
        {section === "woods" && <MaterialAdmin title="Wood types" items={woods} setItems={setWoods} allowTexture token={token} />}
        {section === "resins" && <MaterialAdmin title="Resin fills" items={resins} setItems={setResins} token={token} />}
        {section === "sizes" && <SizesAdmin sizes={sizes} setSizes={setSizes} templates={templates} />}
        {section === "presets" && <PresetsAdmin presets={presets} setPresets={setPresets} templates={templates} token={token} />}
      </div>
    </main>
  );
}

function MaterialAdmin({ title, items, setItems, allowTexture, token }) {
  function update(id, field, value) { setItems((arr) => arr.map((m) => (m.id === id ? { ...m, [field]: value } : m))); }
  function add() { const id = "new" + Date.now().toString(36); setItems((arr) => [...arr, { id, name: "New material", base: "#9c7a4f", accent: "#6f5436", costPerSqIn: 0.2, texture: "", resin: !allowTexture }]); }
  function remove(id) { setItems((arr) => arr.filter((m) => m.id !== id)); }
  return (
    <div className="bab-panel">
      <div className="bab-panel-h"><h2>{title}</h2><button className="bab-add" onClick={add}>+ Add</button></div>
      <div className="bab-table">
        <div className="bab-tr bab-th"><span>Swatch</span><span>Name</span><span>Base</span><span>Accent</span><span>$ / in²</span>{allowTexture && <span>Texture</span>}<span></span></div>
        {items.map((m) => (
          <div key={m.id} className="bab-tr">
            <span className="bab-cellpv"><span className="bab-sw-chip lg" style={{ background: m.texture ? "center/cover url(" + m.texture + ")" : m.base }} /></span>
            <span><input className="bab-in" value={m.name} onChange={(e) => update(m.id, "name", e.target.value)} /></span>
            <span><input className="bab-in color" type="color" value={m.base} onChange={(e) => update(m.id, "base", e.target.value)} /></span>
            <span><input className="bab-in color" type="color" value={m.accent} onChange={(e) => update(m.id, "accent", e.target.value)} /></span>
            <span><input className="bab-in num" type="number" step="0.01" min="0" value={m.costPerSqIn} onChange={(e) => update(m.id, "costPerSqIn", parseFloat(e.target.value) || 0)} /></span>
            {allowTexture && (
              <span className="bab-texcell">
                <ImageUploader value={m.texture || ""} onChange={(url) => update(m.id, "texture", url)} aspect="3 / 2" token={token} />
                <input className="bab-in tiny" placeholder="…or paste URL" value={m.texture || ""} onChange={(e) => update(m.id, "texture", e.target.value)} />
              </span>
            )}
            <span><button className="bab-del" onClick={() => remove(m.id)}>✕</button></span>
          </div>
        ))}
      </div>
      <p className="bab-note">Costs are per square inch and feed the live build price. Upload a texture image to render real wood on the board; leave blank to use the generated grain.</p>
    </div>
  );
}

function SizesAdmin({ sizes, setSizes, templates }) {
  function updateSize(tplId, sizeId, field, value) {
    setSizes((all) => ({ ...all, [tplId]: (all[tplId] || []).map((s) => s.id === sizeId ? { ...s, [field]: field === "label" ? value : (parseFloat(value) || 0) } : s) }));
  }
  function addSize(tplId) { setSizes((all) => ({ ...all, [tplId]: [...(all[tplId] || []), { id: "sz" + Date.now().toString(36), label: 'New 0" x 0"', w: 12, h: 12 }] })); }
  function removeSize(tplId, sizeId) { setSizes((all) => ({ ...all, [tplId]: (all[tplId] || []).filter((s) => s.id !== sizeId) })); }
  return (
    <div className="bab-panel">
      <div className="bab-panel-h"><h2>Template sizes</h2></div>
      {templates.map((t) => (
        <div key={t.id} className="bab-sizeblock">
          <div className="bab-sizeblock-h"><span>{t.name}</span><button className="bab-add sm" onClick={() => addSize(t.id)}>+ Add size</button></div>
          <div className="bab-table">
            <div className="bab-tr bab-th sz"><span>Dropdown label</span><span>Width (in)</span><span>Height (in)</span><span></span></div>
            {(sizes[t.id] || []).map((s) => (
              <div key={s.id} className="bab-tr sz">
                <span><input className="bab-in" value={s.label} onChange={(e) => updateSize(t.id, s.id, "label", e.target.value)} /></span>
                <span><input className="bab-in num" type="number" value={s.w} onChange={(e) => updateSize(t.id, s.id, "w", e.target.value)} /></span>
                <span><input className="bab-in num" type="number" value={s.h} onChange={(e) => updateSize(t.id, s.id, "h", e.target.value)} /></span>
                <span><button className="bab-del" onClick={() => removeSize(t.id, s.id)}>✕</button></span>
              </div>
            ))}
          </div>
        </div>
      ))}
      <p className="bab-note">These are the custom sizes shown in the builder's size dropdown for each template.</p>
    </div>
  );
}

function PresetsAdmin({ presets, setPresets, templates, token }) {
  function update(id, field, value) { setPresets((arr) => arr.map((p) => p.id === id ? { ...p, [field]: field === "price" ? (parseFloat(value) || 0) : value } : p)); }
  function add() { setPresets((arr) => [...arr, { id: "pr" + Date.now().toString(36), name: "New preset", template: templates[0].id, price: 99, photo: "", recipe: "Describe the build…" }]); }
  function remove(id) { setPresets((arr) => arr.filter((p) => p.id !== id)); }
  return (
    <div className="bab-panel">
      <div className="bab-panel-h"><h2>Preset boards</h2><button className="bab-add" onClick={add}>+ Add</button></div>
      <div className="bab-presetlist">
        {presets.map((p) => (
          <div key={p.id} className="bab-presetcard">
            <div className="bab-presetcard-photo"><ImageUploader value={p.photo || ""} onChange={(url) => update(p.id, "photo", url)} label="Board photo" aspect="16 / 10" token={token} /></div>
            <div className="bab-presetcard-fields">
              <label className="bab-field"><span className="bab-field-l">Name</span><input className="bab-in" value={p.name} onChange={(e) => update(p.id, "name", e.target.value)} /></label>
              <div className="bab-field-row">
                <label className="bab-field"><span className="bab-field-l">Template</span>
                  <select className="bab-in" value={p.template} onChange={(e) => update(p.id, "template", e.target.value)}>{templates.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}</select>
                </label>
                <label className="bab-field price"><span className="bab-field-l">Price ($)</span><input className="bab-in num" type="number" value={p.price} onChange={(e) => update(p.id, "price", e.target.value)} /></label>
              </div>
              <label className="bab-field"><span className="bab-field-l">Recipe / description</span><input className="bab-in" value={p.recipe} onChange={(e) => update(p.id, "recipe", e.target.value)} /></label>
              <button className="bab-del wide" onClick={() => remove(p.id)}>Remove preset</button>
            </div>
          </div>
        ))}
      </div>
      <p className="bab-note">Presets are fixed-price, pre-built boards shown on the Shop page. Upload a photo of the finished board — it appears on the shop card in place of the generated preview.</p>
    </div>
  );
}

/* ---------- shared bits ---------------------------------------------------- */
function SectionLabel({ n, title, note }) {
  return (<div className="bab-seclabel"><span className="bab-seclabel-n">{n}</span><span className="bab-seclabel-t">{title}</span><span className="bab-seclabel-note">{note}</span></div>);
}
function Step({ n, title, disabled, children }) {
  return (<div className={"bab-step " + (disabled ? "off" : "")}><div className="bab-step-h"><span className="bab-step-n">{n}</span>{title}</div><div className="bab-step-b">{children}</div></div>);
}
function Row({ k, v, mono }) {
  return (<div className="bab-row"><span className="bab-row-k">{k}</span><span className={"bab-row-v " + (mono ? "mono" : "")}>{v}</span></div>);
}

ReactDOM.createRoot(document.getElementById("bab-app")).render(<App />);
"""

build_page_body = (
    BAB_CSS
    + '\n  <section class="section" style="padding-top:28px;">\n'
    + '    <div class="wrap">\n'
    + '      <div id="bab-app"><noscript>The Build-A-Board studio needs JavaScript enabled.</noscript></div>\n'
    + '    </div>\n'
    + '  </section>\n'
    + '  <script type="text/babel" data-presets="react">\n'
    + BAB_APP_SRC
    + '\n  </script>\n'
)

# Custom writer for build.html so we can inject BAB_HEAD into <head>.
build_head = header_for_build = header("build").replace(
    '<link rel="stylesheet" href="/css/styles.css">',
    '<link rel="stylesheet" href="/css/styles.css">' + BAB_HEAD
).replace("{title}", "Build-A-Board — Made by J Woodworking").replace(
    "{desc}", "Design your own custom wood-burned board — choose a template, size, and wood, and see your price live.")

with open(os.path.join(OUT, "build.html"), "w") as f:
    f.write(build_head + build_page_body + FOOTER)
print("wrote build.html (with embedded Build-A-Board module)")

print("\nAll pages generated.")
