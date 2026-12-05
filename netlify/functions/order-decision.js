// netlify/functions/order-decision.js
// ---------------------------------------------------------------------------
// OWNER-ONLY. Approve or decline an authorized order.
//
//   • approve  -> captures the PaymentIntent (NOW the customer is charged)
//   • decline  -> cancels the authorization (the hold is released; no charge,
//                 no refund needed)
//
// You normally don't need this endpoint at all — you can capture or cancel
// straight from the Stripe Dashboard (Payments → click the uncaptured payment
// → Capture / Cancel). This endpoint exists so the owner approval page in
// /admin-approve.html can do it with one click, and so you can wire it into
// your own tooling later.
//
// SECURITY:
//   • Requires a secret OWNER_TOKEN (set as a Netlify env var) sent in the
//     Authorization: Bearer <token> header. Compared in constant time.
//   • Accepts either a Checkout Session id (cs_…) or a PaymentIntent id (pi_…).
//   • This must never be callable by a customer. Do not expose the token in
//     any client-side code that ships to visitors.
// ---------------------------------------------------------------------------

import Stripe from "stripe";
import crypto from "node:crypto";

const json = (status, body) => ({
  statusCode: status,
  headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
  body: JSON.stringify(body),
});

// Constant-time string compare to avoid timing attacks on the token.
function safeEqual(a, b) {
  const ab = Buffer.from(String(a));
  const bb = Buffer.from(String(b));
  if (ab.length !== bb.length) return false;
  return crypto.timingSafeEqual(ab, bb);
}

function getBearer(event) {
  const h = event.headers || {};
  const raw = h.authorization || h.Authorization || "";
  const m = /^Bearer\s+(.+)$/i.exec(raw);
  return m ? m[1].trim() : "";
}

export async function handler(event) {
  if (event.httpMethod !== "POST") return json(405, { error: "Method not allowed." });

  const ownerToken = process.env.OWNER_TOKEN;
  if (!ownerToken) {
    return json(503, { error: "Approvals aren't configured. (Missing OWNER_TOKEN.)" });
  }
  const provided = getBearer(event);
  if (!provided || !safeEqual(provided, ownerToken)) {
    return json(401, { error: "Not authorized." });
  }

  const key = process.env.STRIPE_SECRET_KEY;
  if (!key) return json(503, { error: "Missing Stripe key." });
  const stripe = new Stripe(key);

  let payload;
  try {
    payload = JSON.parse(event.body || "{}");
  } catch {
    return json(400, { error: "Bad request." });
  }

  const action = String(payload.action || "").toLowerCase();
  if (action !== "approve" && action !== "decline") {
    return json(400, { error: "action must be 'approve' or 'decline'." });
  }

  let id = String(payload.id || "").trim();
  if (!id) return json(400, { error: "Missing order id (cs_… or pi_…)." });

  try {
    // Resolve a Checkout Session id to its PaymentIntent id if needed.
    if (id.startsWith("cs_")) {
      const session = await stripe.checkout.sessions.retrieve(id);
      if (!session.payment_intent) {
        return json(400, { error: "That session has no payment to act on." });
      }
      id = session.payment_intent;
    }
    if (!id.startsWith("pi_")) {
      return json(400, { error: "Expected a PaymentIntent (pi_…) or Checkout Session (cs_…) id." });
    }

    // Check current state so we can give a clear message.
    const pi = await stripe.paymentIntents.retrieve(id);
    if (pi.status !== "requires_capture") {
      return json(409, {
        error: `This order isn't awaiting approval (status: ${pi.status}).`,
        status: pi.status,
      });
    }

    if (action === "approve") {
      const captured = await stripe.paymentIntents.capture(id);
      return json(200, {
        ok: true,
        action: "approved",
        status: captured.status, // "succeeded"
        amount: captured.amount,
        currency: captured.currency,
      });
    } else {
      const canceled = await stripe.paymentIntents.cancel(id, {
        cancellation_reason: "requested_by_customer",
      });
      return json(200, {
        ok: true,
        action: "declined",
        status: canceled.status, // "canceled"
      });
    }
  } catch (e) {
    return json(502, { error: "Stripe request failed.", detail: String(e.message || e).slice(0, 200) });
  }
}
