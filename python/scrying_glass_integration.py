"""SG-TODO-045: campaign tokens and the storage of the integration API (Looking Glass).

A campaign token belongs to exactly one campaign and is accepted only by the integration API
(`/api/integration/v1/`), never by the Admin, Client Display or statblock sign-in. Only a SHA-256
hash of the token is stored; the value is shown once. A token works while:

- it is not revoked (revoking deletes it) and not expired;
- its campaign exists (deleting the campaign deletes its tokens);
- its creator still exists and is either a superadmin or the campaign's current owner.

Changing a campaign's owner revokes its tokens (`revoke_campaign`, called by the ownership
reassignment). Tokens live in their own table, so campaign bundles never contain them.

The tables are created on first use, without changing the schema version: they are additions
that older code ignores.
"""
from __future__ import annotations

import hashlib
import json
import logging
import secrets
import time
from collections import deque

LOG = logging.getLogger('scrying_glass.integration')

PREFIX = 'sgc_'
SCOPES = ('read', 'read write')
NAME_LIMIT = 100
TOKENS_PER_CAMPAIGN = 20
EVENT_LIMIT = 1000          # events kept per campaign
EVENT_DAYS = 30             # and for at most this many days
FAILURE_LIMIT = 10          # failed authentications per address ...
FAILURE_WINDOW = 60.0       # ... within this many seconds; then 429 until the window clears
LAST_USE_INTERVAL = 30.0    # last use is written at most this often per token

SCHEMA = (
    """CREATE TABLE IF NOT EXISTS integration_tokens (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 campaign_id INTEGER NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
 name TEXT NOT NULL,
 token_hash TEXT NOT NULL UNIQUE,
 hint TEXT NOT NULL,
 scopes TEXT NOT NULL CHECK(scopes IN ('read','read write')),
 created REAL NOT NULL,
 created_by_user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
 created_by TEXT NOT NULL,
 expires REAL,
 last_used REAL,
 last_address TEXT)""",
    'CREATE INDEX IF NOT EXISTS integration_tokens_campaign ON integration_tokens(campaign_id)',
    """CREATE TABLE IF NOT EXISTS integration_events (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 campaign_id INTEGER NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
 created REAL NOT NULL,
 kind TEXT NOT NULL,
 data TEXT NOT NULL)""",
    'CREATE INDEX IF NOT EXISTS integration_events_campaign ON integration_events(campaign_id,id)',
    """CREATE TABLE IF NOT EXISTS integration_event_floor (
 campaign_id INTEGER PRIMARY KEY REFERENCES campaigns(id) ON DELETE CASCADE,
 pruned_through INTEGER NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS integration_battles (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 campaign_id INTEGER NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
 battle_id TEXT NOT NULL,
 end_entry_id TEXT,
 setup_name TEXT,
 outcome TEXT NOT NULL,
 ended_at TEXT,
 rounds INTEGER,
 foes TEXT NOT NULL,
 UNIQUE(campaign_id,battle_id))""",
    """CREATE TABLE IF NOT EXISTS integration_checkpoints (
 snapshot_id INTEGER PRIMARY KEY REFERENCES encounter_snapshots(id) ON DELETE CASCADE,
 campaign_id INTEGER NOT NULL REFERENCES campaigns(id) ON DELETE CASCADE,
 token_name TEXT NOT NULL,
 request_id TEXT,
 label TEXT NOT NULL,
 note TEXT NOT NULL DEFAULT '',
 UNIQUE(campaign_id,request_id))""",
) + tuple(
    # Setup and campaign changes reach the event feed from every code path (Admin, imports,
    # statblock saves, the integration API) through triggers, in the same transaction.
    f"""CREATE TRIGGER IF NOT EXISTS {name} AFTER {when} BEGIN
 INSERT INTO integration_events(campaign_id,created,kind,data)
 SELECT {campaign},(julianday('now')-2440587.5)*86400.0,'{kind}',{data}
 WHERE EXISTS (SELECT 1 FROM campaigns WHERE id={campaign}){condition}; END"""
    for name, when, campaign, kind, data, condition in (
        ('integration_setup_created', 'INSERT ON battle_setups', 'NEW.campaign_id', 'setup-created',
         "json_object('setup',NEW.name,'setup_id',CAST(NEW.id AS TEXT))", ''),
        ('integration_setup_renamed', 'UPDATE OF name ON battle_setups', 'NEW.campaign_id', 'setup-renamed',
         "json_object('old_name',OLD.name,'new_name',NEW.name,'setup_id',CAST(NEW.id AS TEXT))",
         ' AND OLD.campaign_id=NEW.campaign_id AND OLD.name<>NEW.name'),
        ('integration_setup_moved_out', 'UPDATE OF campaign_id ON battle_setups', 'OLD.campaign_id', 'setup-deleted',
         "json_object('setup',OLD.name,'setup_id',CAST(OLD.id AS TEXT),'moved',json('true'))",
         ' AND OLD.campaign_id<>NEW.campaign_id'),
        ('integration_setup_moved_in', 'UPDATE OF campaign_id ON battle_setups', 'NEW.campaign_id', 'setup-created',
         "json_object('setup',NEW.name,'setup_id',CAST(NEW.id AS TEXT),'moved',json('true'))",
         ' AND OLD.campaign_id<>NEW.campaign_id'),
        ('integration_setup_deleted', 'DELETE ON battle_setups', 'OLD.campaign_id', 'setup-deleted',
         "json_object('setup',OLD.name,'setup_id',CAST(OLD.id AS TEXT))", ''),
        ('integration_campaign_renamed', 'UPDATE OF name ON campaigns', 'NEW.id', 'campaign-renamed',
         "json_object('old_name',OLD.name,'new_name',NEW.name)", ' AND OLD.name<>NEW.name'),
    )
)


