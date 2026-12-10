"""Campaign Setup: the monsters of every room (battle setup) and their Markdown export.

Native SQLite storage and the statblock import fixture; the HTTP routes are covered in
test_campaign_monsters_http.py.
"""
import copy
import unittest

import test_statblock_import_service as service_tests
from test_statblock_encounters import snapshot
from python import scrying_glass_campaign_monsters as monsters
from python.scrying_glass_statblock_encounters import PRIVATE_KEY, PrivateEncounterStorage
from python.scrying_glass_statblock_model import validate_snapshot
from python.scrying_glass_statblock_service import StatblockAPIError


def rich():
    """A statblock using every layout part, with text that would otherwise be Markdown."""
    value = snapshot('5e.tools MM')
    value.update(subtitle='Small humanoid (goblinoid), neutral evil', completeness='partial')
    facts = [('speed', 'Speed', '30 ft.', None)]
    for i, key in enumerate(('str', 'dex', 'con', 'int', 'wis', 'cha')):
        facts.append((key, key.upper(), '%d (%+d)' % (8 + 2 * i, (8 + 2 * i - 10) // 2), 8 + 2 * i))
    facts += [('saving_throws', 'Saving Throws', 'Dex +6', None), ('senses', 'Senses', 'darkvision 60 ft.', None),
              ('skills', 'Skills', 'Stealth +6 *sneaky* | quiet', None), ('environment', 'Environment', 'forest', None)]
    value['facts'] = [dict(position=i, key=key, label=label, display_text=text,
                           **({'integer_value': number} if number is not None else {}))
                      for i, (key, label, text, number) in enumerate(facts)]
    value['facts'].append(dict(position=0, key='casting', label='Casting', display_text='1 action',
                               definition_id='d1'))
    value['definitions'] = [dict(local_id='d1', kind='spell', name='Sleep', source_key='sleep|phb', position=0)]
    value['warnings'] = [dict(position=0, code='unresolved', message='Variant rule not resolved')]
    rows = [('s', None, 'section', dict(label='Actions')),
            ('e', 's', 'entry', dict(label='Scimitar')),
            ('p', 'e', 'paragraph', {}),
            ('t1', 'p', 'text', dict(text='Melee hit: 5 slashing. Casts ')),
            ('r', 'p', 'reference', dict(target_definition_local_id='d1', label='sleep')),
            ('t2', 'p', 'text', dict(text=' on a ')),
            ('em', 'p', 'emphasis', {}),
            ('t3', 'em', 'text', dict(text='[target]')),
            ('br', 'p', 'line_break', {}),
            ('sp', 'p', 'species_placeholder', {}),
            ('l', 'p', 'link', dict(url='https://example.test/goblin_(rules)')),
            ('t4', 'l', 'text', dict(text='rules')),
            ('list', 's', 'list', dict(ordered=True)),
            ('li1', 'list', 'list_item', {}), ('lt1', 'li1', 'text', dict(text='First')),
            ('li2', 'list', 'list_item', {}), ('lt2', 'li2', 'text', dict(text='Second')),
            ('tab', 's', 'table', dict(label='Loot')),
            ('row1', 'tab', 'row', {}), ('c1', 'row1', 'cell', {}), ('ct1', 'c1', 'text', dict(text='d6')),
            ('c2', 'row1', 'cell', {}), ('ct2', 'c2', 'text', dict(text='Item')),
            ('row2', 'tab', 'row', {}), ('c3', 'row2', 'cell', {}), ('ct3', 'c3', 'text', dict(text='1')),
            ('c4', 'row2', 'cell', {}), ('ct4', 'c4', 'text', dict(text='Coins | gems')),
            ('dp', None, 'paragraph', dict(definition_id='d1')),
            ('dt', 'dp', 'text', dict(text='Creatures fall asleep.', definition_id='d1'))]
    positions = {}
    value['nodes'] = []
    for local, parent, kind, extra in rows:
        owner = extra.pop('definition_id', None)
        positions[(owner, parent)] = positions.get((owner, parent), -1) + 1
        value['nodes'].append(dict(local_id=local, parent_local_id=parent, definition_id=owner,
                                   position=positions[(owner, parent)], kind=kind, **extra))
    value['provenance'][0].update(provider='5e.tools', source_code='MM', source_url='https://5e.tools/bestiary.html',
                                  credits=[dict(position=0, attribution='Monster Manual', license_name='Licence',
                                                license_url='https://example.test/licence')])
    return value


class CampaignMonsterTests(service_tests.ImportFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        c = self.c
        campaign = c.active_campaign()
        self.campaign = campaign
        c.STORAGE.save_setup(campaign, 'Crypt', {'monsters': [
            dict(id='x', name='Ghoul', monster_species='Ghoul', hp=22, max_hp=22, ac=12, initiative_bonus=2)]})
        row = c.STORAGE.connection.execute('SELECT encounter_id FROM battle_setups WHERE campaign_id=? AND name=?',
                                           (campaign, 'Crypt')).fetchone()
        api = PrivateEncounterStorage(c.STORAGE)
        state = api.load(row[0])
        state[PRIVATE_KEY]['x'] = rich()
        api.save(row[0], state)
        self.active = c.active_setup_reference()['name']

    def put_live(self, monster_id, value):
        reference = self.c.active_setup_reference()
        row = self.c.STORAGE.connection.execute('SELECT encounter_id FROM battle_setups WHERE campaign_id=? AND name=?',
                                                (reference['campaign_id'], reference['name'])).fetchone()
        api = PrivateEncounterStorage(self.c.STORAGE)
        state = api.load(row[0])
        state[PRIVATE_KEY][monster_id] = value
        api.save(row[0], state)
        self.c.load_state()

    def test_rich_fixture_is_a_valid_snapshot(self):
        validate_snapshot(rich())

    def test_listing_has_every_room_with_live_values_for_the_active_setup(self):
        self.put_live('m', snapshot('Live'))
        self.c.entity('m')['hp'] = 3
        data = monsters.listing(self.c, self.campaign)
        self.assertEqual(data['campaign_id'], str(self.campaign))
        self.assertEqual([room['setup'] for room in data['rooms']], sorted([self.active, 'Crypt'], key=str.casefold))
        rooms = {room['setup']: room for room in data['rooms']}
        self.assertTrue(rooms[self.active]['active'])
        self.assertFalse(rooms['Crypt']['active'])
        live = {item['monster_id']: item for item in rooms[self.active]['monsters']}
        self.assertEqual(live['m']['hp'], 3)
        self.assertEqual((live['m']['statblock'], live['n']['statblock']), ('available', 'missing'))
        self.assertEqual(rooms['Crypt']['monsters'], [dict(monster_id='x', name='Ghoul', species='Ghoul', hp=22,
                                                           max_hp=22, ac=12, statblock='partial')])
        self.assertNotIn('nodes', repr(data))

    def test_unsaved_encounter_is_listed_first(self):
        state = copy.deepcopy(dict(self.c.STATE))
        state['active_setup'] = None
        self.c.STATE = self.c.normalize_state(state)
        rooms = monsters.listing(self.c, self.campaign)['rooms']
        self.assertEqual((rooms[0]['setup'], rooms[0]['label']), (None, monsters.UNSAVED))
        self.assertEqual([item['monster_id'] for item in rooms[0]['monsters']], ['m', 'n'])
        self.assertEqual(monsters.statblock(self.c, self.campaign, None, 'm')['live']['name'],
                         self.c.entity('m')['name'])

    def test_statblock_of_another_room_and_missing_monsters(self):
        result = monsters.statblock(self.c, self.campaign, 'Crypt', 'x')
        self.assertEqual(result['live'], dict(name='Ghoul', species='Ghoul', ac=12, hp=22, max_hp=22,
                                              initiative_bonus=2))
        self.assertEqual((result['status'], result['statblock']['source_label']), ('partial', '5e.tools MM'))
        self.assertNotIn('statblock', monsters.statblock(self.c, self.campaign, self.active, 'n'))
        for setup, ident in (('Crypt', 'm'), ('Nowhere', 'x'), (None, 'm')):
            with self.subTest(setup=setup), self.assertRaises(StatblockAPIError) as raised:
                monsters.statblock(self.c, self.campaign, setup, ident)
            self.assertEqual(raised.exception.status, 404)

    def test_other_campaigns_are_not_read(self):
        self.c.STORAGE.save_setup(self.other, 'Secret', {'monsters': [dict(id='z', name='Hidden')]})
        names = [item['name'] for room in monsters.listing(self.c, self.campaign)['rooms'] for item in room['monsters']]
        self.assertNotIn('Hidden', names)

    def test_markdown_export(self):
        text = monsters.campaign_markdown(self.c, self.campaign, '2026-12-10 21:00')
        name = monsters.campaign_name(self.c, self.campaign)
        self.assertTrue(text.startswith('# %s — monsters\n' % monsters.escape(name)))
        self.assertIn('Exported 2026-12-10 21:00 from Scrying Glass.', text)
        self.assertLess(text.index('## Room: Crypt'), text.index('## Room: %s (active)' % monsters.escape(self.active)))
        self.assertIn('| Ghoul | Ghoul | 22 / 22 | 12 | partial |', text)
        crypt = text[text.index('### Ghoul'):text.index('## Room: %s' % monsters.escape(self.active))]
        for expected in (
                '*Ghoul — Small humanoid (goblinoid), neutral evil*',
                '> Partial statblock: some source content could not be resolved. See Warnings.',
                '**Armor Class** 12  ', '**Hit Points** 22 / 22  ', '**Initiative** +2  ', '**Speed** 30 ft.  ',
                '| | Score | Mod | Save |', '| STR | 8 | −1 | −1 |', '| DEX | 10 | +0 | +6 |',
                '**Senses** darkvision 60 ft.  ', '**Skills** Stealth +6 \\*sneaky\\* \\| quiet  ',
                '#### Actions', '**Scimitar.** Melee hit: 5 slashing. Casts sleep on a *\\[target\\]*  \nGhoul'
                '[rules](https://example.test/goblin_%28rules%29)',
                '1. First', '2. Second', '*Loot*', '| d6 | Item |', '|---|---|', '| 1 | Coins \\| gems |',
                '**Environment** forest  ', '**Warnings**', '- Variant rule not resolved',
                '#### References', '##### Sleep (spell)', '**Casting** 1 action  ', 'Creatures fall asleep.',
                '#### Source and credits', '- [5e.tools · MM](https://5e.tools/bestiary.html)',
                '  - Monster Manual — [Licence](https://example.test/licence)'):
            with self.subTest(expected=expected):
                self.assertIn(expected, crypt)
        self.assertLess(crypt.index('**Skills**'), crypt.index('**Senses**'))
        self.assertNotIn('**Saving Throws**', crypt)
        self.assertIn('*No statblock loaded.*', text)
        self.assertTrue(text.endswith('\n') and not text.endswith('\n\n'))

    def test_markdown_without_monsters_and_file_names(self):
        for name in self.c.STORAGE.list_setups(self.campaign):
            self.c.STORAGE.delete_setup(self.campaign, name) if name == 'Crypt' else None
        self.c.STATE['monsters'] = []
        self.c.save_active_setup_monsters()
        self.assertTrue(monsters.campaign_markdown(self.c, self.campaign, 'now').endswith(
            'No monsters in this campaign.\n'))
        self.assertEqual(monsters.file_name('The Lost Mine: Act 1!', '3'), 'the-lost-mine-act-1-monsters.md')
        self.assertEqual(monsters.file_name('Ünïcode ✨', '3'), 'n-code-monsters.md')
        self.assertEqual(monsters.file_name('', '3'), 'campaign-3-monsters.md')

    def test_escape_removes_markup_and_line_breaks(self):
        self.assertEqual(monsters.escape('<b>#1</b>\n_x_ `y` [z](u)'), '\\<b\\>\\#1\\</b\\> \\_x\\_ \\`y\\` \\[z\\](u)')
        self.assertIsNone(monsters.safe_url('javascript:alert(1)'))
        self.assertIsNone(monsters.safe_url('https://user:pw@example.test/'))
        self.assertIsNone(monsters.safe_url('http://example.test/'))
        self.assertEqual(monsters.safe_url('https://example.test/a b'), 'https://example.test/a%20b')


if __name__ == '__main__':
    unittest.main()
