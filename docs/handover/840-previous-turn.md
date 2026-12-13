# 840 - Previous turn (SG-TODO-036)

[Back to HANDOVER index](../../HANDOVER.md) · [Task SG-TODO-036](../history/390-previous-turn.md) · [830 - Miss](830-miss-action.md)

Delivered 2026-12-13 on `features/claude` for SG-TODO-036 ("Add a Previous button in both the
Battle action modal and the top pane between Start battle and Next"), with the user's decisions of
2026-12-13: effects stay as they are; the previous participant is the one before the current one
in the current order; Previous in Battle actions works like Next there.

## Changes

- `python/scrying_glass_service_battle.py`: `retreat_turn` gives the turn to the participant
  before the current one after the same order clean-up and insertion of newly eligible
  participants as `advance_turn` (shared `_merged_order`). Passing the start of the order lowers
  the round; the first turn of round 1 and a missing current turn are refused with 400 and no
  change. No effects are expired, counted or restored; remembered successors are cleared as with
  Next.
- `python/scrying_glass_admin_battle.py`, `python/scrying_glass_api_admin.py`,
  `python/scrying_glass_services.py`: `POST /api/battle/previous` (`battle_previous`), returning
  `{current}` like Next. `python/scrying_glass_service_features.py`: `battle_previous` is a tracked
  undo operation. Like Next it is not written to the activity log.
- `templates/admin/020_battle_controls.html`, `static/admin-header-hierarchy.js/.css`:
  **Previous** (`#previousBattle`) between Start battle and Next in the top pane.
  `templates/admin/180_battle_action_modal.html`: **Previous** (`#previousBattleActions`) before
  Next in Battle actions.
- `static/battle-actions-next.js`: both Previous buttons use the existing guarded Next path with
  `/api/battle/previous` (shared in-flight guard with Next and Apply, scope and turn checks, closing
  and reopening Battle actions, no automatic retry). A server refusal is reported as "Previous
  turn refused: <reason>" instead of an uncertain outcome. `static/admin-feedback-admin.js`: the
  global feedback region also anchors on `#previousBattle`.
- Wiki: Initiative and turns, Battle actions (Next and Previous), Effects and concentration, Combat
  model, HTTP API.

## Tests

- `tests/test_battle_previous.py` (new): back within a round, the round-1 limit without changes,
  back over the round boundary and forward again, skipping a creature that died, stepping back from
  a turn owner who died on its turn, effects and creatures unchanged, refused without a turn.
- `tests/admin-next-feedback.test.cjs`: modal and top-pane Previous, the refusal message, the shared
  guard with Next and Apply.
- Asset versions updated in `tests/test_admin_header_hierarchy.py` and
  `tests/admin-feedback-encounter-context.test.cjs`.
- e2e `test_combat.py::test_previous_moves_the_turn_back`: button order, refusal on round 1, back
  over the round, Previous from Battle actions reopening it for the previous creature.

## Evidence

- Local with FastAPI: full suite 2,409 tests with only the 5 known `test_monster_refresh_end_to_end`
  errors of the local browser setup; all 645 Node tests pass; the full e2e suite in Chromium
  (system Chrome): 73 passed. Firefox not available here.
- CI 49136297986 on `2b17d02` green.
- e2e 20261213T191301Z (151 passed at `e4b5a37`, the CI results commit after `cf7bf4b`) and e2e 20261213T204819Z (153 passed at `36e833e`, after `8a7b815`), 0 failed, Chromium and Firefox.
- Delivered and verified 2026-12-13.
