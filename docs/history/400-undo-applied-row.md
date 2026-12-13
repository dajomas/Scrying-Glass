# 400 - Undo an applied Battle actions row

[Back to history index](../../HISTORY.md)

## Task and status

SG-TODO-037 - proposed 2026-12-12 by the user: "Add an undo button in the target section for each
row that was applied". Completed 2026-12-13 ([handover 850](../handover/850-undo-applied-row.md)): `1579bf1`; CI 49138754583; e2e 20261213T191301Z (151 passed at `e4b5a37`, the CI results commit after `cf7bf4b`) and e2e 20261213T204819Z (153 passed at `36e833e`, after `8a7b815`), Chromium and Firefox.

## Current state

- Applied rows in Battle actions show **Applied** and are locked; they stay visible until the window
  closes. Reopening starts a fresh draft.
- Apply sends all pending rows as one batch (`POST /api/battle/actions`), which is one step of the
  global **Undo** (up to 30 steps, refused when the encounter no longer matches the step).

## Scope

- Each applied row (target and reaction rows) gets an **Undo** button that takes back exactly that
  row's effect: HP, temporary HP, death-save failures, life state, statistics reductions or Max HP
  increases.
- After an undo the row is shown as Undone, and the activity log gets an entry for the undo while
  the original entry stays.

## Decisions (2026-12-13)

Answered by the user:

- Undo takes back only that row, also when it was part of a batch; the other rows stay.
- Undo is refused, with an explanation, when the target is no longer exactly as that row left it
  (another row, a later Apply or a turn change touched it).
- An undone row shows **Undone** and stays locked; a new row is needed to redo it differently.

Default chosen (not asked; can be changed):

- A row undo is its own step in the global Undo history, so global Undo can bring the row back;
  the batch's own step is kept and is refused by its existing fingerprint check when it no longer
  matches.
- A Miss row (SG-TODO-038) can be undone too; it only adds a log entry.

## Acceptance criteria

- The button is shown only for rows applied in the open window, is keyboard-reachable and has a
  label naming the target and action.
- Server tests for every action type, for reactions and for refused cases; JavaScript tests for
  the row states; e2e coverage in Chromium and Firefox.
- Wiki updated (Battle actions, Undo/checkpoints/bundles, Combat model, HTTP API).
