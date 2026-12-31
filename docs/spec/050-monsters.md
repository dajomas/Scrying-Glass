# 050 - Monsters (sources, images and lair)

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

The monsters of a battle setup: adding them by hand, from a source or from files, looking them up
in D&D Beyond, 5e.tools and Open5e, images, the Monsters roster and its bulk actions, Refresh from
source, and the lair. Statblocks are in 060, initiative in 070, damage in 080.

## Requirements

### Adding monsters

**SG-SPEC-050-001** - **Add monster** must take name, monster species, AC, HP (fixed, a range, or dice
such as `3d8+9`), initiative bonus, quantity (1-50), colour and image. Each copy rolls its own HP and is
numbered (*Goblin - 1*, *Goblin - 2*). An empty name takes the species; an existing name is never
replaced.
- Source: original behaviour
- Verified by: e2e `test_add_edit_and_remove_monsters`, `test_monster_hp_from_dice_expression`,
  `tests/test_manual_monster_bonus_creation.py`
- Documented in: [Monsters](../../wiki/Monsters.md#add-monster)

**SG-SPEC-050-002** - A new monster's colour must be the first of the 12 palette colours not yet used by a
monster in the setup (the least used when all are taken); copies get the next free colours; a colour
picked by the user is used for every copy.
- Source: original behaviour
- Verified by: `tests/test_monster_default_color.py`
- Documented in: [Monsters](../../wiki/Monsters.md#add-monster)

**SG-SPEC-050-003** - An uploaded image must take precedence over images from a source.
- Source: original behaviour
- Verified by: `tests/test_monster_source_image.py`
- Documented in: [Monsters](../../wiki/Monsters.md#add-monster)

### Lookup in sources

**SG-SPEC-050-004** - A lookup by species must search every enabled provider (D&D Beyond public pages,
the configured 5e.tools books, all Open5e documents) and keep every distinct provider, book and edition
as its own signed candidate; values are never merged across candidates.
- Source: SG-TODO-006, SG-TODO-016; Open5e task
- Verified by: `tests/test_combined_monster_lookup.py`, `tests/test_open5e_provider.py`
- Documented in: [Monster lookup providers](../../wiki/Monster-Lookup-Providers.md#combined-lookup)

**SG-SPEC-050-005** - The lookup must fail closed: when any enabled provider fails or a configured 5e.tools
book is missing from its index, no candidates are offered. Only choosing an image may use a partial
result, naming the providers that failed or timed out.
- Source: original behaviour; image lookup task (2026-11)
- Verified by: `tests/test_combined_monster_lookup.py`, `tests/test_image_lookup_partial.py`
- Documented in: [Monster lookup providers](../../wiki/Monster-Lookup-Providers.md#combined-lookup)

**SG-SPEC-050-006** - One candidate must be used automatically; several open a selection dialog that names
provider, book and edition, whether an image exists, and a View source link with book and page or
publisher and licence. **Choose again** reopens it; Cancel keeps the current monster.
- Source: SG-TODO-006
- Verified by: `tests/test_monster_candidate_selection.py`, `tests/test_monster_candidate_browser.py`,
  `tests/fivetools-source-labels.test.cjs`, `tests/open5e-source-labels.test.cjs`
- Documented in: [Monsters](../../wiki/Monsters.md#looking-a-monster-up-by-name)

**SG-SPEC-050-007** - **Overwrite** (on by default) must decide what a chosen candidate fills: with
overwrite, AC, HP and initiative bonus are replaced (a missing source bonus clears the field);
without, only empty fields are filled. A value the user edits while the lookup or dialog is open is
never replaced; an explicit source bonus of 0 is kept apart from a missing one.
- Source: original behaviour; source bonus task
- Verified by: `tests/test_source_bonus_offer.py`, `tests/test_source_bonus_offer_acceptance.py`
- Documented in: [Monsters](../../wiki/Monsters.md#looking-a-monster-up-by-name)

**SG-SPEC-050-008** - **Source** and **Monster** lists must offer each configured 5e.tools book and every
Open5e document with their complete monster lists (D&D Beyond by name only); a list that cannot be
loaded completely says so. Picking a monster takes its statistics; its image may be chosen from all
enabled sources.
- Source: SG-TODO-016; 2026-11-23 image change
- Verified by: `tests/test_monster_source_catalog.py`, `tests/test_monster_source_picker_browser.py`
- Documented in: [Monsters](../../wiki/Monsters.md#source-and-monster-lists)

**SG-SPEC-050-009** - A superadmin must be able to switch each provider on or off for everyone; with all
off, no lookup requests are made and messages name only enabled providers.
- Source: provider switches task
- Verified by: `tests/test_lookup_provider_settings.py`
- Documented in: [Monster lookup providers](../../wiki/Monster-Lookup-Providers.md#provider-switches)

**SG-SPEC-050-010** - Fetches must be bounded: at most 16 MB per JSON file, a five-second socket timeout,
an in-process cache of one hour with at most 32 entries; D&D Beyond paywalled monsters are not offered.
- Source: original behaviour
- Verified by: `tests/test_fivetools_fetch.py`, `tests/test_dndbeyond_locked_pages.py`
- Documented in: [Monster lookup providers](../../wiki/Monster-Lookup-Providers.md#fetching)

### Images

**SG-SPEC-050-011** - When found monsters have different images, **Select monster image** must show the
chosen monster's image first, then the others with provider and book; Cancel keeps the chosen
monster's image. Source images are remote URLs, never downloaded.
- Source: monster images task (2026-11-14)
- Verified by: `tests/test_monster_source_image_browser.py`
- Documented in: [Monsters](../../wiki/Monsters.md#choosing-the-image)

**SG-SPEC-050-012** - **Select image from sources** (Edit and bulk) must take only the image, never
statistics; the bulk dialog has one choice per monster, shows progress, looks each species up once
and reuses results for 10 minutes (failed or partial lookups are retried).
- Source: monster images task (2026-11-14)
- Verified by: `tests/test_image_lookup_partial.py`
- Documented in: [Monsters](../../wiki/Monsters.md#select-image-from-sources-bulk)

### Roster and bulk actions

**SG-SPEC-050-013** - The Monsters roster must show per row selection, Active, Visible, Ally, initiative
(raw roll plus bonus and total), HP current/maximum, Edit, Reset, Restore statistics and Remove, with
the buttons on one line. Ally changes only the Client Display label.
- Source: original behaviour; SG-TODO-007
- Verified by: `tests/test_monster_button_layout.py`, `tests/test_monster_name_layout.py`
- Documented in: [Monsters](../../wiki/Monsters.md#the-monsters-roster)

**SG-SPEC-050-014** - The Bulk list must offer Roll individual / shared initiative, Join / Leave Battle,
Set / Unset Ally, Show / Hide AC, HP and Initiative, Load statblocks, Select image from sources,
Refresh from source, Reset and Remove, plus Select all, Select dead and Unselect all. Only Remove asks
for confirmation.
- Source: original behaviour; 2026-11-29 individual initiative
- Verified by: e2e `test_bulk_select_all_and_remove`, `tests/test_shared_monster_initiative.py`
- Documented in: [Monsters](../../wiki/Monsters.md#the-monsters-roster)

**SG-SPEC-050-015** - During a running battle, taking a living hostile monster out of the battle must ask
**Fled** or **Captured** (or Cancel) and log the answer; making a living monster an ally must log it as
**turned**.
- Source: SG-TODO-045
- Verified by: e2e `test_leaving_a_running_battle_asks_fled_or_captured`, `tests/test_integration_api.py::BattleHistoryTests`
- Documented in: [Monsters](../../wiki/Monsters.md#the-monsters-roster)

### Refresh from source

**SG-SPEC-050-016** - **Refresh from source** must look a monster up again from its own provider, book and
edition only, show source and current values for initiative bonus, AC, Max HP and HP, and change
nothing before **Apply**. A monster without a recorded source is resolved automatically only when
exactly one usable result is found. Raising Max HP without HP raises HP by the same amount.
- Source: refresh task (2026-11)
- Verified by: `tests/test_monster_refresh_review.py`, `tests/test_monster_refresh_sources.py`,
  `tests/test_monster_refresh_sole_candidate.py`, e2e `test_monster_refresh_review_without_sources`
- Documented in: [Monsters](../../wiki/Monsters.md#refresh-from-source)

### Importing

**SG-SPEC-050-017** - **Import .monster** must read a Tetra-cube compatible UTF-8 JSON statblock with a
usable name, type, AC and HP and keep its statblock; **Import CSV** appends monsters from a UTF-8 file
(BOM allowed) with `name`, `monster_species` (or `type`), `ac` and `hp`, generating blank IDs and
failing on duplicate or conflicting IDs.
- Source: original behaviour
- Verified by: `tests/test_monster_bonus_import.py`, e2e `test_statblock_import.py`
- Documented in: [Monsters](../../wiki/Monsters.md#importing)

### Lair

**SG-SPEC-050-018** - An encounter must have at most one lair, acting at initiative 20 after creatures
tied at 20, without HP, AC, life state or conditions; its Lair pane shows only when **Has lair** is ticked.
- Source: original behaviour (lair actions)
- Verified by: `tests/test_lairs.py`, `tests/test_lairs.js`, `tests/test_lair_pane_visibility.js`
- Documented in: [Lair actions](../../wiki/Lair-Actions.md)

**SG-SPEC-050-019** - **Resolve lair action** must apply damage (0-99,999, never critical) and/or
conditions to 1-100 active, not-dead targets (at most 20 new conditions each, 100 effects in total),
with expiry Manual, Start of next lair turn or End of target's next turn; it is refused when the
encounter changed since the dialog opened.
- Source: original behaviour
- Verified by: `tests/test_lairs.py`, `tests/test_lair_damage_logging.py`
- Documented in: [Lair actions](../../wiki/Lair-Actions.md#resolving-a-lair-action)

**SG-SPEC-050-020** - **Belongs to** names the monster that owns the lair; when that monster is defeated
and its statblock has a lair XP, the lair XP counts in Campaign insights. Removing the lair keeps its
effects (unlinked, lair-anchored expiry becomes manual); disabling keeps the anchors but stops their
counters; Reset All disables and hides the lair.
- Source: SG-TODO-044 (Belongs to); original behaviour
- Verified by: e2e `test_campaign_insights_counts_defeated_foes_and_lair_owner`, `tests/test_lairs.py`
- Documented in: [Lair actions](../../wiki/Lair-Actions.md)

## Deliberately not built

- Bundling any provider's data; images and statistics are fetched at use and not stored (except
  statblocks, see 060).
- Combining values from several candidates into one monster.
- Offering D&D Beyond paywalled content or signing in to D&D Beyond.
