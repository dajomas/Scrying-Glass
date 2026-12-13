# 850 - Undo an applied Battle actions row (SG-TODO-037)

[Back to HANDOVER index](../../HANDOVER.md) · [Task SG-TODO-037](../history/400-undo-applied-row.md) · [840 - Previous turn](840-previous-turn.md)

Delivered 2026-12-13 on `features/claude` for SG-TODO-037 ("Add an undo button in the target
section for each row that was applied"), with the user's decisions of 2026-12-13: only that row is
undone; refused with an explanation when the target changed since; an undone row shows Undone and
stays locked. Defaults noted in the task: a row undo is its own global undo step; Miss rows can be
undone.

## Design

- Applying a batch records a receipt per row (`python/scrying_glass_battle_row_undo.py`,
  `RowRecorder`): the target as it was before the row and a SHA-256 digest of the target (all its
  fields, sorted JSON) right after the row, bound to the active campaign and setup. A row that also
  changed any other creature (for example concentration effects removed when the target went down)
  gets no receipt and is reported as not undoable.
- Receipts live in memory on the context (`battle_row_receipts`, at most 500, oldest dropped), are
  used once and are lost on restart; the Battle actions window starts fresh after a reload anyway.
- `POST /api/battle/actions/undo` (`{token}`, `BattleActionRowUndo`): 410 for an unknown token,
  409 when the campaign or setup changed, the target is gone or its digest differs (another row, a
  later batch, a turn change, any edit). Otherwise the target is replaced by its earlier form, the
  battle order is cleaned and the target re-inserted when it can take turns, and `row-undone` is
  logged as `Undo of <label>; <HP or statistics change>` (or `no change`). Several rows on one
  target are undone last first. `undo_battle_action_row` is a tracked undo operation.
- `python/scrying_glass_admin_battle.py`: the row application moved into `run_row` (unchanged
  logic, `continue` became `return`) so each row is wrapped by its recorder; the response has
  `rows` with `undoable`, `label` and `token` or `reason`.

## Client

- `static/battle-action-row-undo.js` (new): `attach(row, receipt)` adds **Undo** (labelled
  `Undo: <label>`) to an applied row, or a disabled Undo with the reason. Undo posts the token, then
  marks the row Undone (`data-undone`), removes the button, reports `Undid <label>.` and refreshes.
  A refusal is shown as `Undo failed: <reason>`; the button stays available except after 410. It
  does nothing while Apply or another undo runs.
- `static/admin.js`: Apply hands each applied row its receipt; applied rows stay locked except
  their Undo button. `static/battle-actions-next.js`: the undo request counts as an action write
  for the Next/Previous guard. `static/battle-turn-actions.css`: Undo styling.
- Wiki: Battle actions (Applying), Undo/checkpoints/bundles, Activity log, Combat model, HTTP API.

## Tests

- `tests/test_battle_row_undo.py` (new): undo and log, persistence after reload, one row of a batch,
  last-first on one target, refused after a later change, twice (410), after a turn change and after
  a setup change, a killed monster back in the order, rows that changed other creatures, miss and
  reaction rows.
- `tests/battle-action-row-undo.test.cjs` (new): the button and label, undo once, the disabled
  button with reason, refusal and retry, 410, busy guards. `tests/battle-action-apply.test.cjs`:
  receipts handed to the rows in order.
- e2e `test_combat.py::test_undo_one_applied_row`: undo one of two rows, Undone state, refusal
  after a later heal, HP and log.

## Evidence

- `tests/test_damage_logic.py`: the two minimal fake contexts that call the real handler gained
  `entities`, `active_campaign` and `active_setup_reference`, which the receipts use.
- Local with FastAPI: full suite 2,418 tests with only the 5 known `test_monster_refresh_end_to_end`
  errors of the local browser setup; all 649 Node tests pass; full e2e suite in Chromium (system
  Chrome): 74 passed. Firefox not available here.
- CI 49138754583 on `1579bf1` green.
- e2e 20261213T191301Z (151 passed at `e4b5a37`, the CI results commit after `cf7bf4b`) and e2e 20261213T204819Z (153 passed at `36e833e`, after `8a7b815`), 0 failed, Chromium and Firefox.
- Delivered and verified 2026-12-13.
