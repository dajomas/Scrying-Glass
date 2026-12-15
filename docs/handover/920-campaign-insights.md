# 920 - Campaign insights (SG-TODO-043)

[Back to HANDOVER index](../../HANDOVER.md) · [Task SG-TODO-043](../history/470-campaign-insights.md) · [910 - Foes defeated and XP](910-foes-defeated-xp.md)

Delivered 2026-12-14 on `features/claude` for SG-TODO-043, after the mock-ups on the design canvas
and the user's decisions of 2026-12-13 (all five views; sessions are calendar days; PNG per card).

## How it got here

- `e8cfc5e` (2026-12-14) built the five views on a separate page `/insights` (new tab from Campaign
  Setup), with a read-only copy for viewers on the Client portal (`/insights` and
  `/api/insights/{campaign_id}` on the Client listener, toolbar link). `ce71720` fixed long names.
- The user then explained what was meant (2026-12-14): the Admin shows insights **on the Client
  Display**; and decided: full screen until hidden; remove the players' own page and link; any time,
  battle or not; all displays of the campaign; Campaign insights as a **modal** on the Admin page.
  The rework below replaces the separate page and the Client-portal page.

## Changes

- `python/scrying_glass_campaign_insights.py`: `insights()` builds the recap, awards (all sessions
  and per session), party performance (all and per session), an encounter report per setup with log
  entries, and embeds the foes overview of SG-TODO-044. Counting rules are in the module docstring
  and the wiki; `_transitions()` follows each hero's logged state for downed, recovered and lost;
  death saves come from `death-save-failure` rows and the counters in `combat-features` notes.
- `python/scrying_glass_campaign_foes.py`: each defeated foe also carries `defeated_by_id`,
  `defeated_by` and `round` (the entry that began its last dead stretch), used to credit heroes.
- `GET /api/campaigns/{campaign_id}/insights` (serialized, campaign ownership checked) also returns
  `display_insight`, the card shown on the displays.
- Show on display: `python/scrying_glass_campaign_display_insight.py` (new). `POST
  /api/campaigns/{campaign_id}/display-insight` takes the card as a PNG upload (`image`, saved by
  `save_image`, `.png` only) and `title` (one of the five view names); it is stored as the campaign
  attributes `display_insight` (`/media/<32 hex>.png`) and `display_insight_title`. `DELETE` hides it.
  Replacing or hiding deletes the previous image file. `display_state()` adds `display.insight` in
  every round, so live and saved-campaign viewers both get it; `campaigns_payload()` lists it per
  campaign. Campaign bundles leave both attributes out.
- Admin page: `templates/admin/155_campaign_insights_modal.html` (new, `.modal` like the other Admin
  overlays, Escape and × close it and return focus to the button), `static/campaign-insights.js` v4
  (opened by **Campaign insights** for the active campaign; five tabs, session and encounter choices,
  **Show on display**, **Hide on display**, **Download PNG**; every card is an SVG built in the
  browser with text via `textContent`, and both Download and Show use the same PNG at twice the card
  size), `static/campaign-insights.css` v3.
- Client Display: `#displayInsight` overlay in `web_html/client_html.py`, `static/display-insight.js`
  and `.css` (new; only `/media/<32 hex>.png` images are shown, scaled to fit the screen, above
  everything) and one call in `static/client.js` (v4).
- Removed: `templates/insights.html`, the Admin `/insights` route, the Client-listener page and API,
  the toolbar link (`client_html.py`, `viewer-campaigns.js`/`.css` back to their earlier versions),
  `/insights` in the no-store page list, and the Campaign Setup button's new-tab code in
  `campaign-activity-export.js` (v3, back to its SG-TODO-040 content).
- Wiki: Campaign insights, Client Display, Campaigns and setups, HTTP API, Data and storage, Home;
  Accounts and access no longer mentions viewer access to insights.

Defaults chosen during implementation (not asked; can be changed):

