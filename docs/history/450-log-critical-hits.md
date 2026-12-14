# 450 - Critical hits in the activity log

[Back to history index](../../HISTORY.md)

## Task and status

SG-TODO-041 - proposed 2026-12-13 by the user: "There is a critical hit checkmark in the Battle
Actions modal, but it is not mentioned in the activity log. (This should be added)". Completed 2026-12-14 ([handover 890](../handover/890-log-critical-hits-and-rounds.md)): `a480478`; CI 49171874751; CSV byte-order-mark follow-up `5e7c6b5`, CI 49233824380; e2e 20261214T063325Z (155 passed at `b95d7ef`, the CI results commit after `a480478`) and e2e 20261214T080358Z (155 passed at `1537479`, after `5e7c6b5`), Chromium and Firefox; live-tested by the user 2026-12-14 (log entries and Excel CSV).

## Current state

- Damage rows (actions and reactions) have a **Critical hit** checkbox; `critical_hit` is sent with
  the row. It changes only the death-save failures of a target at 0 HP.
- The log entry of a damage row has no critical-hit field. Only the death-save note mentions
  "(critical hit)", and only when the target was at 0 HP.

## Scope

- Every damage row applied with Critical hit is logged as critical: a field on the entry (for
  example `critical: true`), shown in the Admin activity log and included in the CSV and JSON
  exports (per setup and per campaign).
- Row undo (SG-TODO-037) and global undo keep the original entry; the undo entry names the row as
  critical.

## Decisions (2026-12-13)

Answered by the user: reports assume the Critical hit checkbox and the Miss action are used, so
critical hits and misses are reported as recorded (SG-TODO-043).

## Acceptance criteria

- Server tests for actions, reactions and the exports; a JavaScript test for the log view; e2e
  coverage in Chromium and Firefox.
- Wiki updated (Battle actions, Activity log, HTTP API).
