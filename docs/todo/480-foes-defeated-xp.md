# 480 - Foes defeated and XP overview

[Back to TODO index](../../TODO.md)

## Task and status

SG-TODO-044 - proposed 2026-12-13 by the user: "An overview and summary of monsters killed and
their XP (if known from the statsblock) (Total, not per PC)". Mocked up on the design canvas as
"Foes defeated and XP". Open; decisions taken 2026-12-13, not started.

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
