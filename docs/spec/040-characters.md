# 040 - Characters

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

The campaign's roster of player characters: adding, editing, HP tracking, life states and death
saves, bulk actions and CSV import. HP rules shared with monsters (temporary HP, damage and healing)
are in 080; initiative and turns in 070.

## Requirements

### Roster

**SG-SPEC-040-001** - Characters must belong to the campaign, not to a setup: the same roster appears in
every setup of the campaign, and removing a character removes it from all of them.
- Source: original behaviour
- Verified by: `tests/test_admin_rosters.py`, e2e `test_add_edit_and_remove_character`
- Documented in: [Characters](../../wiki/Characters.md)

**SG-SPEC-040-002** - **Add character** must require a name and HP (unless Track HP is off) and take
colour, maximum HP, initiative and Track HP.
- Source: original behaviour; SG-TODO-024
- Verified by: e2e `test_character_form_requires_name_and_hp`, `tests/test_character_hp_tracking.py::test_create_without_hp_and_the_setting_persists`
- Documented in: [Characters](../../wiki/Characters.md#adding-and-editing)

**SG-SPEC-040-003** - The roster must show HP read-only as current/maximum; HP changes go through
**Edit** (Save or Cancel; a rejected save keeps the dialog open). Initiative can be edited in the row.
- Source: original behaviour (inline HP controls removed in PR #30)
- Verified by: `tests/character-edit-feedback.test.cjs`, `tests/test_character_hp_display.py`
- Documented in: [Characters](../../wiki/Characters.md#adding-and-editing)

**SG-SPEC-040-004** - Raising only Max HP in Edit must raise current HP by the same amount; values typed
for both are used as typed. A maximum lowered by a statistics reduction can only be changed through
the original/base editor.
- Source: SG-TODO-025/026
- Verified by: `tests/test_max_hp_increase.py`
- Documented in: [Characters](../../wiki/Characters.md#adding-and-editing)

### Track HP

**SG-SPEC-040-005** - **Track HP** must be on by default and can be switched per character (Add, Edit,
or the Bulk actions Track HP / Do not track HP); monsters always track HP.
- Source: SG-TODO-024
- Verified by: `tests/test_character_hp_tracking.py::test_monsters_always_track_and_characters_by_default`,
  `::test_bulk_track_and_do_not_track`
- Documented in: [Characters](../../wiki/Characters.md#track-hp)

**SG-SPEC-040-006** - For an untracked character, damage, healing, Max HP changes and temporary HP must be
recorded in the activity log but change no HP; life state and death saves do not follow HP; the
Admin shows "Not tracked". Switching tracking back on continues from the stored HP.
- Source: SG-TODO-024
- Verified by: `tests/test_character_hp_tracking.py::test_damage_and_healing_change_nothing`,
  `::test_life_state_is_not_derived_from_hp`, `::test_switching_tracking_on_uses_the_stored_hp`,
  `::test_battle_actions_damage_is_logged_and_hp_kept`
- Documented in: [Characters](../../wiki/Characters.md#track-hp)

### Life states and death saves

**SG-SPEC-040-007** - A creature must be **standing**, **down**, **stable** or **dead**. Recovery raises HP
to at least 1 and clears the death-save counters; healing brings back a down or stable creature but
not an explicitly dead one.
- Source: original behaviour
- Verified by: `tests/test_damage_logic.py::test_healing_resets_saves`, `::test_dead_not_healed`
- Documented in: [Health and death saves](../../wiki/Health-and-Death-Saves.md#life-states)

**SG-SPEC-040-008** - Damage to a character must follow these rules: HP never go below zero; leftover
damage after reaching 0 that is at least the maximum HP kills instantly; the first drop to 0 makes it
down without a failed save; damage at 0 adds one failure (two for a critical hit), at most three;
three failures mean death; damage to a stable character starts a fresh count; becoming stable or
healing resets the counts. Temporary HP reduce the leftover for instant death but do not prevent the
failure.
- Source: original behaviour (5e rules)
- Verified by: `tests/test_damage_logic.py`, `tests/test_death_save_validation_2ba6607.py`
- Documented in: [Health and death saves](../../wiki/Health-and-Death-Saves.md#death-saves-for-characters)

**SG-SPEC-040-009** - Monsters must not make death saves.
- Source: original behaviour
- Verified by: `tests/test_damage_logic.py::test_monster_no_death_saves`
- Documented in: [Health and death saves](../../wiki/Health-and-Death-Saves.md#death-saves-for-characters)

### Bulk actions and import

**SG-SPEC-040-010** - The roster must offer selection (Select all, Clear selection, Select dead) and the
Bulk actions Join Battle, Leave Battle, Track HP, Do not track HP, Reset and Remove; a Bulk action
without a selection is refused. Select dead selects characters that are explicitly dead or have three
failed death saves.
- Source: original behaviour
- Verified by: e2e `test_bulk_select_all_and_remove`, `test_bulk_actions_need_a_selection`, `tests/admin-roster-feedback.test.cjs`
- Documented in: [Characters](../../wiki/Characters.md#row-controls-and-selection)

**SG-SPEC-040-011** - **Reset** must restore a character's starting values and battle flags; **Remove**
deletes it permanently.
- Source: original behaviour
- Verified by: `tests/test_reset_health.py`
- Documented in: [Characters](../../wiki/Characters.md#row-controls-and-selection)

**SG-SPEC-040-012** - **Import CSV** must append characters from a UTF-8 file (BOM allowed) with a header
row (trimmed, case-insensitive) and at least one data row; `name` is required; a negative HP is stored as 0 and a
negative maximum HP is refused; booleans accept true/false, yes/no, y/n, on/off and 1/0.
- Source: original behaviour
- Verified by: `tests/test_spec_requirements.py::CharacterImportTests::test_040_012_csv_import`
- Documented in: [Characters](../../wiki/Characters.md#csv-import)

## Deliberately not built

- Rolling dice, saving throws, critical-hit decisions or resurrection: these stay with the GM.
- Character sheets or statistics beyond HP, AC-like display values and initiative.
