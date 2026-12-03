# SlateSims lead endpoint

A Cloudflare Worker that collects beta signups, replacing Formspree. Formspree's
free tier stops accepting submissions after 50 a month and drops the rest
without telling you; this has no practical cap on Cloudflare's free plan, and
because the data is yours it can be counted, which is what makes the lead total
on the admin page possible.

The D1 database **already exists** and the schema is **already applied**:

    name  slatesims-leads
    id    ee9dac61-52e6-446f-901c-07cf4af275a4

## Deploy (two commands)

    cd worker
    npx wrangler login        # once, opens a browser
    npx wrangler secret put ADMIN_KEY     # paste any long random string
    npx wrangler deploy

The last command prints a URL like

    https://slatesims-leads.<your-subdomain>.workers.dev

Send me that URL and I will point the site at it. Until then the site keeps
using Formspree, so nothing breaks while this sits undeployed.

## Routes

| Route | Purpose |
|---|---|
| `POST /lead` | `{email, source}` from the site. CORS limited to slatesims.com. |
| `GET /count?key=…` | Totals, by source, last 7 days. Admin page header. |
| `GET /leads?key=…&q=&limit=&offset=` | The full list, newest first, searchable by address. This is what makes the admin page the record. |
| `GET /export?key=…` | Every lead as CSV. |

`ADMIN_KEY` guards the two read routes. It is not in this repo and must not go
into `admin.html`, which is a public file — the admin page prompts for it and
keeps it in that browser only.

## Behaviour worth knowing

- **One row per address.** A repeat signup bumps `hits` and `last_seen` instead
  of adding a duplicate, so the total is a subscriber count, not a submission
  count. If the same person arrives from a different part of the site the
  sources are joined, e.g. `NFL+PGA`.
- **Honeypot.** A hidden `company` field; anything that fills it gets a 200 and
  is discarded, so the bot thinks it succeeded and does not retry.
- **Rate limit.** 20 writes per IP per hour.
- **Email validation is loose on purpose.** Over-strict rules reject more real
  addresses than the junk they stop.

## Cost

Free tier: 100,000 requests/day and 5 GB of D1. A signup list will not approach
either.

---

## No more typing addresses anywhere

The admin page IS the list. `/leads` returns every address, newest first, with
a search box over it, so there is nothing to maintain by hand and no
spreadsheet in the loop. Export CSV is there if a copy is wanted for something
else, not because the page depends on one.

Search escapes `%` and `_` before the LIKE, so typing either into the box
matches the literal character instead of silently turning into a wildcard and
returning the wrong rows.

## Bringing the existing list in

Signups currently arrive as Formspree emails and get typed into a spreadsheet
by hand. Deploying the Worker stops new ones needing that, but the old list
would be stranded and there would be two records of who signed up, which is
worse than one. So import it once:

    # export the sheet from Excel as CSV first (File, Save As, CSV UTF-8)
    node worker/import_leads.mjs leads.csv > seed.sql
    npx wrangler d1 execute slatesims-leads --remote --file=seed.sql

It finds the email column by name, or falls back to whichever column actually
holds addresses, so a bare one column sheet with no header works. A date or
source column is used when present. Blank rows, duplicates and anything that
is not an address are skipped and counted.

SAFE TO RUN TWICE. Rows upsert on the lower-cased address, so re-importing a
corrected sheet updates instead of duplicating, and a later live signup keeps
the earliest `first_seen` rather than overwriting the imported history.

After this the Worker is the record and the spreadsheet is a backup. The
Export CSV button on the admin page regenerates it any time.

# Accounts (magic link sign in)

Replaces the old gate, which was one `localStorage` flag and therefore
collected unverified addresses and could be bypassed from devtools. An account
only exists once somebody has clicked a link in their own inbox, which is what
makes "who is logging into the beta" answerable.

Same database, because a lead and a login are the same person at two moments
and keeping them apart would mean reconciling them later.

## Deploy, after the base Worker above is live

Two secrets, one schema file, one deploy. `SITE_URL` and `EMAIL_FROM` are plain
vars in `wrangler.toml` and already set; `PUBLIC_URL` is not needed at all,
because the Worker reads its own address off the incoming request.

    npx wrangler d1 execute slatesims-leads --remote --file=worker/schema_auth.sql
    npx wrangler secret put RESEND_API_KEY
    npx wrangler deploy

(`ADMIN_KEY` is from the base Worker setup above. If it is already set, it
covers the account routes too.)

Then set the Worker URL in two places in the site:

    assets/js/auth.js     var WORKER = '...'
    admin.html            var LEAD_WORKER = '...'

**Until both are set nothing changes.** `auth.js` falls back to the old
localStorage flag, so no one is locked out of a beta whose sign in service is
not running yet.

`EMAIL_FROM` has to be on a domain verified in Resend or the send is rejected.

## Routes

| Route | Purpose |
|---|---|
| `POST /auth/request` | `{email}` and a link goes out. Always answers `{ok:true}` so it cannot be used to test whether an address has an account. |
| `GET /auth/verify?token=…` | Spends the link, opens a session, redirects to `signin.html#token=…` |
| `GET /auth/me` | The current session's user, from an `Authorization: Bearer` header |
| `POST /auth/logout` | Ends the session server side |
| `GET /auth/users?key=…` | Admin page: who signed up, who logs in, how often |

## What is and is not protected

Only SHA-256 hashes of link and session tokens are stored, so a dump of D1
cannot be replayed into anyone's account. Links last 15 minutes, work once, and
are capped at 5 live per address. Sessions last 30 days and can be ended from
the server.

The session token lives in `localStorage` and travels in an `Authorization`
header, because the site and the Worker are different origins and a cookie
would be third party. **The upgrade worth making later** is putting the Worker
on `api.slatesims.com` through a Cloudflare route, which makes the cookie
same-site and lets it be `HttpOnly`, taking the token out of reach of
cross-site scripting. Nothing else in the design has to change for that.

Expired rows are swept by the `scheduled` handler. Add a cron trigger to drive
it; without one nothing breaks, since every read already filters on expiry.

## Tests

    node worker/test/auth.test.mjs

27 checks against a real SQLite database, covering replayed links, expired
links, forged tokens, blocked accounts, the account oracle problem, throttling,
and admin key enforcement.
