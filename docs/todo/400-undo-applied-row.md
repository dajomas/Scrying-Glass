# 400 - Undo an applied Battle actions row

[Back to TODO index](../../TODO.md)

## Task and status

SG-TODO-037 - proposed 2026-12-12 by the user: "Add an undo button in the target section for each
row that was applied". Open; not started.

## Current state

- Applied rows in Battle actions show **Applied** and are locked; they stay visible until the window
  closes. Reopening starts a fresh draft.
- Apply sends all pending rows as one batch (`POST /api/battle/actions`), which is one step of the
  global **Undo** (up to 30 steps, refused when the encounter no longer matches the step).

## Scope

- Each applied row (target and reaction rows) gets an **Undo** button that takes back exactly that
  row's effect: HP, temporary HP, death-save failures, life state, statistics reductions or Max HP
  increases.
- After an undo the row is shown as undone (or becomes editable again; see below), and the activity
  log gets an entry for the undo while the original entry stays.

## To decide before implementation

- One row of a multi-row batch: undo only that row (a compensating change, recomputed against the
  current values) or the whole batch (the existing undo step)? A compensating change can differ
  from an exact restore, for example when temporary HP absorbed part of the damage or the target
  went down.
- What happens when later changes touched the same target (another row, a later batch, Next with
  effects): refuse with an explanation, or apply the compensating change anyway?
- After undo: keep the row as "Undone" (locked) or turn it back into an editable pending row?
- Relation to the global Undo history: does a row undo also remove or change that batch's undo
  step?

## Acceptance criteria

- The button is shown only for rows applied in the open window, is keyboard-reachable and has a
  label naming the target and action.
- Server tests for every action type, for reactions and for refused cases; JavaScript tests for
  the row states; e2e coverage in Chromium and Firefox.
- Wiki updated (Battle actions, Undo/checkpoints/bundles, Combat model, HTTP API).