def ensure_schema(storage):
    """Create the integration tables and triggers when missing (idempotent).

    Checked every time (one lookup): a creation inside a transaction that is rolled back must not be
    remembered.
    """
    connection = getattr(storage, 'connection', None)
    if connection is None:
        return
    if connection.execute("SELECT COUNT(*) FROM sqlite_master WHERE name IN "
                          "('integration_tokens','integration_campaign_renamed')").fetchone()[0] == 2:
        return
    with storage.transaction():
        for statement in SCHEMA:
            connection.execute(statement)


def _db(context):
    ensure_schema(context.STORAGE)
    return context.STORAGE.connection


def hash_token(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def new_token_value():
    """`sgc_` and 43 URL-safe characters (256 random bits): recognisable and unguessable."""
    return PREFIX + secrets.token_urlsafe(32)


def iso(moment):
    if moment is None:
        return None
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(moment))


# ---------------------------------------------------------------- tokens (Admin management)

def _validate(name, scopes, expires, now):
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= NAME_LIMIT:
        raise ValueError(f'Token name must be 1-{NAME_LIMIT} characters')
    if any(ord(char) < 32 or ord(char) == 127 for char in name):
        raise ValueError('Token name cannot contain control characters')
    if scopes not in SCOPES:
        raise ValueError("Permission must be 'read' or 'read write'")
    if expires is not None:
        if type(expires) not in (int, float) or expires != expires:
            raise ValueError('Expiry must be a time or empty')
        if expires <= now:
            raise ValueError('Expiry must be in the future')
    return name.strip()


def _public(row):
    return {
        'id': str(row['id']), 'campaign_id': str(row['campaign_id']), 'name': row['name'],
        'scopes': row['scopes'].split(), 'hint': row['hint'],
        'created_at': iso(row['created']), 'created_by': row['created_by'],
        'expires_at': iso(row['expires']), 'last_used_at': iso(row['last_used']),
        'last_address': row['last_address'],
    }


