"""SG-TODO-041/042: critical hits and the battle round in the activity log, and turn-change entries."""
import asyncio
import csv
import io
import types
import unittest

import test_battle_reactions as reactions
import test_bughunt_round10 as helpers
from python import scrying_glass_campaign_activity as campaign_activity
from python.scrying_glass_admin_activity import AdminActivityMixin
from python.scrying_glass_classes import BattleStart
from python.scrying_glass_database_transactions import transactional_handler
from python.scrying_glass_feature_rules import apply_hp
from python.scrying_glass_turn_rules import can_take_turn, permanently_dead


class LogCriticalRoundTests(unittest.TestCase):
    setUp = reactions.ReactionTests.setUp
    tearDown = reactions.ReactionTests.tearDown
    submit = reactions.ReactionTests.submit
    start = reactions.ReactionTests.start  # m (Goblin, turn), n (Mephit B), c (Cleric); round 1

    def handler(self):
        cls = helpers.load_class('scrying_glass_admin_battle.py', 'AdminBattleMixin',
            dict(apply_hp=apply_hp, can_take_turn=can_take_turn, permanently_dead=permanently_dead))
        handler = cls(); handler.context = self.c
        return handler

    def call(self, name, *args):
        return asyncio.run(transactional_handler(self.c, getattr(self.handler(), name))(*args))

    def entries(self, action):
        return [x for x in self.c.STATE['activity_log'] if x['action'] == action]

    def test_critical_damage_rows_are_marked(self):
        self.start()
        self.submit([dict(target_id='c', action='damage', amount=5, critical_hit=True),
                     dict(target_id='n', action='damage', amount=1),
                     dict(source_id='c', target_id='m', action='damage', amount=2, critical_hit=True),
                     dict(target_id='c', action='heal', amount=1)])
        damage = self.entries('damage')
        self.assertEqual([(x['target_combatant_id'], x.get('critical')) for x in damage],
                         [('c', True), ('n', None), ('m', True)])
        self.assertNotIn('critical', self.entries('heal')[0])

    def test_entries_carry_the_round_during_a_battle_only(self):
        self.c.STATE['battle_round'] = 0
        self.c.features.log('effect-added', self.c.entity('c'), note='Bless')
        self.assertNotIn('round', self.c.STATE['activity_log'][-1])
        self.start()
        before = len(self.c.STATE['activity_log'])
        self.submit([dict(target_id='c', action='miss'), dict(target_id='n', action='damage', amount=4)])
        new = self.c.STATE['activity_log'][before:]
        self.assertGreaterEqual(len(new), 2)
        self.assertEqual({x.get('round') for x in new}, {1})
        self.c.STATE['battle_round'] = 3
        self.c.log_hp_change(self.c.entity('c'), -1)
        self.assertEqual(self.c.STATE['activity_log'][-1]['round'], 3)

    def test_turn_changes_are_logged(self):
        for ident, value in (('m', 15), ('c', 5)):
            self.c.entity(ident)['initiative'] = value
        self.call('battle_start', BattleStart(order=[x['id'] for x in self.c.eligible()]))
        first = self.c.active_combatant()
        start, = self.entries('battle-start')
        self.assertEqual((start['round'], start['target_combatant_id'], start['note']),
                         (1, first['id'], f"Round 1: {first['name']}'s turn"))
        self.call('battle_next')
        second = self.c.active_combatant()
        turn, = self.entries('turn')
        self.assertEqual((turn['round'], turn['note']), (1, f"Round 1: {second['name']}'s turn"))
        self.call('battle_previous')
        back, = self.entries('turn-back')
        self.assertEqual((back['round'], back['target_combatant_id'], back['note']),
                         (1, first['id'], f"Round 1: {first['name']}'s turn (moved back)"))
        for _ in range(len(self.c.STATE['battle_order'])):
            self.call('battle_next')
        self.assertEqual(self.entries('turn')[-1]['round'], 2)
        self.call('battle_end')
        end, = self.entries('battle-end')
        self.assertEqual((end['round'], end['note']), (2, 'Battle ended in round 2'))
        self.assertEqual(self.c.STATE['battle_round'], 0)

    def test_no_battle_end_entry_without_a_battle(self):
        self.c.STATE['battle_round'] = 0
        self.call('battle_end')
        self.assertEqual(self.entries('battle-end'), [])

    def test_row_undo_label_names_a_critical_hit(self):
        self.start()
        row, = self.submit([dict(target_id='c', action='damage', amount=5, critical_hit=True)])['rows']
        self.assertEqual(row['label'], 'Damage 5 to Cleric from Goblin (critical hit)')

    def test_exports_have_round_and_critical_columns(self):
        self.start()
        self.submit([dict(target_id='c', action='damage', amount=5, critical_hit=True)])
        self.c.Response = lambda **kwargs: types.SimpleNamespace(**kwargs)
        self.c.io, self.c.csv = io, csv
        handler = AdminActivityMixin(); handler.context = self.c
        content = asyncio.run(handler.export_activity_log_csv()).content
        self.assertTrue(content.startswith('\ufeff'))  # Excel reads the file as UTF-8
        rows = list(csv.DictReader(io.StringIO(content.removeprefix('\ufeff'))))
        self.assertEqual(list(rows[0])[:3], ['id', 'timestamp', 'round'])
        damage = [r for r in rows if r['action'] == 'damage'][-1]
        self.assertEqual((damage['round'], damage['critical']), ('1', 'True'))
        self.assertIn('critical', campaign_activity.FIELDS)
        self.assertLess(campaign_activity.FIELDS.index('round'), campaign_activity.FIELDS.index('active_combatant_id'))


if __name__ == '__main__':
    unittest.main()
