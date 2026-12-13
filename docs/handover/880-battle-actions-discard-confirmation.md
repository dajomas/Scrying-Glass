# 880 - Confirm before discarding unapplied Battle actions input

[Back to HANDOVER index](../../HANDOVER.md) · [870 - Campaign activity export](870-campaign-activity-export.md)

User request, no TODO ID, 2026-12-13 on `features/claude`: "if there is a unsave or un-applied data
in the Battle Actions modal, as confirmation before performing the `Previous`, `Next` or `Close`
actions".

## Behaviour

- Unapplied input is a row that is not applied and has a target or reaction source chosen, or a
  start-of-turn damage or healing value. The empty row a fresh window starts with, and applied or
  undone rows, are not.
- With unapplied input, **Close** (also a click outside the window and Escape, which presses Close),
  **Next** and **Previous** in Battle actions ask `Battle actions has input that was not applied.
  Discard it and close the window? / move to the next turn? / move the turn back?`. Cancel keeps the
  window, its rows and values; nothing is sent. Without unapplied input nothing is asked.
- Programmatic closes (campaign or setup changes, start-of-turn changes that end the creature's
  turn) do not ask.

## Changes

- `static/admin.js`: `battleActionsDraftPending`, `confirmBattleActionsDiscard(action)` and
  `closeBattleActionsAfterConfirm`, used by the Close button and the backdrop click;
  `closeBattleActions` itself is unchanged.
- `static/battle-actions-next.js` (v3): Next and Previous from the window ask before the preflight
  request.
- Wiki: Battle actions.

## Tests

- `tests/battle-action-apply.test.cjs`: declining keeps the window and rows (Close and backdrop),
  accepting closes; the question text.
- `tests/test_battle_action_statistics.py`: a browser test that closes with a chosen target now
  accepts the question and checks its text.
- `e2e/conftest.py`: `session.decline_confirms` dismisses that many confirm dialogs (others are
  still accepted). e2e `test_combat.py::test_unapplied_input_is_confirmed_before_close_next_and_previous`:
  no question for an empty or applied-only window; declined Close and Next keep the input; accepted
  Next moves on; a start-of-turn value counts for Previous; HP shows only the applied row.

## Evidence

- Local with FastAPI: full suite with only the 5 known `test_monster_refresh_end_to_end` errors of
  the local browser setup (the browser test above passes after its update); every `tests/*.js` and
  `tests/*.cjs` file passes; full e2e suite in Chromium (system Chrome): 77 passed.
- CI 49156818237 on `03802cc` green.
- e2e 20261213T204819Z (153 passed at `36e833e`, after `8a7b815`), 0 failed, Chromium and Firefox.
- Delivered and verified 2026-12-13.
