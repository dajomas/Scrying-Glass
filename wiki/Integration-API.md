# Integration API

Another application, such as Looking Glass (a fog-of-war tool), can work with one Scrying Glass
campaign through the integration API. It connects with a **campaign token** that the campaign's
owner creates in Scrying Glass. A token reaches only its own campaign and only this API: it cannot
sign in to the Admin, the Client Display or the statblock viewer, see other campaigns or manage
accounts.

The API is server to server: JSON in and out, no cookies, no redirects and no browser origin check.
It runs on the Admin listener (default port 3000) under `/api/integration/v1/`.

## Connecting a campaign

1. In the Admin, open **Campaign Setup**, select the campaign and open **Integration tokens
   (Looking Glass)**. Only the campaign's owner or a superadmin sees its tokens; a superadmin can
   also create tokens, for example for a campaign without an owner.
2. Enter a name (for example "Looking Glass – Thursday group"), choose **Read only** or **Read and
   write**, optionally an expiry date (the token stops at the end of that day), and select **Create
   token**.
3. Copy the token from the box that appears and paste it into the other application's campaign
   settings. **Scrying Glass shows a token only once**: it stores a fingerprint (SHA-256 hash), not
   the token. Select **Done** to hide it.

The list shows each token's name and last four characters, permission, when and by whom it was
created, when and from which address it was last used, and its expiry. **Replace** gives a token a
new value with the same name, permission and expiry; the old value stops at once. **Revoke** deletes
it. A campaign can have up to 20 tokens.

A token stops working at once when:

- it is revoked, replaced or expires;
- its campaign is deleted;
- the campaign's owner changes (a superadmin assigns it to another admin, or removes the owner): all
  of the campaign's tokens are revoked, and the new owner creates new ones;
- the account that created it is deleted, loses the admin role, or (for an admin) is no longer the
  campaign's owner. Tokens created by a superadmin keep working while that superadmin exists.

