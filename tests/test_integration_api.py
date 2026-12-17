"""SG-TODO-045: the integration API and campaign tokens, against a real server process.

Covers authentication (missing, malformed, unknown, revoked, rotated, expired tokens; owners that
change, lose the admin role or are deleted; deleted campaigns), isolation (a token of campaign A
on campaign B answers exactly like an unknown campaign), scopes, that a token signs in nowhere,
the Admin token management, the campaign and setup endpoints, monsters, checkpoints, the event
feed, and that Looking Glass's existing `/login` + `GET /api/campaigns` flow is unchanged.
"""
import json
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone

from integration_server import ACCOUNTS, Browser, Integration, Server


class IntegrationFixture(unittest.TestCase):
    server = None

    @classmethod
    def setUpClass(cls):
        cls.server = Server().start()
        cls.root = Browser(cls.server.admin)
        cls.root.login('root')
        cls.dm = Browser(cls.server.admin)
        cls.dm.login('dm')
        cls.other = Browser(cls.server.admin)
        cls.other.login('other')
        cls.users = {item['username']: str(item['id']) for item in cls.root.request('GET', '/api/users').json}

    @classmethod
    def tearDownClass(cls):
        cls.server.stop()

    def ok(self, response, status=200):
        self.assertEqual(response.status, status, response.body[:500])
        return response.json

    def campaign(self, owner='dm', activate=False):
        name = 'Campaign ' + uuid.uuid4().hex[:8]
        created = self.ok(self.root.request('POST', '/api/campaigns', body={'name': name, 'activate': activate}))
        ident = next(item['id'] for item in created['campaigns'] if item['name'] == name)
        if owner:
            self.ok(self.root.request('PUT', f'/api/campaign-ownership/{ident}',
                                      body={'owner_user_id': self.users[owner]}))
        return ident, name

    def token(self, campaign, scopes='read write', browser=None, name='Looking Glass – test', **extra):
        browser = browser or self.dm
        data = self.ok(browser.request('POST', f'/api/campaigns/{campaign}/integration-tokens',
                                       body={'name': name, 'scopes': scopes, **extra}), 201)
        return data['created']

    def api(self, token):
        return Integration(self.server.admin, token['token'] if isinstance(token, dict) else token)

    def activate(self, campaign, browser=None):
        self.ok((browser or self.dm).request('POST', f'/api/campaigns/{campaign}/activate'))

    def state(self, browser=None):
        return self.ok((browser or self.root).request('GET', '/api/state'))


class LegacyLookupTests(IntegrationFixture):
    def test_login_and_campaign_list_used_by_looking_glass_are_unchanged(self):
        campaign, name = self.campaign()
        for user, home in (('dm', '/'), ('root', '/users')):
            browser = Browser(self.server.admin)
            response = browser.request('POST', '/login', form={'username': user, 'password': ACCOUNTS[user][1]})
            self.assertEqual(response.status, 303)
            self.assertEqual(response.headers['Location'], home)
            data = self.ok(browser.request('GET', '/api/campaigns', headers={'Accept': 'application/json'}))
            item = next(entry for entry in data['campaigns'] if entry['id'] == campaign)
            self.assertEqual(item['name'], name)
            self.assertIsInstance(item['setups'], list)


