# 130 - Integration API (Looking Glass)

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

The server-to-server API that lets another application (Looking Glass) work with one campaign through a
campaign token: tokens and their management, authentication, the endpoints, battle history and the
event feed. Looking Glass's older session-based lookup (`POST /login` + `GET /api/campaigns`) must keep
working unchanged (SG-SPEC-130-001).

## Requirements

### Compatibility

**SG-SPEC-130-001** - `POST /login` (303 to `/` or `/users`) followed by `GET /api/campaigns` with `id`,
`name` and `setups` (setup names) per campaign must keep working unchanged, as must the setup-name rules
(SG-SPEC-030-010).
- Source: SG-TODO-045 (must keep working)
- Verified by: `tests/test_integration_api.py::LegacyLookupTests`
- Documented in: [Integration API](../../wiki/Integration-API.md#looking-glasss-older-read-only-lookup)

### Campaign tokens

**SG-SPEC-130-002** - The owner of a campaign (or a superadmin) must be able to create, list, replace and
revoke its tokens in Campaign Setup: name, permission `read` or `read write`, optional expiry; at most 20
per campaign. The value (`sgc_` plus 43 URL-safe characters) is shown once; only a SHA-256 hash and the
last four characters are stored. The list shows creator, creation, last use (time and address) and expiry.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::AuthenticationTests`, `tests/test_integration_units.py::TokenTests`,
  e2e `test_campaign_token_create_use_replace_and_revoke`
- Documented in: [Integration API](../../wiki/Integration-API.md#connecting-a-campaign)

**SG-SPEC-130-003** - A token must work only while it is not revoked, replaced or expired, its campaign exists,
and its creator exists and is a superadmin or the campaign's current owner; changing the owner revokes
all of the campaign's tokens.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::AuthenticationTests` (revoked, rotated, expired, owner change,
  deleted or demoted owner, deleted campaign)
- Documented in: [Integration API](../../wiki/Integration-API.md#connecting-a-campaign)

**SG-SPEC-130-004** - A token must reach only its own campaign and only `/api/integration/v1/`; it signs in to
no page, Admin API, Client Display or statblock viewer. Any other campaign is answered exactly like one
that does not exist (404).
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::AuthenticationTests::test_a_token_of_campaign_a_on_campaign_b_is_answered_like_an_unknown_campaign`,
  `::test_a_token_signs_in_to_no_page_or_admin_api`
- Documented in: [Integration API](../../wiki/Integration-API.md#requests-and-errors)

**SG-SPEC-130-005** - Failed authentications must be rate-limited per address (10 per minute by default,
`security.integration_failure_limit`, then 429) and logged with the token's ID and name, never its value.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::RateLimitTests`, `tests/test_integration_units.py::TokenTests`
- Documented in: [Integration API](../../wiki/Integration-API.md#security)

**SG-SPEC-130-006** - Tokens and the event feed must never travel in campaign bundles.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::AuthenticationTests::test_tokens_never_travel_in_campaign_bundles`
- Documented in: [Integration API](../../wiki/Integration-API.md#connecting-a-campaign)

### Requests

**SG-SPEC-130-007** - The API must take and return JSON only (bodies at most 16 KiB), use `Authorization:
Bearer`, need no cookies, CSRF or origin check, never redirect, and answer errors as `{"error", "message"}`
with 400, 401 (with `WWW-Authenticate: Bearer`), 403, 404, 409, 410, 413, 422 or 429; unknown paths answer
JSON 404. A read-only token gets 403 on write calls.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::AuthenticationTests::test_missing_malformed_and_unknown_tokens_get_401_json`,
  `::test_read_only_token_gets_403_on_writes`
- Documented in: [Integration API](../../wiki/Integration-API.md#requests-and-errors)

**SG-SPEC-130-008** - No call may change the active campaign, load a setup, start or end a battle or change a
display, except an explicitly confirmed checkpoint restore; reads change nothing. Calls share the Admin's
locks.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::CampaignAndSetupTests::test_reads_change_nothing`
- Documented in: [Integration API](../../wiki/Integration-API.md#requests-and-errors)

### Endpoints

**SG-SPEC-130-009** - `GET /whoami` must return the API version, the server version, the token's name, scopes
and expiry, and its campaign's ID and name.
- Source: SG-TODO-045; handover 990 (server version)
- Verified by: `tests/test_integration_api.py::AuthenticationTests::test_whoami_names_the_campaign_and_never_the_token_value`
- Documented in: [Integration API](../../wiki/Integration-API.md#get-whoami)

**SG-SPEC-130-010** - `GET /campaigns/{id}` must return ID, name, whether it is active, the active setup,
whether a battle runs, a revision that changes with the name or setup list, and the setups with ID, name
and display name.
- Source: SG-TODO-045; SG-TODO-046
- Verified by: `tests/test_integration_api.py::CampaignAndSetupTests::test_campaign_reports_setups_activity_and_a_revision`,
  `tests/test_setup_display_names.py`
- Documented in: [Integration API](../../wiki/Integration-API.md#get-campaignscampaign_id)

**SG-SPEC-130-011** - `POST /campaigns/{id}/setups` (write) must create an empty setup in any of the token's
campaign, active or not, without touching the working encounter; 201 when created, 200 with
`created: false` when `if_absent` and it exists (unchanged), 409 otherwise; the sent name becomes the
display name.
- Source: SG-TODO-045; SG-TODO-046
- Verified by: `tests/test_integration_api.py::CampaignAndSetupTests::test_create_empty_setup_in_an_inactive_campaign_leaves_everything_alone`
- Documented in: [Integration API](../../wiki/Integration-API.md#post-campaignscampaign_idsetups-write)

**SG-SPEC-130-012** - `GET /campaigns/{id}/setups/{name}/monsters` must return the setup's monsters (at most
2,000) with ID, name, species, AC, HP, maximum and temporary HP, state, alive, defeated, ally, in battle
and whether a statblock exists: live values for the setup loaded in the active campaign, saved values
otherwise. Characters are not included.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::CampaignAndSetupTests::test_monsters_are_live_for_the_loaded_setup_and_saved_otherwise`
- Documented in: [Integration API](../../wiki/Integration-API.md#get-campaignscampaign_idsetupsnamemonsters)

**SG-SPEC-130-013** - Checkpoints must be saved (idempotent by `request_id`), previewed and restored (with the
preview's revision; 409 when stale) only in the active campaign (409 `campaign_not_active` otherwise),
with the Admin's rules and side effects.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::CheckpointTests`
- Documented in: [Integration API](../../wiki/Integration-API.md#checkpoints)

### Battle history

**SG-SPEC-130-014** - `GET /campaigns/{id}/battles` must list battles newest first (paged, at most 50; filter by
current or battle-time setup name) with battle ID, setup names, start, end, rounds, outcome, foes and
whether the result is estimated, plus notes when battles are missing from the logs.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::BattleHistoryTests::test_pages_setup_filter_and_names_at_battle_time`
- Documented in: [Integration API](../../wiki/Integration-API.md#get-campaignscampaign_idbattlessetuplimitcursor)

**SG-SPEC-130-015** - When a battle ends, its foes and outcome must be recorded. Foes are the monsters that took
part (in battle at the end or named in its entries), with state defeated, captured, turned, fled, left or
standing; allies all along are not foes. The outcome is **cleared** when at least one foe took part and
every foe still hostile is defeated or captured; **ended** otherwise; **interrupted** after Reset all (or a
new start while open); **running** while it runs. Undo of Battle end reopens the battle; undo of Battle
start removes it. Older battles are worked out from the log and marked estimated.
- Source: SG-TODO-045 (user decisions on captured, turned, interrupted)
- Verified by: `tests/test_integration_api.py::BattleHistoryTests`, `tests/test_integration_units.py::SpanTests`,
  `::OutcomeTests`
- Documented in: [Integration API](../../wiki/Integration-API.md#how-battles-foes-and-cleared-are-decided)

### Event feed

**SG-SPEC-130-016** - `GET /campaigns/{id}/events?after=` must return events after a cursor, oldest first, with
a `next` cursor (none and the current position without `after`): battle-started, battle-ended,
setup-created, setup-renamed, setup-deleted, campaign-renamed, checkpoint-restored and history-changed.
Setup and campaign events must come from every code path. The newest 1,000 events per campaign, none older
than 30 days, are kept; an older cursor answers 410.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::EventTests`, `tests/test_integration_units.py::EventTests`
- Documented in: [Integration API](../../wiki/Integration-API.md#get-campaignscampaign_ideventsafterlimit)

**SG-SPEC-130-017** - Admin pages must reload their campaign list and state within a few seconds after a setup
is created or a checkpoint saved or restored through the API.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::CheckpointTests::test_save_is_idempotent_listed_in_the_admin_and_restorable` (counter only)
- Documented in: [Integration API](../../wiki/Integration-API.md#requests-and-errors)

## Deliberately not built

- Loading a setup when Looking Glass reveals a room, and Looking Glass following the loaded setup
  (rejected by the user).
- A list of all campaigns for a token (a token knows only its own campaign).
- Pushing events to Looking Glass (it polls; no inbound connection needed).
