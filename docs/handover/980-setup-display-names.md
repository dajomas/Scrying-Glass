# 980 - Battle setup display names (SG-TODO-046)

[Back to handover index](../../HANDOVER.md) · Task: [500](../history/500-setup-display-names.md)

## Request

User question 2026-12-16: why is a battle setup's name altered before storing? Answer: the slug
rule dates from the file-based first version and is still the setup's key (see the task file).
The user asked to keep the typed name and to write a prompt for Looking Glass.

## Delivered

- `python/scrying_glass_setup_display_names.py`: table `setup_display_names` (setup ID → display
  name, cascade on delete, created on first use); `clean` (trim, whitespace runs as one space, no
  control characters, at most 100 characters); stored only when it differs from the slug and slugs
  back to it.
- Set on New setup, Save, Rename (a rename to another spelling of the same slug changes only the
  display name), the integration API's create setup, copy to another campaign (when the name is
  kept), and bundle import (`setup_display_names` in the bundle manifest; older versions ignore it).
  Moving a setup keeps its row and so its display name.
- Exposed: `GET /api/campaigns` (`setup_display_names` per campaign; `setups` unchanged),
  `GET /api/setups` (`display_names`), setup save/new/load/rename/delete answers, Campaign insights
  (`setup_display_names`), integration API (`display_name` per setup, on create, monsters
  `setup_display_name`, battles `current_setup_display_name`).
- Admin: setup dropdowns, the active setup (and so the header context), Save field, rename prompt,
  delete confirmation and messages, campaign-delete messages, Campaign insights cards show display
  names; option values stay setup names. `setup-switch.js` v5, `campaign-insights.js` v12.
- Wiki: Campaigns and setups (Setup names), Integration API, HTTP API, Data and storage, Undo,
  checkpoints and bundles.

## Verification

- Local, 2026-12-16: `tests/test_setup_display_names.py` (4: new/save/rename, copy/move/delete and a
  bundle round trip, integration API, clean); full Python suite only the 5 known
  `test_monster_refresh_end_to_end` errors; all JS tests pass; e2e (Chromium) 87 passed, with the new
  `test_battle_setup_keeps_the_name_as_typed`.
- Found on the way: the integration tables (SG-TODO-045) and this table were remembered as created
  even when the creating transaction was rolled back; both are now checked with one lookup each time.
- Setup answers include `display_name` (and `old_display_name`, `opened_display_name`) only when it
  differs from the setup name, so existing clients see the same answers as before.
- CI 49909826037 (`c7ebefc`) success; the user's e2e run 20261217T173809Z: 173 passed, 0 failed
  (Chromium and Firefox). The user's live test (save, rename, copy) passed 2026-12-17. Closed.

## Looking Glass

The user reported on 2026-12-20 that Looking Glass has been updated with the prompt from this
handover (matching on setup names, showing display names, creating setups with the room's own name).
