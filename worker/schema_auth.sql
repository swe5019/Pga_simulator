-- Accounts for the SlateSims beta: magic link sign in, real sessions, and a
-- record of who actually logged in and when.
--
-- WHY THIS EXISTS. Until now the gate was one localStorage flag, so anyone
-- could type any address or skip the form by setting a key in devtools. That
-- collects submitted emails, not logins, and none of them are verified. These
-- tables make "who is logging into the beta" a question the data can answer.
--
-- Apply with:
--     npx wrangler d1 execute slatesims-leads --remote --file=worker/schema_auth.sql
--
-- The existing `leads` and `rate` tables are untouched. A lead is still a lead,
-- and signing in is a separate thing that can happen later or not at all.

-- One row per verified person.
CREATE TABLE IF NOT EXISTS users (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  email         TEXT NOT NULL,
  email_key     TEXT NOT NULL UNIQUE,     -- lower-cased, matches leads.email_key
  created_at    TEXT NOT NULL,
  verified_at   TEXT,                     -- set the first time a link is used
  last_login_at TEXT,
  login_count   INTEGER NOT NULL DEFAULT 0,
  role          TEXT NOT NULL DEFAULT 'user',   -- 'user' or 'admin'
  blocked       INTEGER NOT NULL DEFAULT 0      -- 1 bars sign in without deleting
);
CREATE INDEX IF NOT EXISTS users_last_login ON users(last_login_at);
CREATE INDEX IF NOT EXISTS users_created ON users(created_at);

-- Magic links. ONLY THE HASH IS STORED, so a dump of this table cannot be
-- replayed into somebody's account. Single use and short lived.
CREATE TABLE IF NOT EXISTS login_tokens (
  token_hash TEXT PRIMARY KEY,
  email_key  TEXT NOT NULL,
  created_at TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  used_at    TEXT,
  ip         TEXT
);
CREATE INDEX IF NOT EXISTS login_tokens_expires ON login_tokens(expires_at);
CREATE INDEX IF NOT EXISTS login_tokens_email ON login_tokens(email_key);

-- Live sessions. Hashed for the same reason as the links above.
CREATE TABLE IF NOT EXISTS sessions (
  token_hash   TEXT PRIMARY KEY,
  user_id      INTEGER NOT NULL,
  created_at   TEXT NOT NULL,
  expires_at   TEXT NOT NULL,
  last_seen_at TEXT NOT NULL,
  ua           TEXT,
  country      TEXT
);
CREATE INDEX IF NOT EXISTS sessions_user ON sessions(user_id);
CREATE INDEX IF NOT EXISTS sessions_expires ON sessions(expires_at);

-- An append only log, because `users.last_login_at` answers "when did they
-- last come back" and this answers "how often, from where, on what". Deleting
-- a session must not erase the fact that the sign in happened.
CREATE TABLE IF NOT EXISTS login_events (
  id       INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id  INTEGER NOT NULL,
  at       TEXT NOT NULL,
  ua       TEXT,
  country  TEXT,
  referrer TEXT
);
CREATE INDEX IF NOT EXISTS login_events_at ON login_events(at);
CREATE INDEX IF NOT EXISTS login_events_user ON login_events(user_id);
