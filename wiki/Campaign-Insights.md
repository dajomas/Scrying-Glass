# Campaign insights

**Campaign insights**, in Campaign Setup, opens a page with reports built from the activity logs of
all setups of the active campaign. It opens in a new tab and is for the regular admin who owns the
campaign. The page is `/insights?campaign=<id>`; it reads the data through the campaign's API, so
another user's campaign is refused.

## Foes defeated and XP

A summary for the whole party, not per hero:

- **Foes defeated**, the number of kinds of creature, **Total XP** and **XP unknown** (foes without a
  statblock or without a challenge rating).
- A table per kind of creature (the monster's species, or its name when it has none): where the XP
  comes from (the statblock's source), challenge rating, XP each, number defeated and XP total.
  Foes with unknown XP are listed last.
- **XP per session**: the XP and number of foes per session. A session is a calendar day in the
  server's time zone.

When a foe counts as defeated:

- The activity log of its encounter records it as dead, and the last state the log records for it is
  dead. A kill that was undone (by the row's Undo or by Undo) or a creature revived and left alive
  does not count. While the monster is still in its encounter, it must also be dead there now.
- Each creature counts once, however often it died. Its session is the day its last death began.
- A monster removed from its encounter after it died still counts, under its logged name, with
  unknown XP.
- Characters and the lair never count.

Where the XP comes from:

- The **Challenge** line of the monster's statblock: 5e.tools, Open5e and D&D Beyond give the XP
  there (for example `2 (XP 450; PB +2)` or `1/4 (50 XP)`); a Tetra-cube `.monster` file gives the
  challenge rating and the XP from the standard table. A challenge rating without XP uses that table.
  Thousands may be separated by a comma, a dot or a space (`18,000`, `18.000`, `18 000`).
- **Lair XP** counts instead when the encounter's lair belongs to the monster (see
  [Lair actions](Lair-Actions#belongs-to)) and its Challenge line has a lair XP, such as 5e.tools'
  `XP 5,900, or 7,200 in lair`. Otherwise the normal XP counts.
