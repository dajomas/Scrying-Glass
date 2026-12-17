"""SG-TODO-045: the integration API for Looking Glass, `/api/integration/v1/` on the Admin listener.

Server-to-server: JSON in and out, `Authorization: Bearer <campaign token>`, no cookies, no CSRF
or origin check, no redirects. Errors are `{"error": code, "message": text}` with the matching
status. Every path with `{campaign_id}` answers 404 for any campaign other than the token's own,
exactly as for one that does not exist.

Reads run under the operation lock like the Admin's GET routes; checkpoint saves and restores
run through the same transactional wrapper as the Admin's, so they share its locks, undo
tracking and broadcasts. Nothing here changes the active campaign, loads a setup, starts or ends
a battle or changes a display, except an explicitly confirmed checkpoint restore.
"""
from __future__ import annotations

import hashlib
import json
import logging
import time

from .scrying_glass_integration import AuthError, authenticate, iso, record_event, ensure_schema

LOG = logging.getLogger('scrying_glass.integration')
VERSION = 'v1'
BASE = '/api/integration/v1'
MAX_BODY = 16 * 1024
MAX_MONSTERS = 2000
HISTORY_LIMIT = 50
EVENT_PAGE = 200

STATUS_CODES = {400: 'bad_request', 401: 'unauthorized', 403: 'forbidden', 404: 'not_found',
                405: 'method_not_allowed', 409: 'conflict', 410: 'gone', 413: 'too_large',
                422: 'invalid', 429: 'rate_limited', 500: 'server_error'}


class APIError(Exception):
    def __init__(self, status, message, code=None):
        super().__init__(message)
        self.status, self.message, self.code = status, message, code or STATUS_CODES.get(status, 'error')


NOT_FOUND = 'Campaign not found.'
NOT_ACTIVE = ('This campaign is not the active campaign in Scrying Glass. Switch to it in Scrying '
              'Glass first; checkpoints are saved from and restored into the active campaign.')


def _json(status, payload, headers=None):
    from fastapi.responses import JSONResponse
    response = JSONResponse(payload, status_code=status, headers=headers)
    response.headers['Cache-Control'] = 'no-store'
    return response


def _error(status, code, message):
    headers = {'WWW-Authenticate': 'Bearer'} if status == 401 else None
    return _json(status, {'error': code, 'message': message}, headers)


def _campaign_param(value):
    if not isinstance(value, str) or not value.isascii() or not value.isdecimal() or len(value) > 19:
        return None
    number = int(value)
    return str(number) if 0 < number <= 2 ** 63 - 1 else None


class Call:
    """One authenticated request: the token, its campaign and the server context."""

    def __init__(self, context, request, campaign_id, scope):
        self.context, self.request = context, request
        address = request.client.host if getattr(request, 'client', None) else None
        try:
            self.token = authenticate(context, request.headers.get('authorization'), address)
        except AuthError as exc:
            raise APIError(exc.status, exc.message, exc.code) from exc
        self.campaign = self.token['campaign_id']
        if campaign_id is not None and _campaign_param(campaign_id) != self.campaign:
            raise APIError(404, NOT_FOUND)
        if not self.context.STORAGE.campaign_exists(self.campaign):
            raise APIError(404, NOT_FOUND)
        if scope == 'write' and 'write' not in self.token['scopes']:
            raise APIError(403, f'This campaign token ({self.token["name"]}) is read-only. Create a token with '
                                'read-and-write permission in Scrying Glass for this action.')

    def active(self):
        try:
            return str(self.context.active_campaign()) == self.campaign
        except Exception:
            return False

    def actor(self):
        """Act as the token's creator for the ownership checks of reused Admin code."""
        from .scrying_glass_campaign_ownership import _ACTOR
        return _Actor(_ACTOR, (self.context, self.token['user']))

    def log(self, action, detail=''):
        LOG.info('Integration %s by token %s (%s), campaign %s%s', action, self.token['id'], self.token['name'],
                 self.campaign, f': {detail}' if detail else '')


class _Actor:
    def __init__(self, var, value):
        self.var, self.value, self.reset = var, value, None

    def __enter__(self):
        self.reset = self.var.set(self.value)

    def __exit__(self, *exc):
        self.var.reset(self.reset)


