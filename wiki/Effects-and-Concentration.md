# Effects and concentration

## Adding effects

In **Encounter tools > Combatant health, conditions and effects**, choose a creature and add a named
effect with an optional source and private notes. Effects are **private** by default; a **public**
effect shows its name on the Client Display, never its notes, source or counters.

## Duration and expiry

| Expiry | Ends |
|---|---|
| Manual removal | When you remove it |
| Start of anchor turn | At the start of the anchor creature's turn |
| End of anchor turn | At the end of the anchor creature's turn |

Timed effects count real turn boundaries of their anchor creature made with Next, not rounds:
"End, 1" expires at the anchor's next turn end, "Start, 1" at its next turn start. Assigning a
turn by hand or stepping back with Previous does not count, and Previous does not restore effects. An anchor that is inactive or skipped does not reach its boundaries,
so such effects may need to be removed by hand.

## Concentration

An effect can be linked to a concentrating source, which must be standing. **End concentration**
removes the linked effects that are loaded. When the source goes down, dies or is deleted, the
links are reconciled. End the previous concentration before adding another linked spell. Damage to
a concentrating creature shows a reminder; the concentration check itself is yours to roll.

## Current effects

**Current effects** lists a creature's effects; remove them there. Statistics reductions from Battle
actions are removed with [Restore statistics](Battle-Actions#restore-statistics).
