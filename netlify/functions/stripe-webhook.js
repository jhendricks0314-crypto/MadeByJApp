// netlify/functions/stripe-webhook.js
// ---------------------------------------------------------------------------
// Receives Stripe webhook events and, on a completed checkout, emails YOU the
// order details plus a link to the customer's saved design image.
//
// This is the "send us an email with the information plus the image" piece.
// Because checkout uses manual capture, this fires when the card is
// AUTHORIZED (not yet charged). The email is your cue to review the design
// and then approve (capture) or decline (cancel) — from the Stripe Dashboard
// or the owner approval page.
//
// SETUP (env vars on Netlify):
//   STRIPE_SECRET_KEY        already set for checkout
//   STRIPE_WEBHOOK_SECRET    from Stripe Dashboard → Developers → Webhooks →
//                            your endpoint → "Signing secret" (whsec_…)
//   OWNER_TOKEN              same secret used by the approval/get-design fns
//   ORDER_EMAIL_TO           where order emails should land (your inbox)
//   RESEND_API_KEY           from https://resend.com (free tier is plenty);
//                            optional — if absent, we just log instead.
//   ORDER_EMAIL_FROM         a verified Resend sender, e.g.
//                            "orders@madebyj-woodworking.com"
//   SITE_URL                 e.g. https://madebyj-woodworking.com (for links)
//
// You can point a Stripe webhook at:
//   https://<your-site>/.netlify/functions/stripe-webhook
// and subscribe to the "checkout.session.completed" event.
// ---------------------------------------------------------------------------

import Stripe from "stripe";

function resp(status, body) {
  return {
    statusCode: status,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  };
}

const esc = (s) =>
  String(s == null ? "" : s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

async function sendEmail({ subject, html }) {
  const apiKey = process.env.RESEND_API_KEY;
  const to = process.env.ORDER_EMAIL_TO;
  const from = process.env.ORDER_EMAIL_FROM || "orders@madebyj-woodworking.com";
  if (!apiKey || !to) {
    console.log("[order email] (not sent — missing RESEND_API_KEY or ORDER_EMAIL_TO)\n", subject);
    return false;
  }
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${apiKey}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ from, to, subject, html }),
  });
  if (!r.ok) {
    console.error("[order email] Resend error", r.status, await r.text());
    return false;
  }
  return true;
}