def list_tokens(context, campaign_id):
    rows = _db(context).execute('SELECT * FROM integration_tokens WHERE campaign_id=? ORDER BY created DESC,id DESC',
                                (int(campaign_id),)).fetchall()
    return [_public(row) for row in rows]


def create_token(context, campaign_id, user, body, *, now=None):
    """Create a token for the campaign; returns its public record plus the value (shown once)."""
    now = time.time() if now is None else now
    if not isinstance(body, dict) or set(body) - {'name', 'scopes', 'expires_at'}:
        raise ValueError('Expected name, scopes and an optional expires_at')
    expires = parse_time(body.get('expires_at'))
    name = _validate(body.get('name'), body.get('scopes'), expires, now)
    db = _db(context)
    count = db.execute('SELECT COUNT(*) FROM integration_tokens WHERE campaign_id=?', (int(campaign_id),)).fetchone()[0]
    if count >= TOKENS_PER_CAMPAIGN:
        raise ValueError(f'A campaign can have at most {TOKENS_PER_CAMPAIGN} tokens; revoke one first')
    value = new_token_value()
    ident = db.execute(
        'INSERT INTO integration_tokens(campaign_id,name,token_hash,hint,scopes,created,created_by_user_id,created_by,expires)'
        ' VALUES (?,?,?,?,?,?,?,?,?)',
        (int(campaign_id), name, hash_token(value), value[-4:], body['scopes'], now,
         int(user['id']) if user and user.get('id') is not None else None,
         user['username'] if user else 'unknown', expires)).lastrowid
    row = db.execute('SELECT * FROM integration_tokens WHERE id=?', (ident,)).fetchone()
    LOG.info('Integration token %s (%s) created for campaign %s by %s', ident, name, campaign_id,
             user['username'] if user else 'unknown')
    return {**_public(row), 'token': value}


def _token_row(context, campaign_id, token_id):
    if not isinstance(token_id, str) or not token_id.isascii() or not token_id.isdecimal() or len(token_id) > 19:
        return None
    return _db(context).execute('SELECT * FROM integration_tokens WHERE id=? AND campaign_id=?',
                                (int(token_id), int(campaign_id))).fetchone()


def revoke_token(context, campaign_id, token_id, user=None):
    row = _token_row(context, campaign_id, token_id)
    if row is None:
        return False
    _db(context).execute('DELETE FROM integration_tokens WHERE id=?', (row['id'],))
    LOG.info('Integration token %s (%s) of campaign %s revoked by %s', row['id'], row['name'], campaign_id,
             user['username'] if user else 'system')
    return True


def rotate_token(context, campaign_id, token_id, user, *, now=None):
    """Replace one token: same name, permission and expiry, a new value; the old value stops."""
    now = time.time() if now is None else now
    row = _token_row(context, campaign_id, token_id)
    if row is None:
        return None
    if row['expires'] is not None and row['expires'] <= now:
        raise ValueError('This token has expired; create a new one instead')
    _db(context).execute('DELETE FROM integration_tokens WHERE id=?', (row['id'],))
    created = create_token(context, campaign_id, user, {
        'name': row['name'], 'scopes': row['scopes'], 'expires_at': iso(row['expires'])}, now=now)
    LOG.info('Integration token %s (%s) of campaign %s rotated to %s', row['id'], row['name'], campaign_id,
             created['id'])
    return created


def revoke_campaign(context, campaign_id, reason):
    """Revoke every token of a campaign (owner change)."""
    db = _db(context)
    count = db.execute('DELETE FROM integration_tokens WHERE campaign_id=?', (int(campaign_id),)).rowcount
    if count:
        LOG.info('%s integration token(s) of campaign %s revoked: %s', count, campaign_id, reason)
    return count


def parse_time(value):
    """None, or an ISO 8601 time (date or date and time, `Z` or an offset) as epoch seconds."""
    if value is None or value == '':
        return None
    if not isinstance(value, str) or len(value) > 40:
        raise ValueError('Expiry must be an ISO 8601 date or time')
    from datetime import datetime, timezone
    try:
        moment = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError as exc:
        raise ValueError('Expiry must be an ISO 8601 date or time') from exc
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc) if 'T' not in value else moment.astimezone()
    return moment.timestamp()


