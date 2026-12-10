"""Campaign monster routes through FastAPI: access, the listed statblock and the Markdown download.

Seeded sessions and native SQLite; raw ASGI calls, no network or browser.
"""
import json
import unittest

import test_statblock_import_service as service_tests
from test_campaign_monsters import rich
from python.scrying_glass_service_auth import AuthService
from python.scrying_glass_statblock_encounters import PRIVATE_KEY, PrivateEncounterStorage


class CampaignMonsterHTTPTests(service_tests.ImportFixture, unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        service_tests.ImportFixture.setUp(self)
        from fastapi import FastAPI, HTTPException
        from python.scrying_glass_statblock_routes import install_statblock_routes
        auth = AuthService(self.c)
        self.c.HTTPException = HTTPException
        self.c.user, self.c.require, self.c.auth_session = auth.user, auth.require, auth.session
        campaign = self.c.active_campaign()
        self.c.STORAGE.save_setup(campaign, 'Crypt', {'monsters': [
            dict(id='x', name='Ghoul', monster_species='Ghoul', hp=22, max_hp=22, ac=12, initiative_bonus=2)]})
        row = self.c.STORAGE.connection.execute(
            'SELECT encounter_id FROM battle_setups WHERE campaign_id=? AND name=?', (campaign, 'Crypt')).fetchone()
        api = PrivateEncounterStorage(self.c.STORAGE)
        state = api.load(row[0])
        state[PRIVATE_KEY]['x'] = rich()
        api.save(row[0], state)
        self.app = FastAPI()
        install_statblock_routes(self.c, self.app)
        self.viewer = FastAPI()
        install_statblock_routes(self.c, self.viewer, writes=False)

    async def request(self, path, *, token='alice-token', query=b'', app=None):
        headers = [(b'host', b'fixture.test')]
        if token is not None:
            headers.append((b'cookie', ('admin=' + token).encode()))
        scope = dict(type='http', asgi={'version': '3.0', 'spec_version': '2.3'}, http_version='1.1', method='GET',
                     scheme='http', path=path, raw_path=path.encode(), root_path='', query_string=query,
                     headers=headers, client=('127.0.0.1', 1234), server=('fixture.test', 80))
        messages = []
        async def receive():
            return {'type': 'http.request', 'body': b'', 'more_body': False}
        async def send(message):
            messages.append(message)
        await (app or self.app)(scope, receive, send)
        start = next(m for m in messages if m['type'] == 'http.response.start')
        body = b''.join(m.get('body', b'') for m in messages if m['type'] == 'http.response.body')
        return start['status'], body, dict(start['headers'])

    async def test_listing_requires_the_campaign_admin(self):
        status, body, _ = await self.request('/api/statblocks/campaign-monsters')
        self.assertEqual(status, 200)
        rooms = {room['setup']: room for room in json.loads(body)['rooms']}
        self.assertEqual(rooms['Crypt']['monsters'][0]['statblock'], 'partial')
        for token, expected in ((None, 401), ('root-token', 403), ('viewer-token', 403), ('bob-token', 403)):
            with self.subTest(token=token):
                status, body, _ = await self.request('/api/statblocks/campaign-monsters', token=token)
                self.assertEqual(status, expected)
                self.assertNotIn(b'Ghoul', body)

    async def test_statblock_of_a_listed_monster(self):
        status, body, _ = await self.request('/api/statblocks/campaign-monsters/statblock',
                                             query=b'setup=Crypt&monster_id=x')
        value = json.loads(body)
        self.assertEqual((status, value['status'], value['live']['hp']), (200, 'partial', 22))
        self.assertEqual(value['statblock']['source_label'], '5e.tools MM')
        status, body, _ = await self.request('/api/statblocks/campaign-monsters/statblock',
                                             query=b'setup=Crypt&monster_id=m')
        self.assertEqual((status, json.loads(body)['code']), (404, 'monster_not_found'))
        status, _, _ = await self.request('/api/statblocks/campaign-monsters/statblock',
                                          query=b'setup=Crypt&monster_id=x', token='bob-token')
        self.assertEqual(status, 403)

    async def test_markdown_download(self):
        status, body, headers = await self.request('/api/statblocks/campaign-monsters/markdown')
        self.assertEqual(status, 200)
        self.assertEqual(headers[b'content-type'], b'text/markdown; charset=utf-8')
        self.assertRegex(headers[b'content-disposition'].decode(), r'^attachment; filename="[a-z0-9-]+-monsters\.md"$')
        self.assertEqual(headers[b'cache-control'], b'no-store')
        text = body.decode('utf-8')
        self.assertIn('## Room: Crypt', text)
        self.assertIn('**Scimitar.**', text)
        status, body, _ = await self.request('/api/statblocks/campaign-monsters/markdown', token='root-token')
        self.assertEqual(status, 403)
        self.assertNotIn(b'Scimitar', body)

    async def test_statblock_listener_does_not_serve_the_campaign_routes(self):
        for path in ('/api/statblocks/campaign-monsters', '/api/statblocks/campaign-monsters/markdown'):
            with self.subTest(path=path):
                self.assertEqual((await self.request(path, app=self.viewer))[0], 404)


if __name__ == '__main__':
    unittest.main()
