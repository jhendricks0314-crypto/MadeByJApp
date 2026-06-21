/* ============================================================
   Made by J — shared site behavior
   ============================================================ */

/* ---- Mobile nav ---- */
(function () {
  const t = document.querySelector(".nav-toggle"), l = document.querySelector(".nav-links");
  if (t && l) t.addEventListener("click", () => {
    const open = l.classList.toggle("open");
    t.setAttribute("aria-expanded", open ? "true" : "false");
  });
})();

/* ---- Flame divider ---- */
function flameSVG() {
  return `<svg class="flame-divider" viewBox="0 0 460 40" aria-hidden="true"><path d="M0 32 C 18 30 26 22 34 14 C 40 22 46 28 56 30 C 64 24 68 16 74 8 C 82 18 88 26 100 28 C 110 22 114 14 120 6 C 128 18 136 26 148 28 C 158 22 162 12 170 4 C 178 16 186 26 200 28 C 212 22 218 10 226 2 C 234 12 242 24 256 28 C 268 22 274 12 282 4 C 290 16 298 26 312 28 C 322 22 328 14 334 6 C 342 18 350 26 360 28 C 370 22 374 14 386 8 C 392 22 400 28 410 30 C 418 24 426 22 442 26 C 450 28 456 30 460 32 L 460 40 L 0 40 Z"/></svg>`;
}
document.querySelectorAll("[data-flame]").forEach((el) => (el.innerHTML = flameSVG()));

