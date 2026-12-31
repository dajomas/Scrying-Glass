# 030 - Battle setups

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

A battle setup holds one encounter of a campaign: its monsters, battle order, display settings,
lair and activity log. Characters belong to the campaign, not to a setup. This area covers the
setup lifecycle (new, save, load, rename, delete), setup names, copying and moving setups between
campaigns, and importing monsters from another setup. Statblocks inside setups are in 060, bundles
in 100, the integration API's setup calls in 130.

## Requirements

### Lifecycle

**SG-SPEC-030-001** - New setup, save and load must only act on the **active** campaign; for any
other campaign they are refused (409) with a message to activate it first.
- Source: original behaviour (campaign ownership, handover 2026-10)
- Verified by: e2e `test_battle_setup_save_load_rename_and_delete`, `tests/test_spec_requirements.py::BattleSetupTests::test_030_001_setup_operations_need_the_active_campaign`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#battle-setups)

**SG-SPEC-030-002** - New setup must clear monsters, battle order and log and keep the campaign's
characters (out of their turn). A name already in use in the campaign is refused (409).
- Source: original behaviour
- Verified by: `tests/setup-new-feedback.test.cjs`, e2e `test_battle_setup_save_load_rename_and_delete`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#battle-setups)

**SG-SPEC-030-003** - Save must store the working encounter under the given setup name, overwriting a
setup with the same setup name, and save its statblocks with it; the roster is saved separately.
- Source: original behaviour; statblocks SG-TODO-022
- Verified by: `tests/test_statblock_setup_saving.py`, `tests/test_statblock_setup_saving_http.py`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#battle-setups)

**SG-SPEC-030-004** - Load (also by choosing a setup in the dropdown, without confirmation) must
replace the working encounter with the saved setup plus the campaign's current roster.
- Source: original behaviour
- Verified by: `tests/setup-switch.test.cjs`, e2e `test_battle_setup_save_load_rename_and_delete`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#battle-setups)

**SG-SPEC-030-005** - While a setup is loaded, changes to its monsters must be saved to it as they are
made (no Save needed for monster changes).
- Source: original behaviour (`save_active_setup_monsters`)
- Verified by: `tests/test_spec_requirements.py::BattleSetupTests::test_030_005_monster_changes_are_saved_into_the_loaded_setup`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#battle-setups)

**SG-SPEC-030-006** - Rename must refuse a new setup name already used by another setup of the
campaign (409); renaming to another spelling of the same setup name changes only the display name.
- Source: original behaviour; SG-TODO-046
- Verified by: `tests/test_setup_display_names.py`, e2e `test_battle_setup_keeps_the_name_as_typed`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#setup-names)

**SG-SPEC-030-007** - Delete must ask for confirmation, then open the next setup alphabetically
(wrapping around), or create and open an empty `default` setup when none is left.
- Source: original behaviour
- Verified by: `tests/setup-operations-feedback.test.cjs`, e2e `test_battle_setup_save_load_rename_and_delete`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#battle-setups)

**SG-SPEC-030-008** - A new setup's **Has lair** must start unticked; unticking it must not delete or
disable the lair or remove its turn.
- Source: original behaviour (lair actions)
- Verified by: `tests/test_setup_has_lair.py`, `tests/setup-has-lair.test.cjs`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#has-lair)

**SG-SPEC-030-009** - A setup's background (colour, CSS value or uploaded image) must be stored with
the setup on Save; Apply only previews it. Uploaded background files must be kept when a setup is
deleted, because other setups may use them.
- Source: original behaviour
- Verified by: `tests/setup-transfer-background-feedback.test.cjs`, `tests/test_spec_requirements.py::BattleSetupTests::test_030_009_background_files_survive_deleting_a_setup`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#background)

### Setup names

**SG-SPEC-030-010** - A setup must be identified by its **setup name**: the typed name trimmed,
lowercased, with each run of characters other than `a-z` and `0-9` replaced by one `-`, without
leading or trailing `-`, at most 80 characters (no trailing `-` after cutting). It must be unique
within a campaign. A name without letters or digits must be refused.
- Source: original behaviour (file-based first version); SG-TODO-046
- Verified by: `tests/test_setup_display_names.py`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#setup-names)

