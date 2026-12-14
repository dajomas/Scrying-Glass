# 910 - Foes defeated and XP (SG-TODO-044)

[Back to HANDOVER index](../../HANDOVER.md) · [Task SG-TODO-044](../history/480-foes-defeated-xp.md) · [900 - run_e2e.sh current branch](900-run-e2e-current-branch.md)

Delivered 2026-12-14 on `features/claude` for SG-TODO-044 ("An overview and summary of monsters
killed and their XP (if known from the statsblock) (Total, not per PC)"), with the user's decisions
of 2026-12-13: a creature counts once; lair XP only when the lair belongs to the monster; the
overview is the fifth view of Campaign insights (SG-TODO-043), whole party only.

## Changes

- `python/scrying_glass_campaign_foes.py` (new): `challenge()` reads CR, XP and lair XP from the
  Challenge fact of a statblock snapshot (`XP 450`, `450 XP`, `or 7,200 in lair`; a CR without XP
  uses the 5e XP table); `foes()` finds the defeated monsters of every encounter of a campaign
  (saved setups; the live encounter when the campaign is active, with the unsaved encounter first);
  `overview()` groups them per kind of creature and per session.
- Defeat rule: the last state the encounter's log records for the creature is dead, and, while it
  is still in its encounter, it is dead there now. Undone kills (row Undo logs `row-undone` with the
  target alive; general Undo restores the creature) and creatures revived and left alive do not
  count. The defeat time is the start of the last dead stretch; the session is its calendar day in
  the server's local time. A monster removed after it died counts with its logged name and unknown
  XP. Character ids (encounter lists and the campaign roster) and `lair-` ids are skipped.
- Kinds group by species (or name), source, CR, XP each and whether it is lair XP; unknown XP last.
- Lair owner: `owner_id` on `POST /api/lairs` and `PATCH /api/lairs/{ident}` sets `owns_lair: true`
  on that monster of the encounter and removes it from the others (422 for anything that is not a
  monster of the encounter); removing the lair clears it. Stored as a monster attribute, so no
  schema change; it travels with the monster in setups, bundles and recovery snapshots.
- `GET /api/campaigns/{campaign_id}/foes-defeated` (serialized, campaign ownership checked like the
  activity exports).
- Page `GET /insights?campaign=<id>` (`templates/insights.html`, `static/campaign-insights.js`,
  `static/campaign-insights.css`; admin session, no-store): the first view of Campaign insights,
  Foes defeated and XP. SG-TODO-043 adds the other four views, PNG downloads and viewer access.
- Campaign Setup: **Campaign insights** opens that page for the active campaign in a new tab
  (`static/campaign-activity-export.js` v2). Lair pane: **Belongs to** select (`static/lairs.js` v4,
  `static/lairs.css` v2).
- Wiki: new Campaign insights page (sidebar, Home); Lair actions (Belongs to); Campaigns and setups;
  HTTP API; Data and storage (`owns_lair`).

## Follow-up: thousands separators (2026-12-14)

The user asked for a monster with lair XP; the 2024 Adult Red Dragon line is printed on some sites
as `CR 17 (XP 18 000, or 20 000 in Lair; PB +6)`. `challenge()` read only commas as thousands
separators, so `18 000` would have become 18. It now accepts a comma, dot, space, no-break space or
narrow no-break space between groups of three digits. `test_thousands_separators` covers these and
the Roll20-style `62,000, or 75,000 in lair XP` (lair XP read, normal XP from the table).

## Tests

- `tests/test_campaign_foes.py` (new, 18): Challenge-line parsing (both XP formats, D&D Beyond `CR`
  prefix, lair XP, the table, unknown, owned facts ignored); defeated foes with real SQLite storage
  (counted once, undone/revived not counted, lair XP only for the owner, removed monster, character
  and lair skipped, live encounter, another campaign separate); the overview totals, groups and
  sessions; owner-only access (403 for another user's campaign); the lair owner set, kept, cleared,
  validated and cleared on removal.
- `tests/campaign-insights.test.cjs` (new): rendering of totals, rows and session bars; empty,
  refused and missing-campaign states; the Campaign Setup button opens the page of the active campaign.
- `LairOwnerBundleTests`: `owns_lair` survives a campaign bundle export and import.
- e2e `test_combat.py::test_campaign_insights_counts_defeated_foes_and_lair_owner`: lair owner via
  the API shown in the Lair pane select; a killed monster on the insights page opened from Campaign
  Setup.

## Evidence

- Local, 2026-12-14: Python suite 2,460 tests, only the 5 known `test_monster_refresh_end_to_end`
  errors (async Playwright Chromium not available locally); all `tests/*.js` and `tests/*.cjs` pass;
  e2e (Chromium only, Firefox not available locally) 79 passed. The page was checked on a
  screenshot (one killed monster without a statblock); the XP-from column was then left-aligned.
- CI 49252053241 on `983456f` green; CI 49296501489 on `2c89e40` (thousands separators) green.
- e2e 20261214T092200Z: 157 passed, 0 failed, Chromium and Firefox, at `846d84d` (the CI results
  commit after `983456f`). The separator fix `2c89e40` only touches the XP parser and its unit tests;
  no e2e run on it.
- Live-tested by the user 2026-12-14: the 2024 Adult Red Dragon shows 18,000 XP, and 20,000 (lair)
  when the lair belongs to it; an undone monster death is removed from the list.
- Delivered and verified 2026-12-14. Viewer access to this view on the Client portal is part of
  SG-TODO-043 (user decision 2026-12-14).
