# Battle actions

Click the creature whose turn it is (highlighted in the battle order) to open **Battle actions**.
The window has rows for actions and reactions; **Apply** resolves the pending rows from top to
bottom in one step, each attributed to its source.

## Actions

Each target row has a **Target**, an **Action** and an amount:

| Action | Effect |
|---|---|
| Damage | Reduces temporary HP first, then HP; **Critical hit** only affects failed death saves at 0 HP, not the damage, and marks the row as a critical hit in the activity log |
| Heal | Raises HP up to the maximum; does not restore temporary HP |
| Miss | A missed attack: recorded in the activity log only, with no amount and no change to the target (also for reactions) |
| Buff / Debuff | Recorded in the activity log only; use [effects](Effects-and-Concentration) for lasting conditions (not for reactions) |
| Temporary HP (keep higher) | Grants temporary HP when higher than the current amount |
| Temporary HP (replace) | Sets temporary HP to the amount, also when lower |

Ordinary actions need a standing actor and active targets. Damage and healing may target down or
stable creatures, and so may a miss; an explicitly dead target needs to be recovered first. Buff and debuff need
standing targets. Amounts must be positive whole numbers; Miss, Buff and Debuff take none. Enter damage after deciding mitigation
and critical dice yourself.

**Add target** adds another target row; **Add reaction** adds a reaction row with its own **Reaction
source** and target. Reactions offer Damage, Heal and Miss. They allow down or dead sources and
targets, for effects such as a death burst. Healing never brings back an explicitly dead creature.

### Target and source menus

The Target and Reaction source menus show each combatant's colour dot, in the closed menu and in
every entry of the list. Use the mouse, or the arrow keys, Home, End, Page Up/Down and Enter;
typing a name's first letters jumps to it, and Escape closes only the menu. The list opens below
the menu, or above it near the bottom of the window, and follows the menu when the window
scrolls. Under each menu a short summary shows the chosen creature's AC and HP. When Apply finds
a row without a target, that menu is marked and the window says so; nothing is sent.

### Applying

Apply sends only the pending rows and keeps the window open. Applied rows stay visible, show
**Applied** and are locked, including their Remove button; a later Apply skips them.

