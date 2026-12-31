# 100 - Undo, checkpoints, bundles and backups

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

Taking changes back (Undo), checkpoints, campaign bundles (export and import), storage, schema
upgrades and backups. Undo of a single Battle actions row is in 080 (SG-SPEC-080-007).

## Requirements

### Undo

**SG-SPEC-100-001** - **Undo** must take back the last of up to 30 supported operations on the active
encounter, also after a restart; a bulk action or a batch of battle actions is one step. Health,
effect, turn, recovery and statistics operations can be undone; account changes, uploads and image
edits cannot.
- Source: original behaviour
- Verified by: `tests/test_encounter_features.py`, `tests/test_attack_statistics.py`
- Documented in: [Undo, checkpoints and bundles](../../wiki/Undo-Checkpoints-and-Bundles.md#undo)

**SG-SPEC-100-002** - Switching campaign or setup, and changes Undo does not support, must clear the Undo
history; Undo must be refused when the encounter no longer matches the step being undone. Undoing keeps
the later log entries and adds one for the undo.
- Source: original behaviour
- Verified by: `tests/test_encounter_features.py`
- Documented in: [Undo, checkpoints and bundles](../../wiki/Undo-Checkpoints-and-Bundles.md#undo)

### Checkpoints

**SG-SPEC-100-003** - A checkpoint must store the roster, monsters, health and effects, battle order, round,
display settings and log; **Start battle** makes a "Before battle" checkpoint; each campaign keeps its 50
newest.
- Source: original behaviour
- Verified by: `tests/test_encounter_features.py`
- Documented in: [Undo, checkpoints and bundles](../../wiki/Undo-Checkpoints-and-Bundles.md#checkpoints)

**SG-SPEC-100-004** - Restoring a checkpoint must show a preview and be confirmed against the current
revision; it keeps the current log, adds a `checkpoint-restored` entry, can be undone, and is refused
when the checkpoint refers to a setup that no longer exists.
- Source: original behaviour
- Verified by: `tests/test_encounter_features.py`, `tests/test_statblock_production_restore.py`
- Documented in: [Undo, checkpoints and bundles](../../wiki/Undo-Checkpoints-and-Bundles.md#checkpoints)

**SG-SPEC-100-005** - Checkpoints saved through the integration API must appear in the Admin's checkpoint
list as "*token name*: *label*" and be kept and removed like the others.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::CheckpointTests::test_save_is_idempotent_listed_in_the_admin_and_restorable`
- Documented in: [Undo, checkpoints and bundles](../../wiki/Undo-Checkpoints-and-Bundles.md#checkpoints)

### Campaign bundles

**SG-SPEC-100-006** - **Export campaign bundle** must download a ZIP with the campaign, its roster, setups
(with display names), the current encounter, statblocks, the campaign background and the local images
they use; web image URLs stay URLs. A refused export shows the reason and leaves the page as it is.
- Source: original behaviour; SG-TODO-039 (background), SG-TODO-046 (display names), 2026-12-09 limits
- Verified by: e2e `test_export_and_import_campaign_bundle`, `tests/test_statblock_bundles.py`,
  `tests/campaign-bundle-export-feedback.test.cjs`, `tests/test_setup_display_names.py`
- Documented in: [Undo, checkpoints and bundles](../../wiki/Undo-Checkpoints-and-Bundles.md#campaign-bundles)

**SG-SPEC-100-007** - Bundles must not contain accounts, other campaigns, ownership, the undo and
checkpoint history, campaign tokens or the integration event feed.
- Source: original behaviour; SG-TODO-045
- Verified by: `tests/test_integration_api.py::AuthenticationTests::test_tokens_never_travel_in_campaign_bundles`
- Documented in: [Undo, checkpoints and bundles](../../wiki/Undo-Checkpoints-and-Bundles.md#campaign-bundles)

**SG-SPEC-100-008** - **Import a campaign bundle** must create a new, inactive campaign owned by the
importing admin, never overwrite anything, and rename on name or file conflicts.
- Source: original behaviour
- Verified by: e2e `test_export_and_import_campaign_bundle`, `tests/test_campaign_ownership.py::test_imported_new_campaign_is_owned_by_importing_admin`
- Documented in: [Undo, checkpoints and bundles](../../wiki/Undo-Checkpoints-and-Bundles.md#campaign-bundles)

**SG-SPEC-100-009** - Bundle import must enforce its limits (100 MiB file, 100 MiB uncompressed, 10 MiB
manifest, 1,000 files, 200 setups; images png, jpg, jpeg, gif, webp, avif or bmp) and refuse invalid
paths, duplicate files, unsupported content and missing images.
- Source: original behaviour; 2026-12-09 (100 MiB)
- Verified by: `tests/campaign-bundle-import-feedback.test.cjs`, `tests/test_spec_requirements.py::BundleLimitTests`, `tests/test_spec_units.py::BundleSizeTests`
- Documented in: [Undo, checkpoints and bundles](../../wiki/Undo-Checkpoints-and-Bundles.md#campaign-bundles)

### Storage, upgrades and backups

**SG-SPEC-100-010** - All data must live in the storage directory: the SQLite database and uploaded images.
On start, an older database must be backed up and upgraded; older code cannot open a newer database.
- Source: original behaviour
- Verified by: `tests/test_accounts.py::test_upgrade_v3_preserves_data_and_creates_backup`, `tests/storage_migration_fixtures.py`
- Documented in: [Backup and upgrade](../../wiki/Backup-and-Upgrade.md#schema-upgrades)

**SG-SPEC-100-011** - Tables added by later features (ownership, viewer grants, integration, setup display
names) must be created when missing, without changing the schema version, and a creation inside a
transaction that is rolled back must not be remembered as done.
- Source: original behaviour; SG-TODO-045, SG-TODO-046
- Verified by: `tests/test_setup_display_names.py`, `tests/test_integration_units.py`
- Documented in: [Data and storage](../../wiki/Data-and-Storage.md)

**SG-SPEC-100-012** - Storage from Monster Display (JSON files) must be imported on the first start with that
storage directory, leaving the files unchanged.
- Source: original behaviour
- Verified by: `tests/test_sqlite_storage.py::test_original_json_import_and_source_immutability`
- Documented in: [Backup and upgrade](../../wiki/Backup-and-Upgrade.md#schema-upgrades)

## Deliberately not built

- A redo after Undo.
- Bundles as a full backup (no accounts, no history); full backups are copies of the storage directory.
- Opening a newer database with older code (rollback needs the matching backup).
