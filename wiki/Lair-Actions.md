# Lair actions

An encounter has at most one lair. It acts at initiative 20, after creatures tied at 20, and has no
HP, AC, life state or conditions. Configure its name, colour, private notes, participation and
visibility in the **Lair** pane, which is shown when the setup's **Has lair** is ticked (see
[Campaigns and setups](Campaigns-and-Setups#has-lair)).

## Belongs to

**Belongs to** in the Lair pane names the monster of this encounter the lair belongs to, or none.
When that monster is defeated and its statblock has a lair XP, the lair XP counts in
[Campaign insights](Campaign-Insights#foes-defeated-and-xp). Removing the lair clears it.

## Resolving a lair action

On the lair's turn, open **Resolve lair action**:

1. Select the affected creatures (active and not dead).
2. Enter damage and/or conditions, and adjust each row for saves or mitigation.
3. Set the visibility and expiry of the conditions and apply.

Next moves on as usual. Damage is 0-99,999 per target, and every target needs damage and/or a
condition. There can be 1-100 different targets, each with up to 20 new conditions, and 100
effects in total. Lair damage is never a critical hit.

Expiry of lair conditions: **Manual removal**, **Start of next lair turn** or **End of target's next
turn**.

## Removing or disabling

Removing the lair keeps the effects it applied, clears their link to the lair and makes
lair-anchored expiry manual. Disabling the lair keeps those anchors but stops their counters.
**Reset All** disables and hides the lair without deleting its configuration.

If the encounter changed after you opened a lair dialog, applying is refused; reopen it.
