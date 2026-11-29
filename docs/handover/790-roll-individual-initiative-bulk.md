# 790 - Roll individual initiative moves into the Monsters Bulk list

[Back to HANDOVER index](../../HANDOVER.md) · [780 - Images from all sources](780-source-pick-images-from-all-sources.md)

User request, no TODO ID, 2026-11-29 on `features/claude`: "move the 'Roll monster
initiatives (d20)' button to the bulk actions dropdown as 'Roll individual initiative
(d20)' just above the 'Roll shared initiative (d20)' option. And please remove the request
for confirmation after the option is selected."

## Changes

- `templates/admin/080_monster_display.html`: the `#rollMonsterInitiative` button is gone;
  the Monsters Bulk list has "Roll individual initiative (d20)"
  (`roll-individual-initiative`) directly above "Roll shared initiative (d20)".
- `static/admin.js`: the button's controller (confirmation "Overwrite initiative for all N
  monster(s) …?", `monster.roll-all.*` feedback) is removed. The option runs through the
  normal bulk path (`runBulkAction` → `POST /api/monsters/bulk`), which asks for
  confirmation only for Remove; feedback is `roster.bulk.roll-individual-initiative`
  ("N monsters updated.").
- Server: `bulk_monsters` (`scrying_glass_monster_initiative_edit.py`) handles
  `roll-individual-initiative` with the same `roll_monsters_with_order` as the button's
  endpoint and the shared roll: one d20 per selected monster plus its bonus, the battle
  order updated atomically. The base handler's allowed set lists it too.
- Behaviour change: like every bulk action it applies to the **selected** monsters (with no
  selection the usual "select" error); the button rolled for every monster. Select all
  first to roll for all.
- `POST /api/monsters/roll-initiative` (the button's endpoint) is kept and still tested; the
  Admin page no longer calls it.
- Tests: `tests/monster-roll-all-feedback.test.cjs` (the button controller) removed;
  `test_monster_roll_order_handlers` gains
  `test_individual_bulk_rolls_each_selected_monster_only`;
  `test_admin_global_feedback_composition` uses the bulk option and checks that no dialog
  opens; e2e `test_roll_monster_initiatives` is now `test_roll_individual_initiative`
  (selected monsters rolled, an unselected one left unset, no dialog).
- User Guide and handover 610 updated.

## Evidence

- Full unittest suite here: 2,170 tests, the same known FastAPI failures as before; the
  roll handler tests (FastAPI) pass here with a minimal FastAPI stand-in (14 tests);
  Node: 83 files, all pass.
