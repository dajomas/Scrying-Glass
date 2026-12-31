# 120 - Campaign insights and XP

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

Reports built from the activity logs of a campaign's setups: the five views, their counting rules,
foes defeated and XP, PNG downloads and showing a card to the players. The players' side of the card is
in 110 (SG-SPEC-110-008).

## Requirements

### Access and presentation

**SG-SPEC-120-001** - **Campaign insights** must open, for the active campaign, in a modal on the Admin page;
only the owner (and superadmins) can open it. The button sits at the end of the View panels row after a
divider, in the More menu up to 600 px wide, and only on the Campaign tab.
- Source: SG-TODO-043; user requests 2026-12-15 (handover 940)
- Verified by: e2e `test_campaign_insights_button_placement`, `tests/test_admin_header_hierarchy.py`
- Documented in: [Campaign insights](../../wiki/Campaign-Insights.md)

**SG-SPEC-120-002** - The modal must have five views (Campaign recap, Session awards, Party performance,
Encounter report, Foes defeated and XP), say which card the players see, and download the card as
`<campaign>-<view>.png` at twice its size.
- Source: SG-TODO-043
- Verified by: `tests/test_campaign_insights_browser.py`
- Documented in: [Campaign insights](../../wiki/Campaign-Insights.md)

**SG-SPEC-120-003** - Cards must be built from text only (no HTML from data), widen columns for long names and
shorten names that still do not fit with "…" (full name on hover); setup names are shown as display names.
- Source: SG-TODO-043; user report 2026-12-14 (long names); SG-TODO-046
- Verified by: `tests/test_campaign_insights_browser.py`
- Documented in: [Campaign insights](../../wiki/Campaign-Insights.md)

### Counting rules

**SG-SPEC-120-004** - Heroes must be the campaign's characters, everything else the foes' side; sessions are
calendar days in the server's time zone; a hero's Damage row on a foe is a hit, a Miss row a miss, a
Damage row with Critical hit a critical hit; damage dealt, taken and healing given are the amounts as
entered.
- Source: SG-TODO-043
- Verified by: `tests/test_campaign_insights.py`
- Documented in: [Campaign insights](../../wiki/Campaign-Insights.md#counting-rules)

**SG-SPEC-120-005** - Times downed must count a hero's logged change from standing to down; a hero is lost
when the last logged state is dead; rounds come from the log.
- Source: SG-TODO-043
- Verified by: `tests/test_campaign_insights.py`
- Documented in: [Campaign insights](../../wiki/Campaign-Insights.md#counting-rules)

**SG-SPEC-120-006** - Session awards must show Heaviest blow, Field medic, Sharpshooter (at least 3 attacks)
and Cursed dice (at least 2 misses in a row), with "Nobody yet" for an award nobody earned.
- Source: SG-TODO-043
- Verified by: `tests/test_campaign_insights.py`
- Documented in: [Campaign insights](../../wiki/Campaign-Insights.md#session-awards)

**SG-SPEC-120-007** - Party performance must show a row per hero and, side by side with one legend, Damage
dealt per session (all sessions only) and Hits and misses (critical hits striped, other hits solid, misses
cross-hatched, spread over the same height).
- Source: SG-TODO-043; user mock-up decisions 2026-12-14
- Verified by: `tests/test_campaign_insights_browser.py`
- Documented in: [Campaign insights](../../wiki/Campaign-Insights.md#party-performance)

**SG-SPEC-120-008** - The encounter report must show duration (rounds and minutes), damage dealt and taken,
foes defeated with XP and the last foe, heroes downed, the damage race by round, at most 12 key moments,
and who hit whom (six kinds of foe, the rest as Others).
- Source: SG-TODO-043
- Verified by: `tests/test_campaign_insights.py`
- Documented in: [Campaign insights](../../wiki/Campaign-Insights.md#encounter-report)

### Foes defeated and XP

**SG-SPEC-120-009** - A foe must count as defeated when its encounter's log records it dead and its last
logged state is dead (and, while still in its encounter, it is dead there now); undone kills and revived
foes do not count; each creature counts once; a foe removed after dying counts under its logged name with
unknown XP; characters and the lair never count.
- Source: SG-TODO-044
- Verified by: `tests/test_campaign_foes.py`
- Documented in: [Campaign insights](../../wiki/Campaign-Insights.md#foes-defeated-and-xp)

**SG-SPEC-120-010** - A foe not killed must count when its latest **captured** or **turned** entry stands (a
turned foe only while still an ally); the Foes defeated tile says how many were captured or turned.
- Source: SG-TODO-045 (user decision: overcoming earns XP)
- Verified by: `tests/test_integration_api.py::BattleHistoryTests::test_killed_and_captured_foes_clear_the_room`,
  `::test_turned_foes_count_as_overcome_and_allies_are_not_foes`
- Documented in: [Campaign insights](../../wiki/Campaign-Insights.md#foes-defeated-and-xp)

**SG-SPEC-120-011** - XP must come from the statblock's Challenge line (5e.tools, Open5e, D&D Beyond), or the
standard table for a challenge rating without XP (also Tetra-cube files); thousands may be separated by a
comma, dot or space. The lair XP counts instead when the encounter's lair belongs to the monster and the
Challenge line has a lair XP. XP is shown with thousands separators.
- Source: SG-TODO-044; user requests 2026-12-12/13
- Verified by: `tests/test_campaign_foes.py`
- Documented in: [Campaign insights](../../wiki/Campaign-Insights.md#foes-defeated-and-xp)

**SG-SPEC-120-012** - The hero who dealt the defeating blow must be credited with the foe and its XP.
- Source: SG-TODO-043, SG-TODO-044
- Verified by: `tests/test_campaign_insights.py`
- Documented in: [Campaign insights](../../wiki/Campaign-Insights.md#counting-rules)

## Deliberately not built

- A players' insights page (players only see the card the Admin shows).
- XP per hero for level-up tracking; XP is a party total.
- Guessing XP for foes without a statblock or challenge rating ("XP unknown").
