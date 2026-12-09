# 370 - Campaign bundles larger than 25 MiB

[Back to history index](../../HISTORY.md) · [Handover 810](../handover/810-campaign-bundle-size-limit.md)

## Task and status

Bug report by the user, no TODO ID, 2026-12-09: Export campaign bundle showed the raw page
`{"detail": "Compressed bundle exceeds 25 MiB"}` for a campaign with large images.

Fixed 2026-12-09 ([handover 810](../handover/810-campaign-bundle-size-limit.md)): bundle file limit
100 MiB for export and import (images barely compress), and export refusals are shown as an Admin
error instead of a JSON page. Delivered and verified 2026-12-09 (CI 48390914091, e2e
20261209T200309Z: 137 passed).
