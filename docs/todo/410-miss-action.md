# 410 - Miss in Battle actions

[Back to TODO index](../../TODO.md)

## Task and status

SG-TODO-038 - proposed 2026-12-12 by the user: "Add a miss button in the Battle action modal".
Open; not started.

## Current state

Target rows offer Damage, Heal, Buff, Debuff and the two Temporary HP actions; statistics
reductions and Max HP increases have rows of their own (Add statistics reduction, Increase Max HP).
Every row needs an amount of 1-99,999. A missed attack cannot be recorded; it leaves no trace in
the activity log.

## Scope

- A way to record a **Miss** against a target: logged in the activity log with actor and target,
  with no amount and no change to the target.

## To decide before implementation

- Form: a **Miss** button on each target row (records that row as a miss), a separate button next
  to Add target, or a Miss entry in the Action menu?
- Also for reactions (for example a missed opportunity attack)?
- Does a miss count as an attack for anything else (for example the statistics token or effects),
  or is it log-only?

## Acceptance criteria

- A miss needs no amount, changes no HP or state, is part of the batch and its undo step, and is
  logged as "Miss" with actor and target.
- Server and JavaScript tests, e2e coverage in Chromium and Firefox.
- Wiki updated (Battle actions, Activity log, HTTP API).