- Every Damage row by a hero on a foe is one hit, so an area attack on three foes counts three hits.
- The hero whose entry began a foe's last dead stretch is credited with the foe and its XP.
- Sharpshooter needs at least 3 attacks; Cursed dice at least 2 misses in a row.
- Encounter key moments: at most 12, with "…and N more".
- The party table shows names only: characters have no class field (the mock-up showed one).

## Follow-up: long names (2026-12-14)

The user's live test showed `Dwayne "the stalk" Johanson` running into the next column of the party
table and under the bar in Hits and misses. Card text is now measured with a canvas in the card's
fonts: the party table's hero column and the Hits and misses label column grow to the longest name
(the table's data columns keep 800 of the 1,104 px), as does Who hit whom's hero column; wrapped
text breaks on measured width; and text that still does not fit (table cells, award winners, tile
values, titles, key moments, legends) ends in "…" with the full text as an SVG tooltip. Legends wrap
to a new line. `campaign-insights.js` v3. Test: `test_long_names_fit` (no overlapping text in a party
table row; a long award name is shortened with its full name in the tooltip); it fails on `e8cfc5e`.

## Follow-up: closing hides the card; Party performance charts (2026-12-14)

- The user asked that closing the modal also closes the card on the displays: `close()` now calls
  Hide on display when a card is shown. Escape is handled on the document while the modal is open
  (focus can leave the modal while a card uploads, so a listener on the modal missed it).
- From the user's mock-up rounds: Damage dealt per session and Hits and misses sit side by side, half
  width each, with one legend (hero colours, then Critical hits, Hits, Misses). Hits and misses has one
  unnamed bar per hero with attacks, in the hero's colour: critical hits as vertical stripes at the
  left, then the other hits solid, then the misses cross-hatched; counts on the right as
  "hits (critical) / misses". With one session chosen it is alone at full width. Patterns come from
  one `pattern()` helper with ids `party-<kind>-<n>`. `campaign-insights.js` v7.
- Tests: `test_closing_the_modal_hides_the_card`, `test_party_charts_side_by_side` (one row, right
  half, values, pattern order, legend order, single session), and the e2e display test closes the
  modal with Escape and checks the display.

## Follow-up: the display follows the modal; bars spread (2026-12-15)

- The user removed Show on display and Hide on display: while the modal is open, the card it shows
  is always on the players' displays. `draw()` calls `sync()`, which uploads the card 250 ms after
  the last change (quick clicking sends only the last card); `close()` takes it off; an upload that
  finishes after closing is taken off again. The modal keeps a line saying what the players see.
  `campaign-insights.js` v8; the modal template loses the six buttons.
- Hits and misses bars are spread over the session chart's height (one equal slot per hero, bar
  height 60% of the slot, 10 to 28 px), from mock-ups with 2, 3 and 8 heroes the user approved.
- Tests: `test_the_display_follows_the_modal`, `test_quick_clicks_send_only_the_last_card`,
  `test_closing_the_modal_takes_the_card_off`, `test_closing_during_an_upload_takes_the_late_card_off`;
  the e2e display test opens, switches, closes and reopens the modal. Local evidence: see handover
  930's readability follow-up (same run).

## Follow-up: button in the top bar (2026-12-15)

The user moved **Campaign insights** to the main panel after "Hide character display", with a divider
like the one before End battle. `admin-header-hierarchy.js` (v3) moves `#openCampaignInsights` out of
Campaign Setup into a `.sg-end-action` group at the end of the View panels row of the top bar; the
user then asked that it show on the Campaign tab only, so it is hidden while another tab is active
(`body[data-workflow-view]` rule); the panel strip no longer stretches (`flex: 0 1 auto`, `admin-header-hierarchy.css`
v5), so the button follows the panel buttons. On screens up to 600 px wide it goes into the More
menu instead (a `matchMedia` listener moves it), because next to the panel buttons it left them too
little room (131 px at 375 px) and on a line of its own the top bar grew past the 320 px limit of
`test_admin_header_hierarchy`, whose version pins were updated. Checked on screenshots. The e2e
display test checks it is hidden on Live encounter and Battle preparation and in the top bar on
Campaign; `test_campaign_insights_button_placement` checks the wide and narrow placement.

