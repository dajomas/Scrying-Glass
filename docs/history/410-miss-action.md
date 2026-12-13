# 410 - Miss in Battle actions

[Back to history index](../../HISTORY.md)

## Task and status

SG-TODO-038 - proposed 2026-12-12 by the user: "Add a miss button in the Battle action modal".
Completed 2026-12-13 ([handover 830](../handover/830-miss-action.md)): `623cd55`; CI 49133390102; e2e 20261213T191301Z (151 passed at `e4b5a37`, the CI results commit after `cf7bf4b`) and e2e 20261213T204819Z (153 passed at `36e833e`, after `8a7b815`), Chromium and Firefox.

## Current state

Target rows offer Damage, Heal, Buff, Debuff and the two Temporary HP actions; statistics
reductions and Max HP increases have rows of their own (Add statistics reduction, Increase Max HP).
Every row needs an amount of 1-99,999. A missed attack cannot be recorded; it leaves no trace in
the activity log.

## Scope

- A way to record a **Miss** against a target: logged in the activity log with actor and target,
  with no amount and no change to the target.

## Decisions (2026-12-13)

Answered by the user:

- **Miss** is an entry in the Action menu of a row; choosing it hides the amount field.
- Reaction rows offer Miss too (for example a missed opportunity attack).

Default chosen (not asked; can be changed):

- A miss is log-only: it does not count as an attack for anything else.

## Acceptance criteria

- A miss needs no amount, changes no HP or state, is part of the batch and its undo step, and is
  logged as "Miss" with actor and target.
- Server and JavaScript tests, e2e coverage in Chromium and Firefox.
- Wiki updated (Battle actions, Activity log, HTTP API).
