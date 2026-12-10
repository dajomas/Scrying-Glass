# Statblocks

## The statblock viewer

The statblock viewer, on its own port (default 3200), is for the GM only. The regular admin who
owns the active campaign signs in there; superadmin and client accounts are refused, and
statblocks never appear on the Client Display.

Every monster in battle is a tile. Select a tile, or press Enter on it, to open its statblock:
name and type, Armor Class, Hit Points, Initiative and Speed, an ability table with MOD and
SAVE, the property rows, then traits, actions and the other sections (in a second column on wide
screens), and the source and credits. Escape closes it, and the arrow keys move between tiles.
References (spells, items, conditions and the like) open below the statblock.

Name, species, AC, HP and initiative bonus always show the live tracker values; importing a
statblock never changes them.

## Sources

Statblocks come from D&D Beyond (public pages only; paywalled monsters are not offered),
5e.tools, Open5e, or a Tetra-cube `.monster` file. Disabled providers are not used. A statblock
whose source could not be resolved completely is marked **partial** and lists what is missing; a
failure names its cause.

**Automatic loading.** While a statblock viewer is open, monsters in battle that were added from a
source and have no statblock yet get one from that source. Their tiles show when loading is in
progress, unavailable or failed.

## Add monster

After you choose a monster from a source, **Show statblock** in the Appearance group previews that
source's statblock with the values in the form; nothing is saved. When you add the monster, its
statblock is collected from the same source in the background; **Import .monster** uses the
imported file. Without a source, or when the source has no statblock, the monster is added
without one.

If a monster changed in the meantime (species or source edited, or a different statblock chosen),
**Replace statblocks?** asks per monster: Replace, Keep current, or Decide later. Decide later asks
again after the next add or reload; the question expires after 10 minutes.

## Edit monster

The Statblock section shows the current state.

- **Show statblock** opens the chosen or saved statblock.
- **Find statblock** searches the enabled sources for the species in the form, the monster's own
  source first, and previews a result before you use it.
- **Upload .monster file** uses a file.
- **Use this statblock** takes the previewed statblock; **Keep current statblock** discards the choice.

The choice is saved with **Save** and expires when it is not saved in time. If someone else changed
the monster's statblock in the meantime, the save is refused rather than overwriting it.

## Several monsters

Select monsters in the roster and choose **Load statblocks** in the Bulk list. Each row keeps its
current statblock unless you pick a source result or a `.monster` file for it; wait until the
rows are ready and press **Apply statblocks** to save them.

## Campaign monster list

**List campaign monsters** in Campaign Setup lists the monsters of every setup of the campaign and
shows each saved statblock; **Export monsters (Markdown)** writes them all to one Markdown file. See
[Campaigns and setups](Campaigns-and-Setups#campaign-monsters).

## 5e.tools details

**Versions.** Some 5e.tools creatures have versions, such as *Battle Familiar (Flyer)* or *Animal
Lord; Forager*. Searching for the creature lists its versions under it: in Edit monster in a
closed "versions of …" block below the creature, in Load statblocks in a "Versions of …" group.
Searching for a version's own name finds that version, labelled "version of …". A monster added
from a 5e.tools link to a version uses that version as its source.

**Items.** Item references show the item's rarity and text, including magic items that 5e.tools
generates (such as *+1 Longsword* or *Plate Barding*). They also show the text 5e.tools adds from
the item's type and properties: for example the Versatile or Heavy property text, a weapon's
mastery (such as *Mastery: Sap*), heavy armor's Stealth and Strength lines, a spellcasting focus's
note and a tool's note. When that text cannot be built, the item shows its own text and the
statblock is marked partial.

## Storage

Statblocks are stored with setups and the current encounter, in storage backups and in campaign
bundles. Preparing a statblock runs in a resource-limited worker process: `prlimit` on Linux, a
Job Object on Windows; on other platforms it reports that it is not available. See
[Statblock pipeline](Statblock-Pipeline).
