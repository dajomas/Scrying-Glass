# 430 - Export all activity logs of a campaign

[Back to history index](../../HISTORY.md)

## Task and status

SG-TODO-040 - proposed 2026-12-12 by the user: "In the Campaign section add a button to export all
activity logs of the campaign in one go". Completed 2026-12-13 ([handover 870](../handover/870-campaign-activity-export.md)): `cf7bf4b`; CI 49148968740; e2e 20261213T191301Z (151 passed at `e4b5a37`, the CI results commit after `cf7bf4b`) and e2e 20261213T204819Z (153 passed at `36e833e`, after `8a7b815`), Chromium and Firefox.

## Current state

- The activity log belongs to the running encounter and the saved setup it came from. It can be
  exported as JSON or CSV (the CSV guards formula-like text) and cleared, one setup at a time.

## Scope

- A button in Campaign Setup that exports the activity logs of every setup of the active campaign
  (and of an encounter not saved as a setup) in one download, each entry labelled with its setup.

## Decisions (2026-12-13)

Answered by the user:

- Two buttons, CSV and JSON, each giving one combined file with a Setup column; entries grouped per
  setup (in setup-name order, an unsaved encounter first), chronological within a setup.

## Acceptance criteria

- Only the campaign owner can export; the active setup's log is read live.
- The CSV keeps the existing formula guard; the export is refused with a readable message in the
  Campaign Setup notification.
- Server and JavaScript tests, e2e coverage in Chromium and Firefox.
- Wiki updated (Activity log, Campaigns and setups, HTTP API).