class AuthenticationTests(IntegrationFixture):
    def test_whoami_names_the_campaign_and_never_the_token_value(self):
        campaign, name = self.campaign()
        token = self.token(campaign, scopes='read')
        data = self.ok(self.api(token).get('/whoami'))
        self.assertEqual(data['api_version'], 'v1')
        from python.scrying_glass_version import VERSION
        self.assertEqual(data['server_version'], VERSION)
        self.assertEqual(data['campaign'], {'id': campaign, 'name': name})
        self.assertEqual(data['token']['scopes'], ['read'])
        self.assertEqual(data['token']['name'], 'Looking Glass – test')
        self.assertNotIn(token['token'], json.dumps(data))
        self.assertTrue(token['token'].startswith('sgc_'))
        self.assertGreaterEqual(len(token['token']), 40)

    def test_missing_malformed_and_unknown_tokens_get_401_json(self):
        for value, header in ((None, None), ('x', 'Basic abc'), ('x', 'Bearer'), ('x', 'Bearer not-a-token'),
                              ('x', 'Bearer sgc_' + 'A' * 43)):
            client = Integration(self.server.admin, None)
            response = client.get('/whoami', headers={'Authorization': header} if header else None)
            self.assertEqual(response.status, 401, (header, response.body))
            body = response.json
            self.assertEqual(body['error'], 'unauthorized')
            self.assertIsInstance(body['message'], str)
            self.assertEqual(response.headers['WWW-Authenticate'], 'Bearer')
            self.assertNotIn('detail', body)

    def test_a_token_of_campaign_a_on_campaign_b_is_answered_like_an_unknown_campaign(self):
        a, _ = self.campaign()
        b, _ = self.campaign()
        client = self.api(self.token(a))
        unknown = client.get('/campaigns/987654321')
        foreign = client.get(f'/campaigns/{b}')
        garbage = client.get('/campaigns/abc')
        for response in (unknown, foreign, garbage):
            self.assertEqual(response.status, 404)
            self.assertEqual(response.json, unknown.json)
        for path in (f'/campaigns/{b}/setups/default/monsters', f'/campaigns/{b}/events', f'/campaigns/{b}/battles',
                     f'/campaigns/{b}/checkpoints/1'):
            response = client.get(path)
            self.assertEqual((response.status, response.json), (404, unknown.json), path)
        response = client.post(f'/campaigns/{b}/setups', {'name': 'probe'})
        self.assertEqual((response.status, response.json), (404, unknown.json))

    def test_read_only_token_gets_403_on_writes(self):
        campaign, _ = self.campaign()
        client = self.api(self.token(campaign, scopes='read'))
        for path, body in ((f'/campaigns/{campaign}/setups', {'name': 'room'}),
                           (f'/campaigns/{campaign}/checkpoints', {'label': 'x'}),
                           (f'/campaigns/{campaign}/checkpoints/1/restore', {'confirm': True, 'revision': 1})):
            response = client.post(path, body)
            self.assertEqual(response.status, 403, path)
            self.assertIn('read-only', response.json['message'])

    def test_revoked_and_rotated_tokens_stop_at_once(self):
        campaign, _ = self.campaign()
        first, second = self.token(campaign, name='first'), self.token(campaign, name='second')
        self.ok(self.dm.request('DELETE', f'/api/campaigns/{campaign}/integration-tokens/{first["id"]}'))
        self.assertEqual(self.api(first).get('/whoami').status, 401)
        self.ok(self.api(second).get('/whoami'))
        rotated = self.ok(self.dm.request('POST', f'/api/campaigns/{campaign}/integration-tokens/{second["id"]}/rotate'),
                          201)['created']
        self.assertEqual(rotated['name'], 'second')
        self.assertEqual(self.api(second).get('/whoami').status, 401)
        self.ok(self.api(rotated).get('/whoami'))

    def test_expired_token_is_refused(self):
        campaign, _ = self.campaign()
        soon = (datetime.now(timezone.utc) + timedelta(seconds=2)).isoformat()
        token = self.token(campaign, expires_at=soon)
        self.ok(self.api(token).get('/whoami'))
        time.sleep(2.5)
        response = self.api(token).get('/whoami')
        self.assertEqual(response.status, 401)
        self.assertIn('expired', response.json['message'])

    def test_past_expiry_and_bad_input_are_refused_when_creating(self):
        campaign, _ = self.campaign()
        path = f'/api/campaigns/{campaign}/integration-tokens'
        for body in ({'name': 'x', 'scopes': 'read', 'expires_at': '2000-01-01'},
                     {'name': '', 'scopes': 'read'}, {'name': 'x', 'scopes': 'admin'},
                     {'name': 'x', 'scopes': 'read', 'token': 'sgc_chosen'}):
            self.assertEqual(self.dm.request('POST', path, body=body).status, 422, body)

    def test_owner_change_revokes_and_losing_the_owner_stops_tokens(self):
        campaign, _ = self.campaign()
        token = self.token(campaign)
        self.ok(self.root.request('PUT', f'/api/campaign-ownership/{campaign}', body={'owner_user_id': self.users['other']}))
        self.assertEqual(self.api(token).get('/whoami').status, 401)
        self.assertEqual(self.ok(self.other.request('GET', f'/api/campaigns/{campaign}/integration-tokens'))['tokens'], [])

    def test_deleted_or_demoted_owner_stops_the_token(self):
        for change in ('delete', 'demote'):
            username = 'owner-' + uuid.uuid4().hex[:6]
            created = self.ok(self.root.request('POST', '/api/users', body={
                'username': username, 'role': 'admin', 'password': 'owner-pass-123'}), 201)
            campaign, _ = self.campaign(owner=None)
            self.ok(self.root.request('PUT', f'/api/campaign-ownership/{campaign}', body={'owner_user_id': str(created['id'])}))
            owner = Browser(self.server.admin)
            self.assertEqual(owner.request('POST', '/login', form={'username': username, 'password': 'owner-pass-123'}).status, 303)
            token = self.token(campaign, browser=owner)
            self.ok(self.api(token).get('/whoami'))
            if change == 'delete':
                self.ok(self.root.request('DELETE', f'/api/users/{created["id"]}'))
            else:
                self.ok(self.root.request('PATCH', f'/api/users/{created["id"]}', body={'role': 'client'}))
            self.assertEqual(self.api(token).get('/whoami').status, 401, change)

    def test_deleted_campaign_stops_its_tokens(self):
        campaign, _ = self.campaign()
        token = self.token(campaign)
        self.ok(self.root.request('DELETE', f'/api/campaigns/{campaign}?delete_setups=true'))
        self.assertEqual(self.api(token).get('/whoami').status, 401)

    def test_a_token_signs_in_to_no_page_or_admin_api(self):
        campaign, _ = self.campaign()
        token = self.token(campaign)
        bearer = {'Authorization': f'Bearer {token["token"]}'}
        for base, path in ((self.server.admin, '/api/campaigns'), (self.server.admin, '/api/state'),
                           (self.server.admin, f'/api/campaigns/{campaign}/integration-tokens'),
                           (self.server.client, '/api/state'), (self.server.statblocks, '/api/session')):
            response = Browser(base, cookies=False).request('GET', path, headers=bearer)
            self.assertIn(response.status, (401, 403, 404), (base, path, response.status))
        for base in (self.server.admin, self.server.client, self.server.statblocks):
            response = Browser(base, cookies=False).request('GET', '/', headers=bearer)
            self.assertEqual(response.status, 303, base)
            self.assertTrue(response.headers['Location'].endswith('/login'), base)
        response = Browser(self.server.admin, cookies=False).request('POST', '/login', form={
            'username': 'dm', 'password': token['token']})
        self.assertNotEqual(response.headers.get('Location'), '/')

    def test_management_is_for_the_owner_or_a_superadmin(self):
        campaign, _ = self.campaign()
        path = f'/api/campaigns/{campaign}/integration-tokens'
        self.assertEqual(self.other.request('GET', path).status, 403)
        self.assertEqual(self.other.request('POST', path, body={'name': 'x', 'scopes': 'read'}).status, 403)
        token = self.token(campaign, browser=self.root, name='by superadmin')
        listed = self.ok(self.dm.request('GET', path))['tokens']
        self.assertEqual([item['created_by'] for item in listed], ['root'])
        self.assertNotIn('token', listed[0])
        self.assertEqual(listed[0]['hint'], token['token'][-4:])
        self.ok(self.api(token).get('/whoami'))
        response = self.dm.request('POST', path, body={'name': 'x', 'scopes': 'read'},
                                   headers={'Origin': 'http://evil.example'})
        self.assertEqual(response.status, 403)

    def test_unowned_campaign_needs_a_superadmin(self):
        campaign, _ = self.campaign(owner=None)
        token = self.token(campaign, browser=self.root)
        self.ok(self.api(token).get(f'/campaigns/{campaign}'))
        self.assertEqual(self.dm.request('GET', f'/api/campaigns/{campaign}/integration-tokens').status, 403)

    def test_last_use_is_listed(self):
        campaign, _ = self.campaign()
        token = self.token(campaign)
        self.ok(self.api(token).get('/whoami'))
        listed = self.ok(self.dm.request('GET', f'/api/campaigns/{campaign}/integration-tokens'))['tokens'][0]
        self.assertIsNotNone(listed['last_used_at'])
        self.assertEqual(listed['last_address'], '127.0.0.1')

    def test_tokens_never_travel_in_campaign_bundles(self):
        campaign, _ = self.campaign(activate=False)
        token = self.token(campaign, name='bundle-secret-name')
        self.activate(campaign)
        response = self.dm.request('GET', '/api/campaign-bundle')
        self.assertEqual(response.status, 200)
        import io
        import zipfile
        with zipfile.ZipFile(io.BytesIO(response.body)) as bundle:
            content = b''.join(bundle.read(name) for name in bundle.namelist())
        self.assertNotIn(token['token'].encode(), content)
        self.assertNotIn(b'bundle-secret-name', content)
        self.assertNotIn(b'integration', content)


