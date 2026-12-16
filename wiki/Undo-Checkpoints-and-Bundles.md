# Undo, checkpoints and bundles

## Undo

**Undo** takes back the last of up to 30 supported operations on the active encounter, also after
a restart. A bulk action or a batch of battle actions is one step. Health, effect, turn, recovery
and statistics operations can be undone; account changes, uploads and image edits cannot.
Switching campaign or setup, and changes undo does not support, clear the history. Undo is refused
when the encounter no longer matches the step being undone. Undoing keeps the later log entries
and adds one for the undo.

Undo on a single applied row in [Battle actions](Battle-Actions#applying) is a step of its own:
**Undo** here brings that row back.

## Checkpoints

A checkpoint stores the roster, monsters, health and effects, battle order, round, display
settings and log. **Start battle** makes a "Before battle" checkpoint. Each campaign keeps up to 50;
the oldest are removed first. Checkpoints saved through the [integration API](Integration-API#checkpoints)
(for example by Looking Glass) are listed as "*token name*: *label*" and are kept and removed like
the others.

**Restore a saved checkpoint** shows a preview; confirm it against the current state. Restoring keeps
the current log, adds an entry for the restore and can itself be undone. A checkpoint that refers
to a setup that no longer exists cannot be restored.

## Campaign bundles

**Export campaign bundle**, under Campaign backups in Campaign Setup, downloads a ZIP bundle with the
campaign, its roster, setups, the current encounter, statblocks, the campaign background and the
local images they use. When an
export is refused, for example because a limit is exceeded, the reason is shown as an error message
and the page stays as it is. Image URLs from the web
stay URLs. Bundles keep the setups' display names (`setup_display_names`; older versions ignore it).
Bundles do not contain accounts, other campaigns, the undo and checkpoint history, or
[campaign tokens](Integration-API) and the integration event feed.

**Import a campaign bundle** (select a ZIP file and confirm) creates a new, inactive campaign; it never overwrites anything and
renames on name or file conflicts. Switch to it and restore its imported encounter to continue the
battle. The imported campaign belongs to the admin who imported it.

Limits: 100 MiB for the bundle file and 100 MiB uncompressed, a 10 MiB manifest, 1,000 files and 200 setups.
Images may be png, jpg, jpeg, gif, webp, avif or bmp. Bundles with invalid paths, duplicate files,
unsupported content or missing images are refused.

Bundles contain private GM data; treat them like a backup. They are not a full backup of the
installation; see [Backup and upgrade](Backup-and-Upgrade).
