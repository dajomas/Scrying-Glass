"""SG-TODO-039: the campaign background shown on the Client Display while no battle is running."""
import asyncio
import unittest

import test_bughunt_round10 as helpers
import test_statblock_import_service as service_tests
from python import scrying_glass_campaign_background as idle
from python.scrying_glass_classes import CampaignIdleBackground


class CampaignBackgroundTests(service_tests.ImportFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.campaign = self.c.active_campaign()
        self.changes = 0
        async def changed():
            self.changes += 1
        self.c.changed = changed

    def handler(self):
        cls = helpers.load_class('scrying_glass_admin_campaigns.py', 'AdminCampaignsMixin', {'__package__': 'python'})
        handler = cls(); handler.context = self.c
        return handler

    def test_stored_with_the_campaign_and_removed_with_it(self):
        idle.put(self.c, self.campaign, 'url("/media/castle.png")')
        idle.put(self.c, self.other, '#123456')
        self.assertEqual(idle.get(self.c, self.campaign), 'url("/media/castle.png")')
        self.assertEqual(self.c.read_campaigns()['campaigns'][str(self.other)]['idle_background'], '#123456')
        idle.put(self.c, self.campaign, None)
        self.assertIsNone(idle.get(self.c, self.campaign))
        self.assertNotIn('idle_background', self.c.read_campaigns()['campaigns'][str(self.campaign)])
        self.c.STORAGE.connection.execute('DELETE FROM campaigns WHERE id=?', (self.other,))
        self.assertEqual(self.c.STORAGE.connection.execute(
            "SELECT COUNT(*) FROM campaigns_attributes WHERE field_name='idle_background'").fetchone()[0], 0)

    def test_validation(self):
        self.assertEqual(idle.validate('  #102030 '), '#102030')
        self.assertIsNone(idle.validate('   '))
        self.assertIsNone(idle.validate(None))
        for bad in (5, 'x' * 4097):
            with self.subTest(bad=type(bad)), self.assertRaises(ValueError):
                idle.validate(bad)

    def test_shown_only_while_no_battle_runs(self):
        idle.put(self.c, self.campaign, 'linear-gradient(#000, #333)')
        self.assertNotIn('idle_background', self.c.display_state()['display'])  # the fixture is in round 1
        self.c.STATE['battle_round'] = 0
        self.assertEqual(self.c.display_state()['display']['idle_background'], 'linear-gradient(#000, #333)')
        self.c.begin_battle([x['id'] for x in self.c.eligible()])
        self.assertNotIn('idle_background', self.c.display_state()['display'])
        self.c.STATE['battle_round'] = 0
        self.assertIn('idle_background', self.c.display_state()['display'])
        idle.put(self.c, self.campaign, None)
        self.assertNotIn('idle_background', self.c.display_state()['display'])
        self.assertNotIn('idle_background', self.c.public_state()['display'])

    def test_campaigns_payload_has_the_value(self):
        idle.put(self.c, self.campaign, '#abcdef')
        rows = {row['id']: row for row in self.c.campaigns_payload()['campaigns']}
        self.assertEqual(rows[str(self.campaign)]['idle_background'], '#abcdef')

    def test_handlers_set_remove_and_broadcast(self):
        handler = self.handler()
        result = asyncio.run(handler.update_campaign_idle_background(
            str(self.campaign), CampaignIdleBackground(background='  #222222 ')))
        self.assertEqual(result, {'campaign_id': str(self.campaign), 'idle_background': '#222222'})
        asyncio.run(handler.update_campaign_idle_background(str(self.campaign), CampaignIdleBackground(background=None)))
        self.assertIsNone(idle.get(self.c, self.campaign))
        self.assertEqual(self.changes, 2)
        self.c.save_image = lambda image: '/media/abc.png'
        result = asyncio.run(handler.upload_campaign_idle_background_image(str(self.campaign), object()))
        self.assertEqual(result['idle_background'], 'url("/media/abc.png")')
        self.assertEqual(idle.get(self.c, self.campaign), 'url("/media/abc.png")')
        with self.assertRaises(Exception) as raised:
            asyncio.run(handler.update_campaign_idle_background('999', CampaignIdleBackground(background='#000000')))
        self.assertEqual(raised.exception.status_code, 404)


if __name__ == '__main__':
    unittest.main()
