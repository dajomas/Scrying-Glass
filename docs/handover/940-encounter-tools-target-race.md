# 940 - Encounter tools keep the chosen target

[Back to HANDOVER index](../../HANDOVER.md) · [930 - Temporary messages as an overlay](930-message-overlay.md)

User request, no TODO ID, 2026-12-15 on `features/claude`: "please fix the chosen target jump back".

## Problem

e2e `test_combat.py::test_damage_preview_with_temporary_hp` failed now and then (locally in four of
five full runs, and in Firefox in the user's run 20261215T071348Z): the Encounter tools target went
from Orc back to Borin before Set temporary HP. Encounter tools refresh every 3 seconds and move the
target to the current turn when the turn changes. After Start battle, the tools still show the data
from before the battle (no turn) until the next refresh; a target chosen in that window was then
overruled by the refresh that first saw Borin's turn. The same happens during play whenever a target
is chosen just before a refresh that brings a turn change.

## Fix

`static/features.js` (v8): `targetChoices` counts the user's target choices and `stateChoices` is that
count when the data on screen was requested. A refresh follows the current turn only if the user has
not chosen a target since then and not while it waited for the server; otherwise the user's choice
wins. The next refresh after that follows turn changes again.

## Tests

- `tests/test_feature_target_choice_race.js` (new): a choice made while a refresh waits is kept; a
  choice made on old data, before the refresh that shows the new turn, is kept (the e2e case); a turn
  change without a choice is followed; after a choice, later turn changes are followed. The first two
  fail on the previous `features.js`.

## Evidence

- Local, 2026-12-15: all `tests/*.js` and `tests/*.cjs` pass; Python suite 2,493 tests with only the
  5 known `test_monster_refresh_end_to_end` errors; e2e (Chromium only) 81 passed in the first full
  run with the fix and 82 passed in the next (with the 920 button follow-up), including
  `test_damage_preview_with_temporary_hp`. The user's run 20261215T071348Z (before the fix) had it
  fail in Firefox.
- CI 49503448158 (`eb14a16`) green; e2e 20261215T090345Z (163 passed) and 20261215T100143Z (165),
  Chromium and Firefox, `test_damage_preview_with_temporary_hp` included; live-tested by the user
  2026-12-15. Delivered and verified 2026-12-15.
