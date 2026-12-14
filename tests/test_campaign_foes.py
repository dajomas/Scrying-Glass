"""SG-TODO-044: foes defeated and their XP, for the whole party of a campaign."""
import asyncio
import io
import json
import types
import unittest
import zipfile

import test_bughunt_round21 as bundle_fixture
import test_campaign_ownership as ownership_tests
import test_encounter_features as feature_fixture
import test_statblock_import_service as service_tests
from test_statblock_encounters import snapshot
from python import scrying_glass_campaign_foes as foes
from python.scrying_glass_admin_activity import AdminActivityMixin
from python.scrying_glass_service_lairs import LairService
from python.scrying_glass_statblock_encounters import PRIVATE_KEY, PrivateEncounterStorage


def statblock(challenge, label='5e.tools MM'):
    value = snapshot(label)
    value['facts'] = [dict(position=0, key='challenge', label='Challenge', display_text=challenge)]
    return value


def logged(ident, name, state, timestamp):
    return dict(id=f'{ident}-{timestamp}', timestamp=timestamp, active_combatant='Borin', target_combatant_id=ident,
                target_combatant=name, target_combatant_state=state, action='damage', amount=5)


class ChallengeTests(unittest.TestCase):
    def parse(self, text, label='Source'):
        return foes.challenge(statblock(text, label))

    def test_xp_in_the_challenge_line(self):
        self.assertEqual(self.parse('2 (XP 450; PB +2)', '5e.tools MM'),
                         {'cr': '2', 'xp': 450, 'xp_lair': None, 'source': '5e.tools MM'})
        self.assertEqual(self.parse('1/4 (50 XP)')['xp'], 50)
        self.assertEqual(self.parse('5 (1,800 XP)')['xp'], 1800)
        self.assertEqual(self.parse('CR 1/4 (XP 50; PB +2)')['cr'], '1/4')

    def test_lair_xp(self):
        facts = self.parse('10 (XP 5,900, or 7,200 in lair; PB +4)')
        self.assertEqual((facts['cr'], facts['xp'], facts['xp_lair']), ('10', 5900, 7200))

    def test_thousands_separators(self):
        for text in ('17 (XP 18 000, or 20 000 in Lair; PB +6)', '17 (XP 18.000, or 20.000 in lair)',
                     '17 (XP 18\u00a0000, or 20\u202f000 in lair)', 'CR 17 (XP 18000, or 20000 in lair)'):
            facts = self.parse(text)
            self.assertEqual((facts['cr'], facts['xp'], facts['xp_lair']), ('17', 18000, 20000), text)
        self.assertEqual(self.parse('24 (62,000, or 75,000 in lair XP)')['xp_lair'], 75000)
        self.assertEqual(self.parse('24 (62,000, or 75,000 in lair XP)')['xp'], 62000)  # the table for CR 24

    def test_challenge_rating_without_xp_uses_the_table(self):
        self.assertEqual(self.parse('3')['xp'], 700)
        self.assertEqual(self.parse('1/2')['xp'], 100)

    def test_unknown(self):
        self.assertEqual(foes.challenge(None), {'cr': None, 'xp': None, 'xp_lair': None, 'source': None})
        self.assertEqual(self.parse('Varies')['xp'], None)
        self.assertEqual(foes.challenge(snapshot('Bare'))['xp'], None)

    def test_owned_facts_are_ignored(self):
        value = statblock('1 (XP 200)')
        value['facts'][0]['definition_id'] = 'd1'
        self.assertIsNone(foes.challenge(value)['xp'])


