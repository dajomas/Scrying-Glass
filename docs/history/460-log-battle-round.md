# 460 - Battle round in the activity log

[Back to history index](../../HISTORY.md)

## Task and status

SG-TODO-042 - proposed 2026-12-13 by the user: "Previous is mainly if the next combatant is
accidentally selected. So per round charts could be used if a round counter is added in the
activity log". Completed 2026-12-14 ([handover 890](../handover/890-log-critical-hits-and-rounds.md)): `a480478`; CI 49171874751; CSV byte-order-mark follow-up `5e7c6b5`, CI 49233824380; e2e 20261214T063325Z (155 passed at `b95d7ef`, the CI results commit after `a480478`) and e2e 20261214T080358Z (155 passed at `1537479`, after `5e7c6b5`), Chromium and Firefox; live-tested by the user 2026-12-14 (log entries and Excel CSV).

## Current state

- Log entries have a timestamp but no round. Next and Previous are not logged.
- The round is `battle_round` in the encounter: 0 outside a battle, 1 or more while one runs.

## Scope

- Each log entry records the battle round at the moment it is written (empty outside a battle),
  shown in the Admin activity log and included in the exports.
- Previous is treated as a correction: entries keep the round they were written in.

## Decisions (2026-12-13)

Answered by the user:

- Besides the round on every entry, turn changes are logged as entries of their own: Start battle,
  Next, Previous and End battle (for example `Round 3: Orc's turn`). Previous is logged as a
  correction of the turn, so a report can show whose turn each action fell in.
- Entries written before this change keep an empty round: per-round charts skip them, totals still
  count them.

## Acceptance criteria

- Server tests for entries inside and outside battles, Previous, undo and the exports; e2e
  coverage in Chromium and Firefox.
- Wiki updated (Activity log, Initiative and turns, HTTP API).
