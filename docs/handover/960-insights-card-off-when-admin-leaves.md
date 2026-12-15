# 960 - Insights card off when the Admin page closes

[Back to HANDOVER index](../../HANDOVER.md) · [950 - Join Battle right after typing the initiative](950-join-after-typing-initiative.md) · [920 - Campaign insights](920-campaign-insights.md)

User request, no TODO ID, 2026-12-15 on `features/claude`, after SG-TODO-043 was closed. I pointed out
that a card stayed on the players' displays when the Admin page was closed or reloaded with Campaign
insights open; of three options the user chose: "Take the card off when the Admin page is closed or
reloaded".

## Change

- `static/campaign-insights.js` (v9): on `pagehide` (fired on closing and on reloading) the page sends
  `DELETE /api/campaigns/{campaign_id}/display-insight` with `keepalive: true`, so it completes after
  the page is gone, when a card is shown or the modal is open; a pending upload is cancelled. Nothing
  is sent when no card is shown. A page restored from the back/forward cache with the modal open
  shows its card again (`pageshow` with `persisted`).
- Wiki: Campaign insights and Client Display.

## Follow-up: Firefox (2026-12-15)

The user's e2e run 20261215T124107Z (166 passed, 1 failed, at `58214f1`, after `f8c2307`) failed the new
test in Firefox only: a reload took the card off, closing the tab did not; Firefox dropped the keepalive
fetch when the tab closed. `leavePage()` now sends `navigator.sendBeacon` (made for requests while a
page closes; POST only) to the new route `POST /api/campaigns/{campaign_id}/display-insight/hide`, the
same owner-checked handler as the DELETE; the keepalive DELETE is the fallback when the beacon is not
accepted. `campaign-insights.js` v10. Tests: `test_beacon_route_hides_like_delete`; the browser test
now expects the beacon. Firefox is not available locally, so the user's next e2e run is the check.

## Tests

- e2e `test_access.py::test_campaign_insights_card_goes_when_the_admin_page_goes`: the Admin opens
  Campaign insights, the viewer sees the card; reloading the Admin page removes it; opening again and
  closing the Admin page removes it. Fails on the previous `campaign-insights.js`.
- `tests/test_campaign_insights_browser.py`: `pagehide` sends the DELETE; without a card nothing is
  sent. (The stub cannot intercept a request sent during a real unload; the e2e test covers that.)

## Evidence

- Local, 2026-12-15: all `tests/*.js` and `tests/*.cjs` pass; Python suite 2,495 tests with only the
  5 known `test_monster_refresh_end_to_end` errors; e2e (Chromium only) 84 passed.
- Verified: `f8c2307` CI 49536579656 success; the user's three live tests passed (2026-12-15). The Firefox
  fix `a615c61` CI 49550299996 success; the user's e2e run 20261215T133310Z at `40be34d`: 167 passed,
  0 failed (Chromium and Firefox). Closed.
