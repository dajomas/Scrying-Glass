# HTTP API

Paths are relative to their listener. Admin APIs need an admin or superadmin session and, for
campaign data, a campaign the user owns; account, ownership and provider settings need a
superadmin. Mutations also pass the [origin check](Security#request-protection). The
[integration API](Integration-API) (`/api/integration/v1/`, campaign tokens) is described on its
own page. The running
server's OpenAPI schema and the request classes in `python/scrying_glass_classes.py` are the
exact reference; this page is an overview.

## Admin listener (default 3000)

### Pages, sessions and state

| Method | Path |
|---|---|
| GET, POST | `/login` |
| POST | `/logout` |
| GET | `/` (battle Admin) |
| GET | `/users` (User management) |
| GET | `/api/state` |
| GET | `/api/me` |

### Campaigns and setups

| Method | Path |
|---|---|
| GET, POST | `/api/campaigns` |
| PATCH, DELETE | `/api/campaigns/{campaign_id}` |
| POST | `/api/campaigns/{campaign_id}/activate` |
| PATCH | `/api/campaigns/{campaign_id}/idle-background` (`{background}`; `null` removes it) |
| POST | `/api/campaigns/{campaign_id}/idle-background-image` (multipart `image`) |
| GET | `/api/campaigns/{campaign_id}/activity-logs.csv`, `/api/campaigns/{campaign_id}/activity-logs.json` (all setups, with `setup`) |
| GET | `/api/campaigns/{campaign_id}/foes-defeated` (foes defeated and XP: totals, `creatures`, `sessions`, `foes`) |
| GET | `/api/campaigns/{campaign_id}/insights` (Campaign insights: `recap`, `awards`, `party`, `per_session`, `encounters`, `foes`, `display_insight`) |
| POST, DELETE | `/api/campaigns/{campaign_id}/display-insight` (the card on the Client Display while Campaign insights is open: multipart `image` PNG and `title`; DELETE takes it off) |
| POST | `/api/campaigns/{campaign_id}/display-insight/hide` (the same as the DELETE, for `navigator.sendBeacon` when the Admin page closes) |
| POST | `/api/campaigns/{campaign_id}/setups` |
| GET, PUT | `/api/campaigns/{campaign_id}/viewers` |
| GET, POST | `/api/campaigns/{campaign_id}/integration-tokens` (owner or superadmin; POST `{name, scopes: "read" or "read write", expires_at}` returns the token once in `created.token`) |
| POST | `/api/campaigns/{campaign_id}/integration-tokens/{token_id}/rotate` (a new value, returned once) |
| DELETE | `/api/campaigns/{campaign_id}/integration-tokens/{token_id}` (revoke) |
| GET | `/api/setups` |
| POST | `/api/setups/new`, `/api/setups/save`, `/api/setups/load`, `/api/setups/rename`, `/api/setups/import` |
| DELETE | `/api/setups/{name}` |
| PATCH | `/api/setups/has-lair` |

### Characters, monsters and combatants

| Method | Path |
|---|---|
| POST | `/api/characters` |
| PATCH | `/api/characters/{ident}` |
| POST | `/api/characters/import-csv` |
| POST | `/api/characters/bulk` |
| POST | `/api/monsters` |
| POST | `/api/monsters/import` (`.monster` file) |
| POST | `/api/monsters/import-csv` |
| POST | `/api/monsters/{ident}/edit` |
| PATCH | `/api/monsters/{ident}` |
| PATCH | `/api/monsters/{ident}/initiative-roll` |
| POST | `/api/monsters/roll-initiative` (every monster rolls individually) |
| POST | `/api/monsters/bulk` |
| POST | `/api/monsters/source-image` |
| POST | `/api/monsters/refresh/preview`, `/api/monsters/refresh/apply` |
| DELETE | `/api/combatants/{ident}` |
| POST | `/api/combatants/{ident}/reset` |
| POST | `/api/combatants/{ident}/statistics` |

### Monster lookup and providers

| Method | Path |
|---|---|
| GET | `/api/monsters/lookup?species=…` |
| GET | `/api/dndbeyond/monster-stats` |
| GET | `/api/monsters/catalog/sources` |
| GET | `/api/monsters/catalog/monsters?provider=…&source=…` |
| GET | `/api/monsters/catalog/monster?provider=…&source=…&id=…` |
| GET | `/api/monsters/lookup-providers` (enabled providers, for admins) |
| GET, PUT | `/api/settings/lookup-providers` (superadmin) |

### Battle

| Method | Path |
|---|---|
| POST | `/api/battle/start`, `/api/battle/next`, `/api/battle/previous`, `/api/battle/end`, `/api/battle/reset-all` |
| POST | `/api/battle/actions`, `/api/battle/actions/undo` |
| POST | `/api/battle/undo` |

### Features, recovery and lairs

| Method | Path |
|---|---|
| GET | `/api/features` |
| PATCH | `/api/combatants/{ident}/features` |
| POST | `/api/combatants/{ident}/effects` |
| DELETE | `/api/combatants/{ident}/effects/{effect_id}` |
| POST | `/api/combatants/{ident}/concentration/end` |
| POST | `/api/checkpoints` |
| GET, DELETE | `/api/checkpoints/{ident}` |
| POST | `/api/checkpoints/{ident}/restore` |
| GET, POST | `/api/campaign-bundle` |
| POST | `/api/lairs` |
| PATCH, DELETE | `/api/lairs/{ident}` (`owner_id`: the monster the lair belongs to, or `null`) |
| POST | `/api/lairs/{ident}/actions` |

### Display and activity log

| Method | Path |
|---|---|
| POST | `/api/display/battle-order-font` |
| PATCH | `/api/display/background` |
| POST | `/api/display/background-image` |
| GET | `/api/activity-log.json`, `/api/activity-log.csv` |
| POST | `/api/activity-log/clear` |

Log entries have `id`, `timestamp`, `round` (only during a battle), the actor and target fields,
`action`, `amount`, `critical` (`true` on critical damage rows) and `note`. Turn changes are entries
with action `battle-start`, `turn`, `turn-back` or `battle-end`; Reset all during a battle logs
`battle-interrupted`. A living foe leaving a running battle logs `fled` or `captured`, and one set as
an ally during a battle logs `turned`.

### Accounts and ownership (superadmin)

| Method | Path |
|---|---|
| GET, POST | `/api/users` |
| PATCH, DELETE | `/api/users/{user_id}` |
| GET | `/api/campaign-ownership` |
| PUT | `/api/campaign-ownership/{campaign_id}` |

User APIs accept `username`, `role` and `password`; a PATCH without `password` keeps it, and an
explicit empty or null password is invalid. Errors: 401 not signed in, 403 denied, 404 unknown
user, 409 duplicate name or last superadmin, 422 validation.

### Statblocks

| Method | Path |
|---|---|
| GET | `/api/statblocks/state` |
| GET | `/api/statblocks/monsters/{monster_id}?known_revision=N` |
| POST | `/api/statblocks/discover` |
| POST | `/api/statblocks/prepare` (JSON candidate or multipart `.monster` file; 202) |
| GET, DELETE | `/api/statblocks/jobs/{job_id}` |
| POST | `/api/statblocks/apply` |
| POST | `/api/statblocks/preview` (`{selection_token, species}`; 202) |
| GET | `/api/statblocks/collected` |
| POST | `/api/statblocks/collected/{collected_id}` (`{decision: replace or keep, expected_statblock_revision}`) |
| GET | `/api/statblocks/campaign-monsters` (the monsters of every setup with statblock status) |
| GET | `/api/statblocks/campaign-monsters/statblock?setup=<name>&monster_id=<id>` (no `setup` for an unsaved encounter) |
| GET | `/api/statblocks/campaign-monsters/markdown` (`text/markdown` download) |

See [Statblock pipeline](Statblock-Pipeline#api-contract) for the contract.

## Client Display listener (default 3100)

`GET /`, `GET`/`POST /login`, `GET /display`, `GET /api/state`, `POST /logout` and the WebSocket
`/ws`. `/static` and `/media` are mounted on both the Admin and Client listeners.

## Statblock listener (default 3200)

`GET /`, `GET`/`POST /login`, `POST /logout`, `GET /api/statblocks/state`,
`GET /api/statblocks/monsters/{monster_id}`, the WebSocket `/ws` and `/static`. There are no write
routes and no `/media`.

## Request contracts

- Setups take `name` and an optional campaign ID; rename adds `new_name`. Import copies monsters
  only, with `life_filter` `alive`, `dead` or `all`.
- Monster creation is multipart: `name`, `monster_species`, `ac`, `hprangestart`, optional
  `hprangeend`, `initiative_bonus`, `color`, `quantity` (1-50) and an optional `image`. A monster
  chosen from a source adds its signed `selection_token` (and `initiative_bonus_offer_token` for a
  source bonus); an image chosen from another result adds `image_selection_token`, which must match
  the species.
- File fields: `csv_file` (CSV), `monster_file` (`.monster`), `file` (bundle), `image` (background).
- Campaign entries of `GET /api/campaigns` list `setups` (setup names) and `setup_display_names`
  (`{setup name: name as typed}`, only for setups whose typed name differs); `GET /api/setups`
  adds `display_names` the same way. Setup save, new, load and rename answers include
  `display_name` (rename also `old_display_name`), and delete `opened_display_name`, when it differs
  from the setup name.
- Bulk requests: `{action, ids}` (1-500 IDs); a monster `leave-battle` may add `departure`
  (`fled` or `captured`), as may a monster PATCH with `active: false`. Monster bulk actions include
  `roll-individual-initiative`, `roll-shared-initiative`, `join-battle`, `leave-battle`, `set-ally`,
  `unset-ally`, `show-*`/`hide-*` for `ac`, `hp` and `initiative`, `reset` and `remove`; character bulk
  actions include `join-battle`, `leave-battle`, `track-hp`, `untrack-hp`, `reset` and `remove`.
- Battle start: `order`. Battle actions: `actor_id` and rows with `target_id`, `action` (`damage`,
  `heal`, `miss`, `buff`, `debuff`, `temp-hp`, `temp-hp-replace`, `reduce-stat`, `increase-max-hp`), `amount`,
  optional `source_id` (reactions), `critical_hit` (damage), `stat` (reductions); batches with
  statistics rows need `statistics_token`. The response has a receipt per row (`rows`); undo one row
  with `POST /api/battle/actions/undo` and `{token}`.
- Statistics: `{operation: "restore", stat, token}` (`stat` may be `all`) or
  `{operation: "bases", bases: {...}, token}`.
- Display: `background`; font `direction` `increase` or `decrease` (2 px steps, 12-40).
- Undo: the current top ID and fingerprint. Checkpoint restore: `confirm: true` and the current preview
  revision. Lair actions: name, current revision and target rows.

## WebSockets

Client and statblock sockets carry `{"type": "state", "state": …}` envelopes with the filtered
projection. Broadcasts use their own lock and send concurrently (2 s send timeout, 0.5 s cleanup).
After 15 seconds without incoming messages, the server sends application heartbeats; acknowledgements,
pongs and resync requests track revisions, and missing replies alone do not close a working
connection. The browser reconnects with bounded back-off, keeps its last screen and skips identical
snapshots. The statblock socket also sends `heartbeat` and `revoked` (followed by close code 1008)
and accepts `resync` and `ping`.
