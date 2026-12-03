/**
 * End to end test of the magic link flow, against a real SQLite database
 * standing in for D1 and a stubbed mailer.
 *
 * Run: node worker/test/auth.test.mjs
 *
 * The point of this file is the security properties, not the happy path. A
 * sign in system that only works when used correctly is not a sign in system,
 * so the cases that must FAIL are tested at least as hard as the one that
 * must succeed: replayed links, expired links, forged tokens, blocked users,
 * and whether a database dump could be replayed into somebody's account.
 */
import { DatabaseSync } from 'node:sqlite';
import { readFileSync } from 'node:fs';
import {
  handleAuthRequest, handleAuthVerify, handleAuthMe, handleAuthLogout,
  handleAuthUsers, sweep, LINK_TTL_MIN,
} from '../src/auth.js';

let pass = 0; const fails = [];
const ok = (cond, msg) => {
  console.log(`   ${cond ? 'ok  ' : 'FAIL'} ${msg}`);
  if (cond) pass++; else fails.push(msg);
};

/* ---- a D1 shaped wrapper over node:sqlite ---- */
function makeDb() {
  const db = new DatabaseSync(':memory:');
  for (const f of ['worker/schema.sql', 'worker/schema_auth.sql']) {
    db.exec(readFileSync(f, 'utf8'));
  }
  const prepare = (sql) => {
    // node:sqlite wants ?N or ?; the worker uses both styles.
    const stmt = db.prepare(sql);
    let bound = [];
    const api = {
      bind: (...a) => { bound = a.map((v) => (v === undefined ? null : v)); return api; },
      first: async () => stmt.get(...bound) ?? null,
      all: async () => ({ results: stmt.all(...bound) }),
      run: async () => { stmt.run(...bound); return { success: true }; },
    };
    return api;
  };
  return { prepare, batch: async (stmts) => { for (const s of stmts) await s.run(); } };
}

const sent = [];
const env = () => ({
  DB: makeDb(),
  ADMIN_KEY: 'secret-admin-key',
  SITE_URL: 'https://slatesims.com',
  PUBLIC_URL: 'https://w.example.workers.dev',
  // no RESEND_API_KEY, so auth.js logs instead of sending; captured below
});

const json = (obj, status, _origin) =>
  new Response(JSON.stringify(obj), { status, headers: { 'Content-Type': 'application/json' } });
const validEmail = (e) => /^[^@\s]+@[^@\s.]+\.[^@\s]+$/.test(e);

const post = (body, hdrs = {}) => new Request('https://w.example.workers.dev/auth/request', {
  method: 'POST', headers: { 'Content-Type': 'application/json', ...hdrs },
  body: JSON.stringify(body),
});

// auth.js logs the dev email through console.log; capture the link from it.
const origLog = console.log;
function captureLinks(fn) {
  sent.length = 0;
  console.log = (...a) => { sent.push(a.join(' ')); };
  return fn().finally(() => { console.log = origLog; });
}
const lastToken = () => {
  const m = /token=([A-Za-z0-9_-]+)/.exec(sent.join('\n'));
  return m ? m[1] : null;
};

