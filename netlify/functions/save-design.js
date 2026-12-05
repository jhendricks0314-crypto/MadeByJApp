// netlify/functions/save-design.js
// ---------------------------------------------------------------------------
// Receives the customer's rendered board PNG (a data URL) and stores it in
// Netlify Blobs. Returns a short key the browser then sends to /checkout so
// the order's Stripe metadata can reference the artwork, and your order email
// can link to it.
//
// PRIVACY: the image only exists once a customer chooses to send it to you
// (on add-to-cart / checkout). Until then it never leaves their browser.
// The stored blob is reachable only via your owner-only get-design function
// (which requires your OWNER_TOKEN) — it is NOT publicly listable.
//
// LIMITS: we cap the upload to keep things sane and reject anything that
// isn't a PNG data URL.
// ---------------------------------------------------------------------------

import { getStore } from "@netlify/blobs";
import { Buffer } from "node:buffer";

const json = (status, body) => ({
  statusCode: status,
  headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
  body: JSON.stringify(body),
});

const MAX_BYTES = 6 * 1024 * 1024; // ~6 MB of decoded PNG

// A compact random key. crypto.randomUUID is available in the Netlify
// Node runtime.
function makeKey() {
  const id =
    (globalThis.crypto && globalThis.crypto.randomUUID && globalThis.crypto.randomUUID()) ||
    Math.random().toString(36).slice(2) + Date.now().toString(36);
  const d = new Date();
  const ymd = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(
    d.getDate()
  ).padStart(2, "0")}`;
  return `designs/${ymd}/${id}.png`;
}

export async function handler(event) {
  if (event.httpMethod !== "POST") return json(405, { error: "Method not allowed." });

  let payload;
  try {
    payload = JSON.parse(event.body || "{}");
  } catch {
    return json(400, { error: "Bad request." });
  }

  const dataUrl = String(payload.image || "");
  const m = /^data:image\/png;base64,([A-Za-z0-9+/=]+)$/.exec(dataUrl);
  if (!m) return json(400, { error: "Expected a PNG data URL." });

  let buf;
  try {
    buf = Buffer.from(m[1], "base64");
  } catch {
    return json(400, { error: "Could not decode image." });
  }
  if (!buf.length || buf.length > MAX_BYTES) {
    return json(413, { error: "Image too large or empty." });
  }
  // PNG magic number check (89 50 4E 47).
  if (!(buf[0] === 0x89 && buf[1] === 0x50 && buf[2] === 0x4e && buf[3] === 0x47)) {
    return json(400, { error: "Not a valid PNG." });
  }

  const key = makeKey();
  try {
    const store = getStore("designs");
    await store.set(key, buf, {
      metadata: {
        contentType: "image/png",
        uploadedAt: new Date().toISOString(),
        note: String(payload.note || "").slice(0, 200),
      },
    });
  } catch (e) {
    // Blobs not configured (e.g. local without netlify dev) — fail soft so
    // checkout can still proceed without the stored copy.
    return json(200, { key: null, stored: false });
  }

  return json(200, { key, stored: true });
}