# ---------------------------------------------------------------- authentication

class Failures:
    """Failed authentications per remote address, in memory."""

    def __init__(self):
        self.seen = {}

    def blocked(self, address, now, limit=FAILURE_LIMIT):
        attempts = self.seen.get(address)
        if not attempts:
            return False
        while attempts and attempts[0] <= now - FAILURE_WINDOW:
            attempts.popleft()
        if not attempts:
            del self.seen[address]
            return False
        return len(attempts) >= limit

    def record(self, address, now):
        if len(self.seen) > 10000:  # bounded memory under a flood of addresses
            self.seen.clear()
        self.seen.setdefault(address, deque()).append(now)


def failure_limit(context):
    """`security.integration_failure_limit` in the configuration (failed attempts per minute), default 10."""
    value = (getattr(context, 'CONFIG', None) or {}).get('security', {}).get('integration_failure_limit')
    return value if type(value) is int and value >= 1 else FAILURE_LIMIT


def failures(context):
    value = getattr(context, '_integration_failures', None)
    if value is None:
        value = context._integration_failures = Failures()
    return value


class AuthError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status, self.code, self.message = status, code, message


def _creator_ok(db, row):
    if row['created_by_user_id'] is None:
        return False
    user = db.execute('SELECT id,username,role FROM users WHERE id=?', (row['created_by_user_id'],)).fetchone()
    if user is None:
        return None
    if user['role'] == 'superadmin':
        return dict(user)
    if user['role'] != 'admin':
        return None
    owner = db.execute('SELECT owner_user_id FROM campaign_owners WHERE campaign_id=?', (row['campaign_id'],)).fetchone()
    return dict(user) if owner is not None and owner[0] == user['id'] else None


def authenticate(context, header, address, *, now=None):
    """The token record for an `Authorization` header, or AuthError (401/429)."""
    now = time.time() if now is None else now
    address = address or 'unknown'
    tracker = failures(context)
    if tracker.blocked(address, now, failure_limit(context)):
        raise AuthError(429, 'rate_limited', 'Too many failed attempts with a campaign token from this address; '
                                             'wait a minute and try again.')

    def fail(message, detail):
        tracker.record(address, now)
        LOG.warning('Integration authentication failed from %s: %s', address, detail)
        return AuthError(401, 'unauthorized', message)

    if not isinstance(header, str) or not header.strip():
        raise fail('A campaign token is required: send it as "Authorization: Bearer <token>".', 'no token')
    scheme, _, value = header.strip().partition(' ')
    value = value.strip()
    if scheme.lower() != 'bearer' or not value:
        raise fail('Send the campaign token as "Authorization: Bearer <token>".', 'not a bearer token')
    if not value.startswith(PREFIX) or len(value) > 200:
        raise fail('This is not a Scrying Glass campaign token (they start with "sgc_").', 'wrong format')
    db = _db(context)
    row = db.execute('SELECT * FROM integration_tokens WHERE token_hash=?', (hash_token(value),)).fetchone()
    if row is None:
        raise fail('This campaign token is unknown or was revoked. Create a new token in Scrying Glass.',
                   'unknown token')
    if row['expires'] is not None and row['expires'] <= now:
        raise fail(f'This campaign token ({row["name"]}) expired on {iso(row["expires"])}. '
                   'Create a new token in Scrying Glass.', f'token {row["id"]} ({row["name"]}) expired')
    creator = _creator_ok(db, row)
    if not creator:
        raise fail(f'This campaign token ({row["name"]}) no longer works: the account that created it is no '
                   "longer this campaign's owner. Ask the owner for a new token.",
                   f'token {row["id"]} ({row["name"]}) creator not allowed')
    if row['last_used'] is None or now - row['last_used'] >= LAST_USE_INTERVAL or row['last_address'] != address:
        db.execute('UPDATE integration_tokens SET last_used=?,last_address=? WHERE id=?', (now, address, row['id']))
    return {'id': row['id'], 'name': row['name'], 'campaign_id': str(row['campaign_id']),
            'scopes': row['scopes'].split(), 'expires': row['expires'], 'user': creator}


