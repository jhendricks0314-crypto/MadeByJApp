// netlify/functions/get-design.js
// ---------------------------------------------------------------------------
// OWNER-ONLY. Returns a stored customer design PNG from Netlify Blobs.
//
// Used by the link in your order-notification email so you can see exactly
// what the customer designed. Protected by OWNER_TOKEN so customer artwork
// is never publicly browsable.
//
// Usage:
//   GET /.netlify/functions/get-design?key=designs/2025-06-21/<uuid>.png&token=<OWNER_TOKEN>
//
// We accept the token as a query param here (not just a header) specifically
// so the link is clickable from an email client. Keep your OWNER_TOKEN secret;
// anyone with the token + a key can view that image.
// ---------------------------------------------------------------------------

import { getStore } from "@netlify/blobs";
import crypto from "node:crypto";

function safeEqual(a, b) {
  const ab = Buffer.from(String(a));
  const bb = Buffer.from(String(b));
  if (ab.length !== bb.length) return false;
  return crypto.timingSafeEqual(ab, bb);
}

export async function handler(event) {
  if (event.httpMethod !== "GET") {
    return { statusCode: 405, body: "Method not allowed." };
  }

  const ownerToken = process.env.OWNER_TOKEN;
  if (!ownerToken) {
    return { statusCode: 503, body: "Not configured (missing OWNER_TOKEN)." };
  }

  const params = event.queryStringParameters || {};
  const token = params.token || "";
  const key = params.key || "";

  if (!token || !safeEqual(token, ownerToken)) {
    return { statusCode: 401, body: "Not authorized." };
  }
  // Constrain the key to our namespace to prevent path games.
  if (!/^designs\/[A-Za-z0-9_\-/]+\.png$/.test(key)) {
    return { statusCode: 400, body: "Bad key." };
  }

  try {
    const store = getStore("designs");
    const buf = await store.get(key, { type: "arrayBuffer" });
    if (!buf) return { statusCode: 404, body: "Not found." };
    return {
      statusCode: 200,
      headers: {
        "Content-Type": "image/png",
        "Cache-Control": "private, no-store",
      },
      body: Buffer.from(buf).toString("base64"),
      isBase64Encoded: true,
    };
  } catch (e) {
    return { statusCode: 502, body: "Could not read design." };
  }
}