async function main() {
  console.log('a new address gets an account and a link');
  let e = env();
  await captureLinks(() => handleAuthRequest(post({ email: 'New@User.com' }), e, '', json, validEmail));
  const tok = lastToken();
  ok(!!tok, `a link token was emailed (${tok ? tok.slice(0, 10) + '...' : 'none'})`);
  let u = await e.DB.prepare('SELECT email, email_key, verified_at FROM users').bind().first();
  ok(u && u.email === 'New@User.com' && u.email_key === 'new@user.com',
    'the address is stored as typed, and lower cased for matching');
  ok(u.verified_at === null, 'not verified until the link is actually used');

  console.log('\nonly the HASH of the link is stored, so a database dump is not a key');
  const stored = await e.DB.prepare('SELECT token_hash FROM login_tokens').bind().first();
  ok(stored.token_hash !== tok && /^[0-9a-f]{64}$/.test(stored.token_hash),
    'login_tokens holds a sha256, not the token itself');

  console.log('\nfollowing the link signs you in');
  let res = await handleAuthVerify(new URL(`https://w/auth/verify?token=${tok}`),
    new Request('https://w/auth/verify', { headers: { 'user-agent': 'test' } }), e);
  ok(res.status === 302, `redirects (${res.status})`);
  const loc = res.headers.get('location') || '';
  const sess = (/#token=([A-Za-z0-9_-]+)/.exec(loc) || [])[1];
  ok(!!sess, 'the session token comes back in the URL FRAGMENT, which never reaches a server');
  u = await e.DB.prepare('SELECT verified_at, last_login_at, login_count FROM users').bind().first();
  ok(u.verified_at && u.login_count === 1, `verified and counted (login_count ${u.login_count})`);
  const ev = await e.DB.prepare('SELECT COUNT(*) AS n FROM login_events').bind().first();
  ok(ev.n === 1, 'the login is recorded in login_events');

  console.log('\nthe session identifies the user');
  const authReq = (t) => new Request('https://w/auth/me', { headers: { Authorization: `Bearer ${t}` } });
  let me = await (await handleAuthMe(authReq(sess), e, '', json)).json();
  ok(me.ok && me.email === 'New@User.com', `/auth/me returns ${me.email}`);

  console.log('\nTHE LINK IS SINGLE USE');
  res = await handleAuthVerify(new URL(`https://w/auth/verify?token=${tok}`),
    new Request('https://w/auth/verify'), e);
  ok((res.headers.get('location') || '').includes('error=used'),
    'a second click is refused, not silently re-issued');

  console.log('\nforged and expired tokens are refused');
  res = await handleAuthVerify(new URL('https://w/auth/verify?token=not-a-real-token'),
    new Request('https://w/auth/verify'), e);
  ok((res.headers.get('location') || '').includes('error=invalid'), 'a made up token is invalid');
  me = await handleAuthMe(authReq('made-up-session'), e, '', json);
  ok(me.status === 401, 'a made up session token is a 401');
  me = await handleAuthMe(new Request('https://w/auth/me'), e, '', json);
  ok(me.status === 401, 'no Authorization header is a 401');

  e = env();
  await captureLinks(() => handleAuthRequest(post({ email: 'old@user.com' }), e, '', json, validEmail));
  const oldTok = lastToken();
  await e.DB.prepare('UPDATE login_tokens SET expires_at = ?')
    .bind('2000-01-01T00:00:00.000Z').run();
  res = await handleAuthVerify(new URL(`https://w/auth/verify?token=${oldTok}`),
    new Request('https://w/auth/verify'), e);
  ok((res.headers.get('location') || '').includes('error=expired'),
    `a link older than ${LINK_TTL_MIN} minutes is refused`);

  console.log('\nsigning out ends the session server side, not just in the browser');
  e = env();
  await captureLinks(() => handleAuthRequest(post({ email: 'a@b.com' }), e, '', json, validEmail));
  res = await handleAuthVerify(new URL(`https://w/auth/verify?token=${lastToken()}`),
    new Request('https://w/auth/verify'), e);
  const s2 = (/#token=([A-Za-z0-9_-]+)/.exec(res.headers.get('location')) || [])[1];
  await handleAuthLogout(new Request('https://w/auth/logout', {
    method: 'POST', headers: { Authorization: `Bearer ${s2}` },
  }), e, '', json);
  ok((await handleAuthMe(authReq(s2), e, '', json)).status === 401,
    'the token stops working everywhere, so a stolen copy dies too');

  console.log('\na blocked account cannot get in, and is not told so');
  e = env();
  await captureLinks(() => handleAuthRequest(post({ email: 'bad@actor.com' }), e, '', json, validEmail));
  await e.DB.prepare('UPDATE users SET blocked = 1').bind().run();
  let r = await (await captureLinks(() =>
    handleAuthRequest(post({ email: 'bad@actor.com' }), e, '', json, validEmail))).json();
  ok(r.ok === true, 'the request still answers ok, so the endpoint is not an account oracle');
  ok(!lastToken(), 'but no new link is sent');

  console.log('\nthe request endpoint never reveals whether an address exists');
  e = env();
  const unknown = await (await handleAuthRequest(post({ email: 'nobody@nowhere.com' }), e, '', json, validEmail)).json();
  await captureLinks(() => handleAuthRequest(post({ email: 'known@user.com' }), e, '', json, validEmail));
  const known = await (await handleAuthRequest(post({ email: 'known@user.com' }), e, '', json, validEmail)).json();
  ok(JSON.stringify(unknown) === JSON.stringify(known),
    `identical answers for known and unknown addresses: ${JSON.stringify(known)}`);

  console.log('\nlink requests are throttled per address');
  e = env();
  for (let i = 0; i < 8; i++) {
    await captureLinks(() => handleAuthRequest(post({ email: 'spam@me.com' }), e, '', json, validEmail));
  }
  const n = await e.DB.prepare('SELECT COUNT(*) AS n FROM login_tokens').bind().first();
  ok(n.n <= 5, `at most 5 live links per address, got ${n.n}`);

  console.log('\nbad input is rejected');
  e = env();
  ok((await handleAuthRequest(post({ email: 'not-an-email' }), e, '', json, validEmail)).status === 400,
    'a malformed address is a 400');
  const noBody = new Request('https://w/auth/request', { method: 'POST', body: 'xxx' });
  ok((await handleAuthRequest(noBody, e, '', json, validEmail)).status === 400,
    'a body that is not JSON is a 400 rather than a crash');

  console.log('\nthe admin view needs the key, and reports what you asked for');
  e = env();
  await captureLinks(() => handleAuthRequest(post({ email: 'watcher@x.com' }), e, '', json, validEmail));
  await handleAuthVerify(new URL(`https://w/auth/verify?token=${lastToken()}`),
    new Request('https://w/auth/verify', { headers: { 'user-agent': 'Firefox' } }), e);
  const authed = (url, en) => en.ADMIN_KEY && url.searchParams.get('key') === en.ADMIN_KEY;
  ok((await handleAuthUsers(new URL('https://w/auth/users'), e, '', json, authed)).status === 401,
    'no key is a 401');
  ok((await handleAuthUsers(new URL('https://w/auth/users?key=wrong'), e, '', json, authed)).status === 401,
    'a wrong key is a 401');
  const adm = await (await handleAuthUsers(
    new URL('https://w/auth/users?key=secret-admin-key'), e, '', json, authed)).json();
  ok(adm.ok && adm.summary.total === 1 && adm.summary.verified === 1,
    `summary: ${adm.summary.total} user, ${adm.summary.verified} verified, `
    + `${adm.summary.logins7} login in 7 days`);
  ok(adm.users[0].email === 'watcher@x.com' && adm.users[0].login_count === 1,
    'the user row carries email and login count');
  ok(adm.recent.length === 1 && adm.recent[0].email === 'watcher@x.com',
    'recent logins list who and when');

  console.log('\nhousekeeping drops spent rows without touching live ones');
  await e.DB.prepare("INSERT INTO sessions (token_hash,user_id,created_at,expires_at,last_seen_at)"
    + " VALUES ('dead',1,'2000-01-01','2000-01-02','2000-01-01')").bind().run();
  await sweep(e);
  const left = await e.DB.prepare('SELECT COUNT(*) AS n FROM sessions').bind().first();
  ok(left.n === 1, `expired session swept, live one kept (${left.n} left)`);

  console.log();
  if (fails.length) {
    console.log(`${fails.length} check(s) FAILED`);
    fails.forEach((f) => console.log(`   - ${f}`));
    process.exit(1);
  }
  console.log(`all ${pass} checks passed`);
}

main().catch((e) => { console.error(e); process.exit(1); });
