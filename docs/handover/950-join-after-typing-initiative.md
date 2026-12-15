# 950 - Join Battle right after typing the initiative

[Back to HANDOVER index](../../HANDOVER.md) · [940 - Encounter tools keep the chosen target](940-encounter-tools-target-race.md)

User report, no TODO ID, 2026-12-15 on `features/claude`: "When I enter a value in the initiative edit
field and click the Join Battle button before leaving the initiative field, I get an error ... This
happens for both Characters and Monsters." The error was "Enter initiative before joining battle".

## Cause

Clicking Join Battle moves the focus out of the initiative field, which fires `change` and starts the
save; the click follows at once. `initiative-join-gate.js` checks the initiative in the last loaded
state, where the save had not landed yet, so it refused the join.

## Fix

- `window.scryingInitiativeSaves` (a `Map` keyed `characters:<id>` / `monsters:<id>`) holds the
  initiative saves in progress: `initiative-join-gate.js` (v3) records character saves in its
  existing `patch` wrapper; `monster-initiative-roll.js` (v4) records raw-roll saves.
- A Join Battle click on a creature without saved initiative now waits for that row's save; if the
  field holds a whole number that was never saved, it fires the field's own `change` (so a monster's
  raw roll is saved with its bonus) and waits for that. Then it clicks the re-rendered Join Battle
  button, which passes the gate. Only when there is still no initiative (empty field, or the save
  failed) does it show the error as before. The server's own check is unchanged.
- `CSS.escape` and `document.querySelector` are used when present (the Node unit tests have neither).

## Tests

- e2e `test_initiative.py::test_join_right_after_typing_initiative` (character and monster: fill the
  field, click Join Battle without leaving it; joins, keeps the value, no error). Fails on the
  previous files.
- Version pins updated in `tests/admin-feedback-encounter-context.test.cjs` and
  `tests/test_monster_raw_roll_composition.py`.

## Evidence

- Local, 2026-12-15: all `tests/*.js` and `tests/*.cjs` pass; Python suite 2,493 tests with only the
  5 known `test_monster_refresh_end_to_end` errors; e2e (Chromium only) 83 passed.
- CI 49513869453 (`a3d9588`) green; e2e 20261215T100143Z: 165 passed, Chromium and Firefox; live-tested
  by the user 2026-12-15. Delivered and verified 2026-12-15.
