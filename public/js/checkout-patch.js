/* ============================================================
   REPLACEMENT for the checkout() function in public/js/site.js
   ------------------------------------------------------------
   Paste this over the existing checkout() function. It does two
   new things for CUSTOM items:
     1. Uploads each custom item's rendered PNG preview to Netlify
        Blobs (via /save-design) and remembers the returned key.
     2. Sends the new designs[] descriptor + previewKey to /checkout
        so the server can price it and the order email can show the
        artwork.
   Plain product items are unchanged.

   It expects cart items shaped by customizer.js:
     custom item: { kind:'custom', boardId, qty, designs:[{kind,id,title}],
                    hasUpload, preview (PNG data URL) }
   ============================================================ */
async function checkout() {
  const items = cartLoad();
  if (!items.length) {
    toast("Your cart is empty");
    return;
  }
  const btn = document.getElementById("checkoutBtn");
  if (btn) {
    btn.disabled = true;
    btn.textContent = "Starting checkout…";
  }

  try {
    // 1) For each custom item with a rendered preview, store the PNG and
    //    capture its blob key. We do these sequentially to keep it simple;
    //    a small cart won't notice.
    let topPreviewKey = ""; // first custom preview, surfaced on the PaymentIntent
    for (const it of items) {
      if (it.kind === "custom" && it.preview && !it.previewKey) {
        try {
          const r = await fetch("/.netlify/functions/save-design", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              image: it.preview,
              note: it.title || "",
            }),
          });
          if (r.ok) {
            const d = await r.json();
            if (d && d.key) {
              it.previewKey = d.key;
              if (!topPreviewKey) topPreviewKey = d.key;
            }
          }
        } catch (_) {
          /* fail soft — checkout can proceed without the stored image */
        }
      } else if (it.kind === "custom" && it.previewKey && !topPreviewKey) {
        topPreviewKey = it.previewKey;
      }
    }
    // Persist any previewKeys we just obtained.
    cartSave(items);

    // 2) Build the server payload. Server recomputes every price.
    const payload = {
      previewKey: topPreviewKey,
      items: items.map((it) =>
        it.kind === "custom"
          ? {
              kind: "custom",
              boardId: it.boardId,
              qty: it.qty,
              designs: Array.isArray(it.designs) ? it.designs : [],
              previewKey: it.previewKey || "",
            }
          : { kind: "product", id: it.id, qty: it.qty }
      ),
    };

    const res = await fetch("/.netlify/functions/checkout", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (res.ok && data.url) {
      window.location.href = data.url;
      return;
    }
    toast(data.error || "Checkout isn't available yet.");
  } catch (e) {
    toast("Couldn't reach checkout. Is the site deployed with a Stripe key?");
  }

  if (btn) {
    btn.disabled = false;
    btn.textContent = "Checkout";
  }
}
