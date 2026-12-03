/**
 * SlateSims accounts — magic link sign in on the lead Worker.
 *
 * WHY MAGIC LINKS AND NOT PASSWORDS. Nothing to remember, nothing to reset,
 * and no hashes to store or leak. Clicking the link in an inbox IS the proof
 * that the address is real, which is the whole point: the old gate collected
 * addresses nobody had verified, so the list could not be trusted and a login
 * could not be counted.
 *
 * WHAT IS STORED, AND WHAT IS NOT. Only the SHA-256 of a link token or a
 * session token ever reaches the database. A dump of D1 therefore cannot be
 * replayed into anyone's account, the same reason a password table stores
 * hashes. The raw token exists in the email and in that one browser.
 *
 * WHY A BEARER TOKEN RATHER THAN A COOKIE. The site is on slatesims.com and
 * this Worker answers on workers.dev, so a session cookie would be third
 * party, and browsers are busy killing those. The token goes in localStorage
 * and rides in an Authorization header, which works today without depending
 * on cross-site cookie policy. Put the Worker on api.slatesims.com later and a
 * same-site HTTP-only cookie becomes possible, which would be stronger against
 * cross-site scripting; that upgrade is noted in worker/README.md.
 *
 * Routes
 *   POST /auth/request  { email, source } -> { ok }        always { ok } (see below)
 *   GET  /auth/verify?token=…             -> 302 to the site with #token=…
 *   GET  /auth/me                         -> { ok, email } for the current session
 *   POST /auth/logout                     -> { ok }
 *   GET  /auth/users?key=…                -> who signed up, who logged in, when
 */

export const LINK_TTL_MIN = 15;        // a magic link is good for this long
export const SESSION_TTL_DAYS = 30;    // and a session for this long
const MAX_LIVE_LINKS = 5;              // unused links per address before refusing
const SITE = 'https://slatesims.com';

const nowIso = () => new Date().toISOString();
const plusMin = (m) => new Date(Date.now() + m * 60e3).toISOString();
const plusDays = (d) => new Date(Date.now() + d * 864e5).toISOString();

/** 256 bits of randomness, url safe. */
function mintToken() {
  const b = new Uint8Array(32);
  crypto.getRandomValues(b);
  return btoa(String.fromCharCode(...b))
    .replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

async function sha256(s) {
  const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(d)].map((x) => x.toString(16).padStart(2, '0')).join('');
}

const escapeHtml = (s) => String(s).replace(/[&<>"']/g, (c) => (
  { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

/**
 * Send through Resend, the same provider the other project uses so there is
 * one sending domain to keep warm rather than two. With no API key set the
 * message is logged instead, so the Worker can be deployed and exercised
 * before the email side is configured.
 */
async function sendMail(env, { to, subject, html, text }) {
  if (!env.RESEND_API_KEY) {
    console.log(`[email:dev] to=${to} subject="${subject}"\n${text}`);
    return;
  }
  const res = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${env.RESEND_API_KEY}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      from: env.EMAIL_FROM || 'SlateSims <noreply@slatesims.com>',
      to, subject, html, text,
    }),
  });
  if (!res.ok) throw new Error(`Resend ${res.status}: ${await res.text()}`);
}

function linkEmail(to, url) {
  return {
    to,
    subject: 'Your SlateSims sign in link',
    html: `<div style="font-family:system-ui,sans-serif;max-width:480px;line-height:1.5">
<p>Click to sign in to SlateSims. The link expires in ${LINK_TTL_MIN} minutes and works once.</p>
<p style="margin:22px 0"><a href="${escapeHtml(url)}" style="background:#1f5fbf;color:#fff;text-decoration:none;padding:11px 20px;border-radius:6px;display:inline-block">Sign in</a></p>
<p style="font-size:13px;color:#5b6474">If you did not ask for this, ignore this email and nothing happens.</p>
</div>`,
    text: `Sign in to SlateSims:\n${url}\n\nThe link expires in ${LINK_TTL_MIN} minutes and works once. `
        + `If you did not ask for this, ignore this email.`,
  };
}

/* ------------------------------------------------------------------ */

