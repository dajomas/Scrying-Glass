"""Requirements from SPEC.md that had no test, against a real server process.

Each test names the requirement it verifies (SG-SPEC-<area>-<number>).
"""
import io
import json
import unittest
import uuid
import zipfile

from integration_server import Browser, Integration, Server

PNG = bytes.fromhex('89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489'
                    '0000000d49444154789c63000100000500010d0a2db40000000049454e44ae426082')


def multipart(field, filename, content, content_type):
    boundary = 'spec' + uuid.uuid4().hex
    body = (f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"; filename="{filename}"\r\n'
            f'Content-Type: {content_type}\r\n\r\n').encode() + content + f'\r\n--{boundary}--\r\n'.encode()
    return body, {'Content-Type': f'multipart/form-data; boundary={boundary}'}


class SpecFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = Server().start()
        cls.root = Browser(cls.server.admin)
        cls.root.login('root')

    @classmethod
    def tearDownClass(cls):
        cls.server.stop()

    def ok(self, response, status=200):
        self.assertEqual(response.status, status, response.body[:400])
        return response.json

    def campaign(self, activate=True):
        name = 'Spec ' + uuid.uuid4().hex[:8]
        data = self.ok(self.root.request('POST', '/api/campaigns', body={'name': name, 'activate': activate}))
        return next(item['id'] for item in data['campaigns'] if item['name'] == name)

    def state(self):
        return self.ok(self.root.request('GET', '/api/state'))

    def monsters(self, name='Goblin', quantity=1, hp=7):
        return self.ok(self.root.request('POST', '/api/monsters', form={
            'name': name, 'monster_species': name.lower(), 'ac': '12', 'hprangestart': str(hp), 'hprangeend': '',
            'color': '#aa3333', 'quantity': str(quantity)}))

    def entry(self, campaign):
        data = self.ok(self.root.request('GET', '/api/campaigns'))
        return next(item for item in data['campaigns'] if item['id'] == campaign)

    def token(self, campaign):
        created = self.ok(self.root.request('POST', f'/api/campaigns/{campaign}/integration-tokens',
                                            body={'name': 'spec', 'scopes': 'read'}), 201)
        return Integration(self.server.admin, created['created']['token'])


