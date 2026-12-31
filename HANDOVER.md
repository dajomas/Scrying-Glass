# Scrying Glass handover

This is the index; substantive handover lives in numbered docs/handover sections.

## Index

1. [Scope and current state](docs/handover/010-scope-and-state.md)
2. [CI workflow and test coverage](docs/handover/020-ci-and-tests.md)
   - [Connection-lifetime audit isolation](docs/handover/021-connection-lifetime-audit.md)
   - [Automatic CI evidence publication](docs/handover/025-automatic-ci-publication.md)
3. [Open validation and next steps](docs/handover/030-validation-and-next-steps.md)
4. [Maintaining this handover](docs/handover/040-maintenance-rules.md)
5. [Admin script source split](docs/handover/050-admin-script-split.md)
6. [WebSocket regression fixture repair](docs/handover/060-websocket-regression-fixture.md)
7. [Display-connection fixture repair](docs/handover/070-display-connection-fixture.md)
8. [Monster lookup diagnostics repair](docs/handover/080-monster-lookup-diagnostics.md)
   - [SG-TODO-022.04c.3b array insertion](docs/handover/081-fivetools-array-insertion.md)
   - [SG-TODO-022 Stage A: complete 5e.tools adapter (022.04)](docs/handover/082-fivetools-statblock-stage-a.md) - delivered 2026-11-17 as an archive with `[skip ci]`; CI and acceptance pending; 04e.2 open.
   - [SG-TODO-022 Stage B: Open5e, D&D Beyond and .monster adapters (022.05-07)](docs/handover/083-statblock-stage-b-sources.md) - delivered 2026-11-17 as an archive with `[skip ci]`; CI and acceptance pending.
   - [SG-TODO-022 Stage C1: discovery, preparation and apply APIs (022.08)](docs/handover/084-statblock-stage-c1-import-apis.md) - delivered 2026-11-17 as an archive with `[skip ci]`; C1 read as 022.08 (C2 = 022.09, below); HTTP tests not run locally; CI and acceptance pending.
   - [SG-TODO-022 Stage C2: protected statblock listener and transport (022.09)](docs/handover/085-statblock-stage-c2-listener.md) - delivered 2026-11-17 as an archive with `[skip ci]`; FastAPI/WebSocket tests not run locally; CI and acceptance pending.
   - [SG-TODO-022 Stage D: statblock viewer, keyboard and live sync (022.10-12)](docs/handover/086-statblock-stage-d-viewer.md) - delivered 2026-11-17 as an archive with `[skip ci]`; browser fixture tests pass locally; e2e/axe not run; CI and acceptance pending.
   - [SG-TODO-022 Stage E: Edit Monster and bulk statblock import (022.13-14)](docs/handover/087-statblock-stage-e-import-ui.md) - delivered 2026-11-17 as an archive without `[skip ci]` (last code stage; CI runs); e2e not run locally; acceptance pending.
   - [SG-TODO-022.15 correction round 1: statblock search, Edit dialog and viewer layout](docs/handover/088-statblock-correction-round-1.md) - delivered 2026-11-20 by push (CI runs); gated D&D Beyond results omitted, Edit controls aligned, Show statblock added, viewer layout after D&D Beyond/Open5e; statblock collection on Add Monster/Import and Show statblock in Add Monster added; all accepted by the user 2026-11-20; D&D Beyond habitats separated by commas; e2e suite 137/137 passed 2026-11-21 (022.15 complete).
   - [Statblock preparation workers on Windows (Job Object limits)](docs/handover/089-windows-worker-limits.md) - prepared 2026-11-20: Windows workers bounded by a Job Object instead of prlimit, thread pipe channel; Linux unchanged; Windows worker tests pass on the user's machine and Find statblock and the Add Monster preview work there and on Linux/WSL2 (2026-11-20).
   - [SG-TODO-022 close-out: acceptance and documentation (022.16)](docs/handover/091-statblock-close-out.md) - 2026-11-21: documentation reconciled; SG-TODO-022 accepted by the user and closed; green CI and e2e 137/137; no merge/deployment/release implied.