/**
 * Ask for a link.
 *
 * ALWAYS ANSWERS { ok: true }, even for a blocked address or one that hits the
 * throttle. Saying "no such user" here would turn this endpoint into a way for
 * anyone to test whether an address has an account, which is a leak the beta
 * does not need. The caller cannot tell the difference; the inbox can.
 */
export async function handleAuthRequest(request, env, origin, json, validEmail) {
  let body = {};
  try { body = await request.json(); } catch (e) { /* fall through to invalid */ }
  const email = String(body.email || '').trim().slice(0, 254);
  if (!validEmail(email)) return json({ ok: false, error: 'invalid email' }, 400, origin);

  const key = email.toLowerCase();
  const ip = request.headers.get('cf-connecting-ip') || '';
  const user = await env.DB.prepare(
    'SELECT id, blocked FROM users WHERE email_key = ?').bind(key).first();

  if (user && user.blocked) return json({ ok: true }, 200, origin);

  const live = await env.DB.prepare(
    'SELECT COUNT(*) AS n FROM login_tokens WHERE email_key = ? AND used_at IS NULL AND expires_at > ?',
  ).bind(key, nowIso()).first();
  if (live.n >= MAX_LIVE_LINKS) return json({ ok: true }, 200, origin);

  if (!user) {
    await env.DB.prepare(
      'INSERT INTO users (email, email_key, created_at) VALUES (?, ?, ?)',
    ).bind(email, key, nowIso()).run();
  }

  const token = mintToken();
  await env.DB.prepare(
    'INSERT INTO login_tokens (token_hash, email_key, created_at, expires_at, ip) VALUES (?, ?, ?, ?, ?)',
  ).bind(await sha256(token), key, nowIso(), plusMin(LINK_TTL_MIN), ip).run();

  const base = env.PUBLIC_URL || new URL(request.url).origin;
  await sendMail(env, linkEmail(email, `${base}/auth/verify?token=${token}`));
  return json({ ok: true }, 200, origin);
}

/**
 * Follow the link. Consumes the token, opens a session, records the login, and
 * bounces back to the site with the session token in the URL fragment.
 *
 * The fragment is deliberate: everything after the # is never sent to a server
 * and never lands in a server log or a referrer header. The page reads it,
 * stores it, and strips it from the address bar.
 */
export async function handleAuthVerify(url, request, env) {
  const site = env.SITE_URL || SITE;
  const bounce = (q) => Response.redirect(`${site}/signin.html?${q}`, 302);

  const token = url.searchParams.get('token') || '';
  if (!token) return bounce('error=missing');

  const hash = await sha256(token);
  const row = await env.DB.prepare(
    'SELECT token_hash, email_key, expires_at, used_at FROM login_tokens WHERE token_hash = ?',
  ).bind(hash).first();

  if (!row) return bounce('error=invalid');
  if (row.used_at) return bounce('error=used');
  if (row.expires_at <= nowIso()) return bounce('error=expired');

  // Burn the link first. If anything below fails the link is still spent,
  // which is the safe direction: a second click must never open a session.
  await env.DB.prepare('UPDATE login_tokens SET used_at = ? WHERE token_hash = ?')
    .bind(nowIso(), hash).run();

  const user = await env.DB.prepare(
    'SELECT id, blocked FROM users WHERE email_key = ?').bind(row.email_key).first();
  if (!user) return bounce('error=invalid');
  if (user.blocked) return bounce('error=blocked');

  const ua = (request.headers.get('user-agent') || '').slice(0, 300);
  const country = request.headers.get('cf-ipcountry') || '';
  const session = mintToken();

  await env.DB.batch([
    env.DB.prepare(
      'INSERT INTO sessions (token_hash, user_id, created_at, expires_at, last_seen_at, ua, country)'
      + ' VALUES (?, ?, ?, ?, ?, ?, ?)',
    ).bind(await sha256(session), user.id, nowIso(), plusDays(SESSION_TTL_DAYS),
      nowIso(), ua, country),
    env.DB.prepare(
      'UPDATE users SET verified_at = COALESCE(verified_at, ?), last_login_at = ?,'
      + ' login_count = login_count + 1 WHERE id = ?',
    ).bind(nowIso(), nowIso(), user.id),
    env.DB.prepare(
      'INSERT INTO login_events (user_id, at, ua, country, referrer) VALUES (?, ?, ?, ?, ?)',
    ).bind(user.id, nowIso(), ua, country,
      (request.headers.get('referer') || '').slice(0, 300)),
  ]);

  return Response.redirect(`${site}/signin.html#token=${session}`, 302);
}