class CampaignAndSetupTests(IntegrationFixture):
    def test_campaign_reports_setups_activity_and_a_revision(self):
        campaign, name = self.campaign()
        client = self.api(self.token(campaign))
        data = self.ok(client.get(f'/campaigns/{campaign}'))
        self.assertEqual((data['id'], data['name'], data['active'], data['active_setup'], data['battle_running']),
                         (campaign, name, False, None, False))
        self.assertEqual([item['name'] for item in data['setups']], ['default'])
        self.assertTrue(all(item['id'].isdecimal() for item in data['setups']))
        self.activate(campaign)
        active = self.ok(client.get(f'/campaigns/{campaign}'))
        self.assertTrue(active['active'])
        self.assertEqual(active['active_setup'], 'default')
        self.assertEqual(active['revision'], data['revision'])
        self.ok(client.post(f'/campaigns/{campaign}/setups', {'name': 'Room 2'}), 201)
        self.assertNotEqual(self.ok(client.get(f'/campaigns/{campaign}'))['revision'], data['revision'])

    def test_create_empty_setup_in_an_inactive_campaign_leaves_everything_alone(self):
        active, _ = self.campaign()
        self.activate(active)
        before_state = self.state(self.dm)
        campaign, _ = self.campaign()
        client = self.api(self.token(campaign))
        created = self.ok(client.post(f'/campaigns/{campaign}/setups', {'name': ' 04 Silent Room! '}), 201)
        self.assertEqual((created['created'], created['name']), (True, '04-silent-room'))
        again = self.ok(client.post(f'/campaigns/{campaign}/setups', {'name': '04 silent room', 'if_absent': True}))
        self.assertEqual((again['created'], again['id']), (False, created['id']))
        conflict = client.post(f'/campaigns/{campaign}/setups', {'name': '04-silent-room'})
        self.assertEqual(conflict.status, 409)
        for body in ({'name': '!!!'}, {'name': ''}, {}, {'name': 'x', 'if_absent': 'yes'}, {'name': 'x', 'other': 1}):
            self.assertEqual(client.post(f'/campaigns/{campaign}/setups', body).status, 422, body)
        self.assertEqual(client.post(f'/campaigns/{campaign}/setups', raw=b'{not json').status, 400)
        self.assertEqual(self.state(self.dm), before_state)
        self.assertEqual(self.ok(self.dm.request('GET', '/api/campaigns'))['active'], active)
        monsters = self.ok(client.get(f'/campaigns/{campaign}/setups/04-silent-room/monsters'))
        self.assertEqual((monsters['monsters'], monsters['live']), ([], False))

    def test_create_setup_in_the_active_campaign_does_not_load_it(self):
        campaign, _ = self.campaign()
        self.activate(campaign)
        before = self.state(self.dm)
        client = self.api(self.token(campaign))
        self.ok(client.post(f'/campaigns/{campaign}/setups', {'name': 'Room 9'}), 201)
        self.assertEqual(self.state(self.dm), before)
        self.assertEqual(self.ok(client.get(f'/campaigns/{campaign}'))['active_setup'], 'default')

    def add_monsters(self, browser, name='Goblin', quantity=2):
        return self.ok(browser.request('POST', '/api/monsters', form={
            'name': name, 'monster_species': 'goblin', 'ac': '15', 'hprangestart': '7', 'hprangeend': '',
            'color': '#aa3333', 'quantity': str(quantity)}))

    def test_monsters_are_live_for_the_loaded_setup_and_saved_otherwise(self):
        campaign, _ = self.campaign()
        self.activate(campaign)
        monsters = self.add_monsters(self.dm)
        client = self.api(self.token(campaign, scopes='read'))
        data = self.ok(client.get(f'/campaigns/{campaign}/setups/default/monsters'))
        self.assertTrue(data['live'])
        self.assertEqual([item['name'] for item in data['monsters']], [item['name'] for item in monsters])
        first = data['monsters'][0]
        self.assertEqual({key: first[key] for key in ('species', 'ac', 'hp', 'max_hp', 'temp_hp', 'alive',
                                                      'defeated', 'ally', 'has_statblock')},
                         {'species': 'goblin', 'ac': 15, 'hp': 7, 'max_hp': 7, 'temp_hp': 0, 'alive': True,
                          'defeated': False, 'ally': False, 'has_statblock': False})
        ident = monsters[0]['id']
        self.ok(self.dm.request('PATCH', f'/api/monsters/{ident}', body={'hp': 3}))
        live = self.ok(client.get(f'/campaigns/{campaign}/setups/default/monsters'))
        self.assertEqual(live['monsters'][0]['hp'], 3)
        self.ok(self.dm.request('POST', '/api/setups/new', body={'name': 'Elsewhere', 'campaign': campaign}))
        saved = self.ok(client.get(f'/campaigns/{campaign}/setups/default/monsters'))
        self.assertFalse(saved['live'])
        self.assertEqual(saved['monsters'][0]['hp'], 3)
        self.assertEqual(client.get(f'/campaigns/{campaign}/setups/nope/monsters').status, 404)

    def test_reads_change_nothing(self):
        campaign, _ = self.campaign()
        self.activate(campaign)
        self.add_monsters(self.dm, quantity=1)
        client = self.api(self.token(campaign))
        before = (self.state(self.dm), self.ok(self.dm.request('GET', '/api/campaigns')),
                  self.ok(self.dm.request('GET', '/api/features'))['revision'])
        for path in ('/whoami', f'/campaigns/{campaign}', f'/campaigns/{campaign}/setups/default/monsters',
                     f'/campaigns/{campaign}/events', f'/campaigns/{campaign}/battles'):
            self.ok(client.get(path))
        after = (self.state(self.dm), self.ok(self.dm.request('GET', '/api/campaigns')),
                 self.ok(self.dm.request('GET', '/api/features'))['revision'])
        self.assertEqual(after, before)