class BattleSetupTests(SpecFixture):
    def test_030_001_setup_operations_need_the_active_campaign(self):
        """SG-SPEC-030-001: New, Save and Load are refused (409) for a campaign that is not active."""
        self.campaign()
        other = self.campaign(activate=False)
        for path in ('/api/setups/new', '/api/setups/save', '/api/setups/load'):
            response = self.root.request('POST', path, body={'name': 'default', 'campaign': other})
            self.assertEqual(response.status, 409, path)
            self.assertIn('Activate this campaign', response.json['detail'])

    def test_030_005_monster_changes_are_saved_into_the_loaded_setup(self):
        """SG-SPEC-030-005: a monster change reaches the loaded setup without Save."""
        campaign = self.campaign()
        goblin, = self.monsters()
        self.ok(self.root.request('PATCH', f'/api/monsters/{goblin["id"]}', body={'hp': 3}))
        self.ok(self.root.request('POST', '/api/setups/new', body={'name': 'Elsewhere', 'campaign': campaign}))
        saved = self.ok(self.token(campaign).get(f'/campaigns/{campaign}/setups/default/monsters'))
        self.assertFalse(saved['live'])
        self.assertEqual([item['hp'] for item in saved['monsters']], [3])
        self.ok(self.root.request('POST', '/api/setups/load', body={'name': 'default', 'campaign': campaign}))
        self.assertEqual([item['hp'] for item in self.state()['monsters']], [3])

    def test_030_009_background_files_survive_deleting_a_setup(self):
        """SG-SPEC-030-009: the background is saved with the setup; its file stays when the setup is deleted."""
        campaign = self.campaign()
        self.ok(self.root.request('POST', '/api/setups/new', body={'name': 'Cave', 'campaign': campaign}))
        body, headers = multipart('image', 'cave.png', PNG, 'image/png')
        uploaded = self.ok(self.root.request('POST', '/api/display/background-image', raw=body, headers=headers))
        self.ok(self.root.request('POST', '/api/setups/save', body={'name': 'Cave', 'campaign': campaign}))
        self.ok(self.root.request('POST', '/api/setups/load', body={'name': 'default', 'campaign': campaign}))
        self.assertNotEqual(self.state()['display']['background'], uploaded['background'])
        self.ok(self.root.request('POST', '/api/setups/load', body={'name': 'cave', 'campaign': campaign}))
        self.assertEqual(self.state()['display']['background'], uploaded['background'])
        self.ok(self.root.request('DELETE', f'/api/setups/cave?campaign={campaign}'))
        image = Browser(self.server.admin).request('GET', uploaded['image_url'])
        self.assertEqual((image.status, image.body), (200, PNG))

    def test_030_013_setup_ids_survive_renames_saves_and_moves(self):
        """SG-SPEC-030-013: the setup ID stays through rename, save and move; a copy gets a new ID."""
        source = self.campaign()
        self.ok(self.root.request('POST', '/api/setups/new', body={'name': 'Vault', 'campaign': source}))
        ids = lambda campaign: {item['name']: item['id'] for item in
                                self.ok(self.token(campaign).get(f'/campaigns/{campaign}'))['setups']}
        before = ids(source)['vault']
        self.ok(self.root.request('POST', '/api/setups/rename', body={'name': 'vault', 'new_name': 'Vault 2',
                                                                      'campaign': source}))
        self.ok(self.root.request('POST', '/api/setups/save', body={'name': 'vault-2', 'campaign': source}))
        self.assertEqual(ids(source)['vault-2'], before)
        target = self.campaign(activate=False)
        self.ok(self.root.request('POST', f'/api/campaigns/{target}/setups',
                                  body={'setup': 'vault-2', 'from_campaign': source, 'mode': 'copy'}))
        self.assertNotEqual(ids(target)['vault-2'], before)
        self.ok(self.root.request('POST', '/api/setups/load', body={'name': 'default', 'campaign': source}))
        third = self.campaign(activate=False)
        self.ok(self.root.request('POST', f'/api/campaigns/{third}/setups',
                                  body={'setup': 'vault-2', 'from_campaign': source, 'mode': 'move'}))
        self.assertEqual(ids(third)['vault-2'], before)

    def test_030_015_a_taken_name_gets_a_numbered_suffix(self):
        """SG-SPEC-030-015: copying or moving into a campaign that has the name gives -2, -3, ..."""
        source = self.campaign()
        self.ok(self.root.request('POST', '/api/setups/new', body={'name': 'Hall', 'campaign': source}))
        self.ok(self.root.request('POST', '/api/setups/load', body={'name': 'default', 'campaign': source}))
        target = self.campaign(activate=False)
        for _ in range(2):
            self.ok(self.root.request('POST', f'/api/campaigns/{target}/setups',
                                      body={'setup': 'hall', 'from_campaign': source, 'mode': 'copy'}))
        self.ok(self.root.request('POST', f'/api/campaigns/{target}/setups',
                                  body={'setup': 'hall', 'from_campaign': source, 'mode': 'move'}))
        self.assertEqual(sorted(self.entry(target)['setups']), ['default', 'hall', 'hall-2', 'hall-3'])

    def prepare_effects(self, campaign):
        """Monsters Ogre (concentrating) and Wolf, a character Cleric (concentrating), and effects on Wolf."""
        ogre, = self.monsters('Ogre', hp=30)
        wolf, = self.monsters('Wolf', hp=11)
        cleric = self.ok(self.root.request('POST', '/api/characters', body={'name': 'Cleric', 'color': '#2255aa', 'hp': 20}))
        cleric_id = cleric.get('id') or next(item['id'] for item in self.state()['characters'] if item['name'] == 'Cleric')
        add = lambda body: self.ok(self.root.request('POST', f'/api/combatants/{wolf["id"]}/effects', body=body))
        add({'name': 'From ogre', 'source_id': ogre['id'], 'concentration': True})
        add({'name': 'From cleric', 'source_id': cleric_id, 'concentration': True})
        add({'name': 'Cleric source, no concentration', 'source_id': cleric_id})
        add({'name': 'Timed on cleric', 'timing': 'end', 'turns': 2, 'anchor_id': cleric_id})
        add({'name': 'Timed on ogre', 'timing': 'start', 'turns': 3, 'anchor_id': ogre['id']})
        self.ok(self.root.request('POST', '/api/setups/save', body={'name': 'Den', 'campaign': campaign}))
        return ogre, wolf

    def effects_of(self, monsters, name='Wolf'):
        wolf = next(item for item in monsters if item['name'].startswith(name))
        return {effect['name']: effect for effect in wolf['effects']}

    def check_unlinked(self, effects, ogre_id):
        self.assertNotIn('From cleric', effects)                         # concentration on an outside source
        self.assertIsNone(effects['Cleric source, no concentration']['source_id'])
        self.assertEqual((effects['Timed on cleric']['timing'], effects['Timed on cleric']['turns'],
                          effects['Timed on cleric']['anchor_id']), ('manual', None, None))
        self.assertEqual(effects['From ogre']['source_id'], ogre_id)
        self.assertEqual((effects['Timed on ogre']['timing'], effects['Timed on ogre']['anchor_id']), ('start', ogre_id))

    def test_030_018_import_keeps_links_between_imported_monsters_only(self):
        """SG-SPEC-030-018: imported effects get new IDs; links between imported monsters follow them;
        links to the campaign's characters stay; links to monsters that were not imported go
        (concentration dropped, a timed effect becomes manual)."""
        campaign = self.campaign()
        ogre, wolf = self.prepare_effects(campaign)
        old_ids = {effect['id'] for effect in self.effects_of(self.state()['monsters']).values()}
        cleric_id = next(item['id'] for item in self.state()['characters'] if item['name'] == 'Cleric')
        self.ok(self.root.request('POST', '/api/setups/new', body={'name': 'Copy', 'campaign': campaign}))
        self.ok(self.root.request('POST', '/api/setups/import', body={'name': 'den', 'kind': 'monsters',
                                                                      'campaign': campaign, 'life_filter': 'all'}))
        monsters = self.state()['monsters']
        new_ogre = next(item for item in monsters if item['name'].startswith('Ogre'))
        self.assertNotEqual(new_ogre['id'], ogre['id'])
        effects = self.effects_of(monsters)
        self.assertFalse(old_ids & {effect['id'] for effect in effects.values()})
        self.assertEqual(effects['From ogre']['source_id'], new_ogre['id'])
        self.assertEqual(effects['Timed on ogre']['anchor_id'], new_ogre['id'])
        self.assertEqual(effects['From cleric']['source_id'], cleric_id)
        self.assertEqual(effects['Timed on cleric']['anchor_id'], cleric_id)

        # Only the wolf (dead) comes along: the ogre's links go.
        self.ok(self.root.request('POST', '/api/setups/load', body={'name': 'den', 'campaign': campaign}))
        wolf_now = next(item for item in self.state()['monsters'] if item['name'].startswith('Wolf'))
        self.ok(self.root.request('PATCH', f'/api/monsters/{wolf_now["id"]}', body={'hp_delta': -50}))
        self.ok(self.root.request('POST', '/api/setups/save', body={'name': 'Den', 'campaign': campaign}))
        self.ok(self.root.request('POST', '/api/setups/new', body={'name': 'Only dead', 'campaign': campaign}))
        self.ok(self.root.request('POST', '/api/setups/import', body={'name': 'den', 'kind': 'monsters',
                                                                      'campaign': campaign, 'life_filter': 'dead'}))
        monsters = self.state()['monsters']
        self.assertEqual([item['name'][:4] for item in monsters], ['Wolf'])
        effects = self.effects_of(monsters)
        self.assertNotIn('From ogre', effects)
        self.assertEqual((effects['Timed on ogre']['timing'], effects['Timed on ogre']['turns'],
                          effects['Timed on ogre']['anchor_id']), ('manual', None, None))

    def test_030_019_copied_setups_lose_links_to_the_source_roster(self):
        """SG-SPEC-030-019: a copied setup keeps links between its own monsters and drops the rest."""
        source = self.campaign()
        ogre, wolf = self.prepare_effects(source)
        self.ok(self.root.request('POST', '/api/setups/load', body={'name': 'default', 'campaign': source}))
        target = self.campaign(activate=False)
        self.ok(self.root.request('POST', f'/api/campaigns/{target}/setups',
                                  body={'setup': 'den', 'from_campaign': source, 'mode': 'copy'}))
        self.ok(self.root.request('POST', f'/api/campaigns/{target}/activate'))
        self.ok(self.root.request('POST', '/api/setups/load', body={'name': 'den', 'campaign': target}))
        self.check_unlinked(self.effects_of(self.state()['monsters']), ogre['id'])


