// netlify/functions/checkout.js
// Creates a Stripe Checkout Session. SECURITY: every price is looked up in
// catalog.json on the SERVER and recomputed here. The browser only sends
// product ids, quantities, and (for customized boards) which board + decal.
// Whatever price the browser thinks something costs is ignored — so editing
// the page, the JSON, or the JS in a browser cannot change what is charged.

import Stripe from "stripe";
import catalog from "../../public/catalog.json";

const json = (status, body) => ({
  statusCode: status,
  headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
  body: JSON.stringify(body),
});

const clampQty = (q) => {
  const n = Math.floor(Number(q));
  if (!Number.isFinite(n) || n < 1) return 1;
  return Math.min(n, 99);
};

const decalTitle = (id) => {
  const d = (catalog.decals || []).find((x) => x.id === id);
  return d ? d.title : null;
};

export async function handler(event) {
  if (event.httpMethod !== "POST") return json(405, { error: "Method not allowed." });

  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) {
    return json(503, { error: "Checkout isn't set up yet. (Missing Stripe key.)" });
  }
  const stripe = new Stripe(key);

  let payload;
  try { payload = JSON.parse(event.body || "{}"); }
  catch { return json(400, { error: "Bad request." }); }

  const items = Array.isArray(payload.items) ? payload.items : [];
  if (!items.length) return json(400, { error: "Your cart is empty." });

  const currency = (catalog.currency || "usd").toLowerCase();
  const fee = Number(catalog.customizationFee || 0);
  const line_items = [];

  for (const it of items) {
    const qty = clampQty(it.qty);

    if (it.kind === "product") {
      const p = catalog.products[it.id];
      if (!p) return json(400, { error: `Unknown product: ${it.id}` });
      line_items.push({
        quantity: qty,
        price_data: {
          currency,
          unit_amount: Math.round(Number(p.price) * 100), // SERVER price
          product_data: { name: p.title, metadata: { sku: it.id } },
        },
      });
    } else if (it.kind === "custom") {
      const b = catalog.boards[it.boardId];
      if (!b) return json(400, { error: `Unknown board: ${it.boardId}` });
      let unit = Number(b.price);
      const meta = { board: it.boardId };
      let name = b.title;
      if (it.decal && it.decal.id) {
        const dt = decalTitle(it.decal.id);
        if (!dt) return json(400, { error: `Unknown design: ${it.decal.id}` });
        unit += fee;                       // SERVER customization fee
        meta.decal = it.decal.id;
        name = `${b.title} (customized — ${dt})`;
      }
      line_items.push({
        quantity: qty,
        price_data: {
          currency,
          unit_amount: Math.round(unit * 100),
          product_data: { name, metadata: meta },
        },
      });
    } else {
      return json(400, { error: "Unknown item type." });
    }
  }

  const origin =
    event.headers.origin ||
    (event.headers.host ? `https://${event.headers.host}` : "https://madebyj-woodworking.com");

  try {
    const session = await stripe.checkout.sessions.create({
      mode: "payment",
      line_items,
      success_url: `${origin}/order-success.html`,
      cancel_url: `${origin}/order-cancel.html`,
      shipping_address_collection: { allowed_countries: ["US", "CA"] },
      billing_address_collection: "auto",
      automatic_tax: { enabled: false },
    });
    return json(200, { url: session.url });
  } catch (e) {
    return json(502, { error: "Could not start checkout. Please try again." });
  }
}
