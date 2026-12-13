# Combat model

This page describes how the server applies the rules described in the user pages
([Battle actions](Battle-Actions), [Health and death saves](Health-and-Death-Saves),
[Effects and concentration](Effects-and-Concentration), [Lair actions](Lair-Actions)).

## Turns and eligibility

Standing and future-turn eligibility are separate. Active down and stable characters keep their
turns for manual death saves; dead characters and monsters that are not standing are left out of
future turns. A current turn can stay with a creature that died during it. Remembered successors
keep the next turn and the round boundary when the current participant disappears.

The round starts at 1, increases when the order wraps and is cleared by End, Reset All or when no
eligible participant remains. Previous (`POST /api/battle/previous`) gives the turn to the
participant before the current one in the current order (after the same clean-up and insertion of
newly eligible participants as Next), lowers the round when it passes the start of the order and
is refused on the first turn of round 1 or without a current turn. It does not expire, count or
restore effects. On start-up, the saved turn is restored only when it is still valid.
Joining requires a whole-number initiative (zero and negative are valid); clearing the initiative of
a creature in battle is refused unless it is deactivated in the same change. Initiative rolls for
monsters (`roll_monsters_with_order`) update the battle order atomically with the new values.

## Battle actions

`POST /api/battle/actions` validates every row first and then applies them in order, in one
transaction. An ordinary actor must be standing; reactions (damage, healing or a miss) allow
independent active down or dead sources and targets. A miss is validated like damage but only adds
a log entry; it takes no amount. Shared rules absorb temporary HP, clamp HP, cap healing and
compute leftover damage and death-save failures. The critical-hit flag changes failures, not the
damage. Absolute HP corrections are not attacks. The whole batch is one undo step; logging and
broadcast happen after the commit.

The response lists a receipt per row (`rows`: `undoable`, `label`, and a `token` or a `reason`). The
server keeps the receipts in memory (at most 500, used once, lost on restart), each with the target
as it was before the row and a digest of the target as the row left it. A row that also changed
other creatures gets no token. `POST /api/battle/actions/undo` (`{token}`) puts the target back only
while it matches that digest and the campaign and setup are unchanged (otherwise 409; 410 for an
unknown token), re-checks its place in the battle order and logs `row-undone`. It is a tracked undo
step itself.

For a character whose HP is not tracked, `increase-max-hp`, `reduce-stat` with `stat: max_hp`, and
`temp-hp`/`temp-hp-replace` rows are validated and logged with the note
`<name>: HP not tracked; source: <source>`, and change nothing.

## Attack statistics

`reduce-stat` rows carry a `stat` (`max_hp`, `strength`, `dexterity`, `constitution`,
`intelligence`, `wisdom`, `charisma`) and an amount of 1-99,999; `stat` is refused on other actions.
Reductions cannot be reactions or critical hits. Batches with statistics rows need the
`statistics_token` from the Admin state, which binds the active campaign, the feature revision and an
encounter fingerprint. It is captured when Battle actions opens and refreshed after a successful
apply; a stale token gives 409.

- **Bases.** On first use, `max_hp` becomes `base_max_hp`. Abilities use nullable `base_strength` …
  `base_charisma`; an ability must have a known base (0-30) before it can be reduced. The effective
  values are the unprefixed fields. HP bases use signed 64-bit storage.
- **Reductions** are private manual effects with a strictly validated `mechanical` payload, for
  example `{"version": 1, "stat": "dexterity", "amount": 3}`. Full amounts are kept; effective values
  never go below zero. The attacker is audit information only: deleting it does not remove the
  reduction.
- **Max HP increases** (`increase-max-hp`) raise the maximum and current HP by the amount and are
  stored as mechanical effects of their own; increases and reductions add up.
- `POST /api/combatants/{ident}/statistics` restores (`restore`, a stat or `all`) or sets bases
  (`bases`), with the same token. Restoring removes the matching reductions and increases, keeps
  bases and only caps current HP; it never heals or revives.

The player projection never contains bases, scores, mechanical payloads or tokens.

## Effects

Effects have a private or public name, optional concentration and a start or end anchor with a
count. Only boundaries reached through Next count; assigning a turn by hand does not. Concentration
links require a standing source and are reconciled when the source goes down, dies or is deleted.

## Lairs

One lair per encounter, sorted after creatures tied at initiative 20. Lair actions are batches bound
to the lair's current revision; a stale revision is refused.

## Recovery

Undo keeps up to 30 supported operations (with a top ID and fingerprint check); checkpoints up to 50
per campaign. Campaign or setup boundaries and unsupported operations clear the undo history. The
activity log is kept across undo and restore, which add their own entries.
