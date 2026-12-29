# Scrying Glass specification

What Scrying Glass must do, as numbered, testable requirements per feature area. The other
documents answer other questions:

| Document | Answers |
|---|---|
| **SPEC** (this index and `docs/spec/`) | What must be true: requirements with an ID, their source and how they are verified |
| [Wiki](wiki/Home.md) | How to use it |
| [TODO](TODO.md) | What is still to be done |
| [HISTORY](HISTORY.md), [HANDOVER](HANDOVER.md) | What changed, when and why |

## Conventions

- A requirement's ID is `SG-SPEC-<area>-<number>`, for example `SG-SPEC-030-004`. IDs are never
  reused: a dropped requirement stays, marked **Withdrawn** with the date and the reason.
- **Must** is required; **should** is expected unless there is a stated reason not to.
- Each requirement names its **source** (an SG-TODO item, a handover or "original behaviour"),
  what **verifies** it (tests) and where it is **documented** (wiki). "Not yet verified" marks a
  requirement without a test.
- A change in behaviour adds or updates its requirements in the same commit; a TODO item names the
  requirement IDs it adds or changes.
- Each area file ends with what is **deliberately not built**.

## Areas

| Area | IDs | Detail file | Status | Last reviewed |
|---|---|---|---|---|
| Accounts, sign-in and security | SG-SPEC-010 | [010-accounts-security](docs/spec/010-accounts-security.md) | Draft | 2026-12-29 |
| Campaigns, ownership and viewer access | SG-SPEC-020 | [020-campaigns](docs/spec/020-campaigns.md) | Draft | 2026-12-29 |
| Battle setups | SG-SPEC-030 | [030-battle-setups](docs/spec/030-battle-setups.md) | Draft | 2026-12-29 |
| Characters | SG-SPEC-040 | [040-characters](docs/spec/040-characters.md) | Draft | 2026-12-29 |
| Monsters (sources, images, lair) | SG-SPEC-050 | [050-monsters](docs/spec/050-monsters.md) | Draft | 2026-12-29 |
| Statblocks and the statblock viewer | SG-SPEC-060 | [060-statblocks](docs/spec/060-statblocks.md) | Draft | 2026-12-29 |
| Initiative and battle flow | SG-SPEC-070 | [070-battle-flow](docs/spec/070-battle-flow.md) | Draft | 2026-12-29 |
| Battle actions, health and effects | SG-SPEC-080 | [080-battle-actions](docs/spec/080-battle-actions.md) | Draft | 2026-12-29 |
| Activity log and exports | SG-SPEC-090 | [090-activity-log](docs/spec/090-activity-log.md) | Draft | 2026-12-29 |
| Undo, checkpoints, bundles and backups | SG-SPEC-100 | [100-undo-checkpoints-bundles](docs/spec/100-undo-checkpoints-bundles.md) | Draft | 2026-12-29 |
| Client Display | SG-SPEC-110 | [110-client-display](docs/spec/110-client-display.md) | Draft | 2026-12-29 |
| Campaign insights and XP | SG-SPEC-120 | [120-campaign-insights](docs/spec/120-campaign-insights.md) | Draft | 2026-12-29 |
| Integration API (Looking Glass) | SG-SPEC-130 | [130-integration-api](docs/spec/130-integration-api.md) | Draft | 2026-12-29 |
| Admin interface and messages | SG-SPEC-140 | [140-admin-interface](docs/spec/140-admin-interface.md) | Draft | 2026-12-29 |
| Deployment, configuration and version | SG-SPEC-150 | [150-deployment](docs/spec/150-deployment.md) | Draft | 2026-12-29 |

Status: **Planned** (no file yet), **Draft** (written, not yet reviewed by the user), **Reviewed**.

## Gaps found while writing the first version (2026-12-29)

198 requirements in 15 areas. Some are not (fully) verified by a test, or not described in the wiki:

| Gap | Requirements |
|---|---|
| No test, or only partly | SG-SPEC-010-013, 030-001 (the refusal), 030-005, 030-009 (keeping background files), 030-013 (IDs after a move), 030-015, 030-018 (effect links), 030-019 (effects), 040-012, 090-005, 100-009 (each limit), 100-012, 150-004 |
| Not in the wiki | SG-SPEC-030-015, 030-016, 030-019, 090-005, 140-002, 140-004, 140-005, 140-006, 140-008 |
