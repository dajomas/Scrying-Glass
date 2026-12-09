# 810 - Campaign bundles larger than 25 MiB

[Back to HANDOVER index](../../HANDOVER.md) · [800 - Documentation in wiki/](800-wiki-documentation.md)

Bug report by the user, no TODO ID, 2026-12-09 on `features/claude`: "In Campaign Setup, when I open
Campaign backups and click Export campaign bundle, this page is shown:
`{"detail": "Compressed bundle exceeds 25 MiB"}`".

## Cause

- `export_bundle` refused any ZIP above 25 MiB. The bundle contains the local images the campaign
  uses; images barely compress and a single upload may be 10 MiB, so three large images already
  exceeded the cap while the 100 MiB expanded limit was far away. Import had the same 25 MiB cap.
- The button navigated to `/api/campaign-bundle` (`location.href`), so any refusal replaced the
  Admin page with the server's JSON error.

## Changes

- `python/scrying_glass_campaign_bundle.py`: `BUNDLE_LIMIT` and `EXPANDED_LIMIT`, both 100 MiB.
  Export refuses above 100 MiB compressed ("Compressed bundle exceeds 100 MiB"), import above
  100 MiB ("Bundle exceeds 100 MiB"); the 100 MiB expanded, 1,000-member, 10 MiB manifest and
  200-setup limits are unchanged and still bound decompression.
- `python/scrying_glass_api_features.py`: the import route reads at most `BUNDLE_LIMIT + 1` bytes.
- `static/features.js`: Export campaign bundle fetches the bundle (`cache: 'no-store'`) and saves it
  through a temporary blob link with the server's file name. A refusal or lost connection is
  published as a global error `campaign-bundle.export` ("Export failed: <reason>"); the page stays.
  The button is disabled while the export runs; a successful export resolves an earlier export error.
- `wiki/Undo-Checkpoints-and-Bundles.md`: limits, the button and section names (Campaign backups,
  Export campaign bundle) and the in-page error.

## Tests

- `tests/test_bughunt_130f875.py`: export of a campaign with three incompressible 10 MiB images
  (bundle above 25 MiB) and its re-import; export above the expanded limit refused with 413; import
  above `BUNDLE_LIMIT` refused with 413 before any write. On the old code the first reproduces the
  reported "Compressed bundle exceeds 25 MiB".
- `tests/test_statblock_3b_http.py`: the real upload reader rejects 100 MiB + 1 (was 25 MiB + 1).
- `tests/test_statblock_3b_boundaries.py`: the exact-size import boundary uses `BUNDLE_LIMIT`
  (accepted at exactly 100 MiB, 413 one byte over); the expanded-limit test checks its bundle
  stays below `BUNDLE_LIMIT`. Missed in the first push (CI 48388442755 failed on it).
- `tests/campaign-bundle-export-feedback.test.cjs` (new): download without leaving the page, a 413
  shown as an error, a lost connection reported and cleared by a later successful export.
- e2e `test_campaigns.py` (bundle round trip with `expect_download`) covers the real browser download.

## Evidence

- Local: bundle tests 23 passed; all 635 Node tests passed.
- CI 48388442755 on `29ce80e` failed on the outdated boundary test; CI 48390914091 on `4e7815b`
  green (2,386 Python tests, JavaScript tests, connection audit).
- e2e 20261209T200309Z on `f019ebc`: 137 passed, 0 failed (Chromium and Firefox), including the
  bundle round trip with a real browser download.
- Delivered and verified 2026-12-09.