# ---------------------------------------------------------------- events

EVENT_KINDS = ('battle-started', 'battle-ended', 'setup-created', 'setup-renamed', 'setup-deleted',
               'campaign-renamed', 'checkpoint-restored', 'history-changed')


def record_event(context, campaign_id, kind, data=None, *, now=None):
    """Append one event for a campaign and keep the feed within its limits. Never raises."""
    if kind not in EVENT_KINDS:
        raise ValueError(kind)
    try:
        now = time.time() if now is None else now
        db = _db(context)
        campaign = int(campaign_id)
        if db.execute('SELECT 1 FROM campaigns WHERE id=?', (campaign,)).fetchone() is None:
            return None
        ident = db.execute('INSERT INTO integration_events(campaign_id,created,kind,data) VALUES (?,?,?,?)',
                           (campaign, now, kind, json.dumps(data or {}, ensure_ascii=False))).lastrowid
        prune(db, campaign, now)
        return ident
    except Exception:  # an event must never break the action that caused it
        LOG.exception('Could not record integration event %s for campaign %s', kind, campaign_id)
        return None


def prune(db, campaign, now):
    """Keep the newest EVENT_LIMIT events of a campaign, none older than EVENT_DAYS days."""
    cutoff = db.execute('SELECT id FROM integration_events WHERE campaign_id=? ORDER BY id DESC LIMIT 1 OFFSET ?',
                        (campaign, EVENT_LIMIT)).fetchone()
    old = db.execute('SELECT MAX(id) FROM integration_events WHERE campaign_id=? AND created<?',
                     (campaign, now - EVENT_DAYS * 86400)).fetchone()[0]
    floor = max(cutoff[0] if cutoff else 0, old or 0)
    if floor:
        db.execute('DELETE FROM integration_events WHERE campaign_id=? AND id<=?', (campaign, floor))
        db.execute('INSERT INTO integration_event_floor(campaign_id,pruned_through) VALUES (?,?) '
                   'ON CONFLICT(campaign_id) DO UPDATE SET pruned_through=MAX(pruned_through,excluded.pruned_through)',
                   (campaign, floor))


def events_after(context, campaign_id, after, limit, *, now=None):
    """(events, next cursor) after a cursor; None as cursor gives no events and the current head.

    Raises LookupError when events after the cursor were already removed (the caller answers 410).
    """
    db = _db(context)
    campaign = int(campaign_id)
    prune(db, campaign, time.time() if now is None else now)
    head = db.execute('SELECT MAX(id) FROM integration_events WHERE campaign_id=?', (campaign,)).fetchone()[0]
    floor_row = db.execute('SELECT pruned_through FROM integration_event_floor WHERE campaign_id=?',
                           (campaign,)).fetchone()
    floor = floor_row[0] if floor_row else 0
    head = max(head or 0, floor)
    if after is None:
        return [], str(head)
    if after < floor:
        raise LookupError('Events after this cursor are no longer kept')
    rows = db.execute('SELECT * FROM integration_events WHERE campaign_id=? AND id>? ORDER BY id LIMIT ?',
                      (campaign, after, limit)).fetchall()
    events = [{'cursor': str(row['id']), 'type': row['kind'], 'at': iso(row['created']),
               **json.loads(row['data'])} for row in rows]
    return events, (events[-1]['cursor'] if events else str(max(after, 0) if after <= head else head))


def event_for_current_campaign(context, kind, data=None):
    """Record an event for the active campaign, if there is one."""
    try:
        campaign = context.active_campaign()
    except Exception:
        return None
    return record_event(context, campaign, kind, data)
