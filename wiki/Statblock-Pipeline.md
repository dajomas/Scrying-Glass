# Statblock pipeline

## Overview

`StatblockService` (`scrying_glass_statblock_service.py`, created at start-up) combines discovery,
preparation, apply, automatic loading from a monster's original source, collection after Add monster
and Import .monster, and the Add monster preview.

1. **Discovery** finds candidates per monster and reports per provider whether its search was
   complete.
2. **Preparation** turns a candidate (or an uploaded `.monster` file) into a validated statblock
   snapshot, in a job.
3. **Apply** stores prepared snapshots for monsters, atomically and idempotently.

Snapshots (version 1) are stored per monster with setups and the encounter (schema 9), travel in
campaign bundles (bundle version 2) and are never part of the player projection. Name, species, AC,
HP and initiative bonus are always shown from the live tracker, never from the snapshot.

## Workers and jobs

Preparation runs in a bounded job scheduler and in isolated worker processes
(`scrying_glass_statblock_worker.py`, `scrying_glass_fivetools_preparation_worker.py`) started with
the same interpreter. On Linux, util-linux `prlimit` limits each worker's address space, file size and
CPU time and disables core dumps; on Windows a Job Object limits its memory (`scrying_glass_worker_windows.py`, using the base interpreter behind a virtual
environment). Where the limits cannot be enforced, preparation fails with "not available on this
platform". Workers run outside the operation lock.

Outbound requests go through one shared fetcher with an allowlist of provider hosts, a cache, a
concurrency limit per provider and a cool-down after failures.

## 5e.tools preparation

The 5e.tools statblocks are prepared by a Python port of the 5e.tools runtime (`fivetools_*`
modules): `_copy` inheritance with its modifications, versions, references to spells, items,
conditions and other definitions, generated magic-item variants and the item text 5e.tools adds from
type, properties and mastery. Parts that cannot be resolved make the snapshot **partial** with a list of
what is missing. `tools/fivetools_oracle` compares the port with the pinned 5e.tools JavaScript
runtime (copies, versions and items).

D&D Beyond, Open5e and Tetra-cube `.monster` statblocks have their own converters
(`dndbeyond_statblock`, `open5e_statblock`, `tetracube_statblock`).

## API contract

The write routes are on the Admin listener; the statblock listener is read-only.

- Only a signed-in regular admin who owns the active campaign is accepted (others get 403). Writes are
  same-origin, and every response is `no-store`.
- Errors are `{code, message, items: [{monster_id, code, message}], retry_at?}` with status 401, 403,
  404, 409, 410, 413, 422, 429 or 504.
- Candidate, job and selection IDs are opaque, kept in memory and bound to the session, user, campaign,
  encounter token, target monster, species and the monster's source identity. Logout, a role or
  ownership change or a restart invalidates them.
- Apply takes `{operation_id, campaign_id, encounter_token, items: [{monster_id,
  expected_statblock_revision, selection_id}]}` (at most 50 items and 1 MiB) and changes everything or
  nothing. Repeating the same operation returns the recorded result; different content under the same
  operation ID is 409.
- Discover accepts an optional `species` (Edit monster sends the species in the form; candidates stay
  bound to the saved species and source).
- Edit monster accepts `statblock_selection_id`, `statblock_operation_id`,
  `statblock_expected_revision` and `expected_values` (the previous values of the explicitly edited
  fields) and saves the statblock with the edit.
- Add monster and Import .monster collect a statblock in the background. A collected statblock that
  would replace a different one, or belongs to a monster edited meanwhile, waits for
  `GET /api/statblocks/collected` and a decision via `POST /api/statblocks/collected/{id}`.
- `POST /api/statblocks/preview` prepares the statblock of an Add monster selection without saving it.

## Statblock viewer

The listener has its own cookie; only regular admins can sign in, and every page, read and WebSocket
frame is checked against the active campaign. WebSocket frames: `state` (the projection without
statblock content), `heartbeat` and `revoked` (then close code 1008); the page sends `resync` and
`ping`. The page (`static/statblocks.js`, `statblocks-render.js`) renders tiles and one open statblock
as DOM text only. Tile statuses include automatic loading (`loading`, `unavailable`, `error` with a
`status_detail`).

## Limits

`statblocks.limits` in the configuration sets the discovery, preparation and apply limits; all keys
are optional positive integers and unknown keys are refused at start-up. The defaults:

| Key | Default |
|---|---|
| `inheritance_steps` | 16 |
| `modification_operations` | 1,024 |
| `reference_steps` | 16 |
| `supporting_definitions` | 256 |
| `intermediate_creature_bytes` | 8 MiB |
| `preparation_seconds` | 10 |
| `supporting_reference_bytes` | 16 MiB |
| `snapshot_bytes` | 2 MiB |
| `content_nodes` | 16,384 |
| `content_depth` | 16 |
| `text_value_bytes` | 64 KiB |
| `response_bytes` | 10 MiB |
| `active_jobs` | 2 |
| `queued_jobs` | 16 |
| `outbound_requests` | 4 |
| `provider_requests` | 2 |
| `worker_memory_bytes` | 256 MiB |
| `cache_entries` | 64 |
| `cache_bytes` | 64 MiB |
| `cache_seconds` | 3,600 |
| `failure_cooldown_seconds` | 30 |
| `selection_seconds` | 600 |
| `prepared_snapshots` | 200 |
| `prepared_bytes` | 128 MiB |
| `session_selection_references` | 200 |
| `selection_references` | 1,000 |

Lowered limits apply to new preparations only.