9. [Stats fallback fixture repair](docs/handover/090-stats-fallback-fixture.md)
10. [TODO tracking initialization](docs/handover/100-todo-tracking.md)
11. [Composed campaign router tests](docs/handover/110-composed-campaign-routers.md)
12. [Pytest module imports and execution](docs/handover/120-pytest-module-imports.md)
13. [Accounts migration fixture repair](docs/handover/130-accounts-migration-fixture.md)
14. [Viewer ownership fixture repairs](docs/handover/140-viewer-ownership-fixtures.md)
15. [Renderer VM window fixture repair](docs/handover/150-renderer-vm-window.md)
16. [Standalone audit and smoke fixtures](docs/handover/160-standalone-audit-and-smoke.md)
17. [Manual reductions restart plan](docs/handover/170-manual-reductions-restart.md)
18. [Attack statistics archive implementation](docs/handover/180-attack-statistics-delivery.md)
19. [Restore statistics readability and affected-only display](docs/handover/190-statistics-restoration-layout.md)
20. [Monster candidate selection](docs/handover/200-monster-candidate-selection.md)
21. [Next from Battle Actions](docs/handover/210-battle-actions-next.md)
22. [Initial Admin input visibility](docs/handover/220-admin-initial-visibility.md)
23. [Configurable 5e.tools source stages](docs/handover/230-fivetools-sources.md)
24. [SQLite storage source split](docs/handover/240-sqlite-storage-split.md)
25. [Single-line monster row controls](docs/handover/250-monster-button-layout.md)
26. [Admin visual foundations](docs/handover/260-admin-visual-foundations.md)
27. [Admin header and action hierarchy](docs/handover/270-admin-header-hierarchy.md)
28. [Consistent Admin panels and forms](docs/handover/280-admin-panel-forms.md)
29. [Add Monsters image previews](docs/handover/290-monster-image-previews.md)
30. [Add Monsters source help text](docs/handover/300-monster-source-help-text.md)
31. [Admin roster presentation](docs/handover/310-admin-rosters.md)
32. [Initiative keyboard navigation](docs/handover/320-initiative-keyboard-navigation.md)
33. [Monster initiative and refresh foundations](docs/handover/330-monster-initiative-foundations.md)
34. [5e.tools initiative correction](docs/handover/335-fivetools-initiative-correction.md)
35. [Combined lookup, Refresh and roster correction](docs/handover/340-combined-monster-lookup.md)
36. [Admin workflow navigation](docs/handover/350-admin-workflow-navigation.md)
37. [Battle Actions combatant statistics](docs/handover/360-battle-actions-combatant-statistics.md)
38. [Focused live encounter workspace](docs/handover/370-live-encounter-workspace.md)
39. [Feedback delivery plan and continuity](docs/handover/380-feedback-delivery-plan.md)
   - [State-load feedback](docs/handover/385-state-load-feedback.md)
40. [Reset-all feedback](docs/handover/390-reset-all-feedback.md)
41. [Individual combatant reset feedback](docs/handover/400-individual-reset-feedback.md)
42. [Global removal fallback feedback](docs/handover/410-global-removal-fallback-feedback.md)
43. [Activity-log clear feedback](docs/handover/420-activity-log-clear-feedback.md)
44. [Viewer font adjustment feedback](docs/handover/430-viewer-font-feedback.md)
45. [Battle-action feedback: 4A.11 bounded close-out](docs/handover/440-battle-action-global-feedback.md)
46. [Join reporting: 4A.12 bounded close-out](docs/handover/450-join-reporting.md)
47. [Global feedback reconciliation: audit history](docs/handover/460-global-feedback-reconciliation.md)
   - [Statistics-open feedback](docs/handover/465-statistics-open-feedback.md)
   - [Campaign-bundle import, composition, retirement and corrections](docs/handover/467-bundle-import-feedback.md)
48. [Global feedback reconciliation: 4A.13 bounded close-out](docs/handover/470-global-feedback-close-out.md)

49. [Stage 2 character Edit feedback](docs/handover/480-character-edit-feedback.md)
50. [Stage 2 monster raw-roll feedback](docs/handover/490-monster-raw-roll-feedback.md)
51. [Stage 2 select-dead feedback](docs/handover/500-select-dead-feedback.md)
52. [Stage 2 bulk Join pane feedback](docs/handover/510-bulk-join-pane-feedback.md)

