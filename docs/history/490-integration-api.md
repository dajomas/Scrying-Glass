# 490 - Integration API for Looking Glass (campaign tokens)

[Back to history index](../../HISTORY.md)

## Task and status

SG-TODO-045 - requested 2026-12-15 by the user: an integration API so that Looking Glass (the
user's fog-of-war tool, a separate application on its own server) can work with one Scrying Glass
campaign per connection, authenticated by a **campaign token**. Only the Scrying Glass side is in
scope: the API, its authentication, the token management UI, tests and documentation. Looking
Glass is changed separately. Completed 2026-12-16 ([handover 970](../handover/970-integration-api.md)): `12024c3` (CI 49637526772)
and the e2e test fix `9867eb6` (CI 49850116191); e2e 20261216T164623Z: 171 passed, Chromium and
Firefox; the user's four live tests passed.

## Must keep working unchanged

Looking Glass's current read-only lookup: `POST /login` (form `username`, `password`, 303 to `/`
or `/users`, no redirects followed), then `GET /api/campaigns` (`Accept: application/json`) using
`id`, `name` and `setups` per campaign; setups matched with the `setup_slug` rules (a setup
matches a room slug when it equals it or equals it followed by `-` and a non-empty suffix).

## Scope (from the request)

- Campaign tokens: created by the campaign owner in the campaign's settings (name, scopes `read` /
  `write`, optional expiry), shown once, hash stored, `sgc_` prefix; list with creator, created,
  last use (time and remote address) and expiry; rotate and revoke. Superadmins may list and
  revoke. A token reaches only its campaign and only the integration API; it never signs in to a
  page. It stops on revoke, expiry, campaign deletion, and when the owner is no longer the owner
  (deleted or no longer an admin). Never in campaign bundles. Failed authentication rate-limited;
  token values never logged.
- Versioned API on the Admin listener, `/api/integration/v1/`: JSON only, `Authorization: Bearer`,
  no cookies, CSRF or origin check; JSON errors 400/401/403/404/409/410/422/429; a foreign
  `campaign_id` answers 404 exactly like an unknown one; responses under 2 MiB.
- Endpoints: `whoami`; campaign (id, name, active, active setup, battle running, revision,
  setups with identity); create an empty setup (`if_absent`, works when the campaign is not
  active, never touches the working encounter); monsters of a setup (live when it is the loaded
  setup of the active campaign); checkpoints (create idempotent by `request_id`, only in the active
  campaign; preview; restore with the Admin's checks); battle history per setup (paginated,
  `cleared` / `ended` / `running`, foes with XP); event feed with cursor (410 when too old).
- No call changes the active campaign, loads a setup, starts or ends a battle, or changes the
  displays, except an explicitly requested checkpoint restore.
- Tests (including token of campaign A on campaign B, scopes, revoked/expired tokens, owners
  removed, transfer, 409 for inactive campaigns, idempotency, stale revisions, cleared rules,
  size limits, no side effects of reads, the existing login + campaigns flow), e2e journeys for
  the token UI, wiki (new Integration page, HTTP API, Campaigns and Setups).
- Rejected by the user, not to be built: loading a setup when Looking Glass reveals a room;
  Looking Glass following the setup loaded in Scrying Glass.

## Findings from the code (2026-12-15)

1. Creating a setup outside the active campaign is possible: storage writes a saved setup directly
   (as the automatic "Default" setup does). The Admin's New setup requires the active campaign and
   replaces the working encounter, so the API will not reuse it.
2. Setups have a stable database ID (`battle_setups.id`) that survives renames and saves; moving a
   setup to another campaign or re-importing a bundle gives a new one.
3. There is one active campaign and one working encounter for the whole server. Battles fought
   without a loaded setup live in the unsaved working encounter (setup `null`).
4. Checkpoints: at most 50 per campaign, and every battle start saves an automatic "Before battle"
   checkpoint, so a paired checkpoint can be pruned. The restore revision is the server-wide
   tracker revision, which changes on nearly every tracker action.
5. Battle history can only come from the activity logs stored in each setup (and the working
   encounter): a deleted setup or a cleared log loses its battles, undo removes undone entries,
   and Reset all ends a battle without a `battle-end` entry. The log records neither the setup
   name nor which monsters took part, nor their states when the battle ended.
6. Scrying Glass has no "disabled" account state; the equivalent is losing the admin role or
   deletion, both of which already clear the campaign owner. Campaigns can have no owner.
7. There is no rate limiting yet; it is new.

## Decisions (2026-12-15)

Answered by the user:

- **Battle record at battle end.** From now on a battle's summary is stored when it ends (setup
  name, foes, their final states, outcome). Older battles are worked out from the activity log as
  well as possible and marked as estimated.
- **Leave battle asks for a state.** When the DM sends a living, hostile (non-ally) monster out of
  a running battle, Scrying Glass asks **Fled** or **Captured**, and logs it. Captured counts as
  defeated; Fled does not, so a fled foe keeps the room from being cleared. Outside a battle, and
  for allies and dead monsters, Leave battle works as before.
- **Turned foes.** A hostile monster marked with Set ally during a battle is logged as **turned**.
  Whether a monster is a foe is decided by its ally flag at the end of the battle, so a turned
  monster never keeps a room from being cleared.
- **XP for overcoming, not only killing.** Captured and turned foes earn the party XP, so the
  Campaign insights "Foes defeated and XP" overview counts them too, marked as captured or turned
  (today it counts deaths only).
- **Superadmins may create tokens** for any campaign (needed for campaigns without an owner, such
  as a superadmin-only installation); owners create tokens for their own campaigns. A token still
  reaches only its campaign.
- **Reset all during a battle** gives the outcome **interrupted** (the battle stopped without
  Battle end); the end time is when it was reset, when known.

Taken by Claude (from the user's stated preference or the code):

- Changing a campaign's owner revokes its tokens; a token also stops when its campaign has no
  owner and it was created by that former owner. Tokens created by a superadmin keep working while
  that superadmin exists and keeps the role.
- The event feed also sends `history-changed` when undo, Clear log, Reset all or a setup deletion
  changes past battles, so Looking Glass knows to resync.
- Setup identity is `battle_setups.id`.