class FoesDefeatedTests(service_tests.ImportFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        c = self.c
        self.campaign = c.active_campaign()
        day1, day2 = '2026-12-10T12:00:00+00:00', '2026-12-11T12:00:00+00:00'
        monsters = [
            dict(id='x', name='Ghoul', monster_species='Ghoul', hp=0, max_hp=22, alive=False),
            dict(id='y', name='Ghoul 2', monster_species='Ghoul', hp=5, max_hp=22, alive=True),
            dict(id='o', name='Ogre Chieftain', monster_species='Ogre', hp=0, max_hp=59, alive=False, owns_lair=True),
            dict(id='z', name='Zombie', monster_species='Zombie', hp=0, max_hp=22, alive=False),
        ]
        log = [
            logged('x', 'Ghoul', 'alive', '2026-12-10T11:00:00+00:00'), logged('x', 'Ghoul', 'dead', day1),
            logged('y', 'Ghoul 2', 'dead', day1), logged('y', 'Ghoul 2', 'alive', '2026-12-10T12:05:00+00:00'),
            logged('o', 'Ogre Chieftain', 'dead', day2),
            logged('z', 'Zombie', 'dead', '2026-12-10T10:00:00+00:00'),
            logged('z', 'Zombie', 'alive', '2026-12-10T10:30:00+00:00'),
            logged('z', 'Zombie', 'dead', day2), logged('z', 'Zombie', 'dead', '2026-12-11T12:10:00+00:00'),
            logged('gone', 'Hooded figure', 'dead', day2),
            logged('hero', 'Borin', 'dead', day2),
            logged('lair-1', 'Lair', 'unknown', day2),
        ]
        c.STORAGE.save_setup(self.campaign, 'Crypt', {'monsters': monsters, 'activity_log': log})
        c.STORAGE.save_characters(self.campaign, [dict(id='hero', name='Borin', hp=0, max_hp=30)])
        row = c.STORAGE.connection.execute('SELECT encounter_id FROM battle_setups WHERE campaign_id=? AND name=?',
                                           (self.campaign, 'Crypt')).fetchone()
        api = PrivateEncounterStorage(c.STORAGE)
        state = api.load(row[0])
        state[PRIVATE_KEY].update(x=statblock('1 (XP 200; PB +2)'), y=statblock('1 (XP 200; PB +2)'),
                                  o=statblock('10 (XP 5,900, or 7,200 in lair; PB +4)'),
                                  z=statblock('1/4 (50 XP)', 'Open5e'))
        api.save(row[0], state)
        self.other = c.STORAGE.create_campaign('Elsewhere', '', 'now')
        c.STORAGE.save_setup(self.other, 'Far', {'monsters': [dict(id='q', name='Wolf', hp=0, max_hp=11, alive=False)],
                                                 'activity_log': [logged('q', 'Wolf', 'dead', day1)]})

    def test_defeated_foes(self):
        found = {foe['monster_id']: foe for foe in foes.foes(self.c, self.campaign)}
        self.assertEqual(set(found), {'x', 'o', 'z', 'gone'})
        self.assertEqual((found['x']['xp'], found['x']['cr'], found['x']['source']), (200, '1', '5e.tools MM'))
        self.assertEqual((found['o']['xp'], found['o']['lair_xp']), (7200, True))
        self.assertEqual(found['z']['defeated_at'], '2026-12-11T12:00:00+00:00')  # last dead stretch, once
        self.assertEqual((found['gone']['name'], found['gone']['xp']), ('Hooded figure', None))
        self.assertEqual(found['x']['session'], '2026-12-10')

    def test_lair_xp_only_for_the_lair_owner(self):
        self.c.STORAGE.save_setup(self.campaign, 'Cave', {'monsters': [
            dict(id='p', name='Ogre', monster_species='Ogre', hp=0, max_hp=59, alive=False)],
            'activity_log': [logged('p', 'Ogre', 'dead', '2026-12-11T13:00:00+00:00')]})
        row = self.c.STORAGE.connection.execute('SELECT encounter_id FROM battle_setups WHERE campaign_id=? AND name=?',
                                                (self.campaign, 'Cave')).fetchone()
        api = PrivateEncounterStorage(self.c.STORAGE)
        state = api.load(row[0])
        state[PRIVATE_KEY]['p'] = statblock('10 (XP 5,900, or 7,200 in lair; PB +4)')
        api.save(row[0], state)
        found = {foe['monster_id']: foe for foe in foes.foes(self.c, self.campaign)}
        self.assertEqual((found['p']['xp'], found['p']['lair_xp']), (5900, False))

    def test_a_dead_creature_that_is_alive_now_does_not_count(self):
        self.c.STORAGE.save_setup(self.campaign, 'Undone', {'monsters': [
            dict(id='u', name='Orc', hp=15, max_hp=15, alive=True)],
            'activity_log': [logged('u', 'Orc', 'dead', '2026-12-11T13:00:00+00:00')]})
        self.assertNotIn('u', {foe['monster_id'] for foe in foes.foes(self.c, self.campaign)})

    def test_live_encounter(self):
        monster = next(item for item in self.c.STATE['monsters'] if item['id'] == 'm')
        monster.update(hp=0, alive=False)
        self.c.STATE['activity_log'].append(logged('m', monster['name'], 'dead', '2026-12-11T14:00:00+00:00'))
        found = {foe['monster_id']: foe for foe in foes.foes(self.c, self.campaign)}
        self.assertEqual(found['m']['setup'], self.c.active_setup_reference()['name'])

    def test_overview(self):
        data = foes.overview(self.c, self.campaign)
        self.assertEqual((data['defeated'], data['xp'], data['xp_unknown']), (4, 200 + 7200 + 50, 1))
        rows = {(row['creature'], row['xp_each']): row for row in data['creatures']}
        self.assertEqual(rows[('Ogre', 7200)]['lair_xp'], True)
        self.assertEqual(rows[('Hooded figure', None)]['xp_total'], None)
        self.assertIsNone(data['creatures'][-1]['xp_each'])  # unknown XP last
        self.assertEqual([(s['session'], s['defeated'], s['xp']) for s in data['sessions']],
                         [('2026-12-10', 1, 200), ('2026-12-11', 3, 7250)])
        self.assertEqual(data['kinds'], 4)

    def test_other_campaign_is_separate(self):
        self.assertEqual([foe['monster_id'] for foe in foes.foes(self.c, self.other)], ['q'])


class FoesAccessTests(unittest.TestCase):
    setUp = ownership_tests.OwnershipTests.setUp
    tearDown = ownership_tests.OwnershipTests.tearDown
    request = ownership_tests.OwnershipTests.request
    call = ownership_tests.OwnershipTests.call
    grant = ownership_tests.OwnershipTests.grant

    def test_only_the_owner_sees_the_overview(self):
        self.grant(self.a, 'alice'); self.grant(self.b, 'bob')
        handler = AdminActivityMixin(); handler.context = self.c
        data = self.call('alice', f'/api/campaigns/{self.a}/foes-defeated', handler.campaign_foes_defeated, self.a)
        self.assertEqual(data['defeated'], 0)
        with self.assertRaises(ownership_tests.HTTPError) as raised:
            self.call('alice', f'/api/campaigns/{self.b}/foes-defeated', handler.campaign_foes_defeated, self.b)
        self.assertEqual(raised.exception.status_code, 403)


class HTTPError(Exception):
    def __init__(self, status_code, detail=None):
        super().__init__(detail)
        self.status_code = status_code


class LairOwnerTests(unittest.TestCase):
    def setUp(self):
        self.logged = []
        state = {'monsters': [dict(id='a', name='Dragon'), dict(id='b', name='Kobold', owns_lair=True)],
                 'characters': [dict(id='h', name='Borin')], 'lairs': [], 'battle_order': []}
        async def changed(**kwargs):
            return None
        self.c = types.SimpleNamespace(
            STATE=state, HTTPException=HTTPError, combatants_changed=changed,
            insert_into_battle_order=lambda item: None, clean_order=lambda: None,
            remember_turn_successors=lambda: None, set_turn=lambda item, turn: None,
            entities=lambda: state['monsters'] + state['characters'],
            features=types.SimpleNamespace(log=lambda *args, **kwargs: self.logged.append(args)))
        self.service = LairService(self.c)

    def owners(self):
        return [m['id'] for m in self.c.STATE['monsters'] if m.get('owns_lair')]

    def test_create_with_an_owner_moves_the_flag(self):
        item = asyncio.run(self.service.create_lair({'name': 'Cave', 'owner_id': 'a'}))
        self.assertNotIn('owner_id', item)
        self.assertEqual(self.owners(), ['a'])

    def test_update_sets_and_clears_the_owner(self):
        item = asyncio.run(self.service.create_lair({'name': 'Cave'}))
        self.assertEqual(self.owners(), [])
        asyncio.run(self.service.update_lair(item['id'], {'owner_id': 'b'}))
        self.assertEqual(self.owners(), ['b'])
        asyncio.run(self.service.update_lair(item['id'], {'name': 'Grotto'}))
        self.assertEqual(self.owners(), ['b'])  # unchanged when owner_id is not sent
        asyncio.run(self.service.update_lair(item['id'], {'owner_id': None}))
        self.assertEqual(self.owners(), [])

    def test_only_a_monster_of_the_encounter(self):
        item = asyncio.run(self.service.create_lair({'name': 'Cave'}))
        for owner in ('h', 'nobody', 7):
            with self.assertRaises(HTTPError) as raised:
                asyncio.run(self.service.update_lair(item['id'], {'owner_id': owner}))
            self.assertEqual(raised.exception.status_code, 422)

    def test_removing_the_lair_clears_the_owner(self):
        item = asyncio.run(self.service.create_lair({'name': 'Cave', 'owner_id': 'a'}))
        asyncio.run(self.service.delete_lair(item['id']))
        self.assertEqual(self.owners(), [])


class LairOwnerBundleTests(unittest.TestCase):
    setUp = bundle_fixture.BoundedCombatantImportTests.setUp
    tearDown = bundle_fixture.BoundedCombatantImportTests.tearDown
    call = feature_fixture.FeatureTests.call

    def test_the_owner_flag_travels_in_a_campaign_bundle(self):
        self.c.STATE['monsters'].append(dict(id='dragon', name='Dragon', hp=10, max_hp=10, owns_lair=True))
        self.c.save_active_setup_monsters()
        raw = self.f.export_bundle()
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            data = json.loads(archive.read('campaign.json'))
        exported = {m['id']: m.get('owns_lair') for v in data['setups'].values() for m in v.get('monsters', [])}
        self.assertEqual(exported['dragon'], True)
        result = self.call('import_bundle', raw)
        imported = {m['id']: m.get('owns_lair') for m in self.c.STORAGE.load_setup(result['campaign_id'], 'default')['monsters']}
        self.assertEqual((imported['dragon'], imported['m']), (True, None))

    def test_a_card_shown_on_the_display_is_not_exported(self):
        """SG-TODO-043: the Campaign insights card on the displays is temporary."""
        data = self.c.read_campaigns()
        meta = data['campaigns'][str(self.c.active_campaign())]
        meta.update(display_insight='/media/' + 'd' * 32 + '.png', display_insight_title='Campaign recap')
        self.c.write_campaigns(data)
        with zipfile.ZipFile(io.BytesIO(self.f.export_bundle())) as archive:
            campaign = json.loads(archive.read('campaign.json'))['campaign']
        self.assertNotIn('display_insight', campaign)
        self.assertNotIn('display_insight_title', campaign)


if __name__ == '__main__':
    unittest.main()
