# 020 - Campaigns, ownership and viewer access

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

Campaigns, the one shared active campaign, ownership by admins, viewer grants for clients, the
campaign background and the campaign-wide monster list. Setups are in 030, bundles in 100, Campaign
insights in 120, campaign tokens in 130.

## Requirements

### Campaigns

**SG-SPEC-020-001** - A campaign must have a name that is required and unique (case-insensitive);
renaming keeps its identity and everything in it.
- Source: original behaviour
- Verified by: e2e `test_create_edit_and_switch_campaigns`, `test_campaign_name_is_required`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#campaigns)

**SG-SPEC-020-002** - There must be exactly one active campaign on the server, shared by all admins and
shown on the Client Display. Selecting a campaign does not activate it; **Switch** does, which
replaces the working encounter with the campaign's last-used setup, otherwise its newest one.
- Source: original behaviour
- Verified by: e2e `test_create_edit_and_switch_campaigns`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#one-shared-active-campaign)

**SG-SPEC-020-003** - Deleting a campaign with setups must ask whether to move them to another campaign
or delete them (moving does not merge rosters). The last campaign must not be deleted; deleting the
active campaign needs another campaign the user owns to take its place.
- Source: original behaviour
- Verified by: e2e `test_last_campaign_cannot_be_deleted`, `test_delete_campaign_moving_its_setups`,
  `test_delete_campaign_with_its_setups`, `tests/test_campaign_ownership.py::test_no_other_owned_replacement_deletion_is_rejected_safely`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#campaigns)

### Ownership

**SG-SPEC-020-004** - A campaign must have at most one owner, a regular admin. Campaigns an admin
creates or imports belong to that admin; campaigns a superadmin creates have no owner until one is
assigned under Campaign ownership.
- Source: original behaviour (campaign ownership, 2026-10)
- Verified by: `tests/test_campaign_ownership.py::test_create_campaign_is_automatically_owned_and_visible`,
  `::test_imported_new_campaign_is_owned_by_importing_admin`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#campaign-ownership)

**SG-SPEC-020-005** - Admins must only see and operate on campaigns they own: every operation checks
the target, source and destination campaign; when another owner's campaign is active, the admin gets
an empty encounter, not access.
- Source: original behaviour
- Verified by: `tests/test_campaign_ownership.py` (`test_admin_lists_only_owned_campaigns`,
  `test_owned_state_is_visible_but_other_owner_receives_blank`, `test_cross_campaign_target_is_rejected`,
  `test_transfer_checks_both_source_and_destination`), e2e `test_campaign_ownership_controls_admin_visibility`
- Documented in: [Security](../../wiki/Security.md#campaign-scope)

**SG-SPEC-020-006** - Only a superadmin may reassign ownership; reassignment takes effect on the next
request and keeps viewer grants. Deleting an admin or changing its role removes its ownership without
transferring the campaigns.
- Source: original behaviour
- Verified by: `tests/test_campaign_ownership.py::test_regular_admin_cannot_reassign`,
  `::test_superadmin_reassigns_without_changing_client_grants`, `::test_owner_role_change_and_deletion_clear_owner`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#campaign-ownership)

**SG-SPEC-020-007** - When ownership is first set up on an installation with existing campaigns, they
must go to the only regular admin if there is exactly one, otherwise stay unassigned; this migration
never runs again.
- Source: original behaviour
- Verified by: `tests/test_campaign_ownership.py::test_approved_zero_one_and_multiple_admin_migration_matrix`,
  `::test_migration_never_reruns_after_assignment_or_restart`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#campaign-ownership)

**SG-SPEC-020-008** - Changing a campaign's owner must revoke its campaign tokens.
- Source: SG-TODO-045
- Verified by: `tests/test_integration_api.py::AuthenticationTests::test_owner_change_revokes_and_losing_the_owner_stops_tokens`
- Documented in: [Integration API](../../wiki/Integration-API.md#connecting-a-campaign)

### Viewer access

**SG-SPEC-020-009** - Viewer access must be deny-by-default and granted per client account and campaign
by the campaign's owner (or a superadmin); only client accounts can be granted. The editor follows
the campaign selected in the Admin, active or not.
- Source: original behaviour (viewer permissions, 2026-10)
- Verified by: `tests/test_campaign_viewers.py::test_new_acl_is_deny_by_default_and_backed_up`,
  `::test_nonclient_grants_rejected_atomically`, e2e `test_viewer_access_grant_and_revoke`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#viewer-access)

**SG-SPEC-020-010** - A client with one granted campaign must open it automatically; with several, it
chooses one (only that viewer's page changes, not the active campaign). The active campaign shows the
live battle; other campaigns show their saved setup and roster without a turn in progress.
- Source: original behaviour
- Verified by: `tests/test_campaign_viewers.py::test_single_campaign_auto_selects`,
  `::test_multiple_campaigns_require_selection_before_data`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#viewer-access)

**SG-SPEC-020-011** - Removing a grant, changing the client's role or deleting the client must clear the
viewer's data on its next update; grants persist across restarts.
- Source: original behaviour
- Verified by: `tests/test_campaign_viewers.py::test_broadcast_is_scoped_per_viewer_and_revocation_clears_data`,
  `::test_role_change_removes_grants`, `::test_user_deletion_cascades_grants`, `::test_grants_persist_across_restart`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#viewer-access)

### Campaign background and monsters

**SG-SPEC-020-012** - A campaign may have a background (colour, CSS value or uploaded image) that the
Client Display shows alone while no battle runs; during a battle the setup's own background applies.
It travels in campaign bundles.
- Source: SG-TODO-039
- Verified by: `tests/test_campaign_background.py`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#campaign-background)

**SG-SPEC-020-013** - **List campaign monsters** must list the monsters of every setup of the active
campaign (live values for the active setup, an entry for an unsaved encounter) with their statblocks;
**Export monsters (Markdown)** writes the same with statblock text as plain text and only https links.
- Source: campaign monsters task (2026-12-10)
- Verified by: `tests/test_campaign_monsters_http.py`, e2e `test_list_and_export_campaign_monsters`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#campaign-monsters)

## Deliberately not built

- More than one active campaign per server, or per-admin working encounters.
- Transferring campaigns automatically when their owner is deleted or demoted.
- Ownership carried in campaign bundles.
