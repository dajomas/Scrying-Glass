"""SG-TODO-036: Previous moves the turn back in the current order; effects are left unchanged."""
import asyncio
import copy
import unittest

import test_battle_reactions as reactions
import test_bughunt_round10 as helpers
from python.scrying_glass_database_transactions import transactional_handler
from python.scrying_glass_feature_rules import apply_hp
from python.scrying_glass_turn_rules import can_take_turn, permanently_dead


class PreviousTurnTests(unittest.TestCase):
    setUp = reactions.ReactionTests.setUp
    tearDown = reactions.ReactionTests.tearDown
    start = reactions.ReactionTests.start  # order m (Mephit), n (Mephit B), c (Cleric)

    def current(self):
        return self.c.active_combatant()['id']

    def previous(self):
        cls = helpers.load_class('scrying_glass_admin_battle.py', 'AdminBattleMixin',
            dict(apply_hp=apply_hp, can_take_turn=can_take_turn, permanently_dead=permanently_dead))
        handler = cls(); handler.context = self.c
        return asyncio.run(transactional_handler(self.c, handler.battle_previous)())['current']['id']

    def test_steps_back_within_the_round(self):
        self.start(); self.c.advance_turn(); self.c.advance_turn()
        self.assertEqual((self.current(), self.c.STATE['battle_round']), ('c', 1))
        self.assertEqual(self.previous(), 'n')
        self.assertEqual(self.previous(), 'm')
        self.assertEqual(self.c.STATE['battle_round'], 1)
        self.assertEqual([x['id'] for x in self.c.entities() if x.get('in_turn')], ['m'])

    def test_first_turn_of_round_one_is_the_limit(self):
        self.start()
        before = copy.deepcopy(self.c.STATE)
        with self.assertRaises(Exception) as raised:
            self.previous()
        self.assertEqual(raised.exception.status_code, 400)
        self.assertIn('first turn of round 1', raised.exception.detail)
        self.assertEqual(self.c.STATE, before)

    def test_stepping_back_past_the_start_lowers_the_round(self):
        self.start()
        for _ in range(3): self.c.advance_turn()
        self.assertEqual((self.current(), self.c.STATE['battle_round']), ('m', 2))
        self.assertEqual(self.previous(), 'c')
        self.assertEqual(self.c.STATE['battle_round'], 1)
        self.assertEqual(self.c.advance_turn()['id'], 'm')
        self.assertEqual(self.c.STATE['battle_round'], 2)

    def test_uses_the_current_order_and_skips_participants_out_of_turn(self):
        self.start(); self.c.advance_turn(); self.c.advance_turn()
        apply_hp(self.c.entity('n'), -4)
        self.assertEqual(self.c.entity('n')['life_state'], 'dead')
        self.assertEqual(self.previous(), 'm')
        self.assertNotIn('n', self.c.STATE['battle_order'])

    def test_the_turn_owner_who_died_on_its_turn_can_be_stepped_back_from(self):
        self.start(); self.c.advance_turn()
        apply_hp(self.c.entity('n'), -4)
        self.assertEqual(self.current(), 'n')
        self.assertEqual(self.previous(), 'm')
        self.assertNotIn('n', self.c.STATE['battle_order'])

    def test_effects_and_creatures_are_not_changed(self):
        self.start(); self.c.advance_turn()
        self.c.entity('m')['effects'] = [dict(id='e1', name='Bless', notes='', public=True, concentration=False,
                                              timing='end', turns=1, anchor_id='m')]
        keep = lambda: [{k: v for k, v in x.items() if k not in ('in_turn',)} for x in self.c.entities()]
        before = keep()
        self.assertEqual(self.previous(), 'm')
        self.assertEqual(keep(), before)

    def test_without_a_running_battle_previous_is_refused(self):
        self.c.clear_turns(); self.c.STATE['battle_order'] = []
        with self.assertRaises(Exception) as raised:
            self.previous()
        self.assertEqual(raised.exception.status_code, 400)
        self.assertIn('no current turn', raised.exception.detail)


if __name__ == '__main__':
    unittest.main()
