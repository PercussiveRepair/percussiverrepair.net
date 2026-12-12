// Cloudflare Pages middleware for /lost-isles/*.
// Adventures the players have not reached yet need a password (spoilers).
// Set the password in Cloudflare: Workers & Pages -> this project -> Settings ->
// Variables and Secrets -> add a Secret named LOST_ISLES_PASSWORD (Production and Preview).
// If the secret is missing, the locked pages stay locked for everyone.

// Keep this list in step with static/_routes.json and the lock marks in static/lost-isles/index.html.
const LOCKED = ["jaw", "nazjar", "lu-golu-shrine", "sehir", "azjhara", "well"];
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

function loginPage(wrong) {
  const html = `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>Sealed Chapter · The Lost Isles</title>
<link rel="stylesheet" href="/lost-isles/assets/fonts/fonts.css">
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#2b1d12;font-family:"Libre Baskerville",Georgia,serif;color:#2b1d12}
.page{max-width:26rem;margin:1rem;padding:2.2rem 2rem;background:linear-gradient(#f4e8d1,#e8d8b5);border:2px solid #c59b27;box-shadow:0 0 0 6px #f4e8d1,0 0 0 8px #c59b27,0 10px 30px rgba(0,0,0,.5);text-align:center}
h1{font-family:Cinzel,serif;color:#7a1c1c;font-size:1.5rem;margin:0 0 .4rem}
.rule{height:3px;margin:.8rem auto 1.2rem;background:linear-gradient(90deg,transparent,#7a1c1c 15%,#7a1c1c 85%,transparent)}
p{line-height:1.6;margin:0 0 1rem}
input{width:100%;box-sizing:border-box;padding:.6rem;font:inherit;border:1px solid #c59b27;background:#fffaf0}
button{margin-top:1rem;padding:.6rem 1.6rem;font-family:Cinzel,serif;font-weight:700;color:#f4e8d1;background:radial-gradient(#9a2a2a,#7a1c1c);border:2px solid #c59b27;border-radius:2rem;cursor:pointer}
.err{color:#7a1c1c;font-weight:bold}
a{color:#7a1c1c}
</style></head><body>
<main class="page">
<h1>A Sealed Chapter</h1>
<div class="rule"></div>
<p>This part of the campaign holds secrets your party has not found yet. Speak the password to break the seal.</p>
${wrong ? '<p class="err">That is not the password.</p>' : ""}
<form method="post">
<input type="password" name="password" autocomplete="current-password" aria-label="Password" required autofocus>
<button type="submit">Break the seal</button>
</form>
<p style="margin-top:1.4rem"><a href="/lost-isles/">Back to the book</a></p>
</main></body></html>`;
  return new Response(html, {
    status: wrong ? 403 : 401,
    headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "X-Robots-Tag": "noindex" },
  });
}

export async function onRequest(context) {
  const { request, env } = context;
  const url = new URL(request.url);
  if (!lockedSlug(url.pathname)) return context.next();

  const password = env.LOST_ISLES_PASSWORD || "";
  const expected = password ? await tokenFor(password) : "";

  if (request.method === "POST") {
    const form = await request.formData().catch(() => null);
    const given = form ? String(form.get("password") || "") : "";
    if (expected && sameString(await tokenFor(given), expected)) {
      return new Response(null, {
        status: 303,
        headers: {
          Location: url.pathname + url.search,
          "Set-Cookie": `${COOKIE}=${expected}; Path=/lost-isles/; Max-Age=${MAX_AGE}; HttpOnly; Secure; SameSite=Lax`,
          "Cache-Control": "no-store",
        },
      });
    }
    return loginPage(true);
  }

  if (expected && sameString(readCookie(request, COOKIE), expected)) {
    const res = await context.next();
    const out = new Response(res.body, res);
    out.headers.set("Cache-Control", "private, no-store");
    out.headers.set("X-Robots-Tag", "noindex");
    return out;
  }
  return loginPage(false);
}
