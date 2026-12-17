# 970 - Integration API for Looking Glass (SG-TODO-045)

[Back to handover index](../../HANDOVER.md) · Task: [490](../history/490-integration-api.md)

## Request

User request 2026-12-15: an integration API so that Looking Glass (the user's fog-of-war tool, a
separate application) can work with one Scrying Glass campaign per connection, with a campaign
token. Decisions in the task file.

## Delivered

- **Campaign tokens** (`python/scrying_glass_integration.py`): `sgc_` + 43 URL-safe characters,
  SHA-256 hash stored, last four characters shown; name, `read` or `read write`, optional expiry;
  last use (time, address, written at most every 30 s); 20 per campaign. Valid while not revoked or
  expired, the campaign exists, and the creator exists and is a superadmin or the campaign's current
  owner. Reassigning the owner revokes all of a campaign's tokens (`CampaignOwnership.reassign`).
  Failed authentication is rate-limited per address (10 per minute, `security.integration_failure_limit`)
  and logged without the value.
- **Token management** (`python/scrying_glass_integration_token_routes.py`,
  `static/campaign-integration-tokens.js/.css`, Campaign Setup → "Integration tokens (Looking
  Glass)"): list, create (value shown once with Copy), Replace (rotate), Revoke; owner or superadmin.
- **Integration API** (`python/scrying_glass_integration_api.py`, `..._history.py`,
  `..._battles.py`) under `/api/integration/v1/` on the Admin listener: `whoami`, campaign, create
  empty setup (`if_absent`, any campaign, never touches the working encounter), setup monsters (live
  or saved), checkpoints (save idempotent by `request_id`, preview, restore through the Admin's
  transactional wrapper and `FeaturesService.restore_checkpoint`), battle history (paginated), event
  feed (cursor, 410 when expired). JSON errors `{error, message}`; foreign campaigns answer exactly
  like unknown ones; a catch-all JSON 404 for unknown paths.
- **Events**: setup and campaign changes through SQLite triggers (every code path); battle started,
  ended (with outcome), checkpoint restored and history changed from code. 1,000 per campaign,
  30 days.
- **Battles**: Leave battle on a living foe during a battle asks Fled or Captured (`departure` on the
  monster PATCH and bulk request; a `<dialog>` in `static/admin.js`), logged as `fled` / `captured`;
  Set ally during a battle logs `turned`; Reset all during a battle logs `battle-interrupted`. At battle
  end (or interruption) a record with the foes and outcome is stored (`integration_battles`). The
  history pairs starts and ends from the append-only log, honouring Undo entries (Undo of Battle end
  or of an interrupting Reset all reopens, Undo of Battle start drops); older battles are estimated
  from the log.
- **Campaign insights**: captured and turned foes count as defeated with their XP (`how` on each foe;
  `captured` and `turned` totals; the Foes defeated tile notes them).
- Admin pages reload the campaign list and state when `GET /api/features` reports a new
  `integration_changes` count (setup created, checkpoint saved or restored through the API).
- Wiki: new [Integration API](../../wiki/Integration-API.md) page; HTTP API, Campaigns and setups,
  Monsters, Activity log, Campaign insights, Security, Configuration, Data and storage, Undo,
  checkpoints and bundles, sidebar.

## Differences from the request

- Checkpoint preview of a pruned or unknown checkpoint answers 404 `checkpoint_not_found` rather than
  200 with `exists: false`; a found one has `exists: true`.
- `revision` of the campaign is an opaque string (a hash of name and setup list).
- Events without `after` return no events and the current cursor (start position), rather than the
  whole retained feed.
- Extra event `history-changed` (undo of a battle start/end/reset, cleared log).
- Extra outcome `interrupted` and foe states `captured`, `turned`, `fled`, `left`, `standing`
  (user decisions).
- Tokens created by a superadmin keep working while that superadmin exists, also after the campaign's
  owner is deleted; changing the owner revokes them like any other.
- The tables are created on first use (and at startup), like the ownership tables, without a schema
  version change.

## Verification

- Local, 2026-12-15: new `tests/test_integration_api.py` (34 HTTP tests against a real server
  process, `tests/integration_server.py`) and `tests/test_integration_units.py` (11); full Python suite
  only the 5 known `test_monster_refresh_end_to_end` errors; all JS tests pass; e2e (Chromium) with the
  new `e2e/test_integration.py` (token journey; Fled/Captured dialog): 86 passed.
- CI 49637526772 (`12024c3`) success.
- The user's e2e run 20261215T202650Z at `328f8a5`: 169 passed, 2 failed - the new
  `test_leaving_a_running_battle_asks_fled_or_captured` in Chromium and Firefox. The test read the new
  token's field before the token had arrived (a race in the test, not the feature); it now waits for
  the value. The token journey and every other test passed in both browsers.
- CI 49850116191 (`9867eb6`) success; the user's e2e run 20261216T164623Z at `9867eb6`: 171 passed,
  0 failed (Chromium and Firefox).
- The user's four live tests passed (2026-12-16): creating, replacing and revoking a token; Captured
  on In Battle; a monster made an ally during a battle; both in Foes defeated and XP. Closed.
