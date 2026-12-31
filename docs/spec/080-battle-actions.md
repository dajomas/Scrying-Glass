# 080 - Battle actions, health and effects

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

What happens during a turn: the Battle actions window (damage, healing, misses, buffs, temporary
HP, reactions, statistics reductions, Increase Max HP, undo per row), Encounter tools for health,
conditions and effects, concentration, and Restore statistics. Death-save rules for characters are
in 040, turn order in 070.

## Requirements

### The Battle actions window

**SG-SPEC-080-001** - Clicking the creature whose turn it is must open **Battle actions**; only the current
combatant can act through it.
- Source: original behaviour
- Verified by: e2e `test_only_current_combatant_can_act`, `tests/battle-turn-actions.test.cjs`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md)

**SG-SPEC-080-002** - Target rows must offer Damage, Heal, Miss, Buff, Debuff, Temporary HP (keep higher)
and Temporary HP (replace); amounts are positive whole numbers (none for Miss, Buff, Debuff).
Ordinary actions need a standing actor and active targets; damage, healing and misses may target down
or stable creatures; an explicitly dead target must be recovered first; Buff and Debuff need standing
targets.
- Source: original behaviour; SG-TODO-027 (temporary HP), SG-TODO-038 (Miss)
- Verified by: e2e `test_turn_actions_apply_damage_and_healing`, `test_miss_is_logged_without_changing_hp`,
  `tests/test_battle_miss.py`, `tests/battle-action-eligibility-feedback.test.cjs`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#actions)

**SG-SPEC-080-003** - Damage must use temporary HP first, then HP; **Critical hit** only affects failed
death saves at 0 HP and marks the log entry; healing stops at the maximum and never restores temporary
HP; a Miss is logged without changing the target.
- Source: original behaviour; SG-TODO-038, SG-TODO-042
- Verified by: `tests/test_damage_logic.py`, `tests/test_healing_max_hp_cap.py`, e2e `test_damage_preview_with_temporary_hp`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#actions)

**SG-SPEC-080-004** - Reactions must have their own source and target, offer Damage, Heal and Miss, and
allow down or dead sources and targets; healing never brings back an explicitly dead creature.
- Source: original behaviour
- Verified by: `tests/test_battle_reactions.py`, `tests/battle-reactions.test.cjs`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#actions)

**SG-SPEC-080-005** - The Target and Reaction source menus must show each combatant's colour dot, support
the keyboard (arrows, Home, End, Page Up/Down, Enter, type-ahead, Escape closes only the menu), stay
visible at the window's edge and while scrolling, and show the chosen creature's AC and HP. A row
without a target is marked and nothing is sent. A target chosen during a refresh must stay chosen.
- Source: 2026-11-23 colour markers and menus; user request 2026-12-15 (target race)
- Verified by: `tests/test_battle_action_menus.py`, `tests/test_feature_target_choice_race.js`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#target-and-source-menus)

**SG-SPEC-080-006** - **Apply** must resolve only pending rows, top to bottom, in one step, and keep the
window open; applied rows show **Applied**, are locked and are skipped by a later Apply. A rejected batch
stays editable; a successful one is marked applied before the page refreshes.
- Source: original behaviour (2026-10-17 modal fix)
- Verified by: `tests/battle-action-apply.test.cjs`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#applying)

**SG-SPEC-080-007** - Each applied row must have **Undo**, which puts its target back exactly as it was
before the row, only while the target is still exactly as the row left it (otherwise refused with the
reason); rows that also changed other creatures cannot be undone alone.
- Source: SG-TODO-037
- Verified by: e2e `test_undo_one_applied_row`, `tests/test_battle_row_undo.py`, `tests/battle-action-row-undo.test.cjs`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#applying)

**SG-SPEC-080-008** - Close, clicking outside, Escape, Next and Previous must ask before discarding input
that was not applied; cancelling keeps the window and input. While Apply runs, the window cannot be
closed or changed.
- Source: user request 2026-12-13 (confirm before discarding)
- Verified by: e2e `test_unapplied_input_is_confirmed_before_close_next_and_previous`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#applying)

**SG-SPEC-080-009** - **Next** and **Previous** in the window must move the turn and open Battle actions for
the creature that then has the turn.
- Source: SG-TODO-036
- Verified by: `tests/test_battle_actions_next.py`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#next-and-previous)

