# 390 - Previous turn button

[Back to TODO index](../../TODO.md)

## Task and status

SG-TODO-036 - proposed 2026-12-12 by the user: "Add a Previous button in both the Battle action
modal and the top pane between Start battle and Next". Implemented 2026-12-13 ([handover 840](../handover/840-previous-turn.md)); open until CI, e2e and the
user's live test confirm it.

## Current state

- The top pane has **Start battle** (`#startBattle`) and **Next** (`#nextBattle`); the Battle
  actions window has **Next** (`#nextBattleActions`). Both Next buttons call
  `POST /api/battle/next`.
- Next skips participants that are not eligible for future turns, raises the round when the order
  wraps and counts effect durations at the turn boundaries it passes (see the wiki: Initiative and
  turns, Effects and concentration, Combat model).

## Scope

- A **Previous** button between Start battle and Next in the top pane, and next to Next in the
  Battle actions window.
- Previous moves the turn back to the previous eligible participant, lowering the round when it
  passes the start of the order. It is disabled when no battle is running or at round 1 on the
  first participant.
- Undoable like Next; like Next it is not written to the activity log.

## Decisions (2026-12-13)

Answered by the user:

- Effects stay as they are: Previous only moves the turn and round back. Effects counted down or
  expired when the turn moved forward are not restored (use Undo for a full rollback).
- The previous participant is the eligible one before the current one in the current order (Next
  in reverse), even when the order changed since.
- Previous in the Battle actions window works like Next there: it closes the window, moves the turn
  back and opens the window for the creature that now has the turn.

## Acceptance criteria

- Both buttons are present, keyboard-reachable and labelled; Previous and Next stay consistent
  across reloads and both Admin views.
- Server tests for the turn and round rules (including wrap, skipped participants and round 1),
  JavaScript tests for the buttons, and e2e coverage in Chromium and Firefox.
- Wiki updated (Initiative and turns, Battle actions, HTTP API).
