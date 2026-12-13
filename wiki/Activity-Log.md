# Activity log

The activity log records every action, reaction, HP change, life-state change and recovery
operation of the encounter. Each entry has the time (UTC), the actor and target with their life
state, the action, the amount and **Details**. When an HP change has no current actor, the actor is
System.

## Details

Details name the affected creature, the changed property and its resulting value, for example:

- `Goblin - 2: HP 12 → 10/12; temporary HP 4 → 0`
- `Goblin: STR 12 → 10; source: Cleric`
- `Cleric: death-save failures now 1/3; damage at 0 HP`
- `Goblin: Temporary HP 6 → 6 (kept higher); source: Cleric`
- `Bard: HP not tracked; source: Goblin`
- `Goblin: missed; no change` (a Miss)
- `Undo of Damage 4 to Orc from Borin; Orc: HP 11 → 15/15` (Undo on an applied row)

HP results include the current maximum. For lair damage the lair action's name comes first.

## Export and clear

Export the log as **JSON** or **CSV** before clearing it. In the CSV, text that looks like a formula
gets a leading apostrophe so spreadsheets do not run it; the JSON keeps the original text.

**Export all activity logs (CSV)** and **(JSON)**, in Campaign Setup, export the logs of every setup
of the active campaign in one file, with a **Setup** column (`setup` in the JSON). Entries are
grouped per setup: an encounter that is not saved as a setup first (empty setup), then the setups
in name order; within a setup they are in time order. The active setup's log is included as it is
now. The CSV uses the same formula protection. Only the campaign's owner (or a superadmin) can
export.

**Clear** removes the log of the running encounter and of the saved setup it belongs to, without
saving any other change.
