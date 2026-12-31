# Characters

Characters belong to the campaign, not to a setup, so the same roster appears in every setup
of the campaign. Removing a character removes it from all of them.

## Adding and editing

**Add character** takes a name, colour, HP, maximum HP, initiative and **Track HP**. In the roster,
HP is shown read-only as current/maximum (for example 12/20); to change it, choose the row's
**Edit**, change Current HP and/or Max HP and **Save character**. Cancel makes no change, and a
rejected save keeps the dialog open for correction. Initiative can be edited directly in the
roster.

When you change only Max HP in Edit and the new maximum is higher, current HP rises by the
same amount. If you type a new current HP as well, your values are used. A maximum lowered by a
statistics reduction can only be changed through the original/base editor (see
[Battle actions](Battle-Actions#original-and-base-values)).

## Track HP

Track HP is on by default. Switch it off, in Add character, in Edit, or for several characters
with the Bulk actions **Track HP** and **Do not track HP**, for players who keep their own HP.

For an untracked character:

- The Admin shows "Not tracked" instead of HP and does not ask for HP.
- Damage and healing are recorded in the activity log, but current, maximum and temporary HP
  never change.
- In Battle actions the character can still be chosen for Increase Max HP, a Max HP reduction
  and temporary HP; these rows are recorded in the activity log ("HP not tracked") and change
  nothing. Encounter tools refuse temporary HP for it.
- Life state and death saves do not follow HP: set them yourself in Encounter tools or with the
  row's life-state button (alive/dead).

The stored HP is kept, so switching Track HP back on continues from it.

## Row controls and selection

Each row has a selection box, Active (Join Battle), Visible, the life-state button (alive/dead,
which switches explicit death on or off), the inline initiative field, Edit, Reset, Restore
statistics and Remove.

The toolbar above the roster shows how many characters are selected and has **Select all** and
**Clear selection**. The **Bulk** list applies an action to the selected characters: Join Battle,
Leave Battle, Track HP, Do not track HP, Reset and Remove, plus Select all, Select dead and
Unselect all. **Select dead** replaces the selection with the characters that are explicitly dead or
have three failed death saves. Selecting never changes anything; **Reset** restores a character's
starting values and battle flags; **Remove** deletes it permanently.

## CSV import

Import CSV appends characters to the roster. The file must be UTF-8 (a BOM is allowed) with a
header row and at least one data row. Headers are trimmed and case-insensitive. `name` is
required; other fields have defaults. A negative HP is stored as 0; a negative maximum HP is refused. Booleans accept
true/false, yes/no, y/n, on/off and 1/0.

```csv
name,hp,max_hp,initiative,color
Aelwyn,34,34,16,#1f4e79
```