function escapeHTML(s){return String(s).replace(/[&<>"']/g,(c)=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
function money(n){return "$"+Number(n).toLocaleString("en-US");}
function toast(msg){let t=document.getElementById("toast");if(!t){t=document.createElement("div");t.id="toast";t.className="toast";document.body.appendChild(t);}t.textContent=msg;t.classList.add("show");clearTimeout(t._t);t._t=setTimeout(()=>t.classList.remove("show"),2400);}

/* ============================================================
   Carousels — arrow buttons scroll the row
   ============================================================ */
function initCarousels() {
  document.querySelectorAll("[data-carousel]").forEach((wrap) => {
    if (wrap.dataset.carInit) return;            // skip already-wired carousels
    const track = wrap.querySelector(".carousel");
    const prev = wrap.querySelector(".carousel-btn.prev");
    const next = wrap.querySelector(".carousel-btn.next");
    if (!track) return;
    wrap.dataset.carInit = "1";
    const step = () => Math.max(track.clientWidth * 0.8, 260);
    function update() {
      if (!prev || !next) return;
      prev.disabled = track.scrollLeft <= 4;
      next.disabled = track.scrollLeft + track.clientWidth >= track.scrollWidth - 4;
    }
    prev && prev.addEventListener("click", () => track.scrollBy({ left: -step(), behavior: "smooth" }));
    next && next.addEventListener("click", () => track.scrollBy({ left: step(), behavior: "smooth" }));
    track.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    update();
  });
}
initCarousels();

/* ============================================================
   Cart — persisted in localStorage, server prices the order
   Item shape:
     product:  { kind:"product", id, title, price, qty, image }
     custom:   { kind:"custom", boardId, title, price, qty, image, decal:{id,title,x,y,scale,rot} }
   Only ids/qty/customization are trusted; the checkout function
   recomputes price server-side from catalog.json.
   ============================================================ */
const CART_KEY = "mbj_cart_v1";
function cartLoad(){try{return JSON.parse(localStorage.getItem(CART_KEY))||[];}catch(e){return [];}}
function cartSave(items){localStorage.setItem(CART_KEY, JSON.stringify(items));updateCartCount();}
function cartCount(){return cartLoad().reduce((n,i)=>n+i.qty,0);}
function cartTotal(){return cartLoad().reduce((s,i)=>s+i.price*i.qty,0);}
function updateCartCount(){document.querySelectorAll("[data-cart-count]").forEach(el=>{const n=cartCount();el.textContent=n;el.style.display=n?"inline-flex":"none";});}

function cartAdd(item, silent){
  const items = cartLoad();
  // merge identical plain products; customs are always distinct
  if(item.kind==="product"){
    const ex = items.find(i=>i.kind==="product"&&i.id===item.id);
    if(ex){ex.qty+=item.qty;}else{items.push(item);}
  } else { items.push(item); }
  cartSave(items);
  toast("Added to cart");
  if(!silent) openDrawer();
}
function cartSetQty(idx,qty){const items=cartLoad();if(!items[idx])return;items[idx].qty=Math.max(1,Math.min(99,qty));cartSave(items);renderDrawer();}
function cartRemove(idx){const items=cartLoad();items.splice(idx,1);cartSave(items);renderDrawer();}

/* ---- Cart drawer (injected once per page) ---- */
function ensureDrawer(){
  if(document.getElementById("cartDrawer")) return;
  const bd=document.createElement("div");bd.className="drawer-backdrop";bd.id="cartBackdrop";
  const dr=document.createElement("aside");dr.className="drawer";dr.id="cartDrawer";dr.setAttribute("aria-label","Shopping cart");
  dr.innerHTML=`
    <div class="drawer-head"><h3>Your Cart</h3><button class="drawer-close" id="cartCloseBtn" aria-label="Close">&times;</button></div>
    <div class="drawer-items" id="cartItems"></div>
    <div class="drawer-foot" id="cartFoot"></div>`;
  document.body.appendChild(bd);document.body.appendChild(dr);
  bd.addEventListener("click",closeDrawer);
  document.getElementById("cartCloseBtn").addEventListener("click",closeDrawer);
  document.addEventListener("keydown",(e)=>{if(e.key==="Escape")closeDrawer();});
}
function openDrawer(){ensureDrawer();renderDrawer();document.getElementById("cartBackdrop").classList.add("open");document.getElementById("cartDrawer").classList.add("open");}
function closeDrawer(){const d=document.getElementById("cartDrawer"),b=document.getElementById("cartBackdrop");if(d)d.classList.remove("open");if(b)b.classList.remove("open");}
function renderDrawer(){
  ensureDrawer();
  const items=cartLoad();
  const wrap=document.getElementById("cartItems"), foot=document.getElementById("cartFoot");
  if(!items.length){wrap.innerHTML='<div class="drawer-empty">Your cart is empty.</div>';foot.innerHTML="";return;}
  wrap.innerHTML=items.map((it,idx)=>`
    <div class="cart-item">
      <img src="${escapeHTML(it.image||"")}" alt="">
      <div class="ci-body">
        <div class="ci-title">${escapeHTML(it.title)}</div>
        <div class="ci-meta">${it.kind==="custom"?("Customized"+(it.decal?` &middot; ${escapeHTML(it.decal.title)} decal`:"")):"In stock"}</div>
        <div class="ci-row">
          <span class="qty">
            <button data-q="dec" data-i="${idx}" aria-label="Decrease">&minus;</button>
            <span>${it.qty}</span>
            <button data-q="inc" data-i="${idx}" aria-label="Increase">+</button>
          </span>
          <span class="price">${money(it.price*it.qty)}</span>
        </div>
        <button class="ci-remove" data-rm="${idx}">Remove</button>
      </div>
    </div>`).join("");
  foot.innerHTML=`
    <div class="total"><span>Subtotal</span><span>${money(cartTotal())}</span></div>
    <button class="btn" id="checkoutBtn" style="width:100%;">Checkout</button>
    <div class="checkout-note">Shipping &amp; tax calculated at checkout. Prices are confirmed securely on our server.</div>`;
  wrap.querySelectorAll("[data-q]").forEach(b=>b.addEventListener("click",()=>{
    const i=+b.dataset.i,items=cartLoad();cartSetQty(i, items[i].qty + (b.dataset.q==="inc"?1:-1));
  }));
  wrap.querySelectorAll("[data-rm]").forEach(b=>b.addEventListener("click",()=>cartRemove(+b.dataset.rm)));
  document.getElementById("checkoutBtn").addEventListener("click",checkout);
}

/* ---- Checkout: send only ids/qty/custom; server prices it ---- */
async function checkout(){
  const items=cartLoad();
  if(!items.length){toast("Your cart is empty");return;}
  const btn=document.getElementById("checkoutBtn");
  if(btn){btn.disabled=true;btn.textContent="Starting checkout…";}
  const payload={items:items.map(it=> it.kind==="custom"
    ? {kind:"custom",boardId:it.boardId,qty:it.qty,decal:it.decal?{id:it.decal.id}:null}
    : {kind:"product",id:it.id,qty:it.qty})};
  try{
    const res=await fetch("/.netlify/functions/checkout",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    const data=await res.json();
    if(res.ok && data.url){window.location.href=data.url;return;}
    toast(data.error||"Checkout isn't available yet.");
  }catch(e){toast("Couldn't reach checkout. Is the site deployed with a Stripe key?");}
  if(btn){btn.disabled=false;btn.textContent="Checkout";}
}

document.querySelectorAll("[data-open-cart]").forEach(b=>b.addEventListener("click",openDrawer));

/* ---- Add-to-cart buttons in the gallery ---- */
function wireAddToCart(root){
  (root||document).querySelectorAll("[data-add]").forEach(btn=>{
    if(btn.dataset.addWired) return;
    btn.dataset.addWired = "1";
    btn.addEventListener("click",()=>{
      cartAdd({kind:"product",id:btn.dataset.add,title:btn.dataset.title,price:+btn.dataset.price,image:btn.dataset.image,qty:1});
    });
  });
}
wireAddToCart();

/* ============================================================
   Local live preview: when viewing on localhost, read catalog.json
   straight from the browser and rebuild the gallery from it — so you
   can edit public/catalog.json, refresh, and see the change with no
   rebuild. On the live site this does nothing; the gallery stays the
   static, pre-built version (faster + search-friendly).
   ============================================================ */
function isLocalPreview(){
  const h = location.hostname;
  return h === "localhost" || h === "127.0.0.1" || h === "::1" || h === "0.0.0.0"
      || h.endsWith(".local")
      || /^(192\.168\.|10\.|172\.(1[6-9]|2\d|3[01])\.)/.test(h);
}
async function liveRefreshGallery(){
  const host = document.getElementById("gallerySections");
  if(!host || !isLocalPreview()) return;
  let cat;
  try{
    const res = await fetch("/catalog.json", { cache: "no-store" });
    if(!res.ok) return;            // not served / not found -> keep static cards
    cat = await res.json();
  }catch(e){ return; }             // e.g. opened via file:// -> keep static cards
  if(!cat || !cat.sections || !cat.products) return;

  const card = (key, info) => {
    const img = "/catalog/" + key;
    const t = escapeHTML(info.title);
    const dims = (info.dimensions || "").trim();
    const dimsHtml = dims ? `<span class="dims">${escapeHTML(dims)}</span>` : "";
    let rowHtml = "";
    if(info.price){
      rowHtml = `<div class="row">
          <span class="price">${money(info.price)}</span>
          <button class="btn btn--sm" data-add="${escapeHTML(key)}" data-title="${t}" data-price="${info.price}" data-image="${img}">Add to cart</button>
        </div>`;
    }
    return `<article class="board-card" data-image="${img}" data-title="${t}" data-price="${info.price||''}" data-dimensions="${escapeHTML(dims)}">
      <img class="photo" src="${img}" alt="${t}" loading="lazy">
      <div class="body">
        <span class="title">${t}</span>
        ${dimsHtml}
        ${rowHtml}
      </div>
    </article>`;
  };

  let html = "";
  for(const sec of cat.sections){
    const items = Object.keys(cat.products).filter(k => k.indexOf(sec.id + "/") === 0);
    if(!items.length) continue;
    const cards = items.map(k => card(k, cat.products[k])).join("");
    const noun = items.length === 1 ? "board" : "boards";
    html += `<div class="carousel-section">
      <div class="carousel-head"><h2>${escapeHTML(sec.title)}</h2><span class="count">${items.length} ${noun}</span></div>
      <div class="carousel-wrap" data-carousel>
        <button class="carousel-btn prev" aria-label="Scroll left">&#8249;</button>
        <div class="carousel">${cards}</div>
        <button class="carousel-btn next" aria-label="Scroll right">&#8250;</button>
      </div>
    </div>`;
  }
  host.innerHTML = html;
  wireAddToCart(host);
  initCarousels();
}
liveRefreshGallery();

/* ============================================================
   Lightbox — click a board photo to view it full screen, arrow
   left/right through the pieces, with name + details at the bottom.
   Price and dimensions are only shown when they're filled in.
   ============================================================ */
(function(){
  let lb, lbImg, lbTitle, lbDims, lbPrice, lbAdd, lbPrev, lbNext, items = [], idx = 0;

  function build(){
    if(lb) return;
    lb = document.createElement("div");
    lb.className = "lightbox"; lb.id = "lightbox"; lb.setAttribute("aria-hidden","true");
    lb.innerHTML = `
      <button class="lb-close" aria-label="Close">&times;</button>
      <button class="lb-nav lb-prev" aria-label="Previous piece">&#8249;</button>
      <button class="lb-nav lb-next" aria-label="Next piece">&#8250;</button>
      <figure class="lb-figure">
        <img class="lb-img" alt="">
        <figcaption class="lb-caption">
          <h3 class="lb-title"></h3>
          <p class="lb-dims"></p>
          <div class="lb-meta">
            <span class="lb-price"></span>
            <button class="lb-add btn btn--sm">Add to cart</button>
          </div>
        </figcaption>
      </figure>`;
    document.body.appendChild(lb);
    lbImg = lb.querySelector(".lb-img");
    lbTitle = lb.querySelector(".lb-title");
    lbDims = lb.querySelector(".lb-dims");
    lbPrice = lb.querySelector(".lb-price");
    lbAdd = lb.querySelector(".lb-add");
    lbPrev = lb.querySelector(".lb-prev");
    lbNext = lb.querySelector(".lb-next");
    lb.querySelector(".lb-close").addEventListener("click", close);
    lbPrev.addEventListener("click", (e)=>{ e.stopPropagation(); show(idx-1); });
    lbNext.addEventListener("click", (e)=>{ e.stopPropagation(); show(idx+1); });
    lb.addEventListener("click", (e)=>{ if(e.target === lb || e.target === lbImg || e.target.classList.contains("lb-figure")) close(); });
    lbAdd.addEventListener("click", ()=>{
      const it = items[idx];
      if(it && it.price) cartAdd({kind:"product",id:it.id,title:it.title,price:it.price,image:it.image,qty:1}, true);
    });
    // swipe on touch
    let sx = null;
    lb.addEventListener("touchstart",(e)=>{ sx = e.touches[0].clientX; }, {passive:true});
    lb.addEventListener("touchend",(e)=>{
      if(sx === null) return;
      const dx = e.changedTouches[0].clientX - sx; sx = null;
      if(Math.abs(dx) > 40) show(dx < 0 ? idx+1 : idx-1);
    }, {passive:true});
  }

  function gather(){
    items = Array.prototype.slice.call(document.querySelectorAll(".board-card")).map((c)=>{
      const addBtn = c.querySelector("[data-add]");
      return {
        image: c.dataset.image || (c.querySelector(".photo") ? c.querySelector(".photo").getAttribute("src") : ""),
        title: c.dataset.title || "",
        price: c.dataset.price ? Number(c.dataset.price) : 0,
        dims:  c.dataset.dimensions || "",
        id:    addBtn ? addBtn.dataset.add : null,
        el:    c
      };
    });
  }

  function show(i){
    if(!items.length) return;
    idx = (i + items.length) % items.length;       // wrap around
    const it = items[idx];
    lbImg.src = it.image; lbImg.alt = it.title;
    lbTitle.textContent = it.title;
    if(it.dims){ lbDims.textContent = it.dims; lbDims.style.display = ""; }
    else { lbDims.style.display = "none"; }
    if(it.price){ lbPrice.textContent = money(it.price); lbPrice.style.display = ""; lbAdd.style.display = it.id ? "" : "none"; }
    else { lbPrice.style.display = "none"; lbAdd.style.display = "none"; }
    const multi = items.length > 1;
    lbPrev.style.display = multi ? "" : "none";
    lbNext.style.display = multi ? "" : "none";
  }

  function openAt(card){
    build(); gather();
    let i = items.findIndex((x)=> x.el === card);
    show(i < 0 ? 0 : i);
    lb.classList.add("open"); lb.setAttribute("aria-hidden","false");
    document.body.style.overflow = "hidden";
  }
  function close(){
    if(!lb) return;
    lb.classList.remove("open"); lb.setAttribute("aria-hidden","true");
    document.body.style.overflow = "";
  }

  // Delegated so it works for both the pre-built and the live-refreshed gallery.
  document.addEventListener("click",(e)=>{
    const photo = e.target.closest(".photo");
    if(!photo) return;
    const card = photo.closest(".board-card");
    if(!card) return;
    e.preventDefault();
    openAt(card);
  });
  document.addEventListener("keydown",(e)=>{
    if(!lb || !lb.classList.contains("open")) return;
    if(e.key === "Escape") close();
    else if(e.key === "ArrowLeft") show(idx-1);
    else if(e.key === "ArrowRight") show(idx+1);
  });
})();

updateCartCount();

/* ============================================================
   Customize editor
   ============================================================ */
(function(){
  const stage=document.getElementById("stage");
  if(!stage) return;
  const cfg=window.__CUSTOMIZE__||{boards:[],decals:[],fee:0};
  const baseImg=document.getElementById("boardBase");
  const hint=document.getElementById("stageHint");

  let state={boardId:null, decal:null}; // decal: {id,title,svg,x,y,scale,rot}

  // ---- selection UI ----
  function selectBoard(b){
    state.boardId=b.id;
    baseImg.src=b.image; baseImg.style.display="block";
    if(hint)hint.style.display="none";
    document.querySelectorAll("[data-board-opt]").forEach(o=>o.classList.toggle("active",o.dataset.boardOpt===b.id));
    updateSummary();
  }
  async function selectDecal(d){
    // fetch the SVG markup so we can inline + recolor it
    let svg="";
    try{const r=await fetch(d.file);svg=await r.text();}catch(e){svg="";}
    // strip any width/height so CSS controls size
    svg=svg.replace(/<svg([^>]*)>/,(m,attrs)=>`<svg${attrs.replace(/\s(width|height)="[^"]*"/g,"")}>`);
    state.decal={id:d.id,title:d.title,svg,x:0,y:0,scale:1,rot:0};
    drawDecal();
    document.querySelectorAll("[data-decal-opt]").forEach(o=>o.classList.toggle("active",o.dataset.decalOpt===d.id));
    updateSummary();
  }

  let decalEl=null;
  function drawDecal(){
    if(!state.decal){if(decalEl){decalEl.remove();decalEl=null;}return;}
    if(!decalEl){
      decalEl=document.createElement("div");decalEl.className="decal selected";
      decalEl.innerHTML=`<div class="rot" data-role="rot" title="Rotate">&#8635;</div><div class="handle" data-role="resize" title="Resize"></div>`;
      stage.appendChild(decalEl);
      attachDrag(decalEl);
    }
    // inject svg (keep handles)
    const svgHost=decalEl.querySelector("[data-svg]")||(()=>{const s=document.createElement("div");s.setAttribute("data-svg","");decalEl.insertBefore(s,decalEl.firstChild);return s;})();
    svgHost.innerHTML=state.decal.svg;
    applyTransform();
  }
  function applyTransform(){
    if(!decalEl||!state.decal)return;
    const d=state.decal;
    decalEl.style.transform=`translate(-50%,-50%) translate(${d.x}px,${d.y}px) rotate(${d.rot}deg) scale(${d.scale})`;
  }

  // ---- drag / resize / rotate via pointer events ----
  function attachDrag(el){
    let mode=null,start=null;
    const onDown=(e)=>{
      const role=e.target.dataset.role;
      mode=role||"move";
      el.classList.add("selected");
      const r=stage.getBoundingClientRect();
      const cx=r.left+r.width/2+state.decal.x, cy=r.top+r.height/2+state.decal.y;
      start={px:e.clientX,py:e.clientY,x:state.decal.x,y:state.decal.y,scale:state.decal.scale,rot:state.decal.rot,cx,cy,
             d0:Math.hypot(e.clientX-cx,e.clientY-cy),a0:Math.atan2(e.clientY-cy,e.clientX-cx)};
      el.setPointerCapture(e.pointerId);
      el.style.cursor="grabbing";
      e.preventDefault();e.stopPropagation();
    };
    const onMove=(e)=>{
      if(!mode||!start)return;
      const d=state.decal;
      if(mode==="move"){
        d.x=start.x+(e.clientX-start.px);
        d.y=start.y+(e.clientY-start.py);
      }else if(mode==="resize"){
        const dist=Math.hypot(e.clientX-start.cx,e.clientY-start.cy);
        d.scale=Math.max(0.25,Math.min(4,start.scale*(dist/(start.d0||1))));
      }else if(mode==="rot"){
        const ang=Math.atan2(e.clientY-start.cy,e.clientX-start.cx);
        d.rot=start.rot+(ang-start.a0)*180/Math.PI;
      }
      applyTransform();
    };
    const onUp=(e)=>{mode=null;start=null;el.style.cursor="grab";try{el.releasePointerCapture(e.pointerId);}catch(_){}}
    el.addEventListener("pointerdown",onDown);
    el.addEventListener("pointermove",onMove);
    el.addEventListener("pointerup",onUp);
    el.addEventListener("pointercancel",onUp);
  }

  // ---- buttons: bigger/smaller/rotate/center/remove ----
  document.querySelectorAll("[data-ctl]").forEach(b=>b.addEventListener("click",()=>{
    if(!state.decal){toast("Pick a design first");return;}
    const d=state.decal,k=b.dataset.ctl;
    if(k==="bigger")d.scale=Math.min(4,d.scale*1.12);
    if(k==="smaller")d.scale=Math.max(0.25,d.scale/1.12);
    if(k==="rotateL")d.rot-=15;
    if(k==="rotateR")d.rot+=15;
    if(k==="center"){d.x=0;d.y=0;}
    if(k==="remove"){state.decal=null;drawDecal();document.querySelectorAll("[data-decal-opt]").forEach(o=>o.classList.remove("active"));updateSummary();return;}
    applyTransform();
  }));

  // deselect when clicking empty stage
  stage.addEventListener("pointerdown",(e)=>{if(e.target===stage||e.target===baseImg){if(decalEl)decalEl.classList.remove("selected");}});

  // ---- summary + add to cart ----
  function currentBoard(){return cfg.boards.find(b=>b.id===state.boardId);}
  function priceNow(){const b=currentBoard();if(!b)return 0;return b.price+(state.decal?cfg.fee:0);}
  function updateSummary(){
    const b=currentBoard();
    const el=document.getElementById("custSummary");if(!el)return;
    el.innerHTML=`
      <div class="line"><span>Board</span><span>${b?escapeHTML(b.title)+" — "+money(b.price):"—"}</span></div>
      <div class="line"><span>Design</span><span>${state.decal?escapeHTML(state.decal.title)+" — "+money(cfg.fee):"none"}</span></div>
      <div class="total"><span>Total</span><span>${money(priceNow())}</span></div>`;
    const add=document.getElementById("custAdd");if(add)add.disabled=!b;
  }

  document.querySelectorAll("[data-board-opt]").forEach(o=>o.addEventListener("click",()=>{
    const b=cfg.boards.find(x=>x.id===o.dataset.boardOpt);if(b)selectBoard(b);
  }));
  document.querySelectorAll("[data-decal-opt]").forEach(o=>o.addEventListener("click",()=>{
    const d=cfg.decals.find(x=>x.id===o.dataset.decalOpt);if(d)selectDecal(d);
  }));

  const addBtn=document.getElementById("custAdd");
  if(addBtn)addBtn.addEventListener("click",()=>{
    const b=currentBoard();if(!b){toast("Pick a board first");return;}
    cartAdd({
      kind:"custom",boardId:b.id,title:b.title+(state.decal?" (customized)":""),
      price:priceNow(),image:b.image,qty:1,
      decal:state.decal?{id:state.decal.id,title:state.decal.title,
        x:Math.round(state.decal.x),y:Math.round(state.decal.y),
        scale:+state.decal.scale.toFixed(3),rot:Math.round(state.decal.rot)}:null
    });
  });

  updateSummary();
})();

/* ---- year ---- */
document.querySelectorAll("[data-year]").forEach((el)=>(el.textContent=new Date().getFullYear()));
