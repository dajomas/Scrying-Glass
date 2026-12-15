"""SG-TODO-043: Campaign insights from the activity logs (recap, awards, party, encounters) and the
card shown on the Client Display."""
import types
import unittest

import test_campaign_ownership as ownership_tests
import test_statblock_import_service as service_tests
from test_campaign_foes import statblock
from python.scrying_glass_admin_activity import AdminActivityMixin
from python.scrying_glass_campaign_insights import insights
from python.scrying_glass_statblock_encounters import PRIVATE_KEY, PrivateEncounterStorage

DAY1, DAY2 = '2026-12-10', '2026-12-11'
NAMES = {'b': 'Borin', 'i': 'Ilse', 'c': 'Cara', 'g1': 'Ghoul 1', 'g2': 'Ghoul 2', 'ghast': 'Ghast', 'ogre': 'Ogre'}


def row(time, round_, actor, target, action, amount=None, actor_state='alive', target_state='alive', critical=False, note=''):
    entry = dict(id=f'{time}-{actor}-{target}-{action}', timestamp=time, round=round_, active_combatant_id=actor,
                 active_combatant=NAMES[actor], active_combatant_state=actor_state, target_combatant_id=target,
                 target_combatant=NAMES[target], target_combatant_state=target_state, action=action, amount=amount, note=note)
    if critical:
        entry['critical'] = True
    return entry


def at(day, minute):
    return f'{day}T12:{minute:02d}:00+00:00'


CRYPT = [
    row(at(DAY1, 0), 1, 'b', 'g1', 'damage', 8),
    row(at(DAY1, 1), 1, 'i', 'g1', 'miss'),
    row(at(DAY1, 2), 1, 'i', 'g2', 'miss'),
    row(at(DAY1, 3), 1, 'g1', 'c', 'damage', 12),
    row(at(DAY1, 4), 2, 'b', 'g1', 'damage', 10, target_state='dead', critical=True),
    row(at(DAY1, 5), 2, 'g2', 'c', 'damage', 9, target_state='down'),
    row(at(DAY1, 6), 2, 'i', 'ghast', 'miss'),
    row(at(DAY1, 7), 3, 'ghast', 'c', 'damage', 5, target_state='down'),
    row(at(DAY1, 8), 3, 'ghast', 'c', 'death-save-failure', 1, target_state='down'),
    row(at(DAY1, 9), 3, 'i', 'g2', 'damage', 15, target_state='dead'),
    row(at(DAY1, 10), 4, 'b', 'c', 'heal', 7, target_state='alive'),
    row(at(DAY1, 11), 4, 'i', 'ghast', 'damage', 20, critical=True),
    row(at(DAY1, 12), 4, 'b', 'ghast', 'damage', 16, target_state='dead'),
    row(at(DAY1, 13), None, 'b', 'b', 'battle-end'),
]
BRIDGE = [
    row(at(DAY2, 0), 1, 'b', 'ogre', 'damage', 30),
    row(at(DAY2, 1), 1, 'i', 'ogre', 'damage', 29, target_state='dead'),
    row(at(DAY2, 2), 1, 'c', 'b', 'heal', 5),
    row(at(DAY2, 3), 1, 'c', 'c', 'combat-features', note='Cara: Death-save successes 0 → 1'),
]


class InsightsFixture(service_tests.ImportFixture):
    def setUp(self):
        super().setUp()
        c = self.c
        self.campaign = c.active_campaign()
        c.STORAGE.save_characters(self.campaign, [dict(id=ident, name=NAMES[ident], hp=20, max_hp=20) for ident in 'bic'])
        dead = lambda ident, species: dict(id=ident, name=NAMES[ident], monster_species=species, hp=0, max_hp=20, alive=False)
        self.save('Crypt', [dead('g1', 'Ghoul'), dead('g2', 'Ghoul'), dead('ghast', 'Ghast')], CRYPT,
                  g1='1 (XP 200)', g2='1 (XP 200)', ghast='2 (XP 450)')
        self.save('Bridge', [dead('ogre', 'Ogre')], BRIDGE, ogre='2 (XP 450)')

    def save(self, name, monsters, log, **challenges):
        c = self.c
        c.STORAGE.save_setup(self.campaign, name, {'monsters': monsters, 'activity_log': log})
        encounter = c.STORAGE.connection.execute('SELECT encounter_id FROM battle_setups WHERE campaign_id=? AND name=?',
                                                 (self.campaign, name)).fetchone()[0]
        api = PrivateEncounterStorage(c.STORAGE)
        state = api.load(encounter)
        state[PRIVATE_KEY].update({ident: statblock(text) for ident, text in challenges.items()})
        api.save(encounter, state)


