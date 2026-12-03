/* ============================================================
 * auth.js — the browser half of SlateSims accounts.
 *
 * WHAT CHANGED AND WHY. The old gate was one localStorage flag, so the answer
 * to "who is in the beta" was "anyone who typed anything, plus anyone who
 * opened devtools". This replaces it with a verified account: a link to a real
 * inbox, a session the worker issued, and a login the worker recorded.
 *
 * WHERE THE TOKEN LIVES. localStorage, sent as an Authorization header. It is
 * not an HTTP-only cookie because the site and the worker are different
 * origins, which would make it a third party cookie, and those are being
 * removed by browsers. The cost of localStorage is that cross-site scripting
 * could read it, so this file never writes untrusted text into the page with
 * innerHTML and neither should its callers. Moving the worker to
 * api.slatesims.com later makes a same-site HTTP-only cookie possible, which
 * is strictly better; worker/README.md records that.
 *
 * FAILS OPEN WHILE WORKER IS EMPTY. With no worker URL set, isSignedIn()
 * falls back to the old localStorage flag, so the site keeps working exactly
 * as it does today and nobody is locked out of a beta that has no sign in
 * service yet. Fill WORKER in and the real gate takes over.
 * ============================================================ */
window.SlateAuth = (function () {
  /* Set this to the workers.dev URL that `wrangler deploy` prints, with no
   * trailing slash. Empty means accounts are not live yet. */
  var WORKER = '';

  var TOKEN_KEY = 'slatesims_session';
  var LEGACY_KEY = 'slatesims_access_granted';
  var cached = null;          // the /auth/me answer for this page load

  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } }
  function del(k) { try { localStorage.removeItem(k); } catch (e) { /* private mode */ } }

  function token() { return get(TOKEN_KEY); }
  function live() { return !!WORKER; }

  /** Ask the worker to email a sign in link. Resolves true if it accepted. */
  function requestLink(email, source) {
    if (!live()) return Promise.resolve(false);
    return fetch(WORKER + '/auth/request', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: email, source: source || 'signin' })
    }).then(function (r) { return r.ok; }).catch(function () { return false; });
  }

  /**
   * Pick the session token out of the URL fragment after following the email
   * link, then scrub it from the address bar with replaceState so the token is
   * not in history, not in a screenshot, and not in a URL somebody pastes.
   */
  function consumeFragment() {
    var m = /[#&]token=([^&]+)/.exec(location.hash || '');
    if (!m) return Promise.resolve(false);
    set(TOKEN_KEY, decodeURIComponent(m[1]));
    set(LEGACY_KEY, '1');   // keeps pages that still read the old flag working
    history.replaceState(null, '', location.pathname + location.search);
    cached = null;
    return me().then(function (u) { return !!u; });
  }

  /** The signed in user, or null. Cached for the page load. */
  function me() {
    if (!live() || !token()) return Promise.resolve(null);
    if (cached !== null) return Promise.resolve(cached);
    return fetch(WORKER + '/auth/me', {
      headers: { Authorization: 'Bearer ' + token() }
    }).then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) {
        // A rejected token is a dead token: clear it so the next page does not
        // keep asking, and so the UI shows signed out rather than half in.
        if (!j || !j.ok) { del(TOKEN_KEY); cached = null; return null; }
        cached = { email: j.email, role: j.role };
        return cached;
      }).catch(function () { return null; });
  }

  function logout() {
    var t = token();
    del(TOKEN_KEY);
    del(LEGACY_KEY);
    cached = null;
    if (!live() || !t) return Promise.resolve(true);
    return fetch(WORKER + '/auth/logout', {
      method: 'POST', headers: { Authorization: 'Bearer ' + t }
    }).then(function () { return true; }).catch(function () { return true; });
  }

  /**
   * Synchronous best guess, for code that has to decide before a round trip.
   * Holding a token is not proof it is still valid, so anything that matters
   * should await me() as well.
   */
  function isSignedIn() {
    if (!live()) return !!get(LEGACY_KEY);   // pre-accounts behaviour
    return !!token();
  }

  /**
   * Send an unsigned visitor to the sign in page, remembering where they were
   * so they land back there rather than on the home page.
   */
  function requireSignIn(next) {
    try {
      sessionStorage.setItem('slatesims_after_login',
        next || (location.pathname.replace(/^\//, '') + location.search));
    } catch (e) { /* private mode */ }
    location.href = 'signin.html';
  }

  return {
    requestLink: requestLink,
    consumeFragment: consumeFragment,
    me: me,
    logout: logout,
    isSignedIn: isSignedIn,
    requireSignIn: requireSignIn,
    live: live
  };
}());
