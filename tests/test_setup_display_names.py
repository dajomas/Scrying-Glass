"""SG-TODO-046: battle setups keep the name as typed (display name) beside their setup name."""
import io
import unittest
import zipfile

from integration_server import Browser, Integration, Server


class SetupDisplayNameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = Server().start()
        cls.root = Browser(cls.server.admin)
        cls.root.login('root')
        cls.counter = 0

    @classmethod
    def tearDownClass(cls):
        cls.server.stop()

    def ok(self, response, status=200):
        self.assertEqual(response.status, status, response.body[:400])
        return response.json

    def campaign(self, activate=True):
        type(self).counter += 1
        name = f'Display {self.counter}'
        data = self.ok(self.root.request('POST', '/api/campaigns', body={'name': name, 'activate': activate}))
        return next(item['id'] for item in data['campaigns'] if item['name'] == name)

    def entry(self, campaign):
        data = self.ok(self.root.request('GET', '/api/campaigns'))
        return next(item for item in data['campaigns'] if item['id'] == campaign)

    def test_new_save_and_rename_keep_the_typed_name(self):
        campaign = self.campaign()
        created = self.ok(self.root.request('POST', '/api/setups/new', body={'name': ' 04  Silent Room! ', 'campaign': campaign}))
        self.assertEqual((created['name'], created['display_name']), ('04-silent-room', '04 Silent Room!'))
        entry = self.entry(campaign)
        self.assertIn('04-silent-room', entry['setups'])  # Looking Glass's list is unchanged
        self.assertEqual(entry['setup_display_names'], {'04-silent-room': '04 Silent Room!'})
        listed = self.ok(self.root.request('GET', f'/api/setups?campaign={campaign}'))
        self.assertEqual(listed['display_names'], {'04-silent-room': '04 Silent Room!'})

        saved = self.ok(self.root.request('POST', '/api/setups/save', body={'name': '04 Silent Room!', 'campaign': campaign}))
        self.assertEqual(saved['display_name'], '04 Silent Room!')
        spelled = self.ok(self.root.request('POST', '/api/setups/rename', body={
            'name': '04-silent-room', 'new_name': '04 SILENT ROOM', 'campaign': campaign}))
        self.assertEqual((spelled['name'], spelled['display_name']), ('04-silent-room', '04 SILENT ROOM'))
        renamed = self.ok(self.root.request('POST', '/api/setups/rename', body={
            'name': '04-silent-room', 'new_name': 'The Crypt (B2)', 'campaign': campaign}))
        self.assertEqual((renamed['name'], renamed['display_name'], renamed['old_display_name']),
                         ('the-crypt-b2', 'The Crypt (B2)', '04 SILENT ROOM'))
        self.assertEqual(self.entry(campaign)['setup_display_names'], {'the-crypt-b2': 'The Crypt (B2)'})

        plain = self.ok(self.root.request('POST', '/api/setups/rename', body={
            'name': 'the-crypt-b2', 'new_name': 'the-crypt-b2', 'campaign': campaign}))
        self.assertNotIn('display_name', plain)
        self.assertEqual(self.entry(campaign)['setup_display_names'], {})

    def test_copy_move_delete_and_bundles(self):
        source = self.campaign()
        self.ok(self.root.request('POST', '/api/setups/new', body={'name': 'Hall of Bones', 'campaign': source}))
        target = self.campaign(activate=False)
        self.ok(self.root.request('POST', f'/api/campaigns/{target}/setups',
                                  body={'setup': 'hall-of-bones', 'from_campaign': source, 'mode': 'copy'}))
        self.assertEqual(self.entry(target)['setup_display_names'], {'hall-of-bones': 'Hall of Bones'})

        response = self.root.request('GET', '/api/campaign-bundle')
        self.assertEqual(response.status, 200)
        with zipfile.ZipFile(io.BytesIO(response.body)) as bundle:
            manifest = bundle.read('campaign.json').decode()
        self.assertIn('"setup_display_names"', manifest)
        boundary = 'sgboundary7'
        body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="b.zip"\r\n'
                'Content-Type: application/zip\r\n\r\n').encode() + response.body + f'\r\n--{boundary}--\r\n'.encode()
        imported = self.ok(self.root.request('POST', '/api/campaign-bundle', raw=body, headers={
            'Content-Type': f'multipart/form-data; boundary={boundary}'}))
        self.assertEqual(self.entry(imported['campaign_id'])['setup_display_names'], {'hall-of-bones': 'Hall of Bones'})

        self.ok(self.root.request('DELETE', f'/api/setups/hall-of-bones?campaign={source}'))
        self.assertNotIn('hall-of-bones', self.entry(source)['setup_display_names'])
        self.assertEqual(self.entry(target)['setup_display_names'], {'hall-of-bones': 'Hall of Bones'})

    def test_integration_api_reports_the_display_name(self):
        campaign = self.campaign(activate=False)
        token = self.ok(self.root.request('POST', f'/api/campaigns/{campaign}/integration-tokens',
                                          body={'name': 'LG', 'scopes': 'read write'}), 201)['created']['token']
        client = Integration(self.server.admin, token)
        created = self.ok(client.post(f'/campaigns/{campaign}/setups', {'name': '05 The Crypt'}), 201)
        self.assertEqual((created['name'], created['display_name']), ('05-the-crypt', '05 The Crypt'))
        again = self.ok(client.post(f'/campaigns/{campaign}/setups', {'name': '05 the crypt', 'if_absent': True}))
        self.assertEqual(again['display_name'], '05 The Crypt')  # an existing setup is not changed
        setups = self.ok(client.get(f'/campaigns/{campaign}'))['setups']
        self.assertIn({'id': created['id'], 'name': '05-the-crypt', 'display_name': '05 The Crypt'}, setups)
        self.assertIn('default', [item['display_name'] for item in setups])
        monsters = self.ok(client.get(f'/campaigns/{campaign}/setups/05%20The%20Crypt/monsters'))
        self.assertEqual((monsters['setup'], monsters['setup_display_name']), ('05-the-crypt', '05 The Crypt'))


class DisplayNameUnitTests(unittest.TestCase):
    def test_clean(self):
        from python.scrying_glass_setup_display_names import clean
        self.assertEqual(clean('  a \t b\n c  '), 'a b c')
        self.assertEqual(clean('x\x00y'), 'xy')
        self.assertIsNone(clean('   '))
        self.assertEqual(len(clean('a' * 300)), 100)


if __name__ == '__main__':
    unittest.main()