async def _body(request):
    raw = await request.body()
    if len(raw) > MAX_BODY:
        raise APIError(413, f'The request body is larger than {MAX_BODY // 1024} KiB.')
    if not raw.strip():
        return {}
    try:
        value = json.loads(raw)
    except (ValueError, UnicodeDecodeError) as exc:
        raise APIError(400, 'The request body must be JSON.') from exc
    if not isinstance(value, dict):
        raise APIError(400, 'The request body must be a JSON object.')
    return value


# ---------------------------------------------------------------- data

def setup_rows(context, campaign):
    from .scrying_glass_setup_display_names import display_names
    typed = display_names(context.STORAGE, campaign)
    rows = context.STORAGE.connection.execute('SELECT id,name,updated_at FROM battle_setups WHERE campaign_id=?',
                                              (int(campaign),)).fetchall()
    return sorted(({'id': str(row['id']), 'name': row['name'], 'display_name': typed.get(row['name'], row['name'])}
                   for row in rows), key=lambda x: x['name'].casefold())


def campaign_name(context, campaign):
    row = context.STORAGE.connection.execute('SELECT name FROM campaigns WHERE id=?', (int(campaign),)).fetchone()
    return row['name'] if row else None


def active_setup_name(call):
    if not call.active():
        return None
    reference = call.context.active_setup_reference()
    if reference and str(reference.get('campaign_id')) == call.campaign:
        return reference.get('name')
    return None


def battle_running(call):
    if not call.active():
        return False
    value = call.context.STATE.get('battle_round')
    return type(value) is int and value >= 1


def campaign_payload(call):
    name = campaign_name(call.context, call.campaign)
    setups = setup_rows(call.context, call.campaign)
    revision = hashlib.sha256(json.dumps([name, setups], ensure_ascii=False).encode('utf-8')).hexdigest()[:16]
    return {'id': call.campaign, 'name': name, 'active': call.active(), 'active_setup': active_setup_name(call),
            'battle_running': battle_running(call), 'revision': revision, 'setups': setups}


def find_setup(context, campaign, name):
    """The stored setup name for a name as given (exact, else by the setup-name rules), or None."""
    if not isinstance(name, str) or not name.strip() or len(name) > 200:
        return None
    storage = context.STORAGE
    if storage.setup_exists(campaign, name):
        return name
    try:
        slug = context.setup_slug(name)
    except Exception:
        return None
    return slug if storage.setup_exists(campaign, slug) else None


def monster_payload(monster, has_statblock):
    from .scrying_glass_combatant import combatant_state
    state = combatant_state(monster)
    return {
        'id': monster.get('id'), 'name': monster.get('name'),
        'species': monster.get('monster_species') or None,
        'ac': monster.get('ac'), 'hp': monster.get('hp'), 'max_hp': monster.get('max_hp'),
        'temp_hp': monster.get('temp_hp') or 0,
        'state': state, 'alive': state != 'dead', 'defeated': state == 'dead',
        'ally': monster.get('ally') is True, 'in_battle': monster.get('active') is True,
        'has_statblock': has_statblock,
    }


def setup_monsters(call, name):
    from .scrying_glass_campaign_monsters import _live_private, _snapshots
    from .scrying_glass_statblock_loading import load_setup_private
    context = call.context
    live = active_setup_name(call) == name
    if live:
        private, monsters = _live_private(context), context.STATE.get('monsters', [])
    else:
        state = load_setup_private(context.STORAGE, call.campaign, name)
        private, monsters = _snapshots(state), state.get('monsters', [])
    items = [monster_payload(item, bool(private.get(item.get('id'))))
             for item in monsters if isinstance(item, dict)]
    row = context.STORAGE.connection.execute('SELECT id FROM battle_setups WHERE campaign_id=? AND name=?',
                                             (int(call.campaign), name)).fetchone()
    from .scrying_glass_setup_display_names import display_name
    return {'setup': name, 'setup_display_name': display_name(context.STORAGE, call.campaign, name),
            'setup_id': str(row['id']) if row else None, 'live': live,
            'monsters': items[:MAX_MONSTERS], 'truncated': len(items) > MAX_MONSTERS}


