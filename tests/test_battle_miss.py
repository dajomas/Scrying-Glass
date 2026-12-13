"""SG-TODO-038: Miss in Battle actions is log-only, for target and reaction rows."""
import copy
import unittest

import test_battle_reactions as reactions


class MissTests(unittest.TestCase):
    setUp = reactions.ReactionTests.setUp
    tearDown = reactions.ReactionTests.tearDown
    submit = reactions.ReactionTests.submit
    start = reactions.ReactionTests.start
    reaction = reactions.ReactionTests.reaction
    kill_owner = reactions.ReactionTests.kill_owner

    def misses(self):
        return [x for x in self.c.STATE['activity_log'] if x['action'] == 'miss']

    def creatures(self):
        return copy.deepcopy(self.c.STATE['monsters'] + self.c.STATE['characters'])

    def test_miss_changes_nothing_and_is_logged(self):
        self.start()
        before = self.creatures()
        result = self.submit([dict(target_id='c', action='miss')])
        self.assertEqual(result['applied'], 1)
        self.assertEqual(self.creatures(), before)
        entry, = self.misses()
        self.assertEqual((entry['active_combatant_id'], entry['target_combatant_id'], entry['amount']), ('m', 'c', None))
        self.assertEqual(entry['note'], 'Cleric: missed; no change')

    def test_miss_in_a_batch_and_as_reaction(self):
        self.start()
        self.submit([dict(target_id='c', action='damage', amount=2), dict(target_id='n', action='miss'),
                     self.reaction('c', 'm', None, 'miss')])
        self.assertEqual(self.c.entity('c')['hp'], 18)
        self.assertEqual([(x['active_combatant_id'], x['target_combatant_id']) for x in self.misses()],
                         [('m', 'n'), ('c', 'm')])
        self.assertEqual(self.c.entity('m')['hp'], 12)

    def test_miss_rejects_an_amount_or_critical_hit(self):
        self.start()
        before = copy.deepcopy(self.c.STATE)
        for row in (dict(target_id='c', action='miss', amount=3),
                    dict(target_id='c', action='miss', critical_hit=True)):
            with self.subTest(row=row), self.assertRaises(Exception):
                self.submit([row])
        self.assertEqual(self.c.STATE, before)

    def test_miss_on_a_down_target_and_from_a_dead_owner(self):
        self.start()
        self.submit([dict(target_id='c', action='damage', amount=20), dict(target_id='n', action='damage', amount=4)])
        self.assertEqual((self.c.entity('c')['life_state'], self.c.entity('n')['life_state']), ('down', 'dead'))
        self.submit([dict(target_id='c', action='miss')])
        with self.assertRaises(Exception):
            self.submit([dict(target_id='n', action='miss')])
        self.submit([self.reaction('m', 'n', None, 'miss')])
        self.kill_owner()
        self.submit([self.reaction('m', 'c', None, 'miss')])
        with self.assertRaises(Exception):
            self.submit([dict(target_id='c', action='miss')])
        self.assertEqual(len(self.misses()), 3)

if __name__ == '__main__':
    unittest.main()