Each applied row has an **Undo** button that takes back only that row, also when it was applied
together with other rows: its target is put back exactly as it was before the row. This works only
while the target is still exactly as the row left it; after another row, a later Apply or a turn
change touched the target, Undo is refused with the reason. Undo the later rows on the same target
first. An undone row shows **Undone** and stays locked; add a new row to do it differently. A row
that also changed other creatures (for example when the target went down and its concentration
effects were removed) cannot be undone on its own; use [Undo](Undo-Checkpoints-and-Bundles#undo)
instead. Undo buttons are available while the window stays open, not after a restart of the server. Use Add target
or Add reaction for more. An identical new row is a new action, not a duplicate. With no pending
rows, Apply sends nothing.

**Close**, or clicking outside the window (or Escape), closes it without applying pending rows and
without undoing applied ones. When the window holds input that was not applied (a pending row with
a target or reaction source chosen, or a start-of-turn damage or healing value), Close, Next and
Previous first ask whether to discard it; cancelling keeps the window and its input. While Apply is running, the window cannot be closed or changed. Reopening
starts a fresh draft.

A rejected batch stays editable for correction. A successful batch is marked applied before the
page refreshes, so a refresh failure does not apply it again. If the connection fails before
success is confirmed, check the activity log and HP before retrying; another browser tab does not
know which rows were applied.

### Next and Previous

**Next** and **Previous** in the window close it without applying pending rows (after the
question above when there is unapplied input), move the turn
forward or back (as the buttons in the top pane do; see [Initiative and turns](Initiative-and-Turns#turns-and-rounds))
and open Battle actions for the creature that then has the turn. While Apply is running they do
nothing.

### Start of turn

**Start of turn damage and healing** applies damage and/or healing to the current creature, damage
first, ignoring empty and zero fields, without moving to the next turn. Down or dead creatures
cannot use it.

## Temporary HP

As in the 5e rules, temporary HP never stack: **keep higher** takes the new amount only when it is
higher than what the target has; **replace** always takes it. Granting temporary HP is not healing,
so a creature at 0 HP keeps its life state and death saves. Temporary HP last until damage uses
them up, you change them in Encounter tools or you use Reset; End battle leaves them. Reactions and
dead creatures cannot get them. For a character whose HP is not tracked the grant is only recorded
in the activity log.

Example log entry: `Goblin: Temporary HP 6 → 6 (kept higher); source: Cleric`.

## Statistics reductions

**Add statistics reduction** adds a row that lowers one of Max HP, STR, DEX, CON, INT, WIS or CHA of
an active, living target by a whole number from 1 to 99,999. Reduction rows are resolved in order
with the other rows in the same Apply. An invalid reduction row rejects the whole batch. Remove the
first, unused damage row when you apply only a reduction. Reactions cannot reduce statistics.

- Effective values are the original/base value minus all reductions, never below zero. The full
  reduction is kept, also when the value is already 0.
- A Max HP reduction lowers current HP only when it is above the new maximum. It is not damage: it
  does not use temporary HP, add failed death saves or cause instant death.
- What a zero ability means, and derived values such as AC, initiative and attack modifiers, are
  left to the GM.
- An ability can only be reduced when its original score is known; enter it in the original/base
  editor first.

## Increase Max HP

**Increase Max HP**, next to Add statistics reduction, raises a target's maximum HP, for example for
*Aid*. Current HP rises by the same amount, and a downed character whose HP rises above 0 is
standing again. Dead creatures cannot be chosen. For a character whose HP is not tracked the
increase is only recorded in the activity log. Increases and reductions add up. The increase lasts
until you remove it with Restore statistics, which lowers the maximum again and only caps current
HP. Ending a Max HP reduction does not give back HP, as in the 5e rules.

## Restore statistics

**Restore statistics**, in every character and monster row, opens a table of the statistics with
active reductions, and Max HP while it has an increase:

| Statistic | Original/base | Reduction | Effective |
|---|---|---|---|
| Max HP | 20 | 4 | 16 |

The reduction column shows the full stacked amount; an increase is shown next to it, for example
"0 (increase +5)". Choose a statistic, or **All affected statistics** when more than one is affected,
press **Restore selected statistics** and confirm. Restoring removes the reductions (and, for Max HP,
the increases) and brings the effective value back to the original. It never heals or revives and
does not touch initiative, temporary HP, battle membership or conditions. With nothing to restore,
the dialog says "No statistic reductions or increases to restore".

### Original and base values

**Edit original/base statistics…** switches to an editor with all seven original values. Enter known
ability scores (0-30) and leave unknown ones blank, then **Save original/base statistics**. **Back to
affected statistics** returns to the restore view and discards unsaved changes; so does closing.

An ability's base cannot be cleared while it is reduced. Editing a base never heals and does not
remove reductions. While Max HP is reduced, change the maximum here rather than in Edit; Edit
accepts only the unchanged effective value. Changing campaign or setup closes the dialog. If the
encounter changed since the dialog opened, the operation is refused: reopen and check.

**Reset** keeps bases and reductions and caps its HP at the effective maximum: characters refill to
the effective maximum, monsters return to their original HP. For example, a monster with original
HP 9, base Max HP 20 and a reduction of 4 resets to 9/16; restoring Max HP then gives 9/20.

Reductions do not expire by themselves: turns, rests, the end of concentration or removing the
attacker leave them in place. They are kept through reloads, setups, setup imports, undo,
checkpoints and campaign bundles. A batch of attack rows is one undo step. The Client Display shows
the effective HP according to the monster's visibility settings and never shows bases, ability
scores or reductions.
