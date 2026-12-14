"""SG-TODO-040: export the activity logs of every setup of a campaign in one CSV or JSON file."""
import ast
import asyncio
import csv
import io
import json
import types
import unittest
from pathlib import Path

import test_campaign_ownership as ownership_tests
import test_statblock_import_service as service_tests
from python import scrying_glass_campaign_activity as activity
from python.scrying_glass_admin_activity import AdminActivityMixin


def entry(ident, timestamp, note='', action='damage'):
    return dict(id=ident, timestamp=timestamp, active_combatant='Borin', target_combatant='Orc', action=action,
                amount=3, note=note)


class CampaignActivityTests(service_tests.ImportFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        c = self.c
        self.campaign = c.active_campaign()
        self.active = c.active_setup_reference()['name']
        c.STORAGE.save_setup(self.campaign, 'Crypt', {'monsters': [], 'activity_log': [
            entry('c2', '2026-12-13T10:05:00+00:00', '=SUM(A1)'), entry('c1', '2026-12-13T10:00:00+00:00')]})
        c.STORAGE.save_setup(self.other, 'Secret', {'monsters': [], 'activity_log': [entry('s1', '2026-12-13T09:00:00')]})
        c.STATE['activity_log'] = [entry('a1', '2026-12-13T11:00:00+00:00', 'Orc: HP 15 → 12/15')]
        c.save_active_setup_monsters()

    def test_groups_per_setup_in_name_order_and_time_order(self):
        groups = activity.collect(self.c, self.campaign)
        self.assertEqual([name for name, _ in groups], sorted([self.active, 'Crypt'], key=str.casefold))
        entries = dict(groups)
        self.assertEqual([x['id'] for x in entries['Crypt']], ['c1', 'c2'])
        self.assertEqual([x['id'] for x in entries[self.active]], ['a1'])
        self.assertNotIn('s1', json.dumps(groups))

    def test_live_log_of_the_active_setup(self):
        self.c.STATE['activity_log'].append(entry('a2', '2026-12-13T11:30:00+00:00'))
        entries = dict(activity.collect(self.c, self.campaign))
        self.assertEqual([x['id'] for x in entries[self.active]], ['a1', 'a2'])

    def test_unsaved_encounter_comes_first(self):
        self.c.STATE['active_setup'] = None
        groups = activity.collect(self.c, self.campaign)
        self.assertEqual(groups[0][0], None)
        self.assertEqual([x['id'] for x in groups[0][1]], ['a1'])

    def test_another_campaign_reads_only_its_saved_setups(self):
        groups = activity.collect(self.c, self.other)
        self.assertEqual([(name, [x['id'] for x in entries]) for name, entries in groups if entries], [('Secret', ['s1'])])

    def test_csv_has_a_setup_column_and_the_formula_guard(self):
        rows = list(csv.DictReader(io.StringIO(activity.csv_text(self.c, self.campaign))))
        self.assertEqual(list(rows[0])[:2], ['setup', 'id'])
        crypt = [row for row in rows if row['setup'] == 'Crypt']
        self.assertEqual([row['id'] for row in crypt], ['c1', 'c2'])
        self.assertEqual(crypt[1]['note'], "'=SUM(A1)")
        self.assertEqual(crypt[0]['active_combatant_id'], '')

    def test_json_is_one_list_with_the_setup(self):
        data = json.loads(activity.json_text(self.c, self.campaign))
        self.assertEqual({(x['setup'], x['id']) for x in data}, {('Crypt', 'c1'), ('Crypt', 'c2'), (self.active, 'a1')})
        self.assertEqual(next(x for x in data if x['id'] == 'c2')['note'], '=SUM(A1)')

    def test_file_names(self):
        self.assertEqual(activity.file_name(self.c, self.campaign, 'csv'), 'default-activity-logs.csv')
        self.c.read_campaigns = lambda: {'campaigns': {}}
        self.assertEqual(activity.file_name(self.c, '7', 'json'), 'campaign-7-activity-logs.json')

    def test_same_formula_guard_as_the_per_setup_export(self):
        source = (Path(__file__).resolve().parents[1] / 'python/scrying_glass_admin_activity.py').read_text()
        node = next(n for n in ast.walk(ast.parse(source))
                    if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'formula_prefixes')
        self.assertEqual(ast.literal_eval(node.value), activity.FORMULA_PREFIXES)
        fields = next(n for n in ast.walk(ast.parse(source))
                      if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'fieldnames')
        self.assertEqual(tuple(ast.literal_eval(fields.value)), activity.FIELDS)


class CampaignActivityAccessTests(unittest.TestCase):
    setUp = ownership_tests.OwnershipTests.setUp
    tearDown = ownership_tests.OwnershipTests.tearDown
    request = ownership_tests.OwnershipTests.request
    call = ownership_tests.OwnershipTests.call
    grant = ownership_tests.OwnershipTests.grant

    def test_only_the_owner_exports(self):
        self.grant(self.a, 'alice'); self.grant(self.b, 'bob')
        self.c.Response = lambda **kwargs: types.SimpleNamespace(**kwargs)
        handler = AdminActivityMixin(); handler.context = self.c
        response = self.call('alice', f'/api/campaigns/{self.a}/activity-logs.csv',
                             handler.export_campaign_activity_log_csv, self.a)
        self.assertEqual(response.media_type, 'text/csv; charset=utf-8')
        self.assertTrue(response.content.startswith('\ufeff'))  # Excel reads the file as UTF-8
        self.assertRegex(response.headers['Content-Disposition'], r'^attachment; filename="[a-z0-9-]+-activity-logs\.csv"$')
        with self.assertRaises(ownership_tests.HTTPError) as raised:
            self.call('alice', f'/api/campaigns/{self.b}/activity-logs.json', handler.export_campaign_activity_log_json, self.b)
        self.assertEqual(raised.exception.status_code, 403)
        response = self.call('root', f'/api/campaigns/{self.b}/activity-logs.json',
                             handler.export_campaign_activity_log_json, self.b)
        self.assertEqual(json.loads(response.content), [])


if __name__ == '__main__':
    unittest.main()
