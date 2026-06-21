# Made by J Woodworking — v2.0

Handmade wood-burned boards. Static site + Netlify Functions + Stripe.

## Pages
- **Home** `/index.html`
- **About** `/about.html`
- **Gallery** `/gallery.html` — horizontal-scroll rows per category, prices, add-to-cart
- **Customize** `/customize.html` — pick a board, place/resize/rotate a decal, add to cart
- **Contact** `/contact.html` (Netlify Forms) → `/contact-success.html`
- **Order** `/order-success.html`, `/order-cancel.html` (Stripe redirects)

## How it's organized
- `public/catalog.json` — **single source of truth**: sections, products + prices, customize boards, decals, customization fee.
- `build_pages.py` — reads `public/catalog.json`, writes the pages into `public/`.
- `public/` — the deployed site.
- `netlify/functions/checkout.js` — creates the Stripe Checkout Session and **recomputes every price server-side** from `public/catalog.json`.

## Security model (prices can't be tampered with)
The browser sends only item ids + quantities (and, for customs, the board + decal id). The checkout function looks each item up in `public/catalog.json` on the server and charges *those* prices. Editing the page/JSON/JS in a browser changes nothing about what Stripe charges.

## Update workflow
1. Add a photo to `public/catalog/<section>/`.
2. Add a line under `products` in `public/catalog.json` with its title + price.
3. Commit & push — Netlify rebuilds.

See **INSTALL.txt** for full step-by-step (including Stripe key setup).

## Local preview
```bash
python3 build_pages.py
cd public && python3 -m http.server 8888   # open http://localhost:8888
```
**Live gallery preview:** because `catalog.json` lives in `public/`, the gallery reads it directly in the browser **when you're on `localhost`**. So you can edit `public/catalog.json`, refresh, and see the gallery update with **no rebuild**. (On the live site this is off — visitors get the fast, pre-built static gallery.) The other pages are still static, so re-run `build_pages.py` to refresh those.

To preview the Stripe checkout locally you need the Netlify CLI (it's no longer a project dependency, so install it globally) plus a `STRIPE_SECRET_KEY`:
```bash
npm install            # installs stripe
npm install -g netlify-cli   # one-time, for local function testing only
netlify dev            # serves the site + functions at http://localhost:8888
```
Google Fonts load on the live site; local preview may fall back to system serifs.

## Deploy
Netlify: build command `npm run build` (runs `build_pages.py`), publish dir `public`. Add env var `STRIPE_SECRET_KEY`. Keep Cloudflare DNS records grey-cloud (DNS only) and SSL/TLS = Full.