53. [Stage 1 campaign-operation feedback](docs/handover/520-campaign-operation-feedback.md) - Step 1 accepted/closed 2026-11-12; covering CI 43237771405 attempt 1 for 4f0127b56550cacb821ae2c62cb2057265eaea2a. Historical remaining-Stage-1 notes are superseded by the whole-stage close-out below.
54. [Stage 1 accepted close-out and setup-operation history](docs/handover/530-setup-operation-feedback.md#stage-1-accepted-close-out---2026-11-12) - all agreed campaign/setup/transfer/background work completed and closed, user acceptance 2026-11-12 at 19:45 CET. Final tested revision cc0b67b177772e314b608817f6f51cecc322a065; successful Branch tests 43279736032 attempt 1; evidence 97eedc6da52abcfa94526fee25a3c321f0626844. Historical wider-gate notes are superseded by final close-out 570.
55. [Stage 3 accepted local-feature feedback close-out](docs/handover/540-local-feature-feedback.md#stage-3-accepted-close-out---2026-11-12) - completed/closed for encounter tools, lairs/lair-action dialog, has-lair and selected-campaign viewer access; user accepted 2026-11-12 at 20:48 CET. Tested d17b5885baea02821224d811dffc070d6a7d33a4; successful Branch tests 43291659600 attempt 1; evidence db2daf8a473ebf77ff1626a8709a6a745e45b0b7. Earlier pending notes are superseded.
56. [Stage 4 accepted integration/accessibility close-out](docs/handover/550-integration-accessibility-hardening.md#stage-4-accepted-close-out---2026-11-12) - completed/closed for the agreed compatibility retirement and hardening scope; user accepted 2026-11-12 at 21:49 CET. Tested 535af6f350fdcb0a473d4d43133e0d8ac7c0b50e; successful Branch tests 43302214845 attempt 1; evidence 3bfa218c1ecd0b93c3a7278f88dd811ea4380540. Earlier publication/CI/acceptance-pending notes are superseded.
57. [Deliverable 2 accepted close-out](docs/handover/560-connection-field-feedback.md#deliverable-2-accepted-close-out---2026-11-12) - agreed Admin persistent connection/recovery, polling deduplication and near-field association completed/closed; user accepted 2026-11-12 at 22:43 CET. Tested 8da0657325818c69fc82dc1234995a5146e88ebc; successful Branch tests 43310602854 attempt 1; evidence dbb78d3057a2d38527bd612b948a6566a1a741e3. Historical whole-D1/final-pending notes are superseded by 570.
58. [Final Deliverable 1, 009.7 and overall 009 close-out](docs/handover/570-final-0097-close-out.md) - completed/closed for the agreed scope after final user acceptance 2026-11-12 at 22:58 CET; integrated evidence, unchanged code identity, criterion mapping and limits recorded. No new scope, test run, merge or deployment.
59. [SG-TODO-019 accepted Activity log close-out](docs/handover/580-activity-log-result-details.md#sg-todo-019-accepted-close-out---2026-11-13) - completed/closed for the agreed unit/property/result Details scope; final user acceptance 2026-11-13 at 09:04 CET. Tested 4a1feb47654ea6665862ec44b3f52dc6a27458b8 on features/perplexity; successful Branch tests 43386246710 attempt 1; publication 5b1a0a6270adea9e67ca9ffd1def534b875f1317. Earlier CI/acceptance-pending notes are superseded; evidence limits retained.
60. [Accepted monster source workstream (SG-TODO-016/017)](docs/handover/590-monster-source-workstream.md#stage-3-accepted-close-out---2026-11-13) - all three agreed stages complete; Stage 2/017 remains accepted and closed; Stage 3/016 final user acceptance 2026-11-13 at 13:02 CET. Tested 7e2579efcd3fc2833498edb1bc6e5093612cbc5e; successful Branch tests 43419501886 attempt 1; publication 49822ee7cacfd3bc4e2bd520b98917aef036db2c. Original live samples, fixtures, failures/corrections and verification limits remain linked; no further Stage 3 acceptance request.
61. [Test-suite cleanup (SG-TODO-020)](docs/handover/600-test-suite-cleanup.md) - obsolete pins/oracles and duplicates removed, standalone scripts converted to unittest, composition files consolidated; closed 2026-11-13 after covering CI run 43428109475 succeeded.
62. [Playwright end-to-end suite (SG-TODO-021)](docs/handover/610-playwright-end-to-end-suite.md) - Stage 1: real-server fixtures, access and campaign tests in Chromium and Firefox, `tools/run_e2e.sh`, 2026-11-13 on `features/perplexity-021` (no CI trigger there); user run 58556e4c passed 27/27; Stage 1 accepted and closed 2026-11-13. Stage 2: roster and initiative tests, 2026-11-13; user run 29ff6123 passed 61/61, acceptance pending. Stages 3-4: combat, Client Display, feedback/connection, width, dialog-focus and axe tests, 2026-11-13; local 119 passed + 2 expected failures (known focus finding); user run 180b15c8 (tested 325c685f) passed 119/121 with the same 2 expected failures; Stages 3-4 accepted and SG-TODO-021 closed 2026-11-14 (Stage 2 had no separate acceptance; closed with the task). Stage 4 findings remain open for a follow-up.
63. [Character and Monster Edit modal layout](docs/handover/620-edit-modal-layout.md) - user-reported fix 2026-11-13 on `features/perplexity-021`: required asterisks on the label line, the initiative bonus help text removed, label "Initiative bonus (Leave blank for 0)" (blank now saves 0), and edit fields fit narrow widths; relevant tests passed locally; user e2e run 180b15c8 on 325c685f passed; accepted by the user 2026-11-14 at 19:47 CET.
64. [Keep the Admin view after a reload](docs/handover/630-admin-view-restore.md) - user request 2026-11-14 on `features/perplexity-021`: `static/admin-view-restore.js` restores the workflow tab, panel open/closed state and scroll position after a reload (sessionStorage, per browser tab); dialogs close; new navigations keep the default view. E2E `test_view_restore.py` added; accepted by the user 2026-11-14 at 19:47 CET.
65. [Fixes for the SG-TODO-021 Stage 4 findings](docs/handover/640-e2e-findings-fixes.md) - user request 2026-11-14 on `features/perplexity-021`: focus return after the New campaign dialog (`admin-dialog-accessibility.js` v2); Client Display and Admin go to sign-in after a restart (`client.js` v2, new `admin-session-expiry.js`; sessions stay in memory); axe fixes on login, Client Display and image previews; header tabs and toggles wrap. The e2e axe test now requires zero violations. User e2e run 24802378 passed 127/127. Full local run e601a654: header height over budget (caused by the toggle wrapping; follow-up keeps the toggle strip scrolling and the tabs on one line below 481 px), runner test path after the move to `tools/` (fixed), one background-upload timeout (test fixture decoded the binary upload body as UTF-8; fixed in 6911a78c, user run 15/15 passed). Accepted by the user 2026-11-14 at 19:47 CET.
66. [Choose a monster image from the monster sources](docs/handover/650-monster-source-image.md) - user request 2026-11-14 on `features/perplexity`: new `static/monster-source-image.js` adds "Select image from sources" to Edit monster and to the Monster action dropdown; new authenticated `POST /api/monsters/source-image`; `edit_monster` accepts a signed `image_selection_token`. Handler and browser tests added. Follow-up: Edit button bottom-aligned with the file input and status under it; bulk dialog with one row and one image choice per monster, lookup progress, one cached lookup per species; endpoint takes per-monster `items`; image lookups use `images=true` and keep the providers that answered, with a warning. Accepted by the user 2026-11-14; completed and closed.
67. [Plain message when the ports are already in use](docs/handover/660-port-in-use-message.md) - user request 2026-11-14 on `features/perplexity`: new `python/scrying_glass_port_check.py`; `scrying_glass_server.py` checks both ports before opening the database and exits with a plain message. `tests/test_port_check.py` added. Accepted by the user 2026-11-14; completed and closed.
68. [Implementation group 1: quick wins](docs/handover/670-group-1-quick-wins.md) - SG-TODO-028 to 032, 2026-11-21 on `features/claude`: End battle hides all combatants and lairs (dead or downed stay hidden until the GM shows them or the next battle starts); distinct default monster colour from a 12-colour palette (Add, Import .monster, CSV); HP help folded at the end of Combat statistics; Refresh from source above Remove; Clear selection next to Select all. Completed and closed 2026-11-21.
69. [CI: connection audit as a parallel job](docs/handover/680-ci-parallel-audit.md) - SG-TODO-023 first half, 2026-11-21 on `features/claude`: test-run measurements; the audit rerun of all unittest modules moves to its own `connection-audit` job in parallel with the combined pass (user decision). First run CI 44926301833: green, 7.5 instead of 13.5 minutes.
70. [Optional character HP tracking](docs/handover/690-character-hp-tracking.md) - SG-TODO-024, 2026-11-21 on `features/claude`: Track HP per character (Add, Edit, Bulk); untracked characters keep their stored HP, damage and healing are only logged, life state is set by hand. Completed and closed 2026-11-21.
71. [Max HP increase; current HP follows](docs/handover/700-max-hp-increase.md) - SG-TODO-025 and 026, 2026-11-21 on `features/claude`: Add Max HP increase in Battle Actions (own mechanical effect, removed by Restore statistics); current HP rises with a higher maximum in battle, in the Edit dialogs (maximum only) and on refresh from source; ending a reduction does not heal. Completed and closed 2026-11-21.
72. [Temporary HP in Battle Actions](docs/handover/710-temporary-hp-grant.md) - SG-TODO-027, 2026-11-21 on `features/claude`: Temporary HP (keep higher) and (replace) as target actions; no stacking, not healing, no life-state change at 0 HP; refused for reactions, dead and untracked targets. Completed and closed 2026-11-21 (CI 44937558587, e2e 20261121T184951Z: 137 passed).
73. [5e.tools monster versions](docs/handover/720-fivetools-monster-versions.md) - SG-TODO-033 part 1, 2026-11-22 on `features/claude`: versions prepared like the pinned runtime (oracle: 368 of 368 identical), offered in Find statblock grouped under their base, found by base or own name, usable as original source. Completed and closed 2026-11-22.
74. [5e.tools magic-item variants](docs/handover/730-fivetools-magic-item-variants.md) - SG-TODO-033 part 2, 2026-11-22 on `features/claude`: generic and specific variants built like the pinned runtime (oracle: 230 + 3,513 identical; 90 item copies identical after the item preserve fix); real monsters partial 55 → 1 (the 1 is a missing legendary group). Item type/property text became SG-TODO-034. Completed and closed 2026-11-22 (CI 44964454668, e2e 20261122T073821Z: 137 passed).
75. [Test consolidation](docs/handover/740-test-consolidation.md) - SG-TODO-023 second half, 2026-11-22 on `features/claude`: per-test dispositions for the named paths; one Save As test folded into its overlap (with mutant evidence), one text ban removed (behaviour tests kill all variants), pytest modules kept; CI 45001741568 green (2,371 → 2,369 tests). Completed and closed 2026-11-22; with it the five planned groups are done.
76. [5e.tools item type and property text](docs/handover/750-fivetools-item-enhancement.md) - SG-TODO-034, 2026-11-22 on `features/claude`: item definitions show the property, type and mastery text 5e.tools adds (oracle: 6,706 of 6,706 enhanced items identical); wrappers render in place; real monsters unchanged in completeness, 38 gain the linked tool definitions (largest snapshot 1.03 MB). Completed and closed 2026-11-22 (CI 45018908380, e2e 20261122T160750Z).
77. [Remove the 20,000-byte file splitting](docs/handover/760-remove-file-size-splitting.md) - SG-TODO-035, 2026-11-22 on `features/claude`: `static/admin.js` and `scrying_glass_storage.py` are single files again, Technical Documentation and handover 380 rejoined, the split test runner, CI evidence chunks and size checks removed. Completed and closed 2026-11-22 (CI 45048291349, e2e 20261122T171600Z and 20261122T183509Z).
78. [Colour markers in the Battle Actions menus; Increase Max HP](docs/handover/770-battle-action-colour-menus.md) - user request, no TODO ID, 2026-11-23 on `features/claude`: source and target menus show each combatant's colour dot (custom menu over the native select); the Max HP button is Increase Max HP and its Current HP note is gone; corrections: the list stays visible at the modal edge and while scrolling, untracked characters can be chosen for HP rows (logged only), the Edit Track HP checkbox is aligned. Delivered and verified 2026-11-23 (CI 45221454081, e2e 20261123T165915Z: 137 passed).
79. [Images from all sources for a dropdown monster pick](docs/handover/780-source-pick-images-from-all-sources.md) - user request, no TODO ID, 2026-11-23 on `features/claude`: after a Source/Monster dropdown pick the name is searched in every enabled source and other images are offered in Select monster image; the stats stay from the picked monster. Delivered and verified 2026-11-23 (CI 45248015006, e2e 20261123T193746Z: 137 passed).
80. [Roll individual initiative in the Monsters Bulk list](docs/handover/790-roll-individual-initiative-bulk.md) - user request, no TODO ID, 2026-11-29 on `features/claude`: the Roll monster initiatives button is now the Bulk option Roll individual initiative (d20), above Roll shared initiative, for the selected monsters and without a confirmation. Delivered and verified 2026-11-29 (CI 46246375904, e2e 20261129T091608Z: 137 passed; live-tested by the user).
81. [User and technical documentation in wiki/](docs/handover/800-wiki-documentation.md) - user request, no TODO ID, 2026-12-04 on `features/claude`: all user and technical documentation in `wiki/` (GitHub Wiki layout, current behaviour only), a short README, `DEPLOYMENT.md` moved to `docs/`; the old guides stay frozen in `docs/`. From now on documentation changes go into `wiki/`; handover and history continue as before.
82. [Campaign bundles larger than 25 MiB](docs/handover/810-campaign-bundle-size-limit.md) - bug report, no TODO ID, 2026-12-09 on `features/claude`: Export campaign bundle refused campaigns with more than 25 MiB of images and showed the raw JSON error. Bundle file limit 100 MiB for export and import; export errors appear in the Admin feedback. Delivered and verified 2026-12-09 (CI 48390914091, e2e 20261209T200309Z: 137 passed).
83. [Campaign monster list and Markdown export](docs/handover/820-campaign-monster-list-export.md) - user request, no TODO ID, 2026-12-10 on `features/claude`: Campaign Setup buttons List campaign monsters (room, name, species, HP, AC, Show statblock per monster) and Export monsters (Markdown) with the statblocks; rooms are the battle setups. Delivered and verified 2026-12-10 (CI 48639154403, e2e 20261210T202507Z: 141 passed; live-tested by the user).
84. [Miss in Battle actions](docs/handover/830-miss-action.md) - SG-TODO-038, 2026-12-13 on `features/claude`: Miss in the Action menu of target and reaction rows, log-only. Delivered and verified 2026-12-13 (CI 49133390102; e2e 20261213T191301Z: 151 passed, 20261213T204819Z: 153 passed).
85. [Previous turn](docs/handover/840-previous-turn.md) - SG-TODO-036, 2026-12-13 on `features/claude`: Previous between Start battle and Next and in Battle actions; steps back in the current order, lowers the round at the start, leaves effects unchanged. Delivered and verified 2026-12-13 (CI 49136297986; e2e 20261213T191301Z: 151 passed, 20261213T204819Z: 153 passed).
86. [Undo an applied Battle actions row](docs/handover/850-undo-applied-row.md) - SG-TODO-037, 2026-12-13 on `features/claude`: an Undo button per applied row; refused unless the target is exactly as the row left it; undone rows stay locked. Delivered and verified 2026-12-13 (CI 49138754583; e2e 20261213T191301Z: 151 passed, 20261213T204819Z: 153 passed).
87. [Campaign background when no battle is running](docs/handover/860-campaign-idle-background.md) - SG-TODO-039, 2026-12-13 on `features/claude`: colour, CSS value or image per campaign, shown alone on the Client Display before Start battle and after End battle; stored as a campaign attribute (no schema change); in bundles. Delivered and verified 2026-12-13 (CI 49148968740, 49160629496; e2e 20261213T191301Z: 151 passed, 20261213T204819Z: 153 passed).
88. [Export all activity logs of a campaign](docs/handover/870-campaign-activity-export.md) - SG-TODO-040, 2026-12-13 on `features/claude`: CSV and JSON buttons in Campaign Setup; one file with a Setup column, grouped per setup. Delivered and verified 2026-12-13 (CI 49148968740; e2e 20261213T191301Z: 151 passed, 20261213T204819Z: 153 passed).
89. [Confirm before discarding unapplied Battle actions input](docs/handover/880-battle-actions-discard-confirmation.md) - user request, no TODO ID, 2026-12-13 on `features/claude`: Close, Next and Previous in Battle actions ask before discarding unapplied rows or start-of-turn values. Delivered and verified 2026-12-13 (CI 49156818237; e2e 20261213T204819Z: 153 passed).
90. [Critical hits and the battle round in the activity log](docs/handover/890-log-critical-hits-and-rounds.md) - SG-TODO-041 and SG-TODO-042, 2026-12-13 on `features/claude`: critical damage rows marked, every entry during a battle has its round, turn changes logged as entries. Follow-up: UTF-8 byte-order mark in the activity-log CSV exports so Excel shows the arrow. Delivered and verified 2026-12-14 (CI 49171874751, 49233824380; e2e 20261214T063325Z and 20261214T080358Z: 155 passed; live-tested by the user).
91. [run_e2e.sh pushes to the checked-out branch](docs/handover/900-run-e2e-current-branch.md) - user request, no TODO ID, 2026-12-14 on `features/claude`: `E2E_BRANCH` removed; the results go to the current branch; detached HEAD and a branch missing on the remote are refused. Delivered and verified 2026-12-14 (first run with it: e2e 20261214T092200Z, results pushed to `features/claude`).
92. [Foes defeated and XP](docs/handover/910-foes-defeated-xp.md) - SG-TODO-044, 2026-12-14 on `features/claude`: Campaign insights page with its first view (foes defeated per kind of creature, total and per session, whole party; XP from the statblocks' Challenge line); lair **Belongs to** a monster for lair XP. Follow-up: space and dot thousands separators in XP. Delivered and verified 2026-12-14 (CI 49252053241, 49296501489; e2e 20261214T092200Z: 157 passed; live-tested by the user). Viewer access stays with SG-TODO-043.
93. [Campaign insights](docs/handover/920-campaign-insights.md) - SG-TODO-043, 2026-12-14 on `features/claude`: a modal on the Admin page with five views (campaign recap, session awards, party performance, encounter report, foes and XP) as SVG cards; Download PNG, and Show on display puts the card full screen on every Client Display of the campaign until hidden. Delivered and verified 2026-12-15 (CI green; e2e 20261215T100143Z: 165 passed, Chromium and Firefox; live-tested by the user).
94. [Temporary messages as an overlay](docs/handover/930-message-overlay.md) - user request, no TODO ID, 2026-12-14 on `features/claude`: Admin messages float over the top of the screen (50% background) instead of taking space in the page; same timing and Dismiss; clicks pass through. Delivered and verified 2026-12-15 (CI green; e2e 20261215T100143Z: 165 passed, Chromium and Firefox; live-tested by the user).
95. [Encounter tools keep the chosen target](docs/handover/940-encounter-tools-target-race.md) - user request, no TODO ID, 2026-12-15 on `features/claude`: a target chosen just before or during a refresh is no longer moved to the current turn by that refresh (the flaky `test_damage_preview_with_temporary_hp`). Delivered and verified 2026-12-15 (CI green; e2e 20261215T100143Z: 165 passed, Chromium and Firefox; live-tested by the user).
96. [Join Battle right after typing the initiative](docs/handover/950-join-after-typing-initiative.md) - user report, no TODO ID, 2026-12-15 on `features/claude`: Join Battle clicked while the initiative field still had focus now waits for the save and joins, for characters and monsters. Delivered and verified 2026-12-15 (CI green; e2e 20261215T100143Z: 165 passed, Chromium and Firefox; live-tested by the user).
97. [Insights card off when the Admin page closes](docs/handover/960-insights-card-off-when-admin-leaves.md) - user request, no TODO ID, 2026-12-15 on `features/claude`: closing or reloading the Admin page takes a Campaign insights card off the players' displays (Firefox via `navigator.sendBeacon`, `a615c61`). Verified: CI 49550299996, e2e 20261215T133310Z 167 passed, live tests passed.
98. [Integration API for Looking Glass](docs/handover/970-integration-api.md) - SG-TODO-045, 2026-12-15 on `features/claude`: campaign tokens (Campaign Setup), `/api/integration/v1/` (whoami, campaign, create setup, monsters, checkpoints, battle history, event feed), Fled/Captured on Leave battle, Turned on Set ally, captured and turned foes earn XP. Verified: CI 49850116191, e2e 20261216T164623Z 171 passed, live tests passed. Closed.
99. [Battle setup display names](docs/handover/980-setup-display-names.md) - SG-TODO-046, 2026-12-16 on `features/claude`: a setup keeps its name as typed for the Admin; its setup name (slug) stays the key for URLs, bundles and Looking Glass. Verified: CI 49909826037, e2e 20261217T173809Z 173 passed, live test passed. Closed.
100. [Version number 3.0.0](docs/handover/990-version-number.md) - user request 2026-12-17 on `features/claude`: "Scrying Glass v3.0.0" at the top left of the Admin, Client Display, statblock viewer and sign-in page; minor for features, patch for fixes, major only on the user's word. Verified: CI 50127747794, e2e 20261217T185241Z 173 passed, live test passed. Closed.
101. [Release script tools/merge.sh](docs/handover/1000-release-script.md) - user request 2026-12-24 on `features/claude`: the user's release script adapted to Scrying Glass (bare `<version>` tags, Scrying Glass names, docs-only releases without a new tag, forced tag fetch for `latest`, explicit origin branches); tested in a throwaway repository.
102. [SPEC and the tests it was missing](docs/handover/1010-spec-and-gap-tests.md) - user requests 2026-12-29/31 on `features/claude`: `SPEC.md` with 198 requirements in 15 areas (reviewed), and tests for every requirement that had none (`tests/test_spec_requirements.py`, `tests/test_spec_units.py`). CI pending.

<a id="current-state---2026-11-11"></a>
<a id="current-state---2026-11-12"></a>

## Current state - 2026-11-13

Whole Deliverable 1 and Deliverable 2, SG-TODO-009.7 and parent SG-TODO-009 are
completed and closed following the final 22:58 CET user acceptance/close-out request
on 2026-11-12. 009.1-009.6, Stages 1-4, global units 4A.1-4A.13 and coordinated
previously accepted scopes remain closed. [570 final evidence/limits](docs/handover/570-final-0097-close-out.md)
is the current authority over dated whole-deliverable/final-review-pending notes in
earlier records; their evidence, failure histories and limitations remain historical.
Do not request their acceptance again or treat deferred optional work as a blocker.

The final 009.7 integrated application revision 8da0657325818c69fc82dc1234995a5146e88ebc
is covered by successful Branch tests 43310602854 attempt 1; publication
 dbb78d3057a2d38527bd612b948a6566a1a741e3. That earlier review confirmed main Python
1,583 tests OK and pytest 43 passes plus selected feedback/integration/browser
results. These are historical 009 counts, not SG-TODO-019 CI counts. Original
runtime/test/workflow identity and review limits remain under 570.

SG-TODO-019 is completed and closed on features/perplexity after final acceptance
2026-11-13 at 09:04 CET. Tested 4a1feb47654ea6665862ec44b3f52dc6a27458b8 has green
Branch tests 43386246710 attempt 1, evidence 5b1a0a6270adea9e67ca9ffd1def534b875f1317.
[580](docs/handover/580-activity-log-result-details.md#sg-todo-019-accepted-close-out---2026-11-13)
retains coverage and limits; its pending notes are superseded and no acceptance
request remains. Local counts are not relabelled hosted CI.

SG-TODO-016 is now completed and closed after explicit final user acceptance at
13:02 CET on 2026-11-13. Its source/catalog/dropdown implementation
7e2579efcd3fc2833498edb1bc6e5093612cbc5e has successful covering Branch tests
43419501886 attempt 1; publication 49822ee7cacfd3bc4e2bd520b98917aef036db2c.
[590](docs/handover/590-monster-source-workstream.md#stage-3-accepted-close-out---2026-11-13)
supersedes Stage 3 CI/acceptance-pending notes and retains the agreed D&D Beyond
exclusion, sampled live-catalog observations and fixture limits. SG-TODO-017 Stage 2
was already accepted/closed, tested e5227f423f21cb1d4ed6aa9ac59e40cbd6207f86 with
green run 43416936427 attempt 1; it is not reopened. The agreed three-stage 016/017
workstream is complete; no further feature acceptance request remains for it.

No agreed 009.7/009, SG-TODO-019 or SG-TODO-016/017 implementation/acceptance action
remains. The deferred post-009 test-suite cleanup was requested on 2026-11-13 and is
completed and closed as SG-TODO-020 ([600](docs/handover/600-test-suite-cleanup.md)). SG-TODO-021 (Playwright end-to-end suite) is completed and closed 2026-11-14 ([610](docs/handover/610-playwright-end-to-end-suite.md)); the fixes for its Stage 4 findings ([640](docs/handover/640-e2e-findings-fixes.md)), the Edit modal layout fix ([620](docs/handover/620-edit-modal-layout.md)) and keeping the Admin view after a reload ([630](docs/handover/630-admin-view-restore.md)) are delivered and were accepted by the user 2026-11-14 at 19:47 CET. Choosing a monster image from the monster sources ([650](docs/handover/650-monster-source-image.md)) was accepted by the user 2026-11-14 and is completed and closed. The plain port-in-use message ([660](docs/handover/660-port-in-use-message.md)) was accepted by the user 2026-11-14 and is completed and closed. Existing 115 order is unchanged. No new owner/deadline, scope,
merge/deployment/release operation or blanket future-write approval.

This SG-TODO-016 close-out changes documentation only and uses [skip ci]. No
application, tests, assets, templates, pins or workflows change; no fresh tests or
separate dispatch. Earlier index detail is preserved in the
[pre-016-close-out index](https://github.com/dajomas/Scrying-Glass/blob/49822ee7cacfd3bc4e2bd520b98917aef036db2c/HANDOVER.md).
Existing section order, links and old anchors remain.

## Maintenance

Update relevant numbered sections, preserve capitalization/ordering and links;
update this index when adding/renaming/reordering/removing sections. Follow
[maintenance rules](docs/handover/040-maintenance-rules.md) and live instructions;
never expand this index into a monolithic handover.