def checkpoint_info(call, ident):
    db = call.context.STORAGE.connection
    row = db.execute("SELECT * FROM encounter_snapshots WHERE id=? AND campaign_id=? AND kind='checkpoint'",
                     (ident, int(call.campaign))).fetchone()
    if row is None:
        raise APIError(404, 'This checkpoint no longer exists. Scrying Glass keeps the 50 newest checkpoints of '
                            'a campaign (including the automatic one at every battle start), or it was deleted.',
                       'checkpoint_not_found')
    paired = db.execute('SELECT * FROM integration_checkpoints WHERE snapshot_id=?', (ident,)).fetchone()
    return row, paired


def checkpoint_id(value):
    if not isinstance(value, str) or not value.isascii() or not value.isdecimal() or len(value) > 19:
        return None
    number = int(value)
    return number if 0 < number <= 2 ** 63 - 1 else None


def notify_admin(context):
    """Tell polling Admin pages that an integration call changed something they show."""
    context._integration_changes = getattr(context, '_integration_changes', 0) + 1


# ---------------------------------------------------------------- routes

def _server_log():
    """Integration actions go to the server log (stderr) at INFO, like uvicorn's own lines."""
    if not LOG.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter('%(levelname)s:     %(message)s'))
        LOG.addHandler(handler)
        LOG.setLevel(logging.INFO)
        LOG.propagate = False


