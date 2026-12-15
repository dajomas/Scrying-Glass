# 470 - Campaign insights from the activity logs

[Back to history index](../../HISTORY.md)

## Task and status

SG-TODO-043 - proposed 2026-12-13 by the user, after the mock-ups on the design canvas
"Scrying Glass campaign insights mock-ups" (campaign recap card, session awards, party performance,
encounter report): shareable reports built from a campaign's activity logs. The user's input: "The
critical hit checkmark and the Miss action should be assumed used so reporting should be done on
them"; per-round charts once the log has a round (SG-TODO-042). Decisions taken 2026-12-13.
Completed 2026-12-15 ([handover 920](../handover/920-campaign-insights.md)): `e8cfc5e`, `ce71720`,
`84b10aa`, `51365f2`, `e02cdbf`, `eb14a16` (CI green each); e2e 20261214T201400Z (159 passed),
20261214T220140Z (161), 20261215T090345Z (163) and 20261215T100143Z (165), Chromium and Firefox;
live-tested by the user 2026-12-15.

## Scope (from the mock-ups)

- Party performance per hero: damage dealt and taken, healing given, hit rate (damage rows as hits,
  Miss rows as misses), critical hits (SG-TODO-041), foes defeated, times downed, death saves;
  damage per session.
- Encounter report per setup: totals both ways, a damage race by round (SG-TODO-042), key moments
  from life-state changes and death saves, who hit whom.
- Campaign recap card and session awards as shareable images.
- Foes defeated and XP (SG-TODO-044) as the fifth view.

## Decisions (2026-12-13)

Answered by the user:

- All five mocked-up views are wanted: campaign recap card, session awards, party performance,
  encounter report, and foes defeated and XP ([SG-TODO-044](../history/480-foes-defeated-xp.md), done).
- They live on a new Admin page, Campaign insights, opened from Campaign Setup for the campaign's
  owner (superadmins too). Changed 2026-12-14: a modal on the Admin page instead of a separate page.
- Sessions are the calendar days of the entries: all entries on one day are one session.
- Sharing: each card can be downloaded as a PNG image, and players with viewer access to the
  campaign see the same views read-only on the Client portal, with the same downloads. Changed
  2026-12-14: the Admin shows a card on the Client Display instead: full screen until hidden, at any
  time (battle or not), on every display of the campaign; players get no insights page of their own.
- Critical hits and misses are reported as recorded (the DM is assumed to use the Critical hit
  checkbox and the Miss action); per-round charts use the logged round (SG-TODO-042).

## Progress

SG-TODO-044 (2026-12-14) created the page `/insights?campaign=<id>` with its first view, Foes
defeated and XP, opened by **Campaign insights** in Campaign Setup ([handover 910](../handover/910-foes-defeated-xp.md)).
SG-TODO-043 (2026-12-14) added the other four views and PNG downloads. After the first version the
user clarified (2026-12-14): Campaign insights is a modal on the Admin page, and the Admin shows a card
full screen on every Client Display of the campaign until hidden (battle or not); players get no
insights page of their own ([handover 920](../handover/920-campaign-insights.md)).

## Depends on

SG-TODO-041 and SG-TODO-042 for critical hits and rounds; SG-TODO-044 for the fifth view.
