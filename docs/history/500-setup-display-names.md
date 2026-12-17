# 500 - Battle setup display names

[Back to history index](../../HISTORY.md)

## Task and status

SG-TODO-046 - requested 2026-12-16 by the user, after asking why a battle setup's name is changed
before it is stored. Completed 2026-12-17 ([handover 980](../handover/980-setup-display-names.md)): `c7ebefc`
(CI 49909826037); e2e 20261217T173809Z: 173 passed, Chromium and Firefox; the user's live test passed.

## Why names are changed

`setup_slug` (trim, lowercase, runs outside `a-z0-9` become `-`, at most 80 characters) dates from
the first version (2026-09-25), when each setup was a file `setups/<slug>.json`: it made names safe
file names. Since setups moved into SQLite (2026-10-09) the slug is still the setup's key
(`UNIQUE(campaign_id, name)`), the value in URLs (`DELETE /api/setups/{name}`), validated in bundle
imports, used by the legacy file import, and Looking Glass matches rooms with the same rule.

## Decision

Keep the slug as the setup's key ("setup name") and add a **display name**: the name as typed,
shown in the Admin. Everything that identifies a setup (URLs, bundles' keys, the integration API's
`name`, Looking Glass's old lookup via `setups`) is unchanged.
