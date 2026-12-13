# 870 - Export all activity logs of a campaign (SG-TODO-040)

[Back to HANDOVER index](../../HANDOVER.md) · [Task SG-TODO-040](../history/430-campaign-activity-export.md) · [860 - Campaign background](860-campaign-idle-background.md)

Delivered 2026-12-13 on `features/claude` for SG-TODO-040 ("In the Campaign section add a button to
export all activity logs of the campaign in one go"), with the user's decision of 2026-12-13: two
buttons, CSV and JSON, each one combined file with a Setup column, grouped per setup.

## Changes

- `python/scrying_glass_campaign_activity.py` (new): `collect` returns the logs per setup: an
  encounter not saved as a setup first (only for the active campaign), then the saved setups in
  name order (`list_setups`); the active setup's log is the live `STATE` log, others are read with
  `load_setup`; entries sorted by timestamp within a setup. `csv_text` (columns `setup` plus the
  per-setup export's columns, the same formula guard), `json_text` (one list, each entry with
  `setup`, `null` for the unsaved encounter) and `file_name` (`<campaign-slug>-activity-logs.csv/json`).
- `python/scrying_glass_admin_activity.py`, `python/scrying_glass_api_admin.py`:
  `GET /api/campaigns/{campaign_id}/activity-logs.csv` and `.json`. Ownership is checked by the
  existing request authorization on `campaign_id` (GET routes run through `serialized_handler`).
  The per-setup export is unchanged.
- `templates/admin/030_campaign_input.html`, `static/campaign-activity-export.js` (new): **Export all
  activity logs (CSV)** and **(JSON)** in Campaign Setup, for the active campaign; download through
  fetch, errors in the Campaign Setup notification.
- Wiki: Activity log, Campaigns and setups, HTTP API.

## Tests

- `tests/test_campaign_activity.py` (new): grouping and order, the live log of the active setup, the
  unsaved encounter first, another campaign's saved setups only, CSV Setup column and formula guard,
  JSON with `setup`, file names, the guard and columns equal to the per-setup export's (read from its
  source), owner/other admin (403)/superadmin access through `serialized_handler`.
- `tests/campaign-activity-export.test.cjs` (new): both downloads, a refusal, a lost connection, no
  active campaign.
- e2e `test_campaigns.py::test_export_all_activity_logs_of_the_campaign`: a damage row in one setup,
  then CSV and JSON downloads with the Setup column.

## Evidence

- Local with FastAPI: full suite 2,434 tests with only the 5 known `test_monster_refresh_end_to_end`
  errors of the local browser setup; every `tests/*.js` and `tests/*.cjs` file passes; full e2e
  suite in Chromium (system Chrome): 76 passed. Firefox not available here.
- CI 49148968740 on `cf7bf4b` green.
- e2e 20261213T191301Z (151 passed at `e4b5a37`, the CI results commit after `cf7bf4b`) and e2e 20261213T204819Z (153 passed at `36e833e`, after `8a7b815`), 0 failed, Chromium and Firefox.
- Delivered and verified 2026-12-13.