class CheckpointTests(IntegrationFixture):
    def test_checkpoints_need_the_active_campaign(self):
        campaign, _ = self.campaign()
        client = self.api(self.token(campaign))
        response = client.post(f'/campaigns/{campaign}/checkpoints', {'label': 'Session 4'})
        self.assertEqual(response.status, 409)
        self.assertEqual(response.json['error'], 'campaign_not_active')

    def test_save_is_idempotent_listed_in_the_admin_and_restorable(self):
        campaign, _ = self.campaign()
        self.activate(campaign)
        client = self.api(self.token(campaign, name='Looking Glass – Thursday'))
        request_id = str(uuid.uuid4())
        body = {'label': 'Session 4 start', 'note': 'Before the bridge', 'request_id': request_id}
        created = self.ok(client.post(f'/campaigns/{campaign}/checkpoints', body), 201)
        self.assertEqual((created['created'], created['setup'], created['battle_running'], created['label']),
                         (True, 'default', False, 'Session 4 start'))
        again = self.ok(client.post(f'/campaigns/{campaign}/checkpoints', body))
        self.assertEqual((again['created'], again['checkpoint_id']), (False, created['checkpoint_id']))
        listed = self.ok(self.dm.request('GET', '/api/features'))['checkpoints']
        self.assertIn('Looking Glass – Thursday: Session 4 start', [item['name'] for item in listed])
        self.ok(self.dm.request('POST', '/api/monsters', form={
            'name': 'Ogre', 'monster_species': 'ogre', 'ac': '11', 'hprangestart': '59', 'hprangeend': '',
            'color': '#335533', 'quantity': '1'}))
        preview = self.ok(client.get(f'/campaigns/{campaign}/checkpoints/{created["checkpoint_id"]}'))
        self.assertEqual((preview['exists'], preview['monsters'], preview['note'], preview['created_by']),
                         (True, 0, 'Before the bridge', 'Looking Glass – Thursday'))
        stale = client.post(f'/campaigns/{campaign}/checkpoints/{created["checkpoint_id"]}/restore',
                            {'confirm': True, 'revision': preview['revision'] - 1})
        self.assertEqual((stale.status, stale.json['error']), (409, 'stale_revision'))
        self.assertEqual(client.post(f'/campaigns/{campaign}/checkpoints/{created["checkpoint_id"]}/restore',
                                     {'revision': preview['revision']}).status, 422)
        restored = self.ok(client.post(f'/campaigns/{campaign}/checkpoints/{created["checkpoint_id"]}/restore',
                                       {'confirm': True, 'revision': preview['revision']}))
        self.assertTrue(restored['restored'])
        self.assertEqual(self.state(self.dm)['monsters'], [])
        summary = self.ok(self.dm.request('GET', '/api/features'))
        self.assertTrue(summary['undo'])
        self.assertGreaterEqual(summary['integration_changes'], 2)
        events = self.ok(client.get(f'/campaigns/{campaign}/events?after=0'))['events']
        restored_events = [item for item in events if item['type'] == 'checkpoint-restored']
        self.assertEqual(restored_events[-1]['checkpoint_id'], created['checkpoint_id'])
        self.assertEqual(restored_events[-1]['by'], 'Looking Glass – Thursday')

    def test_unknown_checkpoint_and_bad_input(self):
        campaign, _ = self.campaign()
        self.activate(campaign)
        client = self.api(self.token(campaign))
        self.assertEqual(client.get(f'/campaigns/{campaign}/checkpoints/999999').json['error'], 'checkpoint_not_found')
        self.assertEqual(client.get(f'/campaigns/{campaign}/checkpoints/x').status, 404)
        for body in ({}, {'label': ''}, {'label': 'x' * 101}, {'label': 'x', 'note': 5},
                     {'label': 'x', 'request_id': ''}, {'label': 'x', 'extra': 1}):
            self.assertEqual(client.post(f'/campaigns/{campaign}/checkpoints', body).status, 422, body)

    def test_a_checkpoint_of_another_campaign_is_not_found(self):
        a, _ = self.campaign()
        b, _ = self.campaign()
        self.activate(a)
        mine = self.ok(self.api(self.token(a)).post(f'/campaigns/{a}/checkpoints', {'label': 'A'}), 201)
        self.activate(b)
        response = self.api(self.token(b)).get(f'/campaigns/{b}/checkpoints/{mine["checkpoint_id"]}')
        self.assertEqual(response.status, 404)


