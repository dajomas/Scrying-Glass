# 090 - Activity log and exports

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

The encounter's activity log: what it records, its details text, export per encounter and per
campaign, and clearing it. Battle history built from the log is in 130, Campaign insights in 120.

## Requirements

**SG-SPEC-090-001** - The activity log must record every action, reaction, HP change, life-state change and
recovery operation, each with time (UTC), round (empty outside a battle), actor and target with their
life state, action, amount and details; an HP change without a current actor has actor System; a
critical damage row is marked "critical hit".
- Source: original behaviour; SG-TODO-042 (round, critical)
- Verified by: `tests/test_feature_logging.py`, `tests/test_activity_life_states.py`, `tests/test_log_critical_round.py`
- Documented in: [Activity log](../../wiki/Activity-Log.md)

**SG-SPEC-090-002** - Turn changes must be entries of their own: `battle-start`, `turn`, `turn-back`,
`battle-end` and `battle-interrupted` (Reset all during a battle).
- Source: SG-TODO-042; SG-TODO-036 (turn-back); SG-TODO-045 (battle-interrupted)
- Verified by: e2e `test_log_records_rounds_turns_and_critical_hits`, `tests/test_battle_previous.py`
- Documented in: [Activity log](../../wiki/Activity-Log.md#turns)

**SG-SPEC-090-003** - A living foe leaving a running battle must be logged as `fled` or `captured`, and one
made an ally during a battle as `turned`.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::BattleHistoryTests`
- Documented in: [Activity log](../../wiki/Activity-Log.md#turns)

**SG-SPEC-090-004** - Details must name the affected creature, the changed property and its result
(HP results include the current maximum; lair damage starts with the lair action's name); an untracked
character's entry says "HP not tracked"; an undone row is logged as "Undo of …" with the restored values.
- Source: original behaviour; SG-TODO-024, SG-TODO-037
- Verified by: `tests/test_activity_log_result_details.py`, `tests/test_activity_log_result_render.py`,
  `tests/test_lair_damage_logging.py`
- Documented in: [Activity log](../../wiki/Activity-Log.md#details)

**SG-SPEC-090-005** - The log must be append-only for Undo and checkpoint restores: they add entries
(`undo`, `checkpoint-restored`) and never remove earlier ones.
- Source: original behaviour
- Verified by: `tests/test_spec_requirements.py::ActivityLogTests::test_090_005_undo_and_restore_add_entries_and_remove_none`
- Documented in: not yet documented

**SG-SPEC-090-006** - Export must offer JSON and CSV with the round and the `critical` flag; the CSV must be
UTF-8 with a byte-order mark and protect text that looks like a formula with a leading apostrophe; the JSON
keeps the original text.
- Source: original behaviour; user report 2026-12-11 (BOM)
- Verified by: `tests/test_campaign_activity.py`
- Documented in: [Activity log](../../wiki/Activity-Log.md#export-and-clear)

**SG-SPEC-090-007** - **Export all activity logs** must export every setup's log of the active campaign in
one file with a setup column, the unsaved encounter first, then setups by name, entries in time order,
the active setup's log as it is now; only the owner or a superadmin may export.
- Source: SG-TODO-040
- Verified by: `tests/test_campaign_activity.py`, `tests/campaign-activity-export.test.cjs`,
  e2e `test_export_all_activity_logs_of_the_campaign`
- Documented in: [Activity log](../../wiki/Activity-Log.md#export-and-clear)

**SG-SPEC-090-008** - **Clear** must remove the log of the running encounter and of the saved setup it
belongs to without saving any other change, and tell the integration event feed (`history-changed`).
- Source: original behaviour; SG-TODO-045
- Verified by: `tests/test_activity_log_clear.py`, `tests/test_integration_api.py::BattleHistoryTests::test_undone_battle_end_runs_again_and_clearing_the_log_removes_battles`
- Documented in: [Activity log](../../wiki/Activity-Log.md#export-and-clear)

## Deliberately not built

- Editing log entries.
- A log that survives Clear or the deletion of its setup.
