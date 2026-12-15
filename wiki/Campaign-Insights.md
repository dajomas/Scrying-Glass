# Campaign insights

Campaign insights are reports built from the activity logs of all setups of a campaign. Each view is
a card that can be downloaded as a PNG image or shown to the players on the Client Display.

**Campaign insights**, at the end of the View panels row in the Admin top bar (behind a divider;
in the **More** menu on screens up to 600 px wide; shown on the Campaign tab only), opens them for the active campaign in a modal on the Admin
page. Only the campaign's owner (and superadmins) can open them.

The modal has five tabs. While it is open, the card it shows also fills every
[Client Display](Client-Display#campaign-insights) of this campaign, during a battle or not: changing
the tab, session or encounter changes the players' card too, and closing the modal (× or Escape),
or closing or reloading the Admin page, takes it off. The top of the modal says which card the players see. **Download PNG** saves the card
as `<campaign>-<view>.png`, at twice the card's size.

Players see only the card's image; there is no insights page for them. Columns widen for long names;
a name that is still too long is shortened with "…" (hover it in the modal to see it in full).

## Counting rules

- **Heroes** are the campaign's characters; everything else (monsters, the lair) is on the foes' side.
- **Sessions** are calendar days in the server's time zone: all entries of one day are one session,
  numbered from the first (Session 1, Session 2, …).
- **Hits and misses:** a hero's Damage row on a foe is a hit, a Miss row is a miss; hit rate is hits
  divided by attacks. A Damage row applied with **Critical hit** is a critical hit. The DM is
  assumed to use the Critical hit checkbox and the Miss action.
- **Damage dealt** is the damage of the party's hits; **damage taken** the damage on heroes;
  **healing given** the Heal rows by heroes. Amounts are as entered in Battle actions.
- **Times downed** counts a hero's logged state changing from standing to down; a hero is **lost**
  when the last logged state is dead.
- **Death saves:** failures from damage at 0 HP, and the success and failure counters changed in
  Combat features.
- **Rounds** come from the log (entries written during a battle carry their round).
- **Foes defeated** follow the rules in [Foes defeated and XP](#foes-defeated-and-xp); the hero who
  dealt the defeating blow is credited with the foe and its XP.

## Campaign recap

Damage dealt, foes defeated and XP earned, healing, hit rate with hits, critical hits and misses,
times downed and heroes lost, the biggest hit, each hero's share of the party's damage, and the
**closest call**: the hero who came back from 0 HP with the most failed death saves, and who healed
them.

## Session awards

For one session or all sessions:

- **Heaviest blow:** the biggest single hit.
- **Field medic:** the most healing given, and how many allies it brought back on their feet.
- **Sharpshooter:** the best hit rate, with at least 3 attacks.
- **Cursed dice:** the longest unbroken run of misses (at least 2).

An award nobody earned shows "Nobody yet".

## Party performance

For one session or all sessions, a row per hero: damage dealt and taken, healing given, hit rate
(hits/attacks), critical hits, foes defeated, times downed and death saves (successes / failures).
Below the table, two charts sit side by side with one legend (the heroes' colours and the bar
patterns):

- **Damage dealt per session** (all sessions only): each hero's damage per session.
- **Hits and misses:** one bar per hero who attacked, spread over the same height as the session
  chart, in the hero's colour and legend order:
  critical hits (vertical stripes) first, then the other hits (solid), then the misses
  (cross-hatched). The counts are on the right as hits (critical) / misses. For a single session it
  uses the full width.

## Encounter report

For one setup (or the unsaved live encounter):

- **Duration** in rounds, and the minutes from the first to the last log entry.
- **Damage dealt / taken** by the party.
- **Foes defeated** of all monsters of the encounter, their XP, and the last foe with who defeated it.
- **Heroes downed**, and whether all recovered.
- **Damage race by round:** the party's and the foes' cumulative damage per round.
- **Key moments** (at most 12): heroes going down, failing death saves, getting back up, becoming
  stable or dying; foes slain with a critical hit; the last foe.
- **Who hit whom:** each hero's damage per kind of foe (the first six kinds, the rest as Others).

## Foes defeated and XP

A summary for the whole party, not per hero:

- **Foes defeated**, the number of kinds of creature, **Total XP** and **XP unknown** (foes without a
  statblock or without a challenge rating).
- A table per kind of creature (the monster's species, or its name when it has none): where the XP
  comes from (the statblock's source), challenge rating, XP each, number defeated and XP total.
  Foes with unknown XP are listed last.
- **XP per session**: the XP and number of foes per session.

When a foe counts as defeated:

- The activity log of its encounter records it as dead, and the last state the log records for it is
  dead. A kill that was undone (by the row's Undo or by Undo) or a creature revived and left alive
  does not count. While the monster is still in its encounter, it must also be dead there now.
- Each creature counts once, however often it died. Its session is the day its last death began.
- A monster removed from its encounter after it died still counts, under its logged name, with
  unknown XP.
- Characters and the lair never count.
- Overcoming a foe earns its XP as well as killing it. A foe that was not killed counts when its
  latest **captured** or **turned** entry stands: captured (taken out of a running battle alive and
  answered Captured, see [Monsters](Monsters#the-monsters-roster)), or turned (made an ally during a
  battle) while it is still an ally. Its session is the day of that entry. The Foes defeated tile
  says how many of the defeated were captured or turned; a creature still counts once.

Where the XP comes from:

- The **Challenge** line of the monster's statblock: 5e.tools, Open5e and D&D Beyond give the XP
  there (for example `2 (XP 450; PB +2)` or `1/4 (50 XP)`); a Tetra-cube `.monster` file gives the
  challenge rating and the XP from the standard table. A challenge rating without XP uses that table.
  Thousands may be separated by a comma, a dot or a space (`18,000`, `18.000`, `18 000`).
- **Lair XP** counts instead when the encounter's lair belongs to the monster (see
  [Lair actions](Lair-Actions#belongs-to)) and its Challenge line has a lair XP, such as 5e.tools'
  `XP 5,900, or 7,200 in lair`. Otherwise the normal XP counts.
