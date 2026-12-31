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
| Accounts, sign-in and security | SG-SPEC-010 | [010-accounts-security](docs/spec/010-accounts-security.md) | Reviewed | 2026-12-31 |
| Campaigns, ownership and viewer access | SG-SPEC-020 | [020-campaigns](docs/spec/020-campaigns.md) | Reviewed | 2026-12-31 |
| Battle setups | SG-SPEC-030 | [030-battle-setups](docs/spec/030-battle-setups.md) | Reviewed | 2026-12-31 |
| Characters | SG-SPEC-040 | [040-characters](docs/spec/040-characters.md) | Reviewed | 2026-12-31 |
| Monsters (sources, images, lair) | SG-SPEC-050 | [050-monsters](docs/spec/050-monsters.md) | Reviewed | 2026-12-31 |
| Statblocks and the statblock viewer | SG-SPEC-060 | [060-statblocks](docs/spec/060-statblocks.md) | Reviewed | 2026-12-31 |
| Initiative and battle flow | SG-SPEC-070 | [070-battle-flow](docs/spec/070-battle-flow.md) | Reviewed | 2026-12-31 |
| Battle actions, health and effects | SG-SPEC-080 | [080-battle-actions](docs/spec/080-battle-actions.md) | Reviewed | 2026-12-31 |
| Activity log and exports | SG-SPEC-090 | [090-activity-log](docs/spec/090-activity-log.md) | Reviewed | 2026-12-31 |
| Undo, checkpoints, bundles and backups | SG-SPEC-100 | [100-undo-checkpoints-bundles](docs/spec/100-undo-checkpoints-bundles.md) | Reviewed | 2026-12-31 |
| Client Display | SG-SPEC-110 | [110-client-display](docs/spec/110-client-display.md) | Reviewed | 2026-12-31 |
| Campaign insights and XP | SG-SPEC-120 | [120-campaign-insights](docs/spec/120-campaign-insights.md) | Reviewed | 2026-12-31 |
| Integration API (Looking Glass) | SG-SPEC-130 | [130-integration-api](docs/spec/130-integration-api.md) | Reviewed | 2026-12-31 |
| Admin interface and messages | SG-SPEC-140 | [140-admin-interface](docs/spec/140-admin-interface.md) | Reviewed | 2026-12-31 |
| Deployment, configuration and version | SG-SPEC-150 | [150-deployment](docs/spec/150-deployment.md) | Reviewed | 2026-12-31 |

Status: **Planned** (no file yet), **Draft** (written, not yet reviewed by the user), **Reviewed**.

## Gaps

Found while writing the first version (2026-12-29). The missing and partial tests were added on
2026-12-31 (`tests/test_spec_requirements.py`, `tests/test_spec_units.py`); writing them corrected two
requirements to what Scrying Glass does (SG-SPEC-030-018: links to the campaign's characters and lair
are kept on import; SG-SPEC-040-012: a negative HP in a CSV is stored as 0).

| Gap | Requirements |
|---|---|
| Not in the wiki | SG-SPEC-030-015, 030-016, 030-019, 090-005, 140-002, 140-004, 140-005, 140-006, 140-008 |
