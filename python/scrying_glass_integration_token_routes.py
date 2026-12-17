"""SG-TODO-045: Admin routes to manage a campaign's integration tokens (owner or superadmin).

The token value is returned once, by create and rotate; lists show the last four characters.
"""
from fastapi import Body, Depends, HTTPException

from .scrying_glass_campaign_ownership import actor, require_campaign_owner
from .scrying_glass_database_transactions import serialized_handler, transactional_handler
from .scrying_glass_request_security import same_origin
from . import scrying_glass_integration as integration


def install_integration_token_routes(context, app):
    guard = Depends(context.require('admin', context.ADMIN_SESSION_COOKIE))

    def campaign(campaign_id):
        ident = context.require_campaign(campaign_id)
        require_campaign_owner(context, ident)
        return ident

    def payload(ident):
        row = context.STORAGE.connection.execute('SELECT name FROM campaigns WHERE id=?', (int(ident),)).fetchone()
        return {'campaign': {'id': ident, 'name': row['name'] if row else ident},
                'tokens': integration.list_tokens(context, ident)}

    async def get_integration_tokens(campaign_id: str):
        return payload(campaign(campaign_id))

    async def create_integration_token(campaign_id: str, body: dict = Body(...)):
        ident = campaign(campaign_id)
        try:
            created = integration.create_token(context, ident, actor(context), body)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        return {**payload(ident), 'created': created}

    async def rotate_integration_token(campaign_id: str, token_id: str):
        ident = campaign(campaign_id)
        try:
            created = integration.rotate_token(context, ident, token_id, actor(context))
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
        if created is None:
            raise HTTPException(404, 'Token not found; it may already have been revoked')
        return {**payload(ident), 'created': created}

    async def revoke_integration_token(campaign_id: str, token_id: str):
        ident = campaign(campaign_id)
        if not integration.revoke_token(context, ident, token_id, actor(context)):
            raise HTTPException(404, 'Token not found; it may already have been revoked')
        return payload(ident)

    base = '/api/campaigns/{campaign_id}/integration-tokens'
    cookie = context.ADMIN_SESSION_COOKIE
    app.add_api_route(base, serialized_handler(context, get_integration_tokens, role='admin', cookie_name=cookie),
                      methods=['GET'], dependencies=[guard])
    app.add_api_route(base, transactional_handler(context, create_integration_token, role='admin', cookie_name=cookie),
                      methods=['POST'], status_code=201, dependencies=[guard, Depends(same_origin)])
    app.add_api_route(base + '/{token_id}/rotate',
                      transactional_handler(context, rotate_integration_token, role='admin', cookie_name=cookie),
                      methods=['POST'], status_code=201, dependencies=[guard, Depends(same_origin)])
    app.add_api_route(base + '/{token_id}',
                      transactional_handler(context, revoke_integration_token, role='admin', cookie_name=cookie),
                      methods=['DELETE'], dependencies=[guard, Depends(same_origin)])