class CampaignInsightsTests(InsightsFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.data = insights(self.c, self.campaign)
        self.rows = {row['id']: row for row in self.data['party']}

    def test_party_performance(self):
        borin, ilse, cara = self.rows['b'], self.rows['i'], self.rows['c']
        self.assertEqual((borin['dealt'], borin['hits'], borin['misses'], borin['critical'], borin['healing']), (64, 4, 0, 1, 7))
        self.assertEqual((borin['foes'], borin['xp']), (2, 650))
        self.assertEqual((ilse['dealt'], ilse['hits'], ilse['misses'], ilse['attacks'], ilse['hit_rate']), (64, 3, 3, 6, 0.5))
        self.assertEqual((ilse['foes'], ilse['xp'], ilse['critical']), (2, 650, 1))
        self.assertEqual((cara['taken'], cara['downed'], cara['death_saves'], cara['healing'], cara['hit_rate']),
                         (26, 1, [1, 1], 5, None))

    def test_recap(self):
        recap = self.data['recap']
        self.assertEqual(recap['sessions'], [DAY1, DAY2])
        self.assertEqual((recap['encounters'], recap['heroes'], recap['dealt'], recap['healing']), (2, 3, 128, 12))
        self.assertEqual((recap['foes'], recap['xp'], recap['hits'], recap['misses'], recap['critical']), (4, 1300, 7, 3, 2))
        self.assertEqual((recap['hit_rate'], recap['downed'], recap['lost']), (0.7, 1, 0))
        self.assertEqual({key: recap['biggest'][key] for key in ('amount', 'hero', 'target', 'critical', 'setup')},
                         {'amount': 30, 'hero': 'Borin', 'target': 'Ogre', 'critical': False, 'setup': 'Bridge'})
        self.assertEqual([(hero['name'], hero['share']) for hero in recap['share']], [('Borin', 0.5), ('Ilse', 0.5)])
        call = recap['closest_call']
        self.assertEqual((call['hero'], call['failures'], call['rescuer'], call['round'], call['setup']), ('Cara', 1, 'Borin', 4, 'Crypt'))

    def test_awards(self):
        awards = self.data['awards']
        self.assertEqual((awards['heaviest']['hero'], awards['heaviest']['amount']), ('Borin', 30))
        self.assertEqual((awards['medic']['hero'], awards['medic']['healing'], awards['medic']['raised']), ('Borin', 7, 1))
        self.assertEqual((awards['sharpshooter']['hero'], awards['sharpshooter']['hit_rate']), ('Borin', 1.0))
        self.assertEqual((awards['cursed']['hero'], awards['cursed']['misses']), ('Ilse', 3))
        second = self.data['per_session'][DAY2]['awards']
        self.assertEqual((second['heaviest']['amount'], second['medic']['hero'], second['sharpshooter'], second['cursed']),
                         (30, 'Cara', None, None))

    def test_per_session_party(self):
        first = {row['id']: row for row in self.data['per_session'][DAY1]['party']}
        second = {row['id']: row for row in self.data['per_session'][DAY2]['party']}
        self.assertEqual((first['b']['dealt'], second['b']['dealt'], first['i']['foes'], second['i']['foes']), (34, 30, 1, 1))

    def test_encounter_report(self):
        crypt = next(report for report in self.data['encounters'] if report['setup'] == 'Crypt')
        self.assertEqual((crypt['rounds'], crypt['minutes'], crypt['dealt'], crypt['taken']), (4, 13, 69, 26))
        self.assertEqual((crypt['foes'], crypt['foes_total'], crypt['xp'], crypt['last_foe']), (3, 3, 850, {'name': 'Ghast', 'by': 'Borin'}))
        self.assertEqual(crypt['downed'], [{'name': 'Cara', 'recovered': True}])
        self.assertEqual(crypt['race'], [{'round': 1, 'party': 8, 'foes': 12}, {'round': 2, 'party': 18, 'foes': 21},
                                         {'round': 3, 'party': 33, 'foes': 26}, {'round': 4, 'party': 69, 'foes': 26}])
        self.assertEqual([(moment['round'], moment['text']) for moment in crypt['moments']], [
            (2, 'Borin slays Ghoul 1 with a 10-point critical hit'),
            (2, 'Ghoul 2 downs Cara'),
            (3, 'Cara takes a hit at 0 HP: a failed death save'),
            (4, 'Borin heals Cara: back on their feet'),
            (4, 'Borin defeats Ghast, the last foe'),
        ])
        self.assertEqual(crypt['kinds'], ['Ghoul', 'Ghast'])
        self.assertEqual({row['hero']: (row['damage'], row['total']) for row in crypt['who_hit_whom']},
                         {'Borin': ([18, 16], 34), 'Ilse': ([15, 20], 35)})
        self.assertEqual([report['setup'] for report in self.data['encounters']], ['Crypt', 'Bridge'])

    def test_empty_campaign(self):
        other = self.c.STORAGE.create_campaign('Empty', '', 'now')
        data = insights(self.c, other)
        self.assertEqual((data['sessions'], data['encounters'], data['recap']['hit_rate'], data['recap']['biggest']), ([], [], None, None))
        self.assertEqual(data['foes']['defeated'], 0)


class InsightsAccessTests(unittest.TestCase):
    setUp = ownership_tests.OwnershipTests.setUp
    tearDown = ownership_tests.OwnershipTests.tearDown
    request = ownership_tests.OwnershipTests.request
    call = ownership_tests.OwnershipTests.call
    grant = ownership_tests.OwnershipTests.grant

    def test_only_the_owner_sees_the_admin_insights(self):
        self.grant(self.a, 'alice'); self.grant(self.b, 'bob')
        handler = AdminActivityMixin(); handler.context = self.c
        data = self.call('alice', f'/api/campaigns/{self.a}/insights', handler.campaign_insights, self.a)
        self.assertEqual(data['campaign_id'], str(self.a))
        with self.assertRaises(ownership_tests.HTTPError) as raised:
            self.call('alice', f'/api/campaigns/{self.b}/insights', handler.campaign_insights, self.b)
        self.assertEqual(raised.exception.status_code, 403)


class HTTPError(Exception):
    def __init__(self, status_code, detail=None):
        super().__init__(detail)
        self.status_code = status_code


class DisplayInsightTests(InsightsFixture, unittest.TestCase):
    """Show on display stores the card on the campaign; every display of the campaign shows it."""

    def setUp(self):
        super().setUp()
        import tempfile
        from pathlib import Path
        self.uploads = Path(tempfile.mkdtemp())
        self.addCleanup(__import__('shutil').rmtree, self.uploads, True)
        self.c.UPLOAD_DIR = self.uploads

    def image(self):
        import uuid
        name = f'{uuid.uuid4().hex}.png'
        (self.uploads / name).write_bytes(b'\x89PNG\r\n\x1a\n')
        return f'/media/{name}'

    def test_show_replace_and_hide(self):
        from python import scrying_glass_campaign_display_insight as shown
        first, second = self.image(), self.image()
        self.assertEqual(shown.put(self.c, self.campaign, first, 'Campaign recap'), {'image': first, 'title': 'Campaign recap'})
        self.assertEqual(shown.put(self.c, self.campaign, second, 'Something else')['title'], 'Campaign insights')
        self.assertFalse((self.uploads / first[7:]).exists())  # replaced card's file removed
        meta = self.c.read_campaigns()['campaigns'][str(self.campaign)]
        self.assertEqual(shown.get(meta)['image'], second)
        shown.clear(self.c, self.campaign)
        self.assertIsNone(shown.get(self.c.read_campaigns()['campaigns'][str(self.campaign)]))
        self.assertFalse((self.uploads / second[7:]).exists())

    def test_only_own_png_uploads(self):
        from python import scrying_glass_campaign_display_insight as shown
        for image in ('/media/x.png', 'https://example.test/a.png', '/media/' + 'a' * 32 + '.jpg', None):
            with self.assertRaises(self.c.HTTPException) as raised:
                shown.put(self.c, self.campaign, image, 'Campaign recap')
            self.assertEqual(raised.exception.status_code, 422)
        self.assertIsNone(shown.get({'display_insight': 'url("/media/x.png")'}))

    def test_live_display_shows_it_during_a_battle(self):
        from python import scrying_glass_campaign_display_insight as shown
        image = self.image()
        shown.put(self.c, self.campaign, image, 'Party performance')
        self.c.STATE['battle_round'] = 3
        self.assertEqual(self.c.display_state()['display']['insight'], {'image': image, 'title': 'Party performance'})
        shown.clear(self.c, self.campaign)
        self.assertNotIn('insight', self.c.display_state()['display'])

    def test_viewer_of_a_saved_campaign_sees_it(self):
        from python import scrying_glass_campaign_display_insight as shown
        from python.scrying_glass_campaign_viewers import viewers
        other = self.c.STORAGE.create_campaign('Elsewhere', '', 'now')
        image = self.image()
        shown.put(self.c, other, image, 'Encounter report')
        access = viewers(self.c)
        original = access.choices
        try:
            type(access).choices = lambda self, session: [{'id': str(other), 'name': 'Elsewhere'}]
            self.c.auth_session = lambda token: {'username': 'pat', 'role': 'client'}
            state = access.state('token', str(other))
        finally:
            type(access).choices = original.__func__ if hasattr(original, '__func__') else original
        self.assertEqual(state['viewer_source'], 'saved')
        self.assertEqual(state['display']['insight'], {'image': image, 'title': 'Encounter report'})

    def test_campaign_list_reports_the_shown_card(self):
        from python import scrying_glass_campaign_display_insight as shown
        image = self.image()
        shown.put(self.c, self.campaign, image, 'Campaign recap')
        row = next(item for item in self.c.campaigns_payload()['campaigns'] if item['id'] == str(self.campaign))
        self.assertEqual(row['display_insight'], {'image': image, 'title': 'Campaign recap'})


class DisplayInsightEndpointTests(unittest.TestCase):
    def setUp(self):
        from python.scrying_glass_admin_campaigns import AdminCampaignsMixin
        self.saved, self.changed = [], []
        self.meta = {'name': 'A'}
        async def changed():
            self.changed.append(True)
        self.c = types.SimpleNamespace(
            HTTPException=HTTPError, require_campaign=lambda ident: ident, changed=changed,
            save_image=lambda upload: self.saved.append(upload.filename) or '/media/' + 'c' * 32 + '.png',
            read_campaigns=lambda: {'campaigns': {'1': self.meta}}, write_campaigns=lambda data: None,
            UPLOAD_DIR=__import__('pathlib').Path('/nonexistent'))
        self.handler = AdminCampaignsMixin()
        self.handler.context = self.c

    def upload(self, name):
        return types.SimpleNamespace(filename=name)

    def test_show_and_hide(self):
        import asyncio
        result = asyncio.run(self.handler.show_campaign_insight('1', self.upload('card.png'), 'Foes defeated and XP'))
        self.assertEqual(result['display_insight'], {'image': '/media/' + 'c' * 32 + '.png', 'title': 'Foes defeated and XP'})
        self.assertEqual(self.saved, ['card.png'])
        result = asyncio.run(self.handler.hide_campaign_insight('1'))
        self.assertIsNone(result['display_insight'])
        self.assertEqual(len(self.changed), 2)  # displays are told both times

    def test_only_png(self):
        import asyncio
        with self.assertRaises(HTTPError) as raised:
            asyncio.run(self.handler.show_campaign_insight('1', self.upload('card.jpg'), 'Campaign recap'))
        self.assertEqual((raised.exception.status_code, self.saved), (422, []))


class DisplayInsightRouteTests(unittest.TestCase):
    def test_beacon_route_hides_like_delete(self):
        from python.scrying_glass_api_admin import ADMIN_ROUTES
        routes = {(path, method): (handler, owned) for path, handler, method, owned in ADMIN_ROUTES}
        self.assertEqual(routes[('/api/campaigns/{campaign_id}/display-insight/hide', 'POST')], ('hide_campaign_insight', True))
        self.assertEqual(routes[('/api/campaigns/{campaign_id}/display-insight', 'DELETE')], ('hide_campaign_insight', True))


class DisplayInsightAccessTests(unittest.TestCase):
    setUp = ownership_tests.OwnershipTests.setUp
    tearDown = ownership_tests.OwnershipTests.tearDown
    request = ownership_tests.OwnershipTests.request
    call = ownership_tests.OwnershipTests.call
    grant = ownership_tests.OwnershipTests.grant

    def test_only_the_owner_can_hide(self):
        from python.scrying_glass_admin_campaigns import AdminCampaignsMixin
        self.grant(self.a, 'alice'); self.grant(self.b, 'bob')
        handler = AdminCampaignsMixin(); handler.context = self.c
        async def changed():
            return None
        self.c.changed = changed
        self.assertIsNone(self.call('alice', f'/api/campaigns/{self.a}/display-insight', handler.hide_campaign_insight, self.a)['display_insight'])
        with self.assertRaises(ownership_tests.HTTPError) as raised:
            self.call('alice', f'/api/campaigns/{self.b}/display-insight', handler.hide_campaign_insight, self.b)
        self.assertEqual(raised.exception.status_code, 403)


if __name__ == '__main__':
    unittest.main()
