# 390 - Previous turn button

[Back to TODO index](../../TODO.md)

## Task and status

SG-TODO-036 - proposed 2026-12-12 by the user: "Add a Previous button in both the Battle action
modal and the top pane between Start battle and Next". Open; not started.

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
- Logged in the activity log and undoable like Next.

## To decide before implementation

- Effect durations: should Previous restore effects that expired or were counted down at the
  boundary being stepped back over, or leave effects unchanged? (Next only counts boundaries
  reached through Next.)
- Which participant is "previous" when the order changed since (joined, removed, died or
  initiative changed): the one before the current one in the current order, or the one that
  actually had the turn before?
- Should Previous in the Battle actions window also reopen the window for that creature, as Next
  does for the next one?

## Acceptance criteria

- Both buttons are present, keyboard-reachable and labelled; Previous and Next stay consistent
  across reloads and both Admin views.
- Server tests for the turn and round rules (including wrap, skipped participants and round 1),
  JavaScript tests for the buttons, and e2e coverage in Chromium and Firefox.
- Wiki updated (Initiative and turns, Battle actions, HTTP API).