class CharacterImportTests(SpecFixture):
    def upload(self, text):
        body, headers = multipart('csv_file', 'roster.csv', text.encode('utf-8'), 'text/csv')
        return self.root.request('POST', '/api/characters/import-csv', raw=body, headers=headers)

    def test_040_012_csv_import(self):
        """SG-SPEC-040-012: UTF-8 (BOM allowed), trimmed case-insensitive headers, name required,
        a negative HP stored as 0, a negative maximum refused, the documented booleans."""
        self.campaign()
        before = len(self.state()['characters'])
        data = self.ok(self.upload('\ufeff Name ,HP,MAX_HP, Visible \nAria,7,10,no\nBorin,12,12,Y\nCora,-3,8,off\n'))
        self.assertEqual(data['count'], 3)
        rows = {item['name']: item for item in self.state()['characters'][before:]}
        self.assertEqual({name: (item['hp'], item['max_hp'], item['visible']) for name, item in rows.items()},
                         {'Aria': (7, 10, False), 'Borin': (12, 12, True), 'Cora': (0, 8, False)})
        for text in ('name,hp\n,5\n', 'name,max_hp\nEli,-4\n', 'name,visible\nFen,maybe\n',
                     'name,hp\n', 'hp\n5\n'):
            response = self.upload(text)
            self.assertEqual(response.status, 400, text)
        latin = self.root.request('POST', '/api/characters/import-csv',
                                  **dict(zip(('raw', 'headers'), multipart('csv_file', 'r.csv', 'name\nJos\xe9\n'.encode('latin-1'), 'text/csv'))))
        self.assertEqual(latin.status, 400)
        self.assertEqual(len(self.state()['characters']), before + 3)