## Tests

- `tests/test_campaign_insights.py` (18): a two-session campaign with real SQLite storage checks
  party rows, recap, awards (all and per session), per-session party, the encounter report (rounds,
  minutes, damage race, key moments, who hit whom), an empty campaign and owner-only access; Show on
  display stores, replaces (old file deleted) and hides the card, accepts only own PNG uploads, shows
  it on the live display during a battle and to a viewer of a saved campaign, and lists it with the
  campaign; the endpoints (PNG only, displays told) and owner-only hiding.
- `tests/test_campaign_foes.py`: a shown card is not exported in a campaign bundle.
- `tests/test_campaign_insights_browser.py` (11, Playwright): the modal with that campaign's real
  data: recap texts, tabs and session choice, encounter choice, PNG download (2400 px wide), Show on
  display (multipart PNG upload with the file name and title) and Hide on display, close by Escape and
  ×, no active campaign, a refusal, an empty campaign, long names; and the Client Display overlay
  (full screen, only own PNGs, a tall card scaled to fit; the fit check fails on the first CSS).
- `tests/campaign-insights.test.cjs` removed (the button is now covered by the browser test).
- e2e: `test_combat.py::test_campaign_insights_counts_defeated_foes_and_lair_owner` uses the modal;
  `test_access.py::test_admin_shows_campaign_insights_on_the_display` (replaces the viewer-page test):
  the Admin shows the recap card, a viewer's display shows the 2400 px PNG, Hide removes it, and the
  Client listener has no `/insights` page.

## Evidence

- Local, 2026-12-14 (first version `e8cfc5e`): Python 2,480 tests with only the 5 known
  `test_monster_refresh_end_to_end` errors; all JS tests; e2e (Chromium) 80 passed; every card checked
  on a screenshot. CI 49306203312 and, for `ce71720`, 49308995120 green.
- Local, 2026-12-14 (rework): Python suite 2,489 tests, only the 5 known errors; all JS tests pass;
  e2e (Chromium only) 80 passed. The first full run had 4 errors in `test_client_campaign`, which runs
  `display_state()` outside its module: the shown-card check is now inline in that method (with a
  comment pointing to the module's rule) instead of a relative import. The modal and a viewer's
  display were checked on screenshots: the card was first cropped on a 1280x720 display and is now
  scaled to fit (`max-height: 96vh`); the modal was first 700 px wide and now uses up to 78rem.
- e2e 20261214T201400Z by the user: 159 passed, 0 failed, Chromium and Firefox, at `84b10aa`.
- Local, 2026-12-14 (follow-up: closing hides the card, party charts): see handover 930's local
  evidence (same run); the insights browser tests (13) and both insights e2e tests pass.
- CI 49306203312 (`e8cfc5e`), 49308995120 (`ce71720`), 49381451378 (`84b10aa`), 49392518099
  (`51365f2`), 49483937595 (`e02cdbf`), 49503448158 (`eb14a16`, button in the top bar): all green.
- e2e by the user, Chromium and Firefox: 20261214T201400Z 159 passed (`84b10aa`); 20261214T220140Z
  161 passed (after `51365f2`); 20261215T071348Z 160 passed, 1 failed (after `e02cdbf`; the failure was
  the Encounter tools target race, fixed in handover 940); 20261215T090345Z 163 passed (after
  `eb14a16`); 20261215T100143Z 165 passed (`a3d9588`).
- Live-tested by the user 2026-12-15: the card on the players' display follows the modal and goes
  away when it closes; party charts; the button on the Campaign tab.
- Delivered and verified 2026-12-15.
