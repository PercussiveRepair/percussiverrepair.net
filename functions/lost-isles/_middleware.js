// Cloudflare Pages middleware for /lost-isles/*.
// Adventures the players have not reached yet need a password. This is for fun, not
// security: the password is printed on the password page itself.
// To change it, edit PASSWORD below (and the hint on static/lost-isles/sealed/index.html),
// or set a Cloudflare variable LOST_ISLES_PASSWORD, which wins over PASSWORD.

// Keep this list in step with static/_routes.json (which also lists /lost-isles/sealed/*) and the lock marks in static/lost-isles/index.html.
const LOCKED = ["jaw", "nazjar", "lu-golu-shrine", "sehir", "azjhara", "well", "bestiary", "dm-book", "teeth"];
const PASSWORD = "pacifish";
const COOKIE = "lost_isles_key";
const MAX_AGE = 60 * 60 * 24 * 90; // 90 days

function lockedSlug(pathname) {
  const m = pathname.match(/^\/lost-isles\/([^/]+)/);
  return m && LOCKED.includes(m[1]) ? m[1] : null;
}

async function tokenFor(password) {
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey("raw", enc.encode(password), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, enc.encode("lost-isles-v1"));
  return [...new Uint8Array(sig)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function sameString(a, b) {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

function readCookie(request, name) {
  const header = request.headers.get("Cookie") || "";
  for (const part of header.split(";")) {
    const [k, ...v] = part.trim().split("=");
    if (k === name) return v.join("=");
  }
  return "";
}

// The password page is a static file (a "Here be dragons" sea chart), so it can be styled
// like the rest of the book. The function adds the error line and serves it with 401/403.
const LOGIN_PAGE = "/lost-isles/sealed/";

async function loginPage(context, wrong) {
  const { request, env } = context;
  let html = "";
  try {
    const res = await env.ASSETS.fetch(new URL(LOGIN_PAGE, request.url));
    if (res.ok) html = await res.text();
  } catch (e) {}
  if (!html) {
    html = '<!DOCTYPE html><meta charset="utf-8"><meta name="robots" content="noindex"><title>Sealed</title>' +
      '<p>This chapter is sealed.</p><!--LOGIN-ERROR--><form method="post"><input type="password" name="password" required> <button>Enter</button></form>';
  }
  if (wrong) html = html.replace("<!--LOGIN-ERROR-->", '<p class="err">That is not the password.</p>');
  return new Response(html, {
    status: wrong ? 403 : 401,
    headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "X-Robots-Tag": "noindex" },
  });
}

export async function onRequest(context) {
  const { request, env } = context;
  const url = new URL(request.url);
  // A POST to the password page itself (opened directly) signs in and goes to the contents page.
  const onLoginPage = url.pathname.startsWith(LOGIN_PAGE);
  if (onLoginPage && request.method !== "POST") return context.next();
  if (!onLoginPage && !lockedSlug(url.pathname)) return context.next();

  const password = (env.LOST_ISLES_PASSWORD || PASSWORD).trim().toLowerCase();
  const expected = await tokenFor(password);

  if (request.method === "POST") {
    const form = await request.formData().catch(() => null);
    const given = form ? String(form.get("password") || "").trim().toLowerCase() : "";
    if (sameString(await tokenFor(given), expected)) {
      return new Response(null, {
        status: 303,
        headers: {
          Location: onLoginPage ? "/lost-isles/" : url.pathname + url.search,
          "Set-Cookie": `${COOKIE}=${expected}; Path=/lost-isles/; Max-Age=${MAX_AGE}; HttpOnly; Secure; SameSite=Lax`,
          "Cache-Control": "no-store",
        },
      });
    }
    return loginPage(context, true);
  }

  if (sameString(readCookie(request, COOKIE), expected)) {
    const res = await context.next();
    const out = new Response(res.body, res);
    out.headers.set("Cache-Control", "private, no-store");
    out.headers.set("X-Robots-Tag", "noindex");
    return out;
  }
  return loginPage(context, false);
}