class ActivityLogTests(SpecFixture):
    def test_090_005_undo_and_restore_add_entries_and_remove_none(self):
        """SG-SPEC-090-005: Undo and a checkpoint restore append to the log; earlier entries stay."""
        self.campaign()
        goblin, = self.monsters()
        checkpoint = self.ok(self.root.request('POST', '/api/checkpoints', body={'name': 'Before'}))
        self.ok(self.root.request('PATCH', f'/api/monsters/{goblin["id"]}', body={'hp_delta': -2}))
        logged = [entry['id'] for entry in self.state()['activity_log']]
        undo = self.ok(self.root.request('GET', '/api/features'))['undo']
        self.ok(self.root.request('POST', '/api/battle/undo', body={'id': undo['id']}))
        after_undo = self.state()['activity_log']
        self.assertEqual([entry['id'] for entry in after_undo][:len(logged)], logged)
        self.assertEqual(after_undo[-1]['action'], 'undo')
        ident = checkpoint.get('id') or checkpoint.get('checkpoint', {}).get('id')
        preview = self.ok(self.root.request('GET', f'/api/checkpoints/{ident}'))
        self.ok(self.root.request('POST', f'/api/checkpoints/{ident}/restore',
                                  body={'confirm': True, 'revision': preview['revision']}))
        after_restore = self.state()['activity_log']
        self.assertEqual([entry['id'] for entry in after_restore][:len(after_undo)], [entry['id'] for entry in after_undo])
        self.assertEqual(after_restore[-1]['action'], 'checkpoint-restored')