export async function handler(event) {
  if (event.httpMethod !== "POST") return resp(405, { error: "Method not allowed." });

  const key = process.env.STRIPE_SECRET_KEY;
  const whSecret = process.env.STRIPE_WEBHOOK_SECRET;
  if (!key || !whSecret) return resp(503, { error: "Webhook not configured." });
  const stripe = new Stripe(key);

  // Verify the signature against the RAW body. Netlify gives us the body as a
  // string already; do NOT JSON.parse before verifying.
  const sig = event.headers["stripe-signature"] || event.headers["Stripe-Signature"];
  let stripeEvent;
  try {
    const raw = event.isBase64Encoded
      ? Buffer.from(event.body, "base64").toString("utf8")
      : event.body;
    stripeEvent = await stripe.webhooks.constructEventAsync(raw, sig, whSecret);
  } catch (err) {
    return resp(400, { error: `Webhook signature verification failed: ${err.message}` });
  }

  try {
    if (stripeEvent.type === "checkout.session.completed") {
      const session = stripeEvent.data.object;

      // Pull line items + the PaymentIntent (for id + metadata).
      const full = await stripe.checkout.sessions.retrieve(session.id, {
        expand: ["line_items", "payment_intent"],
      });
      const pi = full.payment_intent;
      const piId = typeof pi === "string" ? pi : pi && pi.id;
      const piMeta = (pi && pi.metadata) || {};

      const lines = (full.line_items && full.line_items.data) || [];
      const itemRows = lines
        .map(
          (li) =>
            `<tr><td style="padding:4px 10px;">${esc(li.description)}</td>` +
            `<td style="padding:4px 10px;text-align:center;">${li.quantity}</td>` +
            `<td style="padding:4px 10px;text-align:right;">$${(li.amount_total / 100).toFixed(2)}</td></tr>`
        )
        .join("");

      const cust = full.customer_details || {};
      const ship = full.shipping_details || (full.collected_information && full.collected_information.shipping_details) || {};
      const addr = (ship && ship.address) || (cust && cust.address) || {};

      const siteUrl = (process.env.SITE_URL || "").replace(/\/$/, "");
      const previewKey = piMeta.preview_key || "";
      const ownerToken = process.env.OWNER_TOKEN || "";
      const designLink =
        previewKey && siteUrl && ownerToken
          ? `${siteUrl}/.netlify/functions/get-design?key=${encodeURIComponent(
              previewKey
            )}&token=${encodeURIComponent(ownerToken)}`
          : "";

      const needsReview = (full.metadata && full.metadata.has_custom_upload === "yes") ||
        piMeta.order_type === "custom_review_required";

      const total = (full.amount_total / 100).toFixed(2);
      const currency = (full.currency || "usd").toUpperCase();

      const html = `
        <div style="font-family:system-ui,Segoe UI,Arial,sans-serif;max-width:640px;">
          <h2 style="margin:0 0 4px;">New order ${needsReview ? "— ⚠ REVIEW REQUIRED (custom upload)" : ""}</h2>
          <p style="margin:0 0 14px;color:#555;">
            The card has been <strong>authorized but not charged</strong>.
            Review, then <strong>capture</strong> to charge or <strong>cancel</strong> to release the hold.
            ${piId ? `<br>PaymentIntent: <code>${esc(piId)}</code>` : ""}
            ${siteUrl ? `<br><a href="${siteUrl}/admin-approve.html">Open the approval page</a>` : ""}
          </p>

          ${
            designLink
              ? `<p style="margin:0 0 14px;"><strong>Customer's design:</strong><br>
                   <a href="${designLink}"><img src="${designLink}" alt="Customer design"
                      style="max-width:320px;border:1px solid #ddd;border-radius:8px;margin-top:6px;"></a><br>
                   <a href="${designLink}">Open full image</a></p>`
              : `<p style="margin:0 0 14px;color:#888;">(No saved design image attached to this order.)</p>`
          }

          <table style="border-collapse:collapse;width:100%;border:1px solid #eee;">
            <thead><tr style="background:#faf7f1;">
              <th style="padding:6px 10px;text-align:left;">Item</th>
              <th style="padding:6px 10px;">Qty</th>
              <th style="padding:6px 10px;text-align:right;">Total</th>
            </tr></thead>
            <tbody>${itemRows}</tbody>
            <tfoot><tr>
              <td colspan="2" style="padding:8px 10px;text-align:right;font-weight:bold;">Total</td>
              <td style="padding:8px 10px;text-align:right;font-weight:bold;">$${total} ${currency}</td>
            </tr></tfoot>
          </table>

          <h3 style="margin:16px 0 4px;">Customer</h3>
          <p style="margin:0;color:#333;">
            ${esc(cust.name || "")}<br>
            ${esc(cust.email || "")}<br>
            ${esc(cust.phone || "")}
          </p>
          <h3 style="margin:16px 0 4px;">Ship to</h3>
          <p style="margin:0;color:#333;">
            ${esc(ship.name || cust.name || "")}<br>
            ${esc(addr.line1 || "")} ${esc(addr.line2 || "")}<br>
            ${esc(addr.city || "")}, ${esc(addr.state || "")} ${esc(addr.postal_code || "")}<br>
            ${esc(addr.country || "")}
          </p>
          ${
            piMeta.custom_items
              ? `<h3 style="margin:16px 0 4px;">Custom details</h3><p style="margin:0;color:#333;">${esc(
                  piMeta.custom_items
                )}</p>`
              : ""
          }
        </div>`;

      await sendEmail({
        subject: `🪵 New order${needsReview ? " — REVIEW (custom)" : ""} — $${total} ${currency}`,
        html,
      });
    }
    return resp(200, { received: true });
  } catch (e) {
    console.error("webhook handler error", e);
    // Return 200 so Stripe doesn't hammer retries for our internal hiccups;
    // the event is logged above for debugging.
    return resp(200, { received: true, note: "handled with internal error" });
  }
}
