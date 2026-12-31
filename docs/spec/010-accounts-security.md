# 010 - Accounts, sign-in and security

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

Who can sign in where, how accounts and sessions work, and how requests and player data are
protected. Campaign ownership and viewer grants are in 020, campaign tokens in 130.

## Requirements

### Roles and accounts

**SG-SPEC-010-001** - There must be three roles: **superadmin** (accounts, campaign ownership and
lookup providers at `/users`), **admin** (runs battles at `/` for the campaigns it owns and uses the
statblock viewer) and **client** (watches the Client Display for granted campaigns). A superadmin
signing in to the Admin is sent to `/users`.
- Source: original behaviour
- Verified by: `tests/test_accounts.py::test_role_authorization`, e2e `test_role_routing`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#roles-and-interfaces)

**SG-SPEC-010-002** - Usernames must be unique and case-sensitive, 1-64 characters, without leading or
trailing whitespace or control characters. New and reset passwords must have 8-1024 characters;
an empty password when editing keeps the old one.
- Source: original behaviour
- Verified by: `tests/test_accounts.py::test_bad_fields_and_passwords`, `::test_duplicate_and_unknown_user`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#user-management)

**SG-SPEC-010-003** - The last superadmin must not be deleted or demoted.
- Source: original behaviour
- Verified by: `tests/test_accounts.py::test_last_superadmin_guard`, `::test_second_superadmin_allows_demote`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#user-management)

**SG-SPEC-010-004** - Passwords must be stored only as salted scrypt hashes and never returned by an API.
- Source: original behaviour
- Verified by: `tests/test_accounts.py::test_create_update_delete_and_no_hash_in_response`
- Documented in: [Security](../../wiki/Security.md#accounts-and-passwords)

**SG-SPEC-010-005** - A fresh installation must create one superadmin with a random password printed
once at start-up. Accounts under `security.users` must be imported atomically on the first start
only (the first admin is promoted when none is a superadmin); afterwards the configuration must not
create, reset or revive accounts.
- Source: original behaviour
- Verified by: `tests/test_accounts.py::test_fresh_bootstrap_only_once`, `::test_import_promotes_first_admin_and_hashes`,
  `::test_repeat_import_does_not_resurrect_deleted_user`, `::test_failed_import_is_atomic`
- Documented in: [Security](../../wiki/Security.md#accounts-and-passwords)

### Sessions

**SG-SPEC-010-006** - Each interface (Admin, Client Display, statblock viewer) must have its own
sign-in and cookie, so all three can be open in one browser; logging out affects only that interface,
and a Client logout also closes that client's display sockets.
- Source: original behaviour
- Verified by: `tests/test_logout.py`, e2e `test_admin_login_logout_and_redirects`
- Documented in: [Security](../../wiki/Security.md#sessions)

**SG-SPEC-010-007** - Sessions must live in memory (a restart signs everyone out), and every request
must re-read the user and role from the database. Editing an account (name, role or password) must
end that user's sessions and display connections on every interface.
- Source: original behaviour
- Verified by: `tests/test_accounts.py::test_session_rechecks_database_role`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#roles-and-interfaces)

**SG-SPEC-010-008** - Session cookies must be `HttpOnly` and `SameSite=Lax`; authenticated pages and
APIs must not be cacheable; logout must be a POST.
- Source: original behaviour
- Verified by: `tests/test_logout.py::test_authenticated_pages_and_apis_not_cacheable`, `::test_post_only_registration`
- Documented in: [Security](../../wiki/Security.md#sessions)

**SG-SPEC-010-009** - Requests without a valid session must be refused (APIs) or sent to the sign-in
page (pages).
- Source: original behaviour
- Verified by: e2e `test_unauthenticated_requests_are_rejected`
- Documented in: [Security](../../wiki/Security.md#sessions)

### Request protection

**SG-SPEC-010-010** - Browser mutations and WebSockets must reject a foreign `Origin` header and
cross-site fetch metadata; a request without these headers is not rejected for that reason alone.
The login post and the integration API (no cookies) are not part of this check.
- Source: original behaviour
- Verified by: `tests/test_logout.py::test_cross_origin_rejected_without_revocation`, `::test_cross_site_rejected_even_without_origin`,
  `tests/test_campaign_viewer_routes.py::test_write_guard_rejects_cross_origin`
- Documented in: [Security](../../wiki/Security.md#request-protection)

**SG-SPEC-010-011** - The statblock viewer must accept only the regular admin who owns the active
campaign, re-authorize every page, read and WebSocket frame, and clear the page when access ends.
- Source: SG-TODO-022 (statblock viewer)
- Verified by: `tests/test_statblock_listener.py`, `tests/test_statblock_listener_http.py`, e2e `test_statblock_viewer.py`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#the-statblock-viewer)

### Player data

**SG-SPEC-010-012** - The Client Display must receive a filtered projection, never the Admin state:
no character statistics, logs, setup references, private effect fields, attack-statistic bases or
statblocks. Monster AC, HP, maximum HP and temporary HP follow the monster's visibility flags, and
hidden initiative is sent as null.
- Source: original behaviour
- Verified by: `tests/test_campaign_viewers.py::test_saved_campaign_projection_never_changes_live_state_or_exposes_hidden_fields`,
  `::test_live_campaign_uses_existing_player_filter`
- Documented in: [Security](../../wiki/Security.md#player-data)

### Outbound requests and exposure

**SG-SPEC-010-013** - Outbound requests must go only to D&D Beyond (public pages), 5e.tools and Open5e,
through bounded and cached fetchers, without credentials; switching all providers off stops them.
- Source: original behaviour; SG-TODO-022
- Verified by: `tests/test_spec_units.py::OutboundRequestTests`, `tests/test_lookup_provider_settings.py::ProviderSettingsStorageTests::test_lookup_and_image_paths_honour_saved_toggles`
- Documented in: [Security](../../wiki/Security.md#outbound-requests)

**SG-SPEC-010-014** - The documentation must tell operators to run Scrying Glass on a trusted LAN or VPN
or behind an HTTPS reverse proxy, not exposed directly to the internet.
- Source: original behaviour
- Verified by: documentation only
- Documented in: [Security](../../wiki/Security.md#exposure)

## Deliberately not built

- `Secure` cookies and TLS in Scrying Glass itself (left to a reverse proxy).
- Rate limiting of the browser sign-in (only the integration API rate-limits failed authentication,
  SG-SPEC-130).
- Conflict detection between admins editing at the same time.