def bundle(manifest=None, members=(), *, raw_manifest=None):
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
        if raw_manifest is not None or manifest is not None:
            archive.writestr('campaign.json', raw_manifest if raw_manifest is not None else json.dumps(manifest))
        for name, content in members:
            archive.writestr(name, content)
    return output.getvalue()


class BundleLimitTests(SpecFixture):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.root.request('POST', '/api/campaigns', body={'name': 'Bundle source', 'activate': True})
        cls.valid = json.loads(zipfile.ZipFile(io.BytesIO(cls.root.request('GET', '/api/campaign-bundle').body))
                               .read('campaign.json'))

    def upload(self, raw):
        body, headers = multipart('file', 'bundle.zip', raw, 'application/zip')
        return self.root.request('POST', '/api/campaign-bundle', raw=body, headers=headers)

    def refused(self, raw, what):
        response = self.upload(raw)
        self.assertIn(response.status, (400, 413, 422), (what, response.status, response.body[:200]))

    def test_100_009_the_valid_bundle_is_accepted(self):
        """SG-SPEC-100-009 (control): the unchanged export imports."""
        self.ok(self.upload(bundle(self.valid)))

    def test_100_009_limits_and_content_checks(self):
        """SG-SPEC-100-009: expansion, member count, manifest size, setups, image types, paths,
        duplicates, empty and missing images are refused."""
        manifest = dict(self.valid)
        self.refused(bundle(manifest, [('media/huge.png', b'\0' * (100 * 1024 * 1024 + 1))]), 'expanded size')
        self.refused(bundle(manifest, [(f'media/{n}.png', PNG) for n in range(1000)]), 'more than 1,000 files')
        self.refused(bundle(raw_manifest=' ' * (10 * 1024 * 1024 + 1)), 'manifest over 10 MiB')
        many = dict(manifest, setups={f'room-{n}': next(iter(manifest['setups'].values())) for n in range(201)})
        self.refused(bundle(many), 'more than 200 setups')
        self.refused(bundle(manifest, [('media/../evil.png', PNG)]), 'unsafe path')
        self.refused(bundle(manifest, [('other/x.png', PNG)]), 'outside media/')
        self.refused(bundle(manifest, [('media/a.png', PNG), ('media/a.png', PNG)]), 'duplicate members')
        self.refused(bundle(manifest, [('media/a.svg', b'<svg/>')]), 'unsupported image type')
        self.refused(bundle(manifest, [('media/empty.png', b'')]), 'empty media')
        missing = json.loads(json.dumps(manifest))
        missing['campaign']['idle_background'] = 'url("/media/missing.png")'
        self.refused(bundle(missing), 'missing referenced image')
        self.refused(bundle(None, [('media/a.png', PNG)]), 'no manifest')
        self.refused(b'not a zip', 'not a zip')


class ServerOptionTests(unittest.TestCase):
    def test_150_004_command_line_overrides_the_configuration(self):
        """SG-SPEC-150-004: --client-port overrides network.client_port from the configuration file."""
        from integration_server import free_ports
        port, = free_ports(1)
        server = Server(extra_args=['--client-port', str(port)])
        configured = server.ports[1]
        server.ports[1] = port  # start() waits for the ports in this list
        try:
            server.start()
            self.assertEqual(Browser(f'http://127.0.0.1:{port}').request('GET', '/login').status, 200)
            import socket
            with self.assertRaises(OSError):
                socket.create_connection(('127.0.0.1', configured), timeout=0.5).close()
        finally:
            server.stop()


if __name__ == '__main__':
    unittest.main()
