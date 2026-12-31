# 060 - Statblocks and the statblock viewer

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

Statblocks: where they come from, how they are attached to monsters, stored and shown in the
GM-only statblock viewer. Sign-in rules for the viewer are in 010 (SG-SPEC-010-011).

## Requirements

### The statblock viewer

**SG-SPEC-060-001** - The statblock viewer must run on its own port (default 3200), be for the GM only
(the regular admin who owns the active campaign), and never send statblocks to the Client Display.
- Source: SG-TODO-022
- Verified by: e2e `test_only_regular_admins_sign_in`, `tests/test_statblock_transport_privacy.py`
- Documented in: [Statblocks](../../wiki/Statblocks.md#the-statblock-viewer)

**SG-SPEC-060-002** - Every monster in battle must be a tile in battle order; selecting a tile (or Enter)
opens its statblock (name and type, AC, HP, initiative and speed, abilities with MOD and SAVE, property
rows, traits, actions and other sections, source and credits); Escape closes it, arrow keys move
between tiles, and references open below the statblock.
- Source: SG-TODO-022
- Verified by: e2e `test_live_tiles_keyboard_and_axe`, `tests/test_statblock_viewer_browser.py`
- Documented in: [Statblocks](../../wiki/Statblocks.md#the-statblock-viewer)

**SG-SPEC-060-003** - Name, species, AC, HP and initiative bonus must always show the live tracker values;
importing a statblock never changes them.
- Source: SG-TODO-022
- Verified by: `tests/test_statblock_import_service.py`
- Documented in: [Statblocks](../../wiki/Statblocks.md#the-statblock-viewer)

**SG-SPEC-060-004** - Signing out of the viewer, or losing access, must clear the page.
- Source: SG-TODO-022
- Verified by: e2e `test_sign_out_clears_the_page`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#the-statblock-viewer)

### Sources and loading

**SG-SPEC-060-005** - Statblocks must come from D&D Beyond (public pages only), 5e.tools, Open5e or a
Tetra-cube `.monster` file; disabled providers are not used. A statblock that could not be resolved
completely is marked **partial** with what is missing; a failure names its cause.
- Source: SG-TODO-022
- Verified by: `tests/test_statblock_source_adapters.py`, `tests/test_fivetools_preparation.py`
- Documented in: [Statblocks](../../wiki/Statblocks.md#sources)

**SG-SPEC-060-006** - While a statblock viewer is open, monsters in battle added from a source without a
statblock must get one from that source automatically; tiles show loading, unavailable or failed.
- Source: SG-TODO-022
- Verified by: `tests/test_statblock_autoload.py`
- Documented in: [Statblocks](../../wiki/Statblocks.md#sources)

**SG-SPEC-060-007** - In Add monster, **Show statblock** must preview the chosen source's statblock with
the form's values without saving; adding the monster collects it from the same source in the
background. When a monster changed meanwhile, **Replace statblocks?** asks per monster (Replace, Keep
current, Decide later; the question expires after 10 minutes).
- Source: SG-TODO-022 (022.15)
- Verified by: `tests/test_statblock_add_preview.py`, `tests/test_statblock_collection.py`
- Documented in: [Statblocks](../../wiki/Statblocks.md#add-monster)

**SG-SPEC-060-008** - In Edit monster, **Find statblock** (the monster's own source first), **Upload
.monster file**, **Use this statblock** and **Keep current statblock** must choose a statblock that is
saved with Save; a save is refused when someone else changed the monster's statblock meanwhile.
- Source: SG-TODO-022
- Verified by: e2e `test_edit_monster_imports_a_monster_file_with_the_save`, `tests/test_statblock_revisions.py`
- Documented in: [Statblocks](../../wiki/Statblocks.md#edit-monster)

**SG-SPEC-060-009** - **Load statblocks** (bulk) must keep each monster's statblock unless a source result
or `.monster` file is picked for it, and save them together with **Apply statblocks**.
- Source: SG-TODO-022
- Verified by: e2e `test_bulk_import_shows_in_the_statblock_viewer`, `tests/test_statblock_import_http.py`
- Documented in: [Statblocks](../../wiki/Statblocks.md#several-monsters)

**SG-SPEC-060-010** - 5e.tools creature versions must be listed under their creature and found by their own
name; item references must show rarity and text, including generated magic items and the text from
item type, properties and mastery; when that text cannot be built, the statblock is marked partial.
- Source: SG-TODO-033, SG-TODO-034
- Verified by: `tests/test_fivetools_versions.py`, `tests/test_fivetools_items.py`, `tests/test_fivetools_item_enhancement.py`
- Documented in: [Statblocks](../../wiki/Statblocks.md#5etools-details)

### Storage and preparation

**SG-SPEC-060-011** - Statblocks must be stored with setups and the working encounter, and travel in
storage backups, campaign bundles, setup copies and moves, and checkpoints.
- Source: SG-TODO-022
- Verified by: `tests/test_statblock_storage.py`, `tests/test_statblock_bundles.py`, `tests/test_statblock_setup_copy.py`,
  `tests/test_statblock_production_restore.py`
- Documented in: [Statblocks](../../wiki/Statblocks.md#storage)

**SG-SPEC-060-012** - Preparing a statblock must run in a resource-limited worker process (`prlimit` on
Linux, a Job Object on Windows); elsewhere it reports that it is not available.
- Source: SG-TODO-022 (022.15), SG-TODO-029
- Verified by: `tests/test_fivetools_worker.py`, `tests/test_statblock_import_workers.py`
- Documented in: [Statblock pipeline](../../wiki/Statblock-Pipeline.md)

**SG-SPEC-060-013** - Statblock text must be shown as text, never as HTML from the source; only https links
are kept in exports.
- Source: SG-TODO-022; campaign monsters export
- Verified by: `tests/test_statblock_model.py`, `tests/test_campaign_monsters.py`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#campaign-monsters)

## Deliberately not built

- Statblocks on the Client Display.
- Editing statblock text in Scrying Glass (statblocks are chosen, imported or uploaded, not authored).
- Statblocks changing tracker values (AC, HP, initiative).