/** The session behind an Authorization header, or null. Refreshes last_seen. */
export async function currentUser(request, env) {
  const h = request.headers.get('authorization') || '';
  const token = h.startsWith('Bearer ') ? h.slice(7).trim() : '';
  if (!token) return null;
  const hash = await sha256(token);
  const row = await env.DB.prepare(
    'SELECT s.token_hash, s.expires_at, u.id, u.email, u.role, u.blocked'
    + ' FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token_hash = ?',
  ).bind(hash).first();
  if (!row || row.blocked || row.expires_at <= nowIso()) return null;
  // Written at most once a day so a busy reader does not write on every call.
  await env.DB.prepare(
    "UPDATE sessions SET last_seen_at = ? WHERE token_hash = ? AND last_seen_at < datetime('now','-1 day')",
  ).bind(nowIso(), hash).run();
  return { id: row.id, email: row.email, role: row.role };
}

export async function handleAuthMe(request, env, origin, json) {
  const u = await currentUser(request, env);
  if (!u) return json({ ok: false }, 401, origin);
  return json({ ok: true, email: u.email, role: u.role }, 200, origin);
}

export async function handleAuthLogout(request, env, origin, json) {
  const h = request.headers.get('authorization') || '';
  const token = h.startsWith('Bearer ') ? h.slice(7).trim() : '';
  if (token) {
    await env.DB.prepare('DELETE FROM sessions WHERE token_hash = ?')
      .bind(await sha256(token)).run();
  }
  return json({ ok: true }, 200, origin);
}

/** Who signed up, who actually came back, and when. For the admin page. */
export async function handleAuthUsers(url, env, origin, json, authed) {
  if (!authed(url, env)) return json({ ok: false, error: 'unauthorized' }, 401, origin);
  const d7 = new Date(Date.now() - 7 * 864e5).toISOString();
  const d30 = new Date(Date.now() - 30 * 864e5).toISOString();

  const summary = await env.DB.prepare(
    'SELECT (SELECT COUNT(*) FROM users) AS total,'
    + ' (SELECT COUNT(*) FROM users WHERE verified_at IS NOT NULL) AS verified,'
    + ' (SELECT COUNT(*) FROM users WHERE created_at > ?1) AS new7,'
    + ' (SELECT COUNT(*) FROM users WHERE last_login_at > ?1) AS active7,'
    + ' (SELECT COUNT(*) FROM users WHERE last_login_at > ?2) AS active30,'
    + ' (SELECT COUNT(*) FROM login_events WHERE at > ?1) AS logins7,'
    + ' (SELECT COUNT(*) FROM sessions WHERE expires_at > ?3) AS liveSessions',
  ).bind(d7, d30, nowIso()).first();

  const users = await env.DB.prepare(
    'SELECT u.id, u.email, u.created_at, u.verified_at, u.last_login_at,'
    + ' u.login_count, u.role, u.blocked,'
    + ' (SELECT COUNT(*) FROM sessions s WHERE s.user_id = u.id AND s.expires_at > ?) AS live'
    + ' FROM users u ORDER BY COALESCE(u.last_login_at, u.created_at) DESC LIMIT 200',
  ).bind(nowIso()).all();

  const recent = await env.DB.prepare(
    'SELECT e.at, u.email, e.country FROM login_events e JOIN users u ON u.id = e.user_id'
    + ' ORDER BY e.id DESC LIMIT 25',
  ).all();

  return json({ ok: true, summary, users: users.results, recent: recent.results },
    200, origin);
}

/** Housekeeping: drop spent links and dead sessions. Safe to call often. */
export async function sweep(env) {
  const t = nowIso();
  await env.DB.batch([
    env.DB.prepare('DELETE FROM login_tokens WHERE expires_at <= ?').bind(t),
    env.DB.prepare('DELETE FROM sessions WHERE expires_at <= ?').bind(t),
  ]);
}
