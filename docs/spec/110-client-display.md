# 110 - Client Display

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

The players' view on a screen or TV: what it shows, how it follows the Admin, backgrounds, text size,
the Campaign insights card and the connection. Access rules are in 020 and the projection's privacy in
010 (SG-SPEC-010-012).

## Requirements

**SG-SPEC-110-001** - The Client Display must show monster cards for active monsters that are not dead (down
and stable ones muted; no cards for characters and the lair), the battle strip with the active, visible
participants in battle order and the current turn, public effect names, life state, turn flags, the round
and the background.
- Source: original behaviour
- Verified by: e2e `test_display_shows_campaign_and_active_monsters`, `test_display_battle_order_follows_visibility`
- Documented in: [Client Display](../../wiki/Client-Display.md#what-it-shows)

**SG-SPEC-110-002** - A monster's AC, HP and initiative must be shown only when set to be shown; **Ally**
changes its label; character statistics, private effects, notes, the log and setup names are never shown.
- Source: original behaviour
- Verified by: `tests/test_client_campaign.py`, `tests/test_campaign_viewers.py::test_live_campaign_uses_existing_player_filter`
- Documented in: [Client Display](../../wiki/Client-Display.md#what-it-shows)

**SG-SPEC-110-003** - The display must update live from Admin actions and reconnect by itself after a network
interruption, showing its last screen meanwhile.
- Source: original behaviour
- Verified by: e2e `test_display_live_updates_from_admin_actions`, `tests/test_display_reconnect.js`
- Documented in: [Client Display](../../wiki/Client-Display.md#connection)

**SG-SPEC-110-004** - The Admin must show whether displays are connected and up to date (not whether someone
looks at them); global connection details are not returned to regular admins.
- Source: original behaviour
- Verified by: e2e `test_display_connection_reported_to_admin`, `tests/test_display_connection.py`,
  `tests/test_campaign_display_status.py`
- Documented in: [Client Display](../../wiki/Client-Display.md#connection)

**SG-SPEC-110-005** - **End battle** must hide every creature and the lair; dead or downed creatures stay
hidden until shown again or the next battle starts.
- Source: original behaviour
- Verified by: e2e `test_end_battle_keeps_combatants`
- Documented in: [Client Display](../../wiki/Client-Display.md#what-it-shows)

**SG-SPEC-110-006** - **A−** and **A+** must change the strip's text size by 2 px between 12 and 40 (default
16), kept by the encounter and saved with the setup.
- Source: original behaviour
- Verified by: `tests/admin-viewer-font-feedback.test.cjs`
- Documented in: [Client Display](../../wiki/Client-Display.md#text-size)

**SG-SPEC-110-007** - Background, entry and exit directions, card width and default colours must come from the
configuration unless the setup has its own background; with a campaign background, only that background
is shown while no battle runs.
- Source: original behaviour; SG-TODO-039
- Verified by: e2e `test_campaign_background_outside_battles`, `tests/test_campaign_background.py`
- Documented in: [Client Display](../../wiki/Client-Display.md#background-and-layout)

**SG-SPEC-110-008** - While the Admin has Campaign insights open, the card shown there must fill every Client
Display of that campaign, scaled to fit, follow the Admin's choice of card (also during a battle), and go
away when the Admin closes Campaign insights or closes or reloads the Admin page (also in Firefox).
- Source: SG-TODO-043; user requests 2026-12-14/15 (handovers 930-960)
- Verified by: e2e `test_admin_shows_campaign_insights_on_the_display`, `test_campaign_insights_card_goes_when_the_admin_page_goes`
- Documented in: [Client Display](../../wiki/Client-Display.md#campaign-insights)

**SG-SPEC-110-009** - A client without a grant must see an access message and no campaign data.
- Source: original behaviour
- Verified by: e2e `test_display_without_campaign_access`
- Documented in: [Accounts and access](../../wiki/Accounts-and-Access.md#viewer-access)

**SG-SPEC-110-010** - The top bar must show the name and version ("Scrying Glass v…") at the left.
- Source: user request 2026-12-17 (handover 990)
- Verified by: `tests/test_version.py`
- Documented in: [Home](../../wiki/Home.md)

## Deliberately not built

- Statblocks, character statistics or the log on the Client Display.
- Hiding the relative initiative order (the strip's order still reveals it).
- Protecting uploaded images by session (they are served without a session check).
