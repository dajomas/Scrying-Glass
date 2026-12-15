# 930 - Temporary messages as an overlay

[Back to HANDOVER index](../../HANDOVER.md) · [920 - Campaign insights](920-campaign-insights.md)

User request, no TODO ID, 2026-12-14 on `features/claude`: "The way temporary messages are displayed
changes the position of the page below the message, then when the message disappears, the page parts
below the message move up. This causes clicks in the wrong places. Can you change the message system
to not display the message on the page but as an 50% opaque overlay at the top of the screen that is
displayed for the same duration as the current message block, including the dismiss button."

## Behaviour

- Every Admin feedback region (`.sg-feedback-region`: the global `#message`, the pane notices and the
  regions inside dialogs) is shown, while it holds a message, as a fixed overlay at the top centre of
  the screen: background `rgb(12 17 30 / 50%)` with a light blur behind it, white text with a shadow.
  It takes no space in the page, so nothing moves when a message appears or disappears.
- Timing and Dismiss are unchanged: the feedback controller still clears successes after 3 seconds
  (pane) or 5 seconds (global) and keeps errors until Dismiss.
- `static/admin-feedback-overlay.js` (new) stacks regions that show a message at the same time, in
  page order, 8 px apart, and re-stacks on changes and resizes.
- Clicks on a message reach the page below (`pointer-events: none`), except on Dismiss.
- The empty-background check in Campaign Setup wrote its message straight into the region, so it had
  no Dismiss and never cleared; it now goes through the feedback controller as an error
  (`campaign-idle-background.js` v2).
- `admin-feedback.css` v3.

## Follow-up: readability (2026-12-15)

White page text behind a message showed through as a grey smear (user screenshot). From four
mock-ups the user chose D: the 50% background stays, the page behind is blurred and dimmed
(`backdrop-filter: blur(8px) brightness(.45) saturate(.6)`), and each message gets a 4 px coloured
left edge: green success, amber warning, red error, blue otherwise (`admin-feedback.css` v4). The
e2e overlay test checks the red edge and the dimming.

## Tests

- e2e `test_feedback.py::test_messages_float_over_the_top_without_moving_the_page`: a global and a
  pane message at once; the page below does not move; the regions are fixed with the 50% background and
  no pointer events; they stack without overlap; a click on the message text reaches the page; Dismiss
  works. The existing timing tests (3 s, 5 s, errors until dismissed) still pass.
- `tests/test_admin_shell_layout.py`: two tests pinned the old in-page message (header grows, message
  below the button bar); they now check the overlay: fixed at the top after scrolling, header and
  scroll area unchanged, a long message wraps within a 390 px screen.

## Evidence

- Local, 2026-12-14: Python suite 2,491 tests, only the 5 known `test_monster_refresh_end_to_end`
  errors; all JS tests pass; e2e (Chromium only) 80 passed, 1 failed: `test_damage_preview_with_temporary_hp`,
  an older race (the Encounter tools target falls back from Orc to Borin before Set temporary HP;
  it also failed on `a480478`) that passes when run alone; reported to the user, not changed here.
- CI 49392518099 (`51365f2`) and 49483937595 (`e02cdbf`, option D) green; e2e 20261214T220140Z (161
  passed), 20261215T090345Z (163) and 20261215T100143Z (165), Chromium and Firefox; live-tested by the
  user 2026-12-15. Delivered and verified 2026-12-15.
