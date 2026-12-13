# 860 - Campaign background when no battle is running (SG-TODO-039)

[Back to HANDOVER index](../../HANDOVER.md) · [Task SG-TODO-039](../history/420-campaign-idle-background.md) · [850 - Undo per row](850-undo-applied-row.md)

Delivered 2026-12-13 on `features/claude` for SG-TODO-039 ("In the Campaign definition, add an
option to upload a background image that is shown when no battle is in progress"), with the user's
decisions of 2026-12-13: shown before Start battle and after End battle only; the idle screen shows
only the background; colour, CSS value or uploaded image like a setup background.

## Storage: no schema change

The user first chose a schema upgrade to v10 (2026-12-13). While implementing it turned out that
campaigns already have a typed attribute table (`campaigns_attributes`, `ON DELETE CASCADE`), which
`read_campaigns`/`write_campaigns` pass through as extra campaign metadata. The background is stored
there as `idle_background`, so the schema stays at v9 and older versions can still open the
database. The user was told.

## Changes

- `python/scrying_glass_campaign_background.py` (new): `get`, `validate` (text, stripped, empty
  means none, at most 4,096 characters) and `put` (sets or removes the attribute).
- `python/scrying_glass_admin_campaigns.py`, `python/scrying_glass_api_admin.py`,
  `python/scrying_glass_classes.py` (`CampaignIdleBackground`), `scrying_glass_server.py`:
  `PATCH /api/campaigns/{campaign_id}/idle-background` (`{background}`, `null` removes) and
  `POST /api/campaigns/{campaign_id}/idle-background-image` (multipart `image`, stored through the
  existing image upload as `url("/media/…")`). Campaign ownership is checked by the existing request
  authorization (`campaign_id`); both broadcast with `changed()`. Not undo steps (campaign
  metadata, not encounter state).
- `python/scrying_glass_service_state.py`: `display_state` adds `display.idle_background` while the
  battle round is 0 and the campaign has one (live and saved viewer projections).
  `python/scrying_glass_service_campaigns.py`: `campaigns_payload` includes `idle_background` for
  the Admin form.
- `python/scrying_glass_campaign_bundle.py`: export collects the image of the campaign background
  (the campaign metadata was already exported); import validates it, remaps its media and stores it
  on the new campaign. A reference to a missing image is refused like other media.
- `static/client.js` (v3): with `display.idle_background` the body gets class `idle-screen`, the
  background is applied and the stage and battle order are emptied and hidden.
- `templates/admin/030_campaign_input.html`, `static/campaign-idle-background.js` (new),
  `static/admin.css`: Background when no battle is running: colour, value, image upload (saved at
  once), preview, Save background, Remove; feedback in the Campaign Setup notification.
- Wiki: Campaigns and setups (Campaign background), Client Display, Data and storage, Undo/
  checkpoints/bundles, HTTP API.

## Tests

- `tests/test_campaign_background.py` (new): stored per campaign and removed with it, validation,
  projection only while no battle runs, the Admin payload, the handlers (set, remove, upload,
  broadcast, unknown campaign).
- `tests/test_bughunt_130f875.py`: export includes the image and the value; import remaps it and
  writes the file; a missing image is refused. The ZIP harness supplies the two new helpers.
- e2e `test_client_display.py::test_campaign_background_outside_battles`: colour saved from Campaign
  Setup, idle screen on the display, Start battle and End battle switching, image upload, Remove.

## Evidence

- Local with FastAPI: full suite 2,425 tests with only the 5 known `test_monster_refresh_end_to_end`
  errors of the local browser setup; all 649 Node tests pass; full e2e suite in Chromium (system
  Chrome): 75 passed. Firefox not available here.
- CI 49142191696 on `0a2d580` failed: `tests/test_bughunt_985b4b2.js` and
  `tests/test_lair_presentation.js` render `client.js` with a fake `document.body` without
  `classList`. Locally only `tests/*.cjs` had been run, not the `tests/*.js` files that CI also runs.
  Fixed by `document.body.classList?.toggle(...)`; all `tests/*.js` and `tests/*.cjs` files now
  pass locally, and both file groups are run locally from now on.
- CI 49148968740 on `cf7bf4b` (with the fix `d8e1404`) and CI 49160629496 on `8a7b815` (alignment) green.
- e2e 20261213T191301Z (151 passed at `e4b5a37`, the CI results commit after `cf7bf4b`) and e2e 20261213T204819Z (153 passed at `36e833e`, after `8a7b815`), 0 failed, Chromium and Firefox.
- Delivered and verified 2026-12-13.

## Follow-up: alignment (2026-12-13)

The user reported that Save background and Remove were misaligned. The row used the default
centred alignment while the preview box made it taller, the buttons (moved out of their label
wrappers by the panel layout) kept their 2.88px margin, and the colour picker was 27px tall.
`static/admin-panel-forms.css` (v4): the row is bottom-aligned like the campaign controls row, the
buttons get no block margin and the colour picker is 2.5rem tall; every control now ends on the same
line (measured in Chromium at 1,300 px; the row wraps cleanly at 420 px).

