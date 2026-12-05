// netlify/functions/checkout.js
// ---------------------------------------------------------------------------
// Creates a Stripe Checkout Session in AUTHORIZE-ONLY mode.
//
// WHAT'S DIFFERENT FROM v2:
//   • capture_method = "manual": the customer's card is AUTHORIZED (a hold is
//     placed) but NOT charged. The order lands in your Stripe Dashboard as
//     "Uncaptured / requires_capture". You review it, then either CAPTURE
//     (charge them) or CANCEL the authorization (the hold drops — no money
//     ever moves, no refund needed). See netlify/functions/order-decision.js.
//   • Custom orders carry their design details in metadata, and a reference
//     to the saved preview image (Netlify Blobs) so your order email can
//     show exactly what the customer designed.
//
// WHAT'S UNCHANGED (the security model):
//   Every price is looked up in catalog.json ON THE SERVER and recomputed
//   here. The browser sends only product ids, quantities, the board id, and
//   which designs were applied. Editing the page / JSON / JS in a browser
//   cannot change what Stripe charges.
//
// IMPORTANT — authorization expiry:
//   A card authorization is typically valid for ~7 days (5 for some Visa
//   cases). If you don't capture within that window the hold auto-releases
//   and you'd have to ask the customer to pay again. Keep your review turn-
//   around inside that window. (Stripe "extended authorization" can lengthen
//   it up to ~30 days for eligible accounts if you need more time.)
// ---------------------------------------------------------------------------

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
  try {
    payload = JSON.parse(event.body || "{}");
  } catch {
    return json(400, { error: "Bad request." });
  }

  const items = Array.isArray(payload.items) ? payload.items : [];
  if (!items.length) return json(400, { error: "Your cart is empty." });

  const currency = (catalog.currency || "usd").toLowerCase();
  const fee = Number(catalog.customizationFee || 0);
  const line_items = [];

  // Collect a short, human-readable summary of any customized boards so the
  // order confirmation email (and your Dashboard) shows what to make. We keep
  // this compact: Stripe metadata values are capped at 500 chars each.
  const customSummaries = [];
  let anyUpload = false;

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

      // Designs applied to this board. Built-in decals are validated against
      // the catalog; uploads are accepted but flagged for your review.
      const designs = Array.isArray(it.designs) ? it.designs : [];
      const decalNames = [];
      const uploadNames = [];

      for (const d of designs) {
        if (d && d.kind === "decal") {
          const dt = decalTitle(d.id);
          if (!dt) return json(400, { error: `Unknown design: ${d.id}` });
          decalNames.push(dt);
        } else if (d && d.kind === "upload") {
          anyUpload = true;
          // Title is customer-supplied; trim hard for safety/length.
          uploadNames.push(String(d.title || "uploaded design").slice(0, 40));
        }
      }

      if (designs.length > 0) {
        unit += fee; // SERVER customization fee (per customized board)
        const parts = [];
        if (decalNames.length) parts.push(decalNames.join(", "));
        if (uploadNames.length) parts.push(`${uploadNames.length} uploaded`);
        name = `${b.title} (customized — ${parts.join(" + ")})`;
        meta.designs = [...decalNames, ...uploadNames.map((u) => `upload:${u}`)]
          .join("; ")
          .slice(0, 480);
        if (uploadNames.length) meta.has_upload = "yes";
      }

      // If this custom item carries a preview reference (set after the image
      // is saved to Blobs), record it so the email can link the artwork.
      if (it.previewKey) meta.preview_key = String(it.previewKey).slice(0, 200);

      customSummaries.push(`${name} x${qty}`);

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
      // ---- THE KEY CHANGE: authorize now, capture after you approve ----
      payment_intent_data: {
        capture_method: "manual",
        metadata: {
          order_type: anyUpload ? "custom_review_required" : "standard",
          custom_items: customSummaries.join(" | ").slice(0, 480),
          preview_key: payload.previewKey ? String(payload.previewKey).slice(0, 200) : "",
        },
      },
      // Surface the same flags on the session for your records/webhooks.
      metadata: {
        has_custom_upload: anyUpload ? "yes" : "no",
      },
      success_url: `${origin}/order-success.html?session_id={CHECKOUT_SESSION_ID}`,
      cancel_url: `${origin}/order-cancel.html`,
      shipping_address_collection: { allowed_countries: ["US", "CA"] },
      billing_address_collection: "auto",
      automatic_tax: { enabled: false },
      // Collect an email even for guest checkout so you can reach the customer
      // if you decline a custom order.
      customer_creation: "if_required",
    });
    return json(200, { url: session.url });
  } catch (e) {
    return json(502, { error: "Could not start checkout. Please try again." });
  }
}
