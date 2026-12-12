# 420 - Campaign background when no battle is running

[Back to TODO index](../../TODO.md)

## Task and status

SG-TODO-039 - proposed 2026-12-12 by the user: "In the Campaign definition, add an option to upload
a background image that is shown when no battle is in progress". Open; not started.

## Current state

- The Client Display background comes from the configuration, unless the active setup has its own
  background (colour, CSS value or uploaded image; Apply previews, Save stores it with the setup).
- Campaigns have a name and description only; there is no campaign-level image.

## Scope

- In the campaign definition (Campaign Setup), upload, preview, replace and remove a campaign
  background image.
- The Client Display shows that image when no battle is in progress, and the usual background
  (setup or configuration) while a battle runs.
- The image is included in campaign bundles and backups like setup backgrounds, and follows the
  same upload limits and type checks.

## To decide before implementation

- "No battle in progress": before Start battle and after End battle only, or also when the
  encounter has no active participants?
- Should the idle screen show anything else (campaign name, monster cards of the setup) or only the
  image?
- Image only, or also a colour or CSS value like setup backgrounds?

## Acceptance criteria

- Upload, replace and remove work for the campaign owner; other admins and clients cannot change it.
- The display switches between the campaign image and the battle background at Start battle and End
  battle without a reload, also after reconnecting.
- Storage, bundle and display tests; e2e coverage in Chromium and Firefox.
- Wiki updated (Campaigns and setups, Client Display, Data and storage, HTTP API).