class EventTests(IntegrationFixture):
    def test_setup_and_campaign_changes_reach_the_feed_in_order(self):
        campaign, _ = self.campaign()
        self.activate(campaign)
        client = self.api(self.token(campaign))
        start = self.ok(client.get(f'/campaigns/{campaign}/events'))
        self.assertEqual(start['events'], [])
        self.ok(client.post(f'/campaigns/{campaign}/setups', {'name': 'Hall'}), 201)
        self.ok(self.dm.request('POST', '/api/setups/rename', body={'name': 'hall', 'new_name': 'Great hall',
                                                                    'campaign': campaign}))
        self.ok(self.dm.request('PATCH', f'/api/campaigns/{campaign}', body={'name': 'Renamed ' + campaign}))
        self.ok(self.dm.request('DELETE', f'/api/setups/great-hall?campaign={campaign}'))
        data = self.ok(client.get(f'/campaigns/{campaign}/events?after={start["next"]}'))
        kinds = [(item['type'], item.get('setup') or item.get('new_name')) for item in data['events']]
        self.assertEqual(kinds, [('setup-created', 'hall'), ('setup-renamed', 'great-hall'),
                                 ('campaign-renamed', 'Renamed ' + campaign), ('setup-deleted', 'great-hall')])
        self.assertEqual(data['events'][1]['old_name'], 'hall')
        later = self.ok(client.get(f'/campaigns/{campaign}/events?after={data["next"]}'))
        self.assertEqual((later['events'], later['next']), ([], data['next']))
        self.assertEqual(client.get(f'/campaigns/{campaign}/events?after=x').status, 400)

    def test_events_of_another_campaign_are_not_visible(self):
        a, _ = self.campaign()
        b, _ = self.campaign()
        start = self.ok(self.api(self.token(a)).get(f'/campaigns/{a}/events'))
        self.ok(self.api(self.token(b)).post(f'/campaigns/{b}/setups', {'name': 'Secret'}), 201)
        self.assertEqual(self.ok(self.api(self.token(a)).get(f'/campaigns/{a}/events?after={start["next"]}'))['events'], [])


