# 420 - Campaign background when no battle is running

[Back to TODO index](../../TODO.md)

## Task and status

SG-TODO-039 - proposed 2026-12-12 by the user: "In the Campaign definition, add an option to upload
a background image that is shown when no battle is in progress". Implemented 2026-12-13 ([handover 860](../handover/860-campaign-idle-background.md)); open until CI, e2e
and the user's live test confirm it.

## Current state

- The Client Display background comes from the configuration, unless the active setup has its own
  background (colour, CSS value or uploaded image; Apply previews, Save stores it with the setup).
- Campaigns have a name and description only; there is no campaign-level image.

## Scope

- In the campaign definition (Campaign Setup), set, preview, replace and remove a campaign
  background: a colour, a CSS value or an uploaded image.
- The Client Display shows it when no battle is in progress, and the usual background (setup or
  configuration) while a battle runs.
- An uploaded image is included in campaign bundles and backups like setup backgrounds, and follows
  the same upload limits and type checks.

## Decisions (2026-12-13)

Answered by the user:

- The campaign background is shown when no battle is in progress: before Start battle and after
  End battle. While a battle runs (also with no active participants) the usual background is shown.
- The idle screen shows only the background: no monster cards, battle strip or campaign name.
- The campaign background offers the same choices as a setup background: a colour, a CSS value or
  an uploaded image, with preview.

## Acceptance criteria

- Set, preview, replace and remove work for the campaign owner; other admins and clients cannot change it.
- The display switches between the campaign image and the battle background at Start battle and End
  battle without a reload, also after reconnecting.
- Storage, bundle and display tests; e2e coverage in Chromium and Firefox.
- Wiki updated (Campaigns and setups, Client Display, Data and storage, HTTP API).
