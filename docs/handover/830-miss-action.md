# 830 - Miss in Battle actions (SG-TODO-038)

[Back to HANDOVER index](../../HANDOVER.md) · [Task SG-TODO-038](../history/410-miss-action.md) · [820 - Campaign monster list](820-campaign-monster-list-export.md)

Delivered 2026-12-13 on `features/claude` for SG-TODO-038 ("Add a miss button in the Battle action
modal"), with the user's decisions of 2026-12-13: Miss is an entry in the Action menu, also for
reaction rows; a miss is log-only.

## Changes

- `python/scrying_glass_classes.py`: `BattleActionRow.action` accepts `miss`.
- `python/scrying_glass_admin_battle.py`: `miss` is a valid action and a valid reaction (reactions
  now allow damage, healing or a miss). It is validated like damage (a down or stable target is
  allowed; an explicitly dead target only from a reaction), takes no amount and no critical hit,
  and is applied as a log entry only, in row order with the rest of the batch.
- `python/scrying_glass_service_activity.py`: a miss is logged with action `miss`, no amount and
  the note `<target>: missed; no change`.
- `static/admin.js`: **Miss** after Heal in the Action menu of target and reaction rows; the amount
  field and Critical hit are hidden for it (no amount is sent).
- Wiki: Battle actions, Activity log, Combat model, HTTP API.

## Tests

- `tests/test_battle_miss.py` (new): nothing changes and the miss is logged; misses within a batch
  and as a reaction; an amount or critical hit is refused without changes; a down target, a dead
  target (refused for an ordinary row, allowed from a reaction) and a dead turn owner's reaction.
- `tests/battle-reactions.test.cjs`, `tests/battle-action-apply.test.cjs`: Miss in both menus; a
  miss row is sent without amount or critical hit.
- `tests/test_temp_hp_grant.py`: the reaction menu now lists `damage`, `heal`, `miss`.
- e2e `test_combat.py::test_miss_is_logged_without_changing_hp`: a target miss and a reaction miss
  in a real browser, HP unchanged, both logged.

## Evidence

- Local with FastAPI: full suite 2,402 tests with only the 5 known `test_monster_refresh_end_to_end`
  errors of the local browser setup; all 641 Node tests pass; e2e `test_combat.py` 10 passed in
  Chromium (system Chrome).
- CI 49133390102 on `623cd55` green (tests and connection audit).
- e2e 20261213T191301Z (151 passed at `e4b5a37`, the CI results commit after `cf7bf4b`) and e2e 20261213T204819Z (153 passed at `36e833e`, after `8a7b815`), 0 failed, Chromium and Firefox.
- Delivered and verified 2026-12-13.
