# 920 - Campaign insights (SG-TODO-043)

[Back to HANDOVER index](../../HANDOVER.md) · [Task SG-TODO-043](../todo/470-campaign-insights.md) · [910 - Foes defeated and XP](910-foes-defeated-xp.md)

Delivered 2026-12-14 on `features/claude` for SG-TODO-043, after the mock-ups on the design canvas
and the user's decisions of 2026-12-13 (all five views; Admin page from Campaign Setup; sessions are
calendar days; PNG per card; read-only for viewers on the Client portal) and 2026-12-14 (viewer
access to the foes view belongs here).

## Changes

- `python/scrying_glass_campaign_insights.py` (new): `insights()` builds the recap, awards (all
  sessions and per session), party performance (all and per session), an encounter report per setup
  with log entries, and embeds the foes overview of SG-TODO-044. Counting rules are in the module
  docstring and the wiki; `_transitions()` follows each hero's logged state for downed, recovered and
  lost; death saves come from `death-save-failure` rows and the counters in `combat-features` notes.
- `python/scrying_glass_campaign_foes.py`: each defeated foe also carries `defeated_by_id`,
  `defeated_by` and `round` (the entry that began its last dead stretch), used to credit heroes.
- Admin listener: `GET /api/campaigns/{campaign_id}/insights` (serialized, ownership checked like
  the other campaign routes).
- Client listener: `GET /insights` (the same template with `data-portal="client"`) and
  `GET /api/insights/{campaign_id}` (serialized; 401 without a client-listener session; 403 unless
  the campaign is among the user's viewer choices: viewer grant, owner, or superadmin; computed under
  `internal_campaign_access()`).
- `templates/insights.html`, `static/campaign-insights.js` (v2), `static/campaign-insights.css` (v2):
  five tabs (Campaign recap, Session awards, Party performance, Encounter report, Foes and XP), session
  and encounter choices, and **Download PNG** per card. Every card is an SVG built in the browser
  (text via `textContent`); the download draws that SVG on a canvas at twice its size and saves
  `<campaign>-<view>.png`, so the image matches the screen.
- Client Display: **Campaign insights** link in the toolbar for the selected campaign
  (`web_html/client_html.py`, `static/viewer-campaigns.js` and `.css` v2).
- Wiki: Campaign insights (rewritten for five views and counting rules), Client Display, Accounts and
  access (viewers see insights), Campaigns and setups, HTTP API, Home.

Defaults chosen during implementation (not asked; can be changed):

- Every Damage row by a hero on a foe is one hit, so an area attack on three foes counts three hits.
- The hero whose entry began a foe's last dead stretch is credited with the foe and its XP.
- Sharpshooter needs at least 3 attacks; Cursed dice at least 2 misses in a row.
- Encounter key moments: at most 12, with "…and N more".
- The party table shows names only: characters have no class field (the mock-up showed one).
- Viewers see the same data as the owner, including the names of the monsters fought and their XP.

## Follow-up: long names (2026-12-14)

The user's live test showed `Dwayne "the stalk" Johanson` running into the next column of the party
table and under the bar in Hits and misses. Card text is now measured with a canvas in the card's
fonts: the party table's hero column and the Hits and misses label column grow to the longest name
(the table's data columns keep 800 of the 1,104 px), as does Who hit whom's hero column; wrapped
text breaks on measured width; and text that still does not fit (table cells, award winners, tile
values, titles, key moments, legends) ends in "…" with the full text as an SVG tooltip. Legends wrap
to a new line. `campaign-insights.js` v3. Test: `test_long_names_fit` (no overlapping text in a party
table row; a long award name is shortened with its full name in the tooltip); it fails on `e8cfc5e`.

## Tests

- `tests/test_campaign_insights.py` (new, 10): a two-session campaign with real SQLite storage checks
  party rows, recap, awards (all and per session), per-session party, the encounter report (rounds,
  minutes, damage race, key moments, who hit whom), an empty campaign, owner-only Admin access, and
  the Client endpoint for a viewer with access, without access (403) and signed out (401).
- `tests/test_campaign_insights_browser.py` (new, 8, Playwright): the page with that campaign's real
  data: recap texts, tabs and session choice, encounter choice, PNG download (PNG signature, 2400 px
  wide), the Client portal API path and back link, a refusal, an empty campaign, and the toolbar link.
- `tests/campaign-insights.test.cjs`: now only the Campaign Setup button (the page moved to the
  browser test).
- e2e: `test_combat.py::test_campaign_insights_counts_defeated_foes_and_lair_owner` checks the SVG
  cards; new `test_access.py::test_viewer_sees_campaign_insights` (viewer opens the page from the
  display; another campaign's data is refused).

## Evidence

- Local, 2026-12-14: Python suite 2,480 tests, only the 5 known `test_monster_refresh_end_to_end`
  errors (async Playwright Chromium not available locally); all `tests/*.js` and `tests/*.cjs` pass;
  e2e (Chromium only, Firefox not available locally) 80 passed. Each card was checked on a screenshot
  with the test campaign's data; the party table headers then got two lines, chart axes round
  steps, and the section spacing was evened out.
- CI, the user's e2e run and live test pending.
