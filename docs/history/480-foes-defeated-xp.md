# 480 - Foes defeated and XP overview

[Back to history index](../../HISTORY.md)

## Task and status

SG-TODO-044 - proposed 2026-12-13 by the user: "An overview and summary of monsters killed and
their XP (if known from the statsblock) (Total, not per PC)". Mocked up on the design canvas as
"Foes defeated and XP". Decisions taken 2026-12-13. Completed 2026-12-14 ([handover 910](../handover/910-foes-defeated-xp.md)):
`983456f` (CI 49252053241) and the thousands-separator fix `2c89e40` (CI 49296501489); e2e
20261214T092200Z (157 passed at `846d84d`, after `983456f`), Chromium and Firefox; live-tested by
the user 2026-12-14. Viewer access to the overview stays with SG-TODO-043.

## Current state

- A monster's death is in the log (life state to dead in the details). Statblocks keep the
  Challenge line with the XP for 5e.tools, Open5e and D&D Beyond (for example `2 (XP 450; PB +2)`);
  a Tetra-cube `.monster` file has the CR, from which the standard table gives the XP.

## Scope

- Per campaign: foes defeated per kind of creature with CR, XP each, count and XP total; the total
  XP; foes whose XP is unknown (no statblock or no CR) counted separately; XP per session.
- Totals for the whole party only, not per hero.

## Decisions (2026-12-13)

Answered by the user:

- A creature counts once, however often it dies (revived and killed again earns its XP once).
- Lair XP is used only when the lair belongs to the monster; otherwise the normal XP. Lairs belong
  to an encounter today, so a lair gets an optional "belongs to" monster in the lair settings; when
  that monster's statblock has a lair XP (5e.tools `xpLair`) and it dies in that encounter, the lair
  XP counts.
- The overview is the fifth view of Campaign insights (SG-TODO-043), whole party only.

Defaults chosen during implementation (not asked; can be changed):

- A foe counts when the last state its encounter's log records is dead and, while it is still in the
  encounter, it is dead now; an undone kill or a creature revived and left alive does not count.
- Kinds of creature are grouped by species (or name when there is none).
- Sessions are calendar days in the server's time zone.
- The Campaign insights page starts with this view; SG-TODO-043 adds the others.
