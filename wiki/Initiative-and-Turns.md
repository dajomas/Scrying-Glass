# Initiative and turns

## Joining the battle

**Active** (Join Battle) decides whether a creature takes part in the battle; **Visible** decides
whether it appears on the Client Display. Monsters also have **Ally** and Show/Hide AC, HP and
Initiative. Pane visibility on the Admin page is only presentation.

A character needs a whole-number initiative, and a monster an initiative roll, before it can join.
Zero and negative values are valid; empty is not. Typing the initiative and clicking Join Battle
straight away works: the click waits until the initiative is saved, then joins. A bulk join fails as a whole when any selected
creature lacks initiative, and the field without initiative is marked. To clear the initiative of
a creature in battle, let it leave first, or deactivate it and clear the initiative in the same
change. The lair's initiative is fixed at 20.

## Initiative values

A character's initiative is the number you enter. A monster's initiative is its raw d20 roll
plus its initiative bonus; the roster shows the roll and the total. Changing the bonus
recalculates the total and keeps the roll. Typing a different total in Edit replaces the roll
relationship with that total.

In the Monsters **Bulk** list:

- **Roll individual initiative (d20)** gives each selected monster its own d20 roll plus its bonus.
- **Roll shared initiative (d20)** gives the selected monsters one d20 roll, each plus its own bonus.
  This shares the roll, not the turn.

Neither asks for confirmation; use Select all first to roll for every monster. When a battle is
running, the battle order is updated for the new values.

## Keyboard navigation

In the Characters and Monsters rosters, Tab moves to the next initiative field and Shift+Tab to
the previous one in displayed order, skipping the other row controls. The last field wraps to the
first and the first to the last, and the loop never jumps to the other roster. Hidden, disabled
and read-only fields are skipped.

Escape in an initiative field leaves the loop and focuses the roster's scroll area; Tab and
Shift+Tab then follow the normal page order until you leave and re-enter the roster or click in
it. After a refresh that reorders rows, focus follows the same creature, and a value you were
typing is kept.

## Starting the battle

**Start battle** sorts the active creatures by initiative. When creatures tie, a dialog lets you
decide their order: characters come before monsters by default, and changing a position swaps
creatures within the tied group. Start also makes a "Before battle" checkpoint.

## Turns and rounds

**Next** moves to the next eligible creature. Down and stable characters keep their turns, for
death saves; dead characters and monsters that are not standing get no further turns. A creature
that dies during its own turn keeps that turn until Next.

**Previous**, between Start battle and Next, gives the turn back to the eligible creature before
the current one in the current order, skipping creatures that get no turns. Stepping back past the
first creature lowers the round; on the first turn of round 1 Previous is refused. Previous does
not change effects: effects that expired or were counted down by Next stay as they are (use Undo
for a full rollback). Both Previous and Next are undo steps.

Start battle, Next, Previous and End battle are written to the [activity log](Activity-Log#turns)
with the round, and every log entry made during a battle records its round.

The round starts at 1 and goes up each time the order wraps around. It is cleared by **End
battle**, **Reset All**, or when no eligible creature is left. Turn and round survive a server
restart; loading a saved setup does not bring back an old turn.

**End battle** stops the battle without resetting the creatures. It hides every monster, character
and the lair on the Client Display. Dead or downed creatures stay hidden until you show them again
or the next battle starts; after that a creature that drops is shown again as usual.

**Reset All** ends the battle and resets every creature, and disables and hides the lair without
deleting it.
