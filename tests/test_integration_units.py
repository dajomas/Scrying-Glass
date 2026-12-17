"""SG-TODO-045: units of the integration API: tokens, rate limiting, events, battle spans, outcomes."""
import tempfile
import time
import types
import unittest
from pathlib import Path

from python import scrying_glass_integration as integration
from python.scrying_glass_integration_battles import battle_spans, decide
from python.scrying_glass_storage import SQLiteStorage


class StoreFixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.storage = SQLiteStorage(Path(self.temp.name) / 'db.sqlite')
        self.context = types.SimpleNamespace(STORAGE=self.storage, CONFIG={})
        self.campaign = self.storage.create_campaign('A', '', 'now')
        db = self.storage.connection
        self.admin = db.execute("INSERT INTO users(username,role,password_hash) VALUES ('dm','admin','x')").lastrowid
        db.execute('CREATE TABLE IF NOT EXISTS campaign_owners (campaign_id INTEGER PRIMARY KEY REFERENCES campaigns(id) '
                   'ON DELETE CASCADE, owner_user_id INTEGER REFERENCES users(id) ON DELETE SET NULL)')
        db.execute('INSERT INTO campaign_owners VALUES (?,?)', (self.campaign, self.admin))

    def tearDown(self):
        self.storage.close()
        self.temp.cleanup()

    def user(self):
        return {'id': self.admin, 'username': 'dm', 'role': 'admin'}


class TokenTests(StoreFixture):
    def test_only_a_hash_is_stored_and_the_value_works(self):
        created = integration.create_token(self.context, self.campaign, self.user(), {'name': 'LG', 'scopes': 'read'})
        rows = [tuple(row) for row in self.storage.connection.execute('SELECT * FROM integration_tokens')]
        self.assertNotIn(created['token'], repr(rows))
        self.assertIn(integration.hash_token(created['token']), repr(rows))
        token = integration.authenticate(self.context, 'Bearer ' + created['token'], '10.0.0.1')
        self.assertEqual((token['campaign_id'], token['scopes']), (str(self.campaign), ['read']))

    def test_limit_per_campaign(self):
        for number in range(integration.TOKENS_PER_CAMPAIGN):
            integration.create_token(self.context, self.campaign, self.user(), {'name': f't{number}', 'scopes': 'read'})
        with self.assertRaises(ValueError):
            integration.create_token(self.context, self.campaign, self.user(), {'name': 'one more', 'scopes': 'read'})

    def test_expiry_parsing(self):
        self.assertIsNone(integration.parse_time(None))
        self.assertEqual(integration.parse_time('2030-01-01T00:00:00Z'), 1893456000.0)
        self.assertEqual(integration.parse_time('2030-01-01'), 1893456000.0)
        for bad in ('tomorrow', 5, '2030-13-01'):
            with self.assertRaises(ValueError):
                integration.parse_time(bad)

    def test_failures_block_an_address_for_the_window(self):
        tracker = integration.Failures()
        for _ in range(integration.FAILURE_LIMIT):
            tracker.record('a', 100.0)
        self.assertTrue(tracker.blocked('a', 100.0))
        self.assertFalse(tracker.blocked('b', 100.0))
        self.assertFalse(tracker.blocked('a', 100.0 + integration.FAILURE_WINDOW + 1))

    def test_configured_failure_limit(self):
        self.assertEqual(integration.failure_limit(types.SimpleNamespace(CONFIG={})), integration.FAILURE_LIMIT)
        self.assertEqual(integration.failure_limit(types.SimpleNamespace(
            CONFIG={'security': {'integration_failure_limit': 3}})), 3)


class EventTests(StoreFixture):
    def test_old_cursor_answers_gone_after_pruning(self):
        for number in range(integration.EVENT_LIMIT + 5):
            integration.record_event(self.context, self.campaign, 'setup-created', {'setup': str(number)})
        with self.assertRaises(LookupError):
            integration.events_after(self.context, self.campaign, 1, 10)
        events, following = integration.events_after(self.context, self.campaign, None, 10)
        self.assertEqual(events, [])
        more, _ = integration.events_after(self.context, self.campaign, int(following) - 2, 10)
        self.assertEqual(len(more), 2)
        count = self.storage.connection.execute('SELECT COUNT(*) FROM integration_events').fetchone()[0]
        self.assertEqual(count, integration.EVENT_LIMIT)

    def test_events_older_than_the_retention_are_removed(self):
        old = time.time() - (integration.EVENT_DAYS + 1) * 86400
        integration.record_event(self.context, self.campaign, 'setup-created', {}, now=old)
        integration.record_event(self.context, self.campaign, 'setup-created', {})
        with self.assertRaises(LookupError):
            integration.events_after(self.context, self.campaign, 0, 10)

    def test_unknown_kinds_are_refused_and_missing_campaigns_ignored(self):
        with self.assertRaises(ValueError):
            integration.record_event(self.context, self.campaign, 'something', {})
        self.assertIsNone(integration.record_event(self.context, 987654, 'setup-created', {}))


def entry(action, ident=None, note=''):
    return {'id': ident or action + str(id(note)), 'action': action, 'note': note}


class SpanTests(unittest.TestCase):
    def test_pairs_and_undo(self):
        log = [entry('battle-start', 's1'), entry('damage', 'd'), entry('battle-end', 'e1'),
               entry('undo', 'u1', 'Battle end'), entry('battle-end', 'e2'),
               entry('battle-start', 's2'), entry('undo', 'u2', 'Battle start'),
               entry('battle-start', 's3'), entry('battle-start', 's4'), entry('battle-interrupted', 'i4')]
        spans = battle_spans(log)
        self.assertEqual([(start['id'], end['id'] if end else None) for start, end, _ in spans],
                         [('s1', 'e2'), ('s3', None), ('s4', 'i4')])
        self.assertEqual([item['id'] for item in spans[0][2]], ['s1', 'd', 'e1', 'u1', 'e2'])

    def test_undone_reset_reopens_an_interrupted_battle(self):
        spans = battle_spans([entry('battle-start', 's'), entry('battle-interrupted', 'i'), entry('undo', 'u', 'Reset all')])
        self.assertEqual([(start['id'], end) for start, end, _ in spans], [('s', None)])


class OutcomeTests(unittest.TestCase):
    def foe(self, state):
        return {'state': state}

    def test_cleared_rules(self):
        self.assertEqual(decide([]), 'ended')
        self.assertEqual(decide([self.foe('defeated'), self.foe('captured')]), 'cleared')
        self.assertEqual(decide([self.foe('defeated'), self.foe('turned')]), 'cleared')
        self.assertEqual(decide([self.foe('turned')]), 'cleared')
        for other in ('fled', 'left', 'standing'):
            self.assertEqual(decide([self.foe('defeated'), self.foe(other)]), 'ended', other)


if __name__ == '__main__':
    unittest.main()
