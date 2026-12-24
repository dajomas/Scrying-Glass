# 990 - Version number 3.0.0

[Back to handover index](../../HANDOVER.md)

## Request

User request 2026-12-17: show a version number next to the name Scrying Glass at the top left of all
three views, starting at 3.0.0; raise it with every change; raise the major number only when the
user says so. (No TODO ID: a user request without one.)

## Delivered

- `python/scrying_glass_version.py`: `VERSION = '3.0.0'` and `brand()` filling `{{SG_VERSION}}`.
- Shown as "Scrying Glass v3.0.0" (the version smaller and muted, class `sg-version` in
  `glass-theme.css` v2): Admin header ("Scrying Glass v3.0.0 — Admin"), a new brand at the left of
  the Client Display toolbar, the statblock viewer ("Scrying Glass v3.0.0 — Statblocks") and the
  sign-in page.
- The integration API's `whoami` adds `server_version`.
- Rule in CLAUDE_INSTRUCTIONS.md ("Version number"): minor for a feature or behaviour change, patch
  for a fix only, major only on the user's word; documentation- and test-only commits keep it.
- Wiki: Home, Backup and upgrade, Integration API.
- `tests/test_version.py`.

## Verification

- Local, 2026-12-17: full Python suite only the 5 known `test_monster_refresh_end_to_end` errors; all JS
  tests pass; e2e (Chromium) 87 passed.
- CI 50127747794 (`1d2f3fb`) success; the user's e2e run 20261217T185241Z: 173 passed, 0 failed
  (Chromium and Firefox); the user's live test (the version in all three views) passed. Closed.

## Later versions

- 3.1.0 (2026-12-24, user request): bumped on `features/claude` for the release with the
  release script (`tools/merge.sh`, handover 1000).
