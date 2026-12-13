# Scrying Glass TODO

This file is the task index. Detailed tasks live in numbered Markdown sections under `docs/todo/`; do not expand this index into a monolithic backlog.

## Index

1. [Previous turn button](docs/todo/390-previous-turn.md) - SG-TODO-036, implemented 2026-12-13, verification pending ([handover 840](docs/handover/840-previous-turn.md)): Previous between Start battle and Next in the top pane and in Battle actions.
2. [Undo an applied Battle actions row](docs/todo/400-undo-applied-row.md) - SG-TODO-037, implemented 2026-12-13, verification pending ([handover 850](docs/handover/850-undo-applied-row.md)): an Undo button per applied target or reaction row.
3. [Miss in Battle actions](docs/todo/410-miss-action.md) - SG-TODO-038, implemented 2026-12-13, verification pending ([handover 830](docs/handover/830-miss-action.md)): record a missed attack in the activity log.
4. [Campaign background when no battle is running](docs/todo/420-campaign-idle-background.md) - SG-TODO-039, implemented 2026-12-13, verification pending ([handover 860](docs/handover/860-campaign-idle-background.md)): a campaign image on the Client Display outside battles.
5. [Export all activity logs of a campaign](docs/todo/430-campaign-activity-export.md) - SG-TODO-040, implemented 2026-12-13, verification pending ([handover 870](docs/handover/870-campaign-activity-export.md)): one export of the logs of every setup.

Completed, closed and cancelled items (SG-TODO-001 to SG-TODO-035) are in
[HISTORY.md](HISTORY.md), with their task files under `docs/history/`. Task files of open items
are under `docs/todo/`, numbered after the last `docs/history/` section (380) so they keep their
number when they move there.

## Maintenance

Follow `PERPLEXITY_INSTRUCTIONS.md`. Add or update task details under `docs/todo/`, preserve stable task identifiers, and update this index in the same commit when sections are added, renamed, removed or reordered. Every section must link back to this index. Do not mark tasks complete before their acceptance criteria and required validation are satisfied.
