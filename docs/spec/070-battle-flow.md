# 070 - Initiative and battle flow

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

Joining the battle, initiative values and rolls, starting the battle and tie decisions, turns and
rounds (Next, Previous), End battle and Reset All. What happens during a turn is in 080.

## Requirements

### Joining

**SG-SPEC-070-001** - A character must have a whole-number initiative, and a monster an initiative roll,
before it can join the battle (zero and negative are valid, empty is not). A bulk join fails as a whole
when any selected creature lacks initiative, marking the missing field.
- Source: original behaviour (2026-10-14 join gate)
- Verified by: e2e `test_join_gate_requires_initiative`, `test_monster_join_gate_requires_raw_roll`,
  `tests/test_initiative_join_gate.py`
- Documented in: [Initiative and turns](../../wiki/Initiative-and-Turns.md#joining-the-battle)

**SG-SPEC-070-002** - Clicking Join Battle right after typing the initiative (without leaving the field)
must wait for the initiative to be saved and then join, for characters and monsters.
- Source: user request 2026-12-15 (handover 950)
- Verified by: e2e `test_join_right_after_typing_initiative`
- Documented in: [Initiative and turns](../../wiki/Initiative-and-Turns.md#joining-the-battle)

**SG-SPEC-070-003** - Active (Join Battle) must decide participation and Visible the Client Display; pane
visibility on the Admin page never changes the encounter. The lair's initiative is fixed at 20.
- Source: original behaviour
- Verified by: `tests/test_turn_eligibility.py`
- Documented in: [Initiative and turns](../../wiki/Initiative-and-Turns.md#joining-the-battle)

### Initiative values

**SG-SPEC-070-004** - A monster's initiative must be its raw d20 roll plus its initiative bonus; changing
the bonus recalculates the total and keeps the roll; typing another total in Edit replaces the roll
relationship.
- Source: original behaviour (raw roll task)
- Verified by: e2e `test_monster_raw_roll_bonus_and_total`, `tests/test_monster_raw_roll_rules.py`
- Documented in: [Initiative and turns](../../wiki/Initiative-and-Turns.md#initiative-values)

**SG-SPEC-070-005** - **Roll individual initiative** must give each selected monster its own d20 plus its
bonus; **Roll shared initiative** one d20 for all, each plus its own bonus. Neither asks for
confirmation; during a battle the order is updated.
- Source: original behaviour; 2026-11-29 individual roll
- Verified by: e2e `test_roll_individual_initiative`, `test_roll_shared_initiative`, `tests/test_shared_monster_initiative.py`
- Documented in: [Initiative and turns](../../wiki/Initiative-and-Turns.md#initiative-values)

**SG-SPEC-070-006** - In the rosters, Tab and Shift+Tab must move between initiative fields in displayed
order, wrapping within the roster and skipping hidden, disabled and read-only fields; Escape leaves the
loop; focus and a value being typed survive a refresh that reorders rows.
- Source: keyboard navigation task
- Verified by: e2e `test_keyboard_navigation_between_initiative_fields`, `tests/test_initiative_keyboard_navigation.py`
- Documented in: [Initiative and turns](../../wiki/Initiative-and-Turns.md#keyboard-navigation)

### Starting

**SG-SPEC-070-007** - **Start battle** must sort the active creatures by initiative; ties open a dialog
(characters before monsters by default; changing a position swaps within the tied group; Cancel leaves
the battle not started). Start makes a "Before battle" checkpoint and logs `battle-start`.
- Source: original behaviour; SG-TODO-042 (log)
- Verified by: e2e `test_battle_order_follows_initiative_and_tie_choice`, `test_tie_dialog_cancel_keeps_battle_inactive`,
  `tests/initiative-tie-defaults.test.cjs`, `tests/initiative-tie-swap.test.cjs`
- Documented in: [Initiative and turns](../../wiki/Initiative-and-Turns.md#starting-the-battle)

**SG-SPEC-070-008** - Start and End must be refused when there is no battle to start or end.
- Source: original behaviour
- Verified by: e2e `test_start_and_end_need_a_battle`
- Documented in: [Initiative and turns](../../wiki/Initiative-and-Turns.md#starting-the-battle)

### Turns and rounds

**SG-SPEC-070-009** - **Next** must move to the next eligible creature: down and stable characters keep
their turns; dead characters and monsters that are not standing get none; a creature that dies in its
own turn keeps it until Next. The round starts at 1 and goes up when the order wraps.
- Source: original behaviour
- Verified by: e2e `test_next_advances_turns_and_rounds`, `tests/test_turn_eligibility.py`
- Documented in: [Initiative and turns](../../wiki/Initiative-and-Turns.md#turns-and-rounds)

**SG-SPEC-070-010** - **Previous** must give the turn back to the eligible creature before the current one,
lowering the round when stepping back past the first creature, and be refused on the first turn of
round 1. It does not change effects. Next and Previous are undo steps.
- Source: SG-TODO-036
- Verified by: e2e `test_previous_moves_the_turn_back`, `tests/test_battle_previous.py`
- Documented in: [Initiative and turns](../../wiki/Initiative-and-Turns.md#turns-and-rounds)

**SG-SPEC-070-011** - Start battle, Next, Previous and End battle must be logged with the round, and every
log entry made during a battle records its round.
- Source: SG-TODO-042
- Verified by: e2e `test_log_records_rounds_turns_and_critical_hits`, `tests/test_log_critical_round.py`
- Documented in: [Activity log](../../wiki/Activity-Log.md)

**SG-SPEC-070-012** - Turn and round must survive a server restart; loading a saved setup must not bring
back an old turn.
- Source: original behaviour
- Verified by: `tests/test_damage_logic.py::test_save_and_restart_zero_hp_turn`
- Documented in: [Initiative and turns](../../wiki/Initiative-and-Turns.md#turns-and-rounds)

### Ending

**SG-SPEC-070-013** - **End battle** must stop the battle without resetting creatures, hide every monster,
character and the lair on the Client Display (dead or downed creatures stay hidden until shown again or
the next battle), record the battle result (SG-SPEC-130) and log `battle-end`.
- Source: original behaviour; SG-TODO-045 (battle record)
- Verified by: e2e `test_end_battle_keeps_combatants`, `tests/test_integration_api.py::BattleHistoryTests`
- Documented in: [Initiative and turns](../../wiki/Initiative-and-Turns.md#turns-and-rounds)

**SG-SPEC-070-014** - **Reset All** must end the battle and reset every creature, disable and hide the lair
without deleting it, and log `battle-interrupted` when a battle was running.
- Source: original behaviour; SG-TODO-045
- Verified by: `tests/test_reset_health.py`, `tests/test_integration_api.py::BattleHistoryTests::test_a_standing_foe_means_ended_and_reset_all_means_interrupted`
- Documented in: [Initiative and turns](../../wiki/Initiative-and-Turns.md#turns-and-rounds)

## Deliberately not built

- Rolling initiative for characters (players roll their own).
- Shared turns for creatures that share an initiative roll.
- Loading a setup when another application reveals a room (SG-TODO-045, rejected).