def install_integration_routes(context, app):
    from contextlib import asynccontextmanager
    from fastapi import APIRouter, Request
    from .scrying_glass_database_transactions import operation_lock, serialized_handler, transactional_handler

    @asynccontextmanager
    async def initialize(application):
        _server_log()
        async with operation_lock(context):
            ensure_schema(context.STORAGE)
        yield
    app.include_router(APIRouter(lifespan=initialize))

    def route(path, method, function, *, locked='read'):
        """locked: 'read' (operation lock), or 'transaction' (the Admin's transactional wrapper)."""
        async def run(request: Request):
            try:
                if locked == 'transaction':
                    # Answer authentication and "not active" before the transaction wrapper, which
                    # itself needs an active campaign.
                    async def precheck(request):
                        call = Call(context, request, request.path_params.get('campaign_id'), 'write')
                        if not call.active():
                            raise APIError(409, NOT_ACTIVE, 'campaign_not_active')
                    await serialized_handler(context, precheck)(request)
                    body = await _body(request) if method == 'POST' else None
                    result = await transactional_handler(context, function)(request, body)
                else:
                    body = await _body(request) if method == 'POST' else None
                    result = await serialized_handler(context, function)(request, body)
            except APIError as exc:
                return _error(exc.status, exc.code, exc.message)
            except AuthError as exc:
                return _error(exc.status, exc.code, exc.message)
            except Exception as exc:
                status = getattr(exc, 'status_code', None)
                if isinstance(status, int) and 400 <= status < 600:
                    detail = getattr(exc, 'detail', '')
                    return _error(status, STATUS_CODES.get(status, 'error'),
                                  detail if isinstance(detail, str) else 'The request was refused.')
                LOG.exception('Integration request %s %s failed', method, request.url.path)
                return _error(500, 'server_error', 'Scrying Glass could not complete this request; see its server log.')
            status, payload = result if isinstance(result, tuple) else (200, result)
            return _json(status, payload)
        run.__name__ = f'integration_{function.__name__}'
        run.__annotations__ = {'request': Request}  # a real class, not the postponed string
        app.add_api_route(BASE + path, run, methods=[method], include_in_schema=False)

    # 1. whoami
    async def whoami(request, body):
        call = Call(context, request, None, 'read')
        from .scrying_glass_version import VERSION as server_version
        return {'api_version': VERSION, 'server_version': server_version,
                'token': {'id': str(call.token['id']), 'name': call.token['name'], 'scopes': call.token['scopes'],
                          'expires_at': iso(call.token['expires'])},
                'campaign': {'id': call.campaign, 'name': campaign_name(context, call.campaign)}}
    route('/whoami', 'GET', whoami)

    # 2. the campaign
    async def campaign(request, body):
        return campaign_payload(Call(context, request, request.path_params['campaign_id'], 'read'))
    route('/campaigns/{campaign_id}', 'GET', campaign)

    # 3. create an empty setup
    async def create_setup(request, body):
        call = Call(context, request, request.path_params['campaign_id'], 'write')
        unknown = set(body) - {'name', 'if_absent'}
        if unknown:
            raise APIError(422, 'Unknown field(s): ' + ', '.join(sorted(unknown)) + '. Send name and if_absent.')
        raw, if_absent = body.get('name'), body.get('if_absent', False)
        if not isinstance(raw, str) or not raw.strip() or len(raw) > 200:
            raise APIError(422, 'Send the setup name as text of 1-200 characters.')
        if not isinstance(if_absent, bool):
            raise APIError(422, 'if_absent must be true or false.')
        try:
            name = context.setup_slug(raw)
        except Exception as exc:
            raise APIError(422, 'A setup name must contain letters or numbers.') from exc
        storage = context.STORAGE
        if storage.setup_exists(call.campaign, name):
            if not if_absent:
                raise APIError(409, f'A battle setup called {name} already exists in this campaign.', 'setup_exists')
            row = storage.connection.execute('SELECT id FROM battle_setups WHERE campaign_id=? AND name=?',
                                             (int(call.campaign), name)).fetchone()
            from .scrying_glass_setup_display_names import display_name
            return 200, {'created': False, 'name': name, 'display_name': display_name(storage, call.campaign, name),
                         'id': str(row['id']), 'campaign_id': call.campaign}
        with call.actor(), storage.transaction():
            empty = context.normalize_state({'display': {'background': context.configured_background()}})
            storage.save_setup(call.campaign, name, context.setup_snapshot(empty))
            from .scrying_glass_setup_display_names import set_display_name
            set_display_name(storage, call.campaign, name, raw)  # SG-TODO-046: as typed
            row = storage.connection.execute('SELECT id FROM battle_setups WHERE campaign_id=? AND name=?',
                                             (int(call.campaign), name)).fetchone()
        call.log('created setup', name)
        notify_admin(context)
        from .scrying_glass_setup_display_names import display_name
        return 201, {'created': True, 'name': name, 'display_name': display_name(storage, call.campaign, name),
                     'id': str(row['id']), 'campaign_id': call.campaign}
    route('/campaigns/{campaign_id}/setups', 'POST', create_setup)

    # 4. monsters of a setup
    async def monsters(request, body):
        call = Call(context, request, request.path_params['campaign_id'], 'read')
        name = find_setup(context, call.campaign, request.path_params['name'])
        if name is None:
            raise APIError(404, 'Battle setup not found in this campaign.', 'setup_not_found')
        return setup_monsters(call, name)
    route('/campaigns/{campaign_id}/setups/{name}/monsters', 'GET', monsters)

    # 5. checkpoints
    async def save_checkpoint(request, body):
        call = Call(context, request, request.path_params['campaign_id'], 'write')
        if not call.active():
            raise APIError(409, NOT_ACTIVE, 'campaign_not_active')
        unknown = set(body) - {'label', 'note', 'request_id'}
        if unknown:
            raise APIError(422, 'Unknown field(s): ' + ', '.join(sorted(unknown)) + '. Send label, note and request_id.')
        label, note, request_id = body.get('label'), body.get('note', ''), body.get('request_id')
        if not isinstance(label, str) or not 1 <= len(label.strip()) <= 100:
            raise APIError(422, 'The checkpoint label must be 1-100 characters.')
        if note is None:
            note = ''
        if not isinstance(note, str) or len(note) > 500:
            raise APIError(422, 'The note must be text of at most 500 characters.')
        if request_id is not None and (not isinstance(request_id, str) or not 1 <= len(request_id) <= 100
                                       or not request_id.isprintable()):
            raise APIError(422, 'request_id must be text of 1-100 printable characters (a UUID is fine).')
        db = context.STORAGE.connection
        ensure_schema(context.STORAGE)
        if request_id is not None:
            existing = db.execute('SELECT snapshot_id FROM integration_checkpoints WHERE campaign_id=? AND request_id=?',
                                  (int(call.campaign), request_id)).fetchone()
            if existing is not None:
                row, paired = checkpoint_info(call, existing[0])
                return 200, _checkpoint_created(db, row, paired, False)
        label = label.strip()
        name = f'{call.token["name"]}: {label}'
        if len(name) > 100:
            name = name[:99].rstrip() + '…'
        with call.actor():
            ident = context.features.store.save_snapshot(call.campaign, context.STATE, 'checkpoint', name)
            db.execute('INSERT INTO integration_checkpoints(snapshot_id,campaign_id,token_name,request_id,label,note) '
                       'VALUES (?,?,?,?,?,?)', (ident, int(call.campaign), call.token['name'], request_id, label, note))
        call.log('saved checkpoint', f'{ident} ({label})')
        notify_admin(context)
        row, paired = checkpoint_info(call, ident)
        return 201, _checkpoint_created(db, row, paired, True)
    route('/campaigns/{campaign_id}/checkpoints', 'POST', save_checkpoint, locked='transaction')

    async def preview_checkpoint(request, body):
        call = Call(context, request, request.path_params['campaign_id'], 'read')
        ident = checkpoint_id(request.path_params['checkpoint_id'])
        if ident is None:
            raise APIError(404, 'Checkpoint not found.', 'checkpoint_not_found')
        row, paired = checkpoint_info(call, ident)
        state = context.features.store.load(ident, call.campaign, 'checkpoint')
        return {'exists': True, 'checkpoint_id': str(ident), 'name': row['name'],
                'label': paired['label'] if paired else row['name'], 'note': paired['note'] if paired else '',
                'created_by': paired['token_name'] if paired else None, 'created_at': iso(row['created']),
                'setup': row['setup_name'], 'battle_round': state.get('battle_round', 0),
                'monsters': len(state.get('monsters', [])), 'characters': len(state.get('characters', [])),
                'combatants': [{'name': item.get('name'), 'hp': item.get('hp'), 'state': item.get('life_state')
                                or ('alive' if item.get('alive', True) else 'dead')}
                               for item in [*state.get('monsters', []), *state.get('characters', [])]][:MAX_MONSTERS],
                'campaign_active': call.active(),
                'revision': context.features.store.revision() if call.active() else None}
    route('/campaigns/{campaign_id}/checkpoints/{checkpoint_id}', 'GET', preview_checkpoint)

    async def restore_checkpoint(request, body):
        call = Call(context, request, request.path_params['campaign_id'], 'write')
        if not call.active():
            raise APIError(409, NOT_ACTIVE, 'campaign_not_active')
        ident = checkpoint_id(request.path_params['checkpoint_id'])
        if ident is None:
            raise APIError(404, 'Checkpoint not found.', 'checkpoint_not_found')
        checkpoint_info(call, ident)
        if body.get('confirm') is not True:
            raise APIError(422, 'Send "confirm": true to restore a checkpoint.')
        if type(body.get('revision')) is not int:
            raise APIError(422, 'Send the revision from the checkpoint preview.')
        if body['revision'] != context.features.store.revision():
            raise APIError(409, 'The encounter changed in Scrying Glass since the preview. Preview the checkpoint '
                                'again, then restore.', 'stale_revision')
        with call.actor():
            await context.features.restore_checkpoint(ident, {'confirm': True, 'revision': body['revision']},
                                                      by=call.token['name'])
        call.log('restored checkpoint', str(ident))
        notify_admin(context)
        return {'restored': True, 'checkpoint_id': str(ident), 'setup': active_setup_name(call),
                'battle_running': battle_running(call)}
    route('/campaigns/{campaign_id}/checkpoints/{checkpoint_id}/restore', 'POST', restore_checkpoint,
          locked='transaction')

    from .scrying_glass_integration_history import install_history_routes
    install_history_routes(context, route, Call, APIError)

    async def unknown(request: Request):
        return _error(404, 'not_found', 'There is no such integration API path. See the Integration page of the '
                                        'Scrying Glass wiki.')
    app.add_api_route(BASE + '/{rest:path}', unknown, methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE'],
                      include_in_schema=False)


def _checkpoint_created(db, row, paired, created):
    encounter = db.execute('SELECT battle_round FROM encounters WHERE id=?', (row['encounter_id'],)).fetchone()
    return {'created': created, 'checkpoint_id': str(row['id']), 'name': row['name'],
            'label': paired['label'] if paired else row['name'], 'note': paired['note'] if paired else '',
            'request_id': paired['request_id'] if paired else None, 'created_at': iso(row['created']),
            'setup': row['setup_name'],
            # Whether a battle was running in the saved encounter.
            'battle_running': bool(encounter and type(encounter[0]) is int and encounter[0] >= 1)}
