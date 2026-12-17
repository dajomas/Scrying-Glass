"""SG-TODO-045: the event feed and the battle history of the integration API."""
from __future__ import annotations

from .scrying_glass_integration import events_after

EVENT_PAGE = 200


def _cursor(value, APIError):
    if value is None or value == '':
        return None
    if not isinstance(value, str) or not value.isascii() or not value.isdecimal() or len(value) > 19:
        raise APIError(400, 'The cursor must be a value returned by Scrying Glass as "next".')
    return int(value)


def _limit(value, default, maximum, APIError):
    if value is None or value == '':
        return default
    if not value.isascii() or not value.isdecimal() or not 1 <= int(value) <= maximum:
        raise APIError(400, f'limit must be a whole number from 1 to {maximum}.')
    return int(value)


def install_history_routes(context, route, Call, APIError):
    async def events(request, body):
        call = Call(context, request, request.path_params['campaign_id'], 'read')
        after = _cursor(request.query_params.get('after'), APIError)
        limit = _limit(request.query_params.get('limit'), EVENT_PAGE, EVENT_PAGE, APIError)
        try:
            items, following = events_after(context, call.campaign, after, limit)
        except LookupError as exc:
            raise APIError(410, 'Events after this cursor are no longer kept. Reload the battle history and the '
                                'campaign, then continue with the "next" cursor of a new request without "after".',
                           'cursor_expired') from exc
        return {'events': items, 'next': following, 'more': len(items) == limit}
    route('/campaigns/{campaign_id}/events', 'GET', events)
    install_battle_routes(context, route, Call, APIError)


def _encode(item):
    import base64
    import json
    raw = json.dumps([item['started_at'] or '', item['battle_id']]).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip('=')


def _decode(value, APIError):
    import base64
    import json
    try:
        raw = base64.urlsafe_b64decode(value + '=' * (-len(value) % 4))
        started, battle = json.loads(raw)
        if not isinstance(started, str) or not isinstance(battle, str):
            raise ValueError
        return started, battle
    except Exception as exc:
        raise APIError(400, 'The cursor must be a value returned by Scrying Glass as "next".') from exc


def install_battle_routes(context, route, Call, APIError):
    from .scrying_glass_integration_battles import history

    async def battles(request, body):
        call = Call(context, request, request.path_params['campaign_id'], 'read')
        query = request.query_params
        limit = _limit(query.get('limit'), 20, 50, APIError)
        setup = query.get('setup')
        if setup is not None and (not setup.strip() or len(setup) > 200):
            raise APIError(400, 'setup must be a setup name.')
        items, notes = history(context, call.campaign)
        if setup is not None:
            wanted = {setup}
            try:
                wanted.add(context.setup_slug(setup))
            except Exception:
                pass
            items = [item for item in items if item['current_setup'] in wanted or item['setup'] in wanted]
        cursor = query.get('cursor')
        if cursor:
            after = _decode(cursor, APIError)
            items = [item for item in items if ((item['started_at'] or ''), item['battle_id']) < after]
        page = items[:limit]
        return {'battles': page, 'next': _encode(page[-1]) if len(items) > limit else None, 'notes': notes}
    route('/campaigns/{campaign_id}/battles', 'GET', battles)
