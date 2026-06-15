// netlify/functions/board-upload.js
// Handles board/texture photo uploads for Build-A-Board, stored in Netlify Blobs.
//
// POST (multipart/form-data, field "file") -> OWNER-GATED. Stores the image and
//      returns { url } pointing back at this same function (GET below).
// GET  ?id=<blobId> -> streams the stored image back with its content type.
//      Public, so the storefront can display photos.
//
// Keeping upload + serve in one function means no extra storage service and the
// returned URL is stable. To change owners, edit ALLOWED (and admin.html).

import { getStore } from "@netlify/blobs";

const ALLOWED = ["jjkbr88531@yahoo.com", "imnotjimmi@yahoo.com"];
const STORE = "board-photos";
const MAX_BYTES = 10 * 1024 * 1024; // 10 MB
const OK_TYPES = ["image/png", "image/jpeg", "image/webp", "image/gif"];

const json = (statusCode, body) => ({
  statusCode,
  headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
  body: JSON.stringify(body),
});

export default async (req, context) => {
  const store = getStore(STORE);
  const url = new URL(req.url);

  // ---- serve an image back (public) ----
  if (req.method === "GET") {
    const id = url.searchParams.get("id");
    if (!id) return json(400, { error: "Missing id." });
    const blob = await store.get(id, { type: "arrayBuffer" });
    if (!blob) return json(404, { error: "Not found." });
    const meta = await store.getMetadata(id);
    const type = meta?.metadata?.contentType || "application/octet-stream";
    return new Response(blob, {
      status: 200,
      headers: {
        "Content-Type": type,
        "Cache-Control": "public, max-age=31536000, immutable",
      },
    });
  }

  // ---- accept an upload (owner-gated) ----
  if (req.method === "POST") {
    const user = context?.clientContext?.user;
    const email = (user?.email || "").toLowerCase();
    if (!email || !ALLOWED.includes(email)) {
      return json(401, { error: "Not authorized. Sign in as a workshop owner." });
    }

    let form;
    try {
      form = await req.formData();
    } catch {
      return json(400, { error: "Expected multipart/form-data." });
    }
    const file = form.get("file");
    if (!file || typeof file === "string") {
      return json(400, { error: "No file provided under field 'file'." });
    }
    if (file.size > MAX_BYTES) {
      return json(413, { error: "Image is over 10 MB." });
    }
    const type = file.type || "application/octet-stream";
    if (!OK_TYPES.includes(type)) {
      return json(415, { error: "Use a PNG, JPG, WebP, or GIF image." });
    }

    const id = `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;
    const buf = await file.arrayBuffer();
    await store.set(id, buf, { metadata: { contentType: type } });

    return json(200, { url: `/.netlify/functions/board-upload?id=${id}` });
  }

  return json(405, { error: "Method not allowed." });
};
