# Data and storage

## Files

`storage_dir` contains:

- `scrying-glass.sqlite3`: all structured data;
- `uploads/`: uploaded images, served at `/media`;
- automatic database backups made before schema upgrades;
- archived Monster Display JSON files, when such storage was imported.

## SQLite model

The database is normalized; there are no JSON payload columns for supported data. The main
groups are:

- accounts: `users`, `account_migration`;
- campaigns and their owners and viewer grants;
- `battle_setups`, `character_rosters`, `characters`, `encounters`, `monsters` and
  `ordered_combatants` (order is by position, not by primary key);
- `activity_log_entries` (log entries refer to creatures by text ID, so they survive deletion);
- `application_state`, migration maps;
- effects, recovery snapshots (undo and checkpoints) and revision records;
- lairs and the setup lair flag;
- attack statistics: bases and mechanical reduction effects;
- statblock snapshots and their revisions per monster;
- `setup_display_names`: a setup's name as typed, when it differs from its setup name;
- the [integration API](Integration-API): `integration_tokens` (hashes, never values),
  `integration_events` (the event feed, with triggers on `battle_setups` and `campaigns` and
  `integration_event_floor` for expired cursors), `integration_battles` (battle records) and
  `integration_checkpoints` (labels and request IDs of checkpoints saved through the API). They are
  removed with their campaign.

Campaign and setup IDs are stable integers; the API sends campaign IDs as decimal strings. A
creature's logical ID differs from its storage record ID. Characters belong to the campaign; a
saved setup owns its monsters, and the unsaved working encounter has its own records. The active
and last-used setup are database relationships; the state exposes the active setup as, for example,
`{"campaign_id": "12", "name": "fight"}`.

The campaign background for outside battles is the campaign attribute `idle_background` (a typed
record in `campaigns_attributes`, removed with the campaign). The player projection includes it as
`display.idle_background` only while the battle round is 0.

A [Campaign insights](Campaign-Insights) card shown on the displays is the campaign attributes
`display_insight` (`/media/<name>.png`, the uploaded card) and `display_insight_title`; the display
state carries it as `display.insight` in every round. Replacing or hiding the card deletes its image
file. Campaign bundles leave it out.

The monster an encounter's lair belongs to carries the monster attribute `owns_lair: true` (a typed
record in `monsters_attributes`); at most one monster per encounter has it, and removing the lair
clears it. [Campaign insights](Campaign-Insights) uses it for lair XP.

Supported scalar fields and explicit absent or null markers are stored as typed records. Unsupported
nested data or duplicate IDs make a write fail and roll back rather than be dropped silently.

## Schema and upgrades

The current schema version is **9**. On start, an older supported database is backed up and upgraded
step by step: normalized records, accounts, effects and recovery, lairs, setup lair flags, attack
statistics (version 8) and statblock storage (version 9). The ownership, viewer and integration
tables are added by the router lifespans (the integration tables on first use as well), so
`PRAGMA user_version` alone does not describe every table.

A database newer than the code is refused. Never change `user_version` by hand; roll back by
restoring a matching backup (see [Backup and upgrade](Backup-and-Upgrade#rollback)).

Monster Display JSON storage is imported once; the source files are left unchanged and become an
archive.

## Transactions and concurrency

Protected mutations run under one operation lock inside an outer SQLite transaction; nested
operations use savepoints. When a mutation fails, both the database and the in-memory `STATE` are
restored, and broadcasts wait until the commit. Most protected reads return detached snapshots
taken under the lock. Remote lookups (monster sources, statblock fetches) run outside the lock.

The single connection belongs to the event-loop thread. General uploads are written outside the
transaction and can be left behind when a mutation fails; campaign-bundle import cleans up after
itself.

The lock serializes changes but does not detect that two admins edited the same thing from stale
pages. Statistics reductions, restorations and base edits additionally carry a token bound to the
campaign, the feature revision and an encounter fingerprint, and a stale token is refused with 409.
Undo, checkpoint restore and lair actions check revisions the same way.

## Campaign bundles

A bundle is a ZIP with a manifest (`format: scrying-glass-campaign`) and the referenced local media.
Version 1 has no statblocks; version 2 adds the monsters' statblock snapshots. The campaign
metadata carries the campaign background; an image it refers to travels as media like setup
backgrounds. Import accepts both,
validates every path, member and limit, remaps media names, and creates a new inactive campaign.
Limits are listed in [Undo, checkpoints and bundles](Undo-Checkpoints-and-Bundles#campaign-bundles).
