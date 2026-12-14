# 890 - Critical hits and the battle round in the activity log (SG-TODO-041, SG-TODO-042)

[Back to HANDOVER index](../../HANDOVER.md) · [Task SG-TODO-041](../history/450-log-critical-hits.md) · [Task SG-TODO-042](../history/460-log-battle-round.md) · [880 - Discard confirmation](880-battle-actions-discard-confirmation.md)

Delivered 2026-12-13 on `features/claude` for SG-TODO-041 ("There is a critical hit checkmark in
the Battle Actions modal, but it is not mentioned in the activity log") and SG-TODO-042 ("per round
charts could be used if a round counter is added in the activity log"), with the user's decisions:
turn changes are logged as entries of their own, Previous as a correction; older entries keep an
empty round.

## Changes

- `python/scrying_glass_service_activity.py`: `log_battle_action` takes `critical` (positional,
  sixth) and sets `critical: true` on damage entries applied as critical hits; it and
  `log_hp_change` add `round` while `battle_round` is 1 or more.
- `python/scrying_glass_service_features.py`: `log` adds `round` the same way (inlined, because a
  test runs that method on its own).
- `python/scrying_glass_admin_battle.py`: rows pass their critical flag to the log; turn entries
  `battle-start` (Start battle), `turn` (Next), `turn-back` (Previous) and `battle-end` (End battle,
  logged before the round is cleared and only while a battle runs), each with target the creature
  that has the turn and the note `Round N: <name>'s turn` (`(moved back)` for Previous, `Battle
  ended in round N` for End). Next that leaves no participant writes no turn entry.
- `python/scrying_glass_battle_row_undo.py`: a critical row's undo label ends `(critical hit)`.
- Storage: `round` and `critical` are stored as typed attributes of `activity_log_entries` (no
  schema change); bundles and checkpoints carry them as part of the log.
- Exports: the per-setup and campaign CSV/JSON gain `round` (after `timestamp`) and `critical`
  (after `amount`); both exports keep identical columns (checked by `tests/test_campaign_activity.py`).
- `static/admin.js`, `static/admin.css`: the Admin activity log has a Round column and a
  "critical hit" marker after the action.
- Wiki: Activity log (Turns), Battle actions, Initiative and turns, HTTP API.

## Tests

- `tests/test_log_critical_round.py` (new): critical flags for actions and reactions (not heal),
  the round only during a battle (battle actions, feature log, HP changes), the four turn entries
  through the real handlers including the wrap to round 2, no `battle-end` without a battle, the
  row-undo label, the export columns.
- `tests/test_activity_log_result_render.py`: columns shifted by Round; the round and the critical
  marker render as text.
- e2e `test_combat.py::test_log_records_rounds_turns_and_critical_hits`: a critical damage row, Next
  over the round, Previous and End battle in a real browser; the entries and the Admin marker.

## Follow-up: CSV encoding (2026-12-14)

The user's live test showed `HP 14 â†’ 6/23` in the CSV opened in a spreadsheet, while the
Admin log showed the arrow. The file was correct UTF-8, but without a byte-order mark Excel
reads a CSV as Windows-1252. Both CSV exports (`/api/activity-log.csv` and
`/api/campaigns/{campaign_id}/activity-logs.csv`) now start with a UTF-8 BOM. The bug existed
before this change; it showed because the note text holds the arrow. Tests: the two unit
tests reading the setup CSV and `test_campaign_activity` assert the BOM;
`e2e/test_campaigns.py` checks the downloaded bytes and reads the file as `utf-8-sig`.
Local: those unit tests (25), the two export `.cjs` tests and `e2e/test_campaigns.py`
(10, Chromium) pass.

## Evidence

- Local, 2026-12-13: all `tests/*.js` and `tests/*.cjs` pass. Python suite: 2441 tests;
  the only errors left are the 5 known `test_monster_refresh_end_to_end` errors (async
  Playwright Chromium not available locally). The first run also had 11 errors in
  `test_bughunt_3d5b2d4`: its fake features object had no `log`, and its lair fake has no
  `name`. Fixed by adding a no-op `log` to the fake and by falling back to the combatant id
  in the turn note; that module and `test_log_critical_round` then pass.
- e2e (Chromium only, Firefox not available locally): first run 77 passed, 1 failed
  (`test_damage_preview_with_temporary_hp`, not touched by this change); the re-run
  passed all 78.
- CI 49171874751 on `a480478` green; CI 49233824380 on `5e7c6b5` (CSV byte-order mark) green.
- e2e 20261214T063325Z (155 passed at `b95d7ef`, the CI results commit after `a480478`) and
  e2e 20261214T080358Z (155 passed at `1537479`, after `5e7c6b5`), 0 failed, Chromium and Firefox.
- Live-tested by the user 2026-12-14: critical hits, rounds and turn entries work; the arrow shows
  correctly in Excel after the CSV fix.
- Delivered and verified 2026-12-14.
