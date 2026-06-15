// netlify/functions/content.js
// Reads and writes site content (text + gallery photos) to Netlify Blobs.
// GET  -> public, returns the current content JSON (used to hydrate the site).
// POST -> owner-only, mutates content. Identity JWT is verified and the email
//         must be on the allowlist, so access control is enforced server-side.

import { getStore } from "@netlify/blobs";

const ALLOWED = ["jjkbr88531@yahoo.com", "imnotjimmi@yahoo.com"];

const DEFAULTS = {
  text: {},
  galleries: { featured: [], main: [] },
};

const json = (status, body) => ({
  statusCode: status,
  headers: {
    "Content-Type": "application/json",
    "Cache-Control": "no-store",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type, Authorization",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  },
  body: JSON.stringify(body),
});

export async function handler(event, context) {
  if (event.httpMethod === "OPTIONS") return json(200, {});

  const store = getStore("madebyj-content");

  // ---- READ (public) ----
  if (event.httpMethod === "GET") {
    const data = (await store.get("site", { type: "json" })) || DEFAULTS;
    return json(200, merge(DEFAULTS, data));
  }

  // ---- WRITE (owner only) ----
  if (event.httpMethod === "POST") {
    // Netlify Identity injects the verified user into clientContext when a
    // valid Bearer token is sent. No token / invalid token => no user.
    const user = context.clientContext && context.clientContext.user;
    const email = user && (user.email || (user.app_metadata && user.app_metadata.email));
    if (!email || !ALLOWED.includes(String(email).toLowerCase())) {
      return json(401, { error: "Not authorized." });
    }

    let payload;
    try { payload = JSON.parse(event.body || "{}"); }
    catch { return json(400, { error: "Bad JSON." }); }

    const data = merge(DEFAULTS, (await store.get("site", { type: "json" })) || {});

    switch (payload.op) {
      case "set-text": {
        if (!payload.key) return json(400, { error: "Missing key." });
        data.text[payload.key] = String(payload.value ?? "");
        break;
      }
      case "add-photo": {
        const album = payload.album;
        if (!data.galleries[album]) data.galleries[album] = [];
        const item = payload.item || {};
        if (!item.url) return json(400, { error: "Missing image." });
        data.galleries[album].unshift({
          url: String(item.url),
          title: String(item.title || ""),
          caption: String(item.caption || ""),
          added: Date.now(),
        });
        // keep albums to a sane size
        data.galleries[album] = data.galleries[album].slice(0, 60);
        break;
      }
      case "remove-photo": {
        const album = payload.album;
        const i = Number(payload.index);
        if (data.galleries[album] && data.galleries[album][i]) {
          data.galleries[album].splice(i, 1);
        }
        break;
      }
      default:
        return json(400, { error: "Unknown operation." });
    }

    await store.setJSON("site", data);
    return json(200, data);
  }

  return json(405, { error: "Method not allowed." });
}

function merge(base, over) {
  return {
    text: { ...base.text, ...(over.text || {}) },
    galleries: {
      featured: (over.galleries && over.galleries.featured) || base.galleries.featured,
      main: (over.galleries && over.galleries.main) || base.galleries.main,
    },
  };
}
