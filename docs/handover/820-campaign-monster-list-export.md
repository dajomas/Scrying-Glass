# 820 - Campaign monster list and Markdown export

[Back to HANDOVER index](../../HANDOVER.md) · [810 - Campaign bundles larger than 25 MiB](810-campaign-bundle-size-limit.md)

User request, no TODO ID, 2026-12-10 on `features/claude`: "In the Campaign input panel, can you
add a button to list all the monsters of the campaign (Room, naam, species, Current/Max HP, AC and
a button for each monster to show the stat block) and a button to export the monsters, including
statblock into a markdown document".

Rooms are the campaign's battle setups.

## Behaviour

- Campaign Setup has **List campaign monsters** and **Export monsters (Markdown)** next to Import
  characters CSV.
- The list dialog shows Room, Name, Species, HP (current / max), AC and Statblock for the monsters
  of every setup, in setup-name order (case-insensitive). The active setup is marked "(active)" and
  uses the live tracker; an encounter that is not saved as a setup is listed first as "Current
  encounter (not saved as a setup)". **Show statblock** (or "Show statblock (partial)") opens a
  second dialog with the statblock rendered by `statblocks-render.js` and the live values; monsters
  without a statblock show "No statblock".
- The export downloads `<campaign-slug>-monsters.md`: a title and export time, then per room a
  summary table and each monster with its statblock in the statblock viewer's order (live AC, HP,
  initiative and the source's speed; ability table with Score, Mod and Save; properties; sections
  with entries, lists and tables; footer facts; warnings; references; source and credits).
  Statblock text is escaped as plain Markdown; only https links without credentials are kept.
- Both use the statblock access rule: a signed-in regular admin who owns the active campaign
  (superadmin and client sessions get 403). Errors appear in the Campaign Setup notification
  (feedback lane `page`, region `campaign`).

## Changes

- `python/scrying_glass_campaign_monsters.py` (new): `collect`, `listing`, `statblock`,
  `statblock_markdown`, `campaign_markdown`, `file_name`. Saved setups are read with
  `load_setup_private`; the active setup and an unsaved encounter from `STATE` and its private
  statblocks (read from storage when the state carries none).
- `python/scrying_glass_statblock_routes.py`: Admin-only reads `GET /api/statblocks/campaign-monsters`,
  `GET /api/statblocks/campaign-monsters/statblock?setup=&monster_id=` and
  `GET /api/statblocks/campaign-monsters/markdown` (serialized, `no-store`). The statblock listener
  does not mount them.
- `static/campaign-monsters.js` (new), `templates/admin/030_campaign_input.html`,
  `templates/admin/190_document_end.html`, `static/monster-statblock-import.css` (table styling).
- Wiki: Campaigns and setups (Campaign monsters), Statblocks, HTTP API.

## Tests

- `tests/test_campaign_monsters.py` (new): rooms with live values for the active setup, the unsaved
  encounter, statblocks of another room, 404s, other campaigns not read, the full Markdown layout
  with escaping and links (a snapshot that passes `validate_snapshot`), empty campaign, file names.
- `tests/test_campaign_monsters_http.py` (new): access (401/403 for anonymous, superadmin, client
  and another admin), the statblock route, the Markdown response headers, the statblock listener
  without the routes.
- `tests/campaign-monsters.test.cjs` (new): table rows, Show statblock per room (including the
  unsaved encounter), empty and refused lists, the download, refused export and lost connection.
- e2e: `test_campaigns.py::test_list_and_export_campaign_monsters` (two setups, rows and the
  downloaded file) and `test_statblock_import.py::test_campaign_monster_list_shows_and_exports_the_statblock`
  (a `.monster` statblock shown from the list with live AC, and in the export).

## Evidence

- Local with FastAPI: the new Python tests (12) pass; full suite 2,398 tests with only the 5
  `test_monster_refresh_end_to_end` errors of the local browser setup (they launch Playwright's
  own Chromium, which cannot be downloaded here; same without the change). All 641 Node tests
  pass. The new e2e tests pass in Chromium (system Chrome); Firefox not available here.
- CI 48639154403 on `a05b6b8` green (tests and connection audit).
- e2e 20261210T202507Z on `a05b6b8`: 141 passed, 0 failed (Chromium and Firefox), including both
  new tests in both browsers.
- Live-tested by the user: both buttons work on a real campaign.
- Delivered and verified 2026-12-10.