**SG-SPEC-080-010** - **Start of turn damage and healing** must apply to the current creature, damage first,
ignoring empty and zero fields, without moving the turn; down or dead creatures cannot use it.
- Source: original behaviour
- Verified by: e2e `test_start_of_turn_damage_and_healing`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#start-of-turn)

### Temporary HP

**SG-SPEC-080-011** - Temporary HP must never stack (keep higher or replace), never be negative, not count
as healing (life state and death saves stay), last until used up, changed or Reset (End battle keeps
them); reactions and dead creatures cannot get them.
- Source: SG-TODO-027
- Verified by: `tests/test_temp_hp_grant.py`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#temporary-hp)

### Statistics reductions and Increase Max HP

**SG-SPEC-080-012** - A statistics reduction must lower Max HP, STR, DEX, CON, INT, WIS or CHA of an
active, living target by 1-99,999, never below zero (the full reduction is kept), resolved in order with
the other rows; an invalid reduction rejects the whole batch. A Max HP reduction lowers current HP only
when above the new maximum and is not damage. An ability needs a known original score first.
- Source: original behaviour (statistics reduction task)
- Verified by: e2e `test_statistics_reduction_and_restore`, `tests/test_battle_action_statistics.py`,
  `tests/test_attack_statistics.py`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#statistics-reductions)

**SG-SPEC-080-013** - **Increase Max HP** must raise the maximum and current HP by the same amount (a downed
character above 0 stands again); dead creatures cannot be chosen; increases and reductions add up; the
increase lasts until Restore statistics, which only caps current HP.
- Source: SG-TODO-025/026
- Verified by: `tests/test_max_hp_increase.py`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#increase-max-hp)

**SG-SPEC-080-014** - **Restore statistics** must remove the chosen reductions (and Max HP increases) and
never heal, revive or touch initiative, temporary HP, battle membership or conditions; the original/base
editor takes ability scores 0-30 and refuses to clear a reduced ability's base; a change made meanwhile
refuses the operation.
- Source: original behaviour
- Verified by: `tests/statistics-restoration.test.cjs`, `tests/test_attack_statistics_cleanup.py`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#restore-statistics)

**SG-SPEC-080-015** - Reductions must not expire by themselves and must survive reloads, setups, setup
imports, undo, checkpoints and bundles; the Client Display shows effective HP by visibility and never
bases, ability scores or reductions.
- Source: original behaviour
- Verified by: `tests/test_attack_statistics.py`
- Documented in: [Battle actions](../../wiki/Battle-Actions.md#original-and-base-values)

### Encounter tools, effects and concentration

**SG-SPEC-080-016** - Encounter tools must set the temporary HP pool (replace), apply an HP change with
**Absorb damage with temporary HP first** on by default, and set life state and death-save counters;
absolute HP corrections in Edit are not attacks.
- Source: original behaviour
- Verified by: `tests/test_encounter_features.py`, `tests/test_character_hp_tracking.py::test_encounter_tools_log_the_amount_and_keep_hp`
- Documented in: [Health and death saves](../../wiki/Health-and-Death-Saves.md#hp-and-temporary-hp)

**SG-SPEC-080-017** - Effects must be private by default; a public effect shows only its name on the Client
Display. Expiry is Manual, Start of anchor turn or End of anchor turn, counted on real turn boundaries
made with Next (not by hand, not by Previous).
- Source: original behaviour
- Verified by: `tests/test_encounter_features.py`, `tests/test_battle_previous.py`
- Documented in: [Effects and concentration](../../wiki/Effects-and-Concentration.md)

**SG-SPEC-080-018** - An effect may be linked to a standing concentrating source; **End concentration**
removes linked effects; when the source goes down, dies or is deleted the links are reconciled; damage to
a concentrating creature shows a reminder.
- Source: original behaviour
- Verified by: `tests/test_attack_statistics.py`, `tests/test_bughunt_4eb87b6.py`
- Documented in: [Effects and concentration](../../wiki/Effects-and-Concentration.md#concentration)

## Deliberately not built

- Dice rolling, mitigation, saving throws and concentration checks (the GM decides and enters the result).
- Effects of zero ability scores or derived values (AC, attack modifiers).
- Reductions that expire by themselves.
