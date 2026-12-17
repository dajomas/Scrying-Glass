# Monsters

Monsters belong to the battle setup. Add them one at a time with **Add monster**, from a
`.monster` file, from a CSV file, or by copying them from another setup (see
[Campaigns and setups](Campaigns-and-Setups#import-from-setup)).

## Add monster

The form has a monster identity row, combat statistics and appearance.

- **Name** and **Monster species**. Leaving Monster species fills an empty name with the
  species; an existing name is never replaced.
- **AC**, **HP Range Start**, **HP Range End**, **Initiative bonus** and **Quantity** (1-50). HP can be
  fixed (`24`), a range (start `18`, end `30`) or dice (`3d8+9` with an empty end). Each copy
  rolls its own HP. "How to enter HP", at the end of Combat statistics, explains the formats.
- **Colour** starts at the first of 12 palette colours that no monster in the setup uses yet (the
  least used one when all are taken; characters do not count). With a quantity above 1, each
  copy gets the next free colour. A colour you pick yourself is used for every copy and stays
  until the form is reset.
- **Image**: an uploaded image file always takes precedence over images from a source.

Copies are named with a number, for example *Goblin - 1*, *Goblin - 2*.

### Looking a monster up by name

Typing a species searches every enabled source: D&D Beyond (public pages only), the
configured 5e.tools books and all Open5e documents. The lookup only offers results when every
enabled source answered completely; if one fails or is incomplete, no results are offered, and
you can retry or enter the statistics yourself.

- One result is used automatically. Several results open a selection dialog. Each choice names
  its provider and book, for example "D&D Beyond / Basic Rules (2014) / legacy", "5e.tools /
  XMM" or "Open5e / 5e 2014 Rules / legacy", and whether an image is available. Choices are
  sorted by book within each provider. Below each choice are a View source link and, when the
  provider supplies them, the book and page (D&D Beyond, 5e.tools) or the publisher and
  licence (Open5e).
- **Choose again**, next to Monster species, reopens the list for the same species. Cancel keeps
  the current monster and image.
- Every result keeps its own statistics; values are never combined across providers or books.

**Overwrite** (ticked by default) decides what a chosen result fills in. With overwrite, AC,
HP range and initiative bonus are replaced; a source without an initiative bonus clears the
field. Without overwrite, only empty fields are filled. A value you edit while the lookup or the
dialog is open is never replaced. An explicit source bonus of 0 is kept apart from a missing
bonus.

### Choosing the image

When the chosen monster and other found monsters have different images, the **Select monster
image** dialog shows thumbnails: the chosen monster's own image first, then the others with
their provider and book. Click one to use it; Cancel keeps the chosen monster's image (or
none). Most Open5e monsters have no image. Images from sources are remote URLs; they are not
downloaded or stored.

### Source and Monster lists

Instead of typing a species, choose a **Source** (None by default, each configured 5e.tools
book and every Open5e document) and then a **Monster** from that source's complete list. Picking a
monster fills the name (when empty or overwrite is ticked), sets Monster species and fills the
statistics by the overwrite rules. For the image, the monster's name is searched in every
enabled source; when that finds other images, the Select monster image dialog lets you keep the
picked monster's image (or none) or take another. The statistics always come from the picked
monster.

D&D Beyond is not listed here (it is searched by name only), and disabled providers are not
offered. If a list cannot be loaded completely, it says so; retry or type the species instead.

### Show statblock

After choosing a monster from a source, **Show statblock** in the Appearance group previews its
statblock with the values in the form. See [Statblocks](Statblocks).

## The Monsters roster

Each row has a selection box, Active (Join Battle), Visible, Ally, the initiative (raw roll plus
bonus, with its total), HP as current/maximum, Edit, Reset, Restore statistics and Remove.
**Ally** changes the label on the Client Display, not the stored name.

During a running battle:

- Taking a living, hostile monster out of the battle (its **In Battle** button, or the **Leave
  Battle** bulk action) asks **Fled** or **Captured** (or Cancel). The answer is logged. Captured
  counts as defeated: it earns its XP in [Campaign insights](Campaign-Insights#foes-defeated-and-xp)
  and lets the [battle](Integration-API#how-battles-foes-and-cleared-are-decided) count as cleared.
  Fled does not.
- Making a living monster an ally (**Ally**, or **Set Ally**) logs it as **turned**: it was overcome
  and earns its XP too.

The toolbar shows how many monsters are selected and has **Select all** and **Clear selection**. The
**Bulk** list applies an action to the selected monsters:

| Bulk action | Effect |
|---|---|
| Roll individual initiative (d20) | Each selected monster rolls its own d20 plus its bonus |
| Roll shared initiative (d20) | One d20 for all selected monsters, each plus its own bonus |
| Join Battle / Leave Battle | Adds or removes them from the battle (during a battle, asks Fled or Captured for living foes) |
| Set Ally / Unset Ally | Ally label on the Client Display (during a battle, a living foe set as ally is turned) |
| Show / Hide AC, HP, Initiative | What the Client Display shows for them |
| Load statblocks | Choose statblocks for them (see [Statblocks](Statblocks#several-monsters)) |
| Select image from sources | Choose a new image for each from the sources |
| Refresh from source | Review their values against their source |
| Reset | Restore starting values and battle flags |
| Remove | Delete them permanently |

The list also has Select all, Select dead (monsters that are explicitly dead or not alive) and
Unselect all. No bulk action except Remove asks for confirmation.

### Edit monster

Edit changes name, species, AC, HP, initiative bonus, colour, image and the statblock. **Select
image from sources** shows the images the enabled sources have for the species and names any
source that failed or timed out; only the image is taken, never statistics.

### Select image from sources (bulk)

The bulk dialog has one row per selected monster, each with its own image choice. It shows the
lookup progress and looks each species up once; results are reused for 10 minutes, and failed or
partial lookups are tried again next time.

### Refresh from source

Refresh from source opens a review for the selected monsters. A monster added from a source is
looked up again from its own provider, book and edition, never another one. The review shows the
source values next to the current ones for initiative bonus, Armor Class, Max HP and current HP.
Choose the fields to take per monster and press **Apply**; nothing changes before that.

A monster without a recorded source is resolved automatically when exactly one usable result is
found; several results need your choice, and none leaves it unresolved. A failed lookup never
substitutes another source. When Refresh raises a monster's maximum HP without its current HP,
current HP rises by the same amount, so damage already taken stays taken.

## Importing

### .monster files

**Import .monster** reads a Tetra-cube compatible UTF-8 JSON statblock with a usable name, type,
AC and HP. **Importing .monster files** in the form explains which fields are used. The file's
statblock is kept for the statblock viewer.

### CSV

Import CSV appends monsters to the setup. The file must be UTF-8 (a BOM is allowed) with a header
row and at least one data row; headers are trimmed and case-insensitive. Required columns:
`name`, `monster_species` (or `type`), `ac` and `hp`. Blank IDs are generated; duplicate or
conflicting IDs fail the import. Rows without a colour get the next free palette colour.

```csv
name,monster_species,ac,hp,max_hp,initiative,color
Goblin,goblin,15,7,7,14,#842029
```