**SG-SPEC-030-011** - A setup must keep its **display name**, the name as typed (whitespace runs as one
space, no control characters, at most 100 characters), when it differs from the setup name and slugs
back to it. New, Save, Rename, the integration API's create setup, copies to another campaign (when
the name is kept) and campaign bundles must set or keep it.
- Source: SG-TODO-046
- Verified by: `tests/test_setup_display_names.py`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#setup-names)

**SG-SPEC-030-012** - The Admin must show display names in the setup lists, the active setup, the
header context, the Save field, the rename prompt, delete messages and Campaign insights; option
values and every identifier (URLs, bundle keys, the integration API's `name`, `GET /api/campaigns`
`setups`) must stay setup names.
- Source: SG-TODO-046
- Verified by: e2e `test_battle_setup_keeps_the_name_as_typed`, `tests/test_setup_display_names.py`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#setup-names),
  [HTTP API](../../wiki/HTTP-API.md)

**SG-SPEC-030-013** - A setup's stable ID (`battle_setups.id`) must survive renames, saves and moves
to another campaign; a copy gets a new ID.
- Source: SG-TODO-045
- Verified by: `tests/test_sqlite_storage.py::test_move_preserves_setup_id_copy_gets_new_id`, `tests/test_spec_requirements.py::BattleSetupTests::test_030_013_setup_ids_survive_renames_saves_and_moves`
- Documented in: [Integration API](../../wiki/Integration-API.md)

### Copy and move between campaigns

**SG-SPEC-030-014** - **Add setup** must copy or move a saved setup from one campaign the user may use
into another, with its statblocks. A setup cannot be added to its own campaign (400).
- Source: original behaviour; statblocks SG-TODO-022
- Verified by: e2e `test_add_setup_copy_to_another_campaign`, `tests/test_statblock_setup_copy.py`,
  `tests/test_statblock_setup_move.py`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#campaigns)

**SG-SPEC-030-015** - When the target campaign already has the setup name, the copy or move must get
the first free name with a suffix (`-2`, `-3`, …) within the 80-character limit.
- Source: original behaviour
- Verified by: `tests/test_spec_requirements.py::BattleSetupTests::test_030_015_a_taken_name_gets_a_numbered_suffix`
- Documented in: not yet documented

**SG-SPEC-030-016** - Moving the setup that is loaded in the active campaign must detach it from the
working encounter, so the encounter no longer saves into the moved setup.
- Source: SG-TODO-022 (loaded setup move)
- Verified by: `tests/test_statblock_loaded_setup_move.py`
- Documented in: not yet documented

**SG-SPEC-030-019** - A setup copied or moved to another campaign must not keep links to the source
campaign's roster: effects whose source is outside the setup are unlinked (concentration effects are
dropped), and timed effects anchored outside it become manual.
- Source: original behaviour
- Verified by: `tests/test_statblock_setup_copy.py`, `tests/test_spec_requirements.py::BattleSetupTests::test_030_019_copied_setups_lose_links_to_the_source_roster`
- Documented in: not yet documented

### Import from setup

**SG-SPEC-030-017** - Import from setup must copy only monsters, filtered by **Alive** (default),
**Dead** or **Alive and Dead** on each monster's stored alive flag; characters and lairs are never
imported (400 for characters).
- Source: original behaviour
- Verified by: `tests/test_setup_import_life_filter.py`, `tests/setup-import-life-filter.test.cjs`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#import-from-setup)

**SG-SPEC-030-018** - Imported monsters must get new IDs, keep HP and maximum HP, get back their
original initiative and lose their battle and display flags. Their effects get new IDs; links between
imported monsters follow them, links to the campaign's characters and lair are kept, effects linked
to a concentration source that was not imported are dropped, and timed effects whose anchor was not
imported become manual.
- Source: original behaviour
- Verified by: `tests/test_setup_import_life_filter.py`, `tests/test_spec_requirements.py::BattleSetupTests::test_030_018_import_keeps_links_between_imported_monsters_only`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#import-from-setup)

## Deliberately not built

- Loading a setup automatically when Looking Glass reveals a room, and Looking Glass following the
  setup loaded in Scrying Glass (rejected by the user, SG-TODO-045).
- Setup names that keep capitals, spaces or punctuation as identifiers (decided in SG-TODO-046: the
  display name carries the spelling instead).
