# 490 - Integration API for Looking Glass (campaign tokens)

[Back to TODO index](../../TODO.md)

## Task and status

SG-TODO-045 - requested 2026-12-15 by the user: an integration API so that Looking Glass (the
user's fog-of-war tool, a separate application on its own server) can work with one Scrying Glass
campaign per connection, authenticated by a **campaign token**. Only the Scrying Glass side is in
scope: the API, its authentication, the token management UI, tests and documentation. Looking
Glass is changed separately. Status: open - code read and conflicts reported to the user; design
questions pending (see below) before building.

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

## Decisions

Pending the user's answers.
