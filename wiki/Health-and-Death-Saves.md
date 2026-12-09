# Health and death saves

## Life states

A creature is **standing**, **down**, **stable** or **dead**. Recovery (choosing Standing / recover)
raises HP to at least 1 and clears the death-save counters. Healing brings back a down or stable
creature, but not an explicitly dead one; it needs recovery first.

## HP and temporary HP

Temporary HP are a separate pool that is never negative. Damage uses temporary HP first. Healing
stops at the maximum HP and does not refill temporary HP.

In **Encounter tools > Combatant health, conditions and effects** you can:

- set the temporary HP pool (this replaces it; it does not add);
- apply an HP change (negative for damage, positive for healing), with **Absorb damage with
  temporary HP first** on by default;
- set the life state and the death-save counters.

Absolute HP corrections made in Edit are not attacks: they do not count as damage events.

## Death saves for characters

When damage hits a character:

- HP never go below zero.
- Damage left over after reaching 0 that is at least the character's maximum HP kills it
  instantly.
- The first drop from above zero to zero makes it down without a failed save, unless the
  leftover damage is lethal.
- Damage while already at zero adds one failed save; a critical hit adds two; three is the most.
- Three failures mean death; three successes (entered by you) make the character stable.
- Damage to a stable character breaks stability and starts a fresh count of failures.
- Becoming stable, or healing above zero, resets the counts.

Temporary HP do not make a character at 0 HP standing and do not prevent the failed save from a
hit, but they reduce the leftover damage that counts for instant death.

Example: maximum HP 25, current HP 10, no temporary HP. Damage 34 leaves 24 over after reaching
zero, so the character goes down; damage 35 leaves 25 over and kills it instantly.

Monsters do not make death saves. Dice, saving throws, critical-hit decisions and resurrection
are up to the GM.

## Turns

Down and stable characters keep their turns so you can roll death saves; dead characters and
monsters that are not standing get no further turns. See [Initiative and turns](Initiative-and-Turns).

## Characters whose HP is not tracked

For a character with Track HP off, HP never change and life state does not follow HP; set it
yourself. See [Characters](Characters#track-hp).