Tokens are never part of a [campaign bundle](Undo-Checkpoints-and-Bundles#campaign-bundles). They
are part of the database, and so of a full [backup](Backup-and-Upgrade) of it.

## Security

- Send tokens only over HTTPS or a trusted local network: the token travels in every request.
- Tokens look like `sgc_` followed by 43 URL-safe characters (256 random bits), so secret scanners can
  find them.
- After 10 failed authentications from one address within a minute, that address gets 429 until the
  minute has passed (`security.integration_failure_limit` in the [configuration](Configuration)).
  Behind a reverse proxy, every request comes from the proxy's address.
- The server log names the token by its ID and name, never its value, for every write and every
  failed authentication.

## Requests and errors

Send the token as `Authorization: Bearer sgc_…`. Request bodies are JSON objects of at most 16 KiB.
Errors are JSON with a stable `error` code and a `message` that can be shown to the DM:

```json
{"error": "campaign_not_active", "message": "This campaign is not the active campaign in Scrying Glass. ..."}
```

| Status | `error` | When |
|---|---|---|
| 400 | `bad_request` | The body is not a JSON object; a bad cursor, `limit` or `setup` |
| 401 | `unauthorized` | Missing, malformed, unknown, revoked or expired token, or its creator lost access (`WWW-Authenticate: Bearer`) |
| 403 | `forbidden` | A read-only token on a write call |
| 404 | `not_found`, `setup_not_found`, `checkpoint_not_found` | Unknown campaign (also any campaign other than the token's own, answered exactly alike), setup, checkpoint or path |
| 409 | `conflict`, `campaign_not_active`, `setup_exists`, `stale_revision` | The campaign is not the active one, the setup exists, or the encounter changed since the preview |
| 410 | `cursor_expired` | Events after the cursor are no longer kept |
| 413 | `too_large` | Request body over 16 KiB |
| 422 | `invalid` | Invalid fields |
| 429 | `rate_limited` | Too many failed authentications |

Every path with `{campaign_id}` answers 404 for any campaign but the token's own, so a token cannot
find out which other campaigns exist.

Reads never change the active campaign, the working encounter or the displays. Writes create
setups and save or restore checkpoints; nothing else. Only a confirmed checkpoint restore changes the
working encounter (and so the displays), exactly like the Admin's restore. Integration calls share
the Admin's locks, so they cannot interleave with a change made in the Admin. After a setup is
created or a checkpoint saved or restored through the API, open Admin pages reload their campaign
list and state within a few seconds.

## Scopes

| Scope | Allows |
|---|---|
| `read` | `whoami`, the campaign, setup monsters, checkpoint previews, battle history, events |
| `write` (with read) | Also: create setups, save and restore checkpoints |

## Endpoints

Paths are relative to `/api/integration/v1`.

### `GET /whoami`

The token and the campaign it connects to; use it to test a pasted token.

`server_version` is the Scrying Glass version (for example `3.0.0`).

```json
{"api_version": "v1", "server_version": "3.0.0",
 "token": {"id": "3", "name": "Looking Glass – Thursday group", "scopes": ["read", "write"], "expires_at": null},
 "campaign": {"id": "2", "name": "Curse of Strahd"}}
```

### `GET /campaigns/{campaign_id}`

```json
{"id": "2", "name": "Curse of Strahd", "active": true, "active_setup": "04-silent-room",
 "battle_running": false, "revision": "9f2c51d0a4b7e613",
 "setups": [{"id": "7", "name": "04-silent-room", "display_name": "04 Silent Room"},
            {"id": "9", "name": "05-crypt", "display_name": "05-crypt"}]}
```

- `id` is the campaign's stable ID: it never changes, also not on a rename, and is never reused.
- `active`: whether it is the server's active campaign. `active_setup`: the setup loaded in the
  working encounter when the campaign is active (`null` otherwise, or when no setup is loaded).
- `revision` changes when the campaign's name or its setup list changes.
- Setup `id` is stable through renames and saves; it changes only when the setup moves to another
  campaign or comes in again from a bundle.
- Each setup has its `name` (the setup name, which identifies it) and `display_name` (the name as
  typed in Scrying Glass, or the setup name when there is none); see
  [Setup names](Campaigns-and-Setups#setup-names).

### `POST /campaigns/{campaign_id}/setups` (write)

Creates an empty battle setup: no monsters, the default display settings. It works whether or not
the campaign is active, and never loads the setup or changes the working encounter. The setup name
follows the setup-name rules (trimmed, lowercase, runs of other characters become `-`, at most 80
characters); the name as sent becomes its display name. An existing setup (`if_absent`) keeps its
display name.

```json
{"name": "04 Silent Room", "if_absent": true}
```

201 when created, 200 with `"created": false` when `if_absent` is true and the setup exists (it is not
changed), 409 `setup_exists` when it exists and `if_absent` is false:

```json
{"created": true, "name": "04-silent-room", "display_name": "04 Silent Room", "id": "7", "campaign_id": "2"}
```

### `GET /campaigns/{campaign_id}/setups/{name}/monsters`

The monsters of a setup (the name as stored, or a name that becomes it under the setup-name rules).
For the setup loaded in the active campaign the values are live (`"live": true`); otherwise they are
the saved values.

```json
{"setup": "04-silent-room", "setup_display_name": "04 Silent Room", "setup_id": "7", "live": true, "truncated": false,
 "monsters": [{"id": "a1b2…", "name": "Goblin - 1", "species": "goblin", "ac": 15, "hp": 3, "max_hp": 7,
               "temp_hp": 0, "state": "alive", "alive": true, "defeated": false, "ally": false,
               "in_battle": true, "has_statblock": true}]}
```

`state` is `alive`, `down`, `stable` or `dead`. At most 2,000 monsters are returned (`truncated`).
Characters are not included.

### Checkpoints

Checkpoints are saved from, and restored into, the working encounter of the **active** campaign; for
any other campaign these calls answer 409 `campaign_not_active`.

`POST /campaigns/{campaign_id}/checkpoints` (write) saves one, exactly like the Admin's **Save
checkpoint**:

```json
{"label": "Session 4 start", "note": "Before the bridge", "request_id": "5b0e8d6e-…"}
```

`label` 1-100 characters, `note` up to 500, `request_id` up to 100 printable characters (a UUID).
A retry with the same `request_id` returns the same checkpoint (200, `"created": false`) instead of
saving another. 201:

```json
{"created": true, "checkpoint_id": "41", "name": "Looking Glass – Thursday group: Session 4 start",
 "label": "Session 4 start", "note": "Before the bridge", "request_id": "5b0e8d6e-…",
 "created_at": "2026-12-15T19:04:11Z", "setup": "04-silent-room", "battle_running": false}
```

The checkpoint appears in the Admin's checkpoint list as "*token name*: *label*". Scrying Glass keeps
the 50 newest checkpoints of a campaign, counting the automatic "Before battle" checkpoint of every
battle start, so an old paired checkpoint can disappear (404 `checkpoint_not_found`).

`GET /campaigns/{campaign_id}/checkpoints/{checkpoint_id}` previews it:

```json
{"exists": true, "checkpoint_id": "41", "label": "Session 4 start", "note": "Before the bridge",
 "created_by": "Looking Glass – Thursday group", "created_at": "2026-12-15T19:04:11Z",
 "setup": "04-silent-room", "battle_round": 0, "monsters": 3, "characters": 4,
 "combatants": [{"name": "Goblin - 1", "hp": 7, "state": "alive"}],
 "campaign_active": true, "revision": 1287}
```

`POST /campaigns/{campaign_id}/checkpoints/{checkpoint_id}/restore` (write) with
`{"confirm": true, "revision": 1287}` restores it with the Admin's rules and side effects (an Undo
step, a `checkpoint-restored` log entry, the displays update). `revision` is the encounter revision
from the preview; it changes with nearly every change to the encounter, so preview right before
restoring. A stale revision gives 409 `stale_revision`.

```json
{"restored": true, "checkpoint_id": "41", "setup": "04-silent-room", "battle_running": false}
```

### `GET /campaigns/{campaign_id}/battles?setup=&limit=&cursor=`

Battles, newest first. `setup` filters by a setup's current name or its name at battle time;
`limit` 1-50 (default 20); `cursor` is the `next` of the previous page (`null` on the last page).

```json
{"battles": [{"battle_id": "c0ffee…", "setup": "04-silent-room", "current_setup": "04-silent-room",
              "current_setup_display_name": "04 Silent Room",
              "setup_id": "7", "started_at": "2026-12-15T19:10:02+00:00", "ended_at": "2026-12-15T19:31:40+00:00",
              "rounds": 5, "outcome": "cleared", "estimated": false,
              "foes": [{"id": "a1b2…", "name": "Goblin - 1", "species": "goblin", "state": "defeated",
                        "defeated": true, "xp": 50},
                       {"id": "c3d4…", "name": "Goblin - 2", "species": "goblin", "state": "captured",
                        "defeated": true, "xp": 50}]}],
 "next": null, "notes": []}
```

- `battle_id` is stable: the ID of the battle's `battle-start` log entry.
- `setup` is the setup's name when the battle ended (when recorded), `current_setup` its name now
  (`null` for a battle in an encounter that is not saved as a setup).
- `ended_at` is `null` while the battle runs, and for an interrupted battle whose end is unknown.
- `notes` says when battles are missing from the logs or when results are estimated (see below).

#### How battles, foes and "cleared" are decided

A battle runs from Start battle to End battle. Battles are read from the activity logs of the
campaign's setups (and the working encounter): a battle whose setup was deleted or whose log was
cleared is gone from the history (`notes` says how many recorded battles are missing).

When a battle ends, Scrying Glass records its foes and outcome. **Foes** are the monsters (not
characters, not the lair) that took part: in the battle when it ended, or named in one of its log
entries. Each foe's `state`:

| State | Meaning | Counts as defeated |
|---|---|---|
| `defeated` | Dead when the battle ended | Yes |
| `captured` | Sent out of the battle alive with **Leave battle**, answered **Captured** | Yes |
| `turned` | Set as an ally (**Set ally**) during the battle, alive | Overcome, not hostile |
| `fled` | Sent out alive with **Leave battle**, answered **Fled** | No |
| `left` | Sent out alive without an answer (for example through the HTTP API) | No |
| `standing` | Still in the battle and alive | No |

A monster that is an ally when the battle ends and was not turned during it is not a foe.

**Outcome:**

- `cleared`: at least one foe took part, and every foe that is still hostile at the end is defeated
  or captured (turned foes are overcome, so a battle won by turning every foe is cleared);
- `ended`: ended any other way (a foe fled, left or is still standing; or there were no foes);
- `interrupted`: **Reset all** stopped the battle (a `battle-interrupted` log entry), or a new battle
  started while it was still open;
- `running`: it is running now.

**Undo** of End battle reopens the battle (running again); Undo of Start battle removes it; Undo of a
Reset all that interrupted a battle reopens it. The activity log keeps every entry and records the
undo, so the history follows it.

Battles fought before Scrying Glass recorded results (and the rare battle whose record no longer
matches its log) are worked out from the log alone and marked `"estimated": true`: the foes are the
monsters named in the battle's entries, and a foe's final state is its last state in the log.

### `GET /campaigns/{campaign_id}/events?after=&limit=`

Changes since a cursor, oldest first. Poll it (every 15 seconds is fine) while the campaign is open;
no inbound connection is needed.

```json
{"events": [{"cursor": "118", "type": "setup-renamed", "at": "2026-12-15T19:40:00Z",
             "old_name": "hall", "new_name": "great-hall", "setup_id": "9"},
            {"cursor": "119", "type": "battle-ended", "at": "2026-12-15T19:41:12Z",
             "battle_id": "c0ffee…", "setup": "04-silent-room", "outcome": "cleared",
             "ended_at": "2026-12-15T19:41:12+00:00"}],
 "next": "119", "more": false}
```

- Without `after`, the answer has no events and `next` is the current position: load the campaign
  and the battle history, then poll with `after=<next>`. Store `next` after every poll.
- `limit` 1-200 (default 200); `more` is true when a full page came back (poll again at once).
- 410 `cursor_expired` when events after the cursor were removed: reload the campaign and the history,
  then start again without `after`.
- Kept per campaign: the newest 1,000 events, none older than 30 days.

| Type | Fields |
|---|---|
| `battle-started` | `battle_id`, `setup`, `started_at` |
| `battle-ended` | `battle_id`, `setup`, `outcome` (`cleared`, `ended` or `interrupted`), `ended_at` |
| `setup-created` | `setup`, `setup_id` (`moved: true` when moved in from another campaign) |
| `setup-renamed` | `old_name`, `new_name`, `setup_id` |
| `setup-deleted` | `setup`, `setup_id` (`moved: true` when moved to another campaign) |
| `campaign-renamed` | `old_name`, `new_name` |
| `checkpoint-restored` | `checkpoint_id`, `setup`, `by` (the token's name, or "Scrying Glass" for the Admin) |
| `history-changed` | `reason`: `undo` (an undone battle start, end or reset; `undone`) or `log-cleared` (`setup`) |

Setup and campaign events come from every way of making the change (the Admin, imports, the API).
After `history-changed`, `setup-deleted` or `checkpoint-restored`, reload the battle history.

## Looking Glass's older read-only lookup

Signing in with `POST /login` and reading `GET /api/campaigns` keeps working as before for an
account assigned to the campaign (or a superadmin); see [HTTP API](HTTP-API).
