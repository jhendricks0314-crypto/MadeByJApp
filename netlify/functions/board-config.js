// netlify/functions/board-config.js
// Reads and writes the Build-A-Board configuration (wood types, resin fills,
// template sizes, preset boards) to Netlify Blobs.
//
// GET  -> returns the saved config (or {} if nothing saved yet). Public:
//         the storefront needs costs/sizes/presets to render and price.
// POST -> overwrites the config. OWNER-GATED: only the two allowlisted
//         Netlify Identity emails may write.
//
// To change owners, edit ALLOWED here AND in public/admin.html (per README).

import { getStore } from "@netlify/blobs";

const ALLOWED = ["jjkbr88531@yahoo.com", "imnotjimmi@yahoo.com"];

const STORE = "board-builder";
const KEY = "config";

const json = (statusCode, body) => ({
  statusCode,
  headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
  body: JSON.stringify(body),
});

export default async (req, context) => {
  const store = getStore(STORE);

  if (req.method === "GET") {
    const saved = await store.get(KEY, { type: "json" });
    return json(200, saved || {});
  }

  if (req.method === "POST") {
    // Netlify Identity populates context.clientContext.user when a valid
    // bearer token is sent. No user, or an email not on the list, is rejected.
    const user = context?.clientContext?.user;
    const email = (user?.email || "").toLowerCase();
    if (!email || !ALLOWED.includes(email)) {
      return json(401, { error: "Not authorized. Sign in as a workshop owner." });
    }
    let incoming;
    try {
      incoming = await req.json();
    } catch {
      return json(400, { error: "Body must be valid JSON." });
    }
    await store.setJSON(KEY, incoming);
    return json(200, { ok: true });
  }

  return json(405, { error: "Method not allowed." });
};