class BattleHistoryTests(IntegrationFixture):
    def setUp(self):
        self.campaign_id, _ = self.campaign()
        self.activate(self.campaign_id)
        self.client = self.api(self.token(self.campaign_id))

    def monsters(self, count=2, ally=False):
        created = self.ok(self.dm.request('POST', '/api/monsters', form={
            'name': 'Ally' if ally else 'Goblin', 'monster_species': 'goblin', 'ac': '15', 'hprangestart': '7',
            'hprangeend': '', 'color': '#aa3333', 'quantity': str(count)}))
        for number, item in enumerate(created):
            self.ok(self.dm.request('PATCH', f'/api/monsters/{item["id"]}',
                                    body={'active': True, 'initiative': 10 + number, 'ally': ally}))
        return [item['id'] for item in created]

    def start(self, ids):
        self.ok(self.dm.request('POST', '/api/battle/start', body={'order': ids}))

    def kill(self, ident):
        self.ok(self.dm.request('PATCH', f'/api/monsters/{ident}', body={'hp_delta': -50}))

    def battles(self, query=''):
        return self.ok(self.client.get(f'/campaigns/{self.campaign_id}/battles{query}'))

    def events(self, after='0'):
        return self.ok(self.client.get(f'/campaigns/{self.campaign_id}/events?after={after}'))['events']

    def test_killed_and_captured_foes_clear_the_room(self):
        a, b = self.monsters()
        self.start([a, b])
        running = self.battles()['battles'][0]
        self.assertEqual((running['outcome'], running['ended_at'], running['setup']), ('running', None, 'default'))
        self.kill(a)
        self.ok(self.dm.request('PATCH', f'/api/monsters/{b}', body={'active': False, 'departure': 'captured'}))
        self.ok(self.dm.request('POST', '/api/battle/end'))
        battle = self.battles()['battles'][0]
        self.assertEqual((battle['outcome'], battle['estimated'], battle['rounds']), ('cleared', False, 1))
        self.assertIsNotNone(battle['ended_at'])
        self.assertEqual(sorted((foe['state'], foe['defeated']) for foe in battle['foes']),
                         [('captured', True), ('defeated', True)])
        ended = [item for item in self.events() if item['type'] == 'battle-ended']
        self.assertEqual((ended[-1]['outcome'], ended[-1]['battle_id']), ('cleared', battle['battle_id']))
        self.assertIn('battle-started', [item['type'] for item in self.events()])
        foes = self.ok(self.dm.request('GET', f'/api/campaigns/{self.campaign_id}/foes-defeated'))
        self.assertEqual((foes['defeated'], foes['captured'], foes['turned']), (2, 1, 0))

    def test_a_fled_foe_keeps_the_room_from_being_cleared(self):
        a, b = self.monsters()
        self.start([a, b])
        self.kill(a)
        self.ok(self.dm.request('POST', '/api/monsters/bulk', body={'action': 'leave-battle', 'ids': [b],
                                                                    'departure': 'fled'}))
        self.ok(self.dm.request('POST', '/api/battle/end'))
        battle = self.battles()['battles'][0]
        self.assertEqual(battle['outcome'], 'ended')
        self.assertIn(('fled', False), [(foe['state'], foe['defeated']) for foe in battle['foes']])

    def test_turned_foes_count_as_overcome_and_allies_are_not_foes(self):
        a, b = self.monsters()
        friend, = self.monsters(1, ally=True)
        self.start([a, b, friend])
        self.kill(a)
        self.ok(self.dm.request('POST', '/api/monsters/bulk', body={'action': 'set-ally', 'ids': [b]}))
        self.ok(self.dm.request('POST', '/api/battle/end'))
        battle = self.battles()['battles'][0]
        self.assertEqual(battle['outcome'], 'cleared')
        self.assertEqual(sorted(foe['state'] for foe in battle['foes']), ['defeated', 'turned'])
        self.assertNotIn(friend, [foe['id'] for foe in battle['foes']])
        foes = self.ok(self.dm.request('GET', f'/api/campaigns/{self.campaign_id}/foes-defeated'))
        self.assertEqual((foes['defeated'], foes['turned']), (2, 1))

    def test_a_standing_foe_means_ended_and_reset_all_means_interrupted(self):
        a, b = self.monsters()
        self.start([a, b])
        self.kill(a)
        self.ok(self.dm.request('POST', '/api/battle/end'))
        self.assertEqual(self.battles()['battles'][0]['outcome'], 'ended')
        self.start([b])
        self.ok(self.dm.request('POST', '/api/battle/reset-all'))
        newest = self.battles()['battles'][0]
        self.assertEqual(newest['outcome'], 'interrupted')
        self.assertIsNotNone(newest['ended_at'])
        self.assertEqual([item['outcome'] for item in self.events() if item['type'] == 'battle-ended'][-1], 'interrupted')

    def test_undone_battle_end_runs_again_and_clearing_the_log_removes_battles(self):
        a, b = self.monsters()
        self.start([a, b])
        self.ok(self.dm.request('POST', '/api/battle/end'))
        undo = self.ok(self.dm.request('GET', '/api/features'))['undo']
        self.ok(self.dm.request('POST', '/api/battle/undo', body={'id': undo['id']}))
        self.assertEqual(self.battles()['battles'][0]['outcome'], 'running')
        self.assertIn('history-changed', [item['type'] for item in self.events()])
        undo = self.ok(self.dm.request('GET', '/api/features'))['undo']
        self.assertEqual(undo['label'], 'Battle start')
        self.ok(self.dm.request('POST', '/api/battle/undo', body={'id': undo['id']}))
        self.assertEqual(self.battles()['battles'], [])
        self.start([a, b])
        self.ok(self.dm.request('POST', '/api/battle/end'))
        self.ok(self.dm.request('POST', '/api/activity-log/clear'))
        data = self.battles()
        self.assertEqual(data['battles'], [])
        self.assertTrue(data['notes'])
        self.assertEqual([item['reason'] for item in self.events() if item['type'] == 'history-changed'][-1],
                         'log-cleared')

    def test_pages_setup_filter_and_names_at_battle_time(self):
        a, b = self.monsters()
        for _ in range(3):
            self.start([a, b])
            self.ok(self.dm.request('POST', '/api/battle/end'))
        first = self.battles('?limit=2')
        self.assertEqual(len(first['battles']), 2)
        rest = self.battles(f'?limit=2&cursor={first["next"]}')
        self.assertEqual((len(rest['battles']), rest['next']), (1, None))
        ids = [item['battle_id'] for item in first['battles'] + rest['battles']]
        self.assertEqual(len(set(ids)), 3)
        self.assertEqual(self.client.get(f'/campaigns/{self.campaign_id}/battles?cursor=%%%').status, 400)
        self.ok(self.dm.request('POST', '/api/setups/rename', body={'name': 'default', 'new_name': 'Crypt',
                                                                    'campaign': self.campaign_id}))
        renamed = self.battles('?setup=Crypt')['battles']
        self.assertEqual(len(renamed), 3)
        self.assertEqual({(item['setup'], item['current_setup']) for item in renamed}, {('default', 'crypt')})
        self.assertEqual(len(self.battles('?setup=default')['battles']), 3)
        self.assertEqual(self.battles('?setup=elsewhere')['battles'], [])


class RateLimitTests(unittest.TestCase):
    """Its own server: the limit is per address and would affect the other tests."""

    @classmethod
    def setUpClass(cls):
        cls.server = Server(failure_limit=None).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.stop()

    def test_failed_authentication_is_rate_limited(self):
        client = Integration(self.server.admin, 'sgc_' + 'B' * 43)
        statuses = [client.get('/whoami').status for _ in range(11)]
        self.assertEqual(statuses[:10], [401] * 10)
        self.assertEqual(statuses[10], 429)
        self.assertEqual(client.get('/whoami').json['error'], 'rate_limited')
        log = self.server.log()
        self.assertIn('Integration authentication failed from 127.0.0.1', log)
        self.assertNotIn('B' * 43, log)


if __name__ == '__main__':
    unittest.main()
