/* ============================================================
   Made by J Woodworking — Auth bootstrap (Clerk)
   ------------------------------------------------------------
   Adds secure sign-in / sign-up with social SSO (Google, Apple,
   etc.) AND email+password — WITHOUT this site ever storing or
   seeing a password. Clerk (a managed identity provider) handles
   password hashing, resets, MFA and breach detection. That's the
   most secure way to handle passwords: don't hold them yourself.

   HOW TO TURN IT ON
   -----------------
   1. Make a free account at https://clerk.com and create an app.
      Enable the sign-in options you want (Google/Apple/email…).
   2. Copy your PUBLISHABLE key (starts with pk_test_ or pk_live_).
   3. Put it in public/auth/clerk-config.js:
         window.CLERK_PUBLISHABLE_KEY = "pk_live_xxx";
      (That file is safe to ship — the publishable key is meant to
       be public. NEVER put your Clerk SECRET key in the browser.)
   4. Deploy. Until a key is present, the login UI shows a friendly
      "coming soon" note and the rest of the site works normally.

   WHAT THIS GIVES YOU
   -------------------
   • <div data-clerk="sign-in"></div>  → full sign-in/up widget
   • <div data-clerk="user-button"></div> → avatar + account menu
   • [data-clerk-show="signed-in"]  shown only when signed in
   • [data-clerk-show="signed-out"] shown only when signed out
   ============================================================ */
(function () {
  "use strict";

  const KEY =
    (window.CLERK_PUBLISHABLE_KEY && String(window.CLERK_PUBLISHABLE_KEY).trim()) || "";

  const isRealKey = /^pk_(test|live)_/.test(KEY);

  // Toggle visibility helpers regardless of whether Clerk loads, so the
  // page never shows a broken state.
  function setSignedState(signedIn) {
    document.querySelectorAll('[data-clerk-show="signed-in"]').forEach((el) => {
      el.style.display = signedIn ? "" : "none";
    });
    document.querySelectorAll('[data-clerk-show="signed-out"]').forEach((el) => {
      el.style.display = signedIn ? "none" : "";
    });
  }

  if (!isRealKey) {
    // Not configured yet — show a tidy placeholder in any sign-in mount,
    // keep "signed-out" content visible, and bail.
    window.addEventListener("DOMContentLoaded", () => {
      setSignedState(false);
      document.querySelectorAll('[data-clerk="sign-in"]').forEach((el) => {
        el.innerHTML =
          '<div style="padding:22px;border:1px dashed var(--cream-d,#e3d6bd);border-radius:12px;' +
          'text-align:center;color:var(--grain,#7a6a55);font-family:system-ui,sans-serif;">' +
          "<strong>Accounts are coming soon.</strong><br>" +
          "Sign-in isn't switched on yet. You can still browse, customize, and check out as a guest." +
          "</div>";
      });
      document.querySelectorAll('[data-clerk="user-button"]').forEach((el) => {
        el.style.display = "none";
      });
    });
    return;
  }

  // Derive the Frontend API domain from the publishable key (base64 of the
  // 3rd underscore-separated segment, minus a trailing "$").
  let clerkDomain = "";
  try {
    clerkDomain = atob(KEY.split("_")[2]).replace(/\$+$/, "");
  } catch (e) {
    console.error("[auth] Could not parse Clerk publishable key.");
    return;
  }

  function addScript(src, attrs) {
    return new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = src;
      s.async = true;
      s.crossOrigin = "anonymous";
      if (attrs) Object.entries(attrs).forEach(([k, v]) => s.setAttribute(k, v));
      s.onload = resolve;
      s.onerror = () => reject(new Error("Failed to load " + src));
      document.head.appendChild(s);
    });
  }

  async function boot() {
    try {
      // Clerk UI bundle + core, served from your app's Frontend API.
      await addScript(`https://${clerkDomain}/npm/@clerk/clerk-js@6/dist/clerk.browser.js`, {
        "data-clerk-publishable-key": KEY,
      });

      // Wait for the global to appear.
      const Clerk = window.Clerk;
      if (!Clerk) throw new Error("Clerk global not found after load.");
      await Clerk.load();

      const render = () => {
        const signedIn = !!Clerk.user;
        setSignedState(signedIn);

        document.querySelectorAll('[data-clerk="user-button"]').forEach((el) => {
          el.style.display = signedIn ? "" : "none";
          el.innerHTML = "";
          if (signedIn && Clerk.mountUserButton) Clerk.mountUserButton(el);
        });

        document.querySelectorAll('[data-clerk="sign-in"]').forEach((el) => {
          el.innerHTML = "";
          if (signedIn) {
            el.innerHTML =
              '<p style="font-family:system-ui,sans-serif;color:var(--grain,#7a6a55);">' +
              "You're signed in." +
              "</p>";
          } else if (Clerk.mountSignIn) {
            Clerk.mountSignIn(el);
          }
        });
      };

      render();
      // Re-render on auth changes (sign in / out in another tab, etc.).
      if (Clerk.addListener) Clerk.addListener(render);
    } catch (e) {
      console.error("[auth]", e);
      setSignedState(false);
    }
  }

  if (document.readyState === "loading") {
    window.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
