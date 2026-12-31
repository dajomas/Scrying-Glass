# 140 - Admin interface and messages

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

The Admin page as a whole: workflow tabs and panels, the header, messages (feedback), restoring the
view after a reload, layout and accessibility. The content of each panel is specified in its own area.

## Requirements

### Layout and navigation

**SG-SPEC-140-001** - The Admin must be organised in workflow tabs (Campaign, Preparation, Live encounter) with
panels that can be shown or hidden; panel visibility changes only the layout, never the encounter or the
Client Display.
- Source: Admin usability redesign (SG-TODO-009 series, 2026-11)
- Verified by: `tests/test_admin_workflow_navigation.py`, `tests/test_admin_shell_layout.py`
- Documented in: [Campaigns and setups](../../wiki/Campaigns-and-Setups.md#panes)

**SG-SPEC-140-002** - A reload must keep the workflow tab and open panels (also during a battle, closing
dialogs); a new navigation starts with the default view.
- Source: Admin redesign
- Verified by: e2e `test_reload_keeps_workflow_tab_and_panels`, `test_reload_during_battle_keeps_reopened_panels_and_closes_dialogs`,
  `test_new_navigation_starts_with_default_view`
- Documented in: not yet documented

**SG-SPEC-140-003** - The header must show "Scrying Glass v<version> — Admin", the toggle strip of panels
(scrolling, not wrapping), and on the Campaign tab the Campaign insights button after a divider; up to
600 px wide, overflow goes into a More menu and the header stays at most 320 px high.
- Source: Admin redesign; handovers 940, 990
- Verified by: `tests/test_admin_header_hierarchy.py`, `tests/test_version.py`
- Documented in: [Campaign insights](../../wiki/Campaign-Insights.md), [Home](../../wiki/Home.md)

**SG-SPEC-140-004** - All pages must fit the viewport width without horizontal scrolling at common widths,
including phones.
- Source: SG-TODO-021 (stage 4)
- Verified by: e2e `test_pages_fit_viewport_width`
- Documented in: not yet documented

### Messages

**SG-SPEC-140-005** - Messages must float as an overlay at the top of the screen (semi-transparent, blurred
backdrop, coloured left edge per severity) without moving the page; only Dismiss takes clicks.
- Source: user request 2026-12-14 (handover 930)
- Verified by: e2e `test_messages_float_over_the_top_without_moving_the_page`
- Documented in: not yet documented

**SG-SPEC-140-006** - A pane's success message must clear after 3 seconds, a global success message after 5,
and errors must stay until dismissed; a field error links to its field and clears on Dismiss.
- Source: SG-TODO-009 (feedback migration)
- Verified by: e2e `test_pane_success_clears_after_three_seconds`, `test_global_success_clears_after_five_seconds`,
  `test_errors_stay_until_dismissed`, `test_field_error_link_clears_on_dismiss`, `tests/admin-feedback-controller.test.cjs`
- Documented in: not yet documented

**SG-SPEC-140-007** - A lost connection must show a warning and recover by itself; a failed setup switch must
fail safely and allow a retry; a server restart keeps data and asks to sign in again.
- Source: original behaviour; SG-TODO-021
- Verified by: e2e `test_connection_warning_and_recovery`, `test_setup_switch_fails_safely_and_retries`,
  `test_server_restart_keeps_data_and_requires_sign_in`
- Documented in: [Troubleshooting](../../wiki/Troubleshooting.md)

### Accessibility

**SG-SPEC-140-008** - Dialogs must trap focus, close on Escape and return focus to the control that opened
them.
- Source: SG-TODO-021
- Verified by: e2e `test_dialog_traps_focus_and_returns_it`, `test_campaign_dialog_traps_focus_and_closes_on_escape`,
  `test_campaign_dialog_returns_focus_to_opener`
- Documented in: not yet documented

**SG-SPEC-140-009** - An automated accessibility scan (axe) of the Admin, Client Display, statblock viewer and
sign-in pages must find no violations.
- Source: SG-TODO-021
- Verified by: e2e `test_axe_scan_finds_no_violations`, `test_live_tiles_keyboard_and_axe`
- Documented in: [Testing](../../wiki/Testing.md)

## Deliberately not built

- Push updates to the Admin over WebSockets (the Admin polls; other tabs' changes show after the next
  refresh or reload).
- Per-user layout settings stored on the server (the view is kept per browser).
