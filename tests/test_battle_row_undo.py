"""SG-TODO-037: undo one applied Battle actions row while its target is exactly as the row left it."""
import asyncio
import copy
import unittest

import test_battle_reactions as reactions
import test_bughunt_round10 as helpers
from python.scrying_glass_classes import BattleActionRowUndo
from python.scrying_glass_database_transactions import transactional_handler
from python.scrying_glass_feature_rules import apply_hp
from python.scrying_glass_turn_rules import can_take_turn, permanently_dead


class RowUndoTests(unittest.TestCase):
    setUp = reactions.ReactionTests.setUp
    tearDown = reactions.ReactionTests.tearDown
    submit = reactions.ReactionTests.submit
    start = reactions.ReactionTests.start  # m (Goblin, 12 HP, turn), n (Mephit B, 4 HP), c (Cleric, 20 HP)

    def handler(self):
        cls = helpers.load_class('scrying_glass_admin_battle.py', 'AdminBattleMixin',
            dict(apply_hp=apply_hp, can_take_turn=can_take_turn, permanently_dead=permanently_dead))
        handler = cls(); handler.context = self.c
        return handler

    def undo(self, row):
        return asyncio.run(transactional_handler(self.c, self.handler().undo_battle_action_row)(
            BattleActionRowUndo(token=row['token'])))

    def refused(self, row, status):
        before = copy.deepcopy(self.c.STATE)
        with self.assertRaises(Exception) as raised:
            self.undo(row)
        self.assertEqual(raised.exception.status_code, status)
        self.assertEqual(self.c.STATE, before)
        return raised.exception.detail

    def undone(self):
        return [x['note'] for x in self.c.STATE['activity_log'] if x['action'] == 'row-undone']

    def test_damage_row_is_undone_and_logged(self):
        self.start()
        rows = self.submit([dict(target_id='c', action='damage', amount=5)])['rows']
        self.assertEqual(rows[0]['label'], 'Damage 5 to Cleric from Goblin')
        self.assertEqual(self.c.entity('c')['hp'], 15)
        self.assertEqual(self.undo(rows[0])['undone'], 'Damage 5 to Cleric from Goblin')
        self.assertEqual(self.c.entity('c')['hp'], 20)
        self.assertEqual(self.undone(), ['Undo of Damage 5 to Cleric from Goblin; Cleric: HP 15 → 20/20'])
        self.assertEqual(len([x for x in self.c.STATE['activity_log'] if x['action'] == 'damage']), 1)
        self.c.load_state()
        self.assertEqual(self.c.entity('c')['hp'], 20)

    def test_only_that_row_of_a_batch_is_undone(self):
        self.start()
        rows = self.submit([dict(target_id='c', action='damage', amount=5),
                            dict(target_id='n', action='damage', amount=1)])['rows']
        self.undo(rows[0])
        self.assertEqual((self.c.entity('c')['hp'], self.c.entity('n')['hp']), (20, 3))

    def test_rows_on_one_target_are_undone_last_first(self):
        self.start()
        first, second = self.submit([dict(target_id='c', action='damage', amount=5),
                                     dict(target_id='c', action='damage', amount=3)])['rows']
        self.assertIn('Cleric changed after this row was applied', self.refused(first, 409))
        self.undo(second)
        self.assertEqual(self.c.entity('c')['hp'], 15)
        self.undo(first)
        self.assertEqual(self.c.entity('c')['hp'], 20)

    def test_refused_after_a_later_change_and_when_used_twice(self):
        self.start()
        row, = self.submit([dict(target_id='c', action='damage', amount=5)])['rows']
        self.submit([dict(target_id='c', action='heal', amount=1)])
        self.refused(row, 409)
        other, = self.submit([dict(target_id='n', action='damage', amount=1)])['rows']
        self.undo(other)
        self.assertIn('can no longer be undone', self.refused(other, 410))

    def test_refused_after_a_turn_change_of_the_target(self):
        self.start()
        row, = self.submit([dict(target_id='n', action='damage', amount=1)])['rows']
        self.c.advance_turn()
        self.assertTrue(self.c.entity('n')['in_turn'])
        self.refused(row, 409)

    def test_a_killed_monster_returns_to_its_place_in_the_order(self):
        self.start()
        row, = self.submit([dict(target_id='n', action='damage', amount=4)])['rows']
        self.assertNotIn('n', self.c.STATE['battle_order'])
        self.undo(row)
        self.assertEqual((self.c.entity('n')['hp'], self.c.entity('n')['life_state']), (4, 'standing'))
        self.assertIn('n', self.c.STATE['battle_order'])

    def test_rows_that_changed_other_creatures_are_not_undoable(self):
        self.start()
        self.c.entity('c')['concentrating'] = True
        self.c.entity('m')['effects'] = [dict(id='e1', name='Bless', notes='', public=True, concentration=True,
                                              source_id='c', timing='manual', turns=None, anchor_id=None)]
        row, = self.submit([dict(target_id='c', action='damage', amount=20)])['rows']
        self.assertEqual(row['undoable'], False)
        self.assertNotIn('token', row)
        self.assertIn('also changed other creatures', row['reason'])

    def test_miss_statistics_and_reactions(self):
        self.start()
        rows = self.submit([dict(target_id='c', action='miss'), dict(target_id='n', action='heal', amount=1),
                            dict(source_id='c', target_id='m', action='damage', amount=2)])['rows']
        self.assertEqual([x['label'] for x in rows], ['Miss to Cleric from Goblin', 'Heal 1 to Mephit B from Goblin',
                                                      'Damage 2 to Goblin from Cleric'])
        self.undo(rows[0])
        self.undo(rows[2])
        self.assertEqual(self.c.entity('m')['hp'], 12)
        self.assertEqual(self.undone()[0], 'Undo of Miss to Cleric from Goblin; Cleric: no change')

    def test_refused_after_the_setup_changed(self):
        self.start()
        row, = self.submit([dict(target_id='c', action='damage', amount=5)])['rows']
        self.c.battle_row_receipts[row['token']]['scope'] = ('other', None)
        self.assertIn('campaign or setup changed', self.refused(row, 409))


if __name__ == '__main__':
    unittest.main()
