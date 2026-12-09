# 800 - User and technical documentation in wiki/

[Back to HANDOVER index](../../HANDOVER.md) · [790 - Roll individual initiative](790-roll-individual-initiative-bulk.md)

User request, no TODO ID, 2026-12-04 on `features/claude`: "Let's rework the Readme and
documentation files. First, please create a wiki directory that will contain all the user- and
technical documentation. Next I want no reference to changes in the Readme and Documentation files
and I want them to describe the current workings of the tool. Leave the docs directory intact and
keep adding to the docs directory in the same way you have been up till now."

Decisions by the user: the old documents stay in `docs/`, frozen; `wiki/` is laid out for the
GitHub Wiki; the README is a short overview.

## Changes

- `wiki/`: 27 pages plus `Home.md` and `_Sidebar.md`, GitHub Wiki style (page links without `.md`,
  e.g. `[Text](Page-Name#anchor)`). User pages: Installation, Configuration, Accounts and access,
  Campaigns and setups, Characters, Monsters, Statblocks, Initiative and turns, Battle actions,
  Health and death saves, Effects and concentration, Lair actions, Client Display, Activity log,
  Undo/checkpoints/bundles, Troubleshooting. Operations: Systemd deployment, Backup and upgrade.
  Technical: Architecture, Data and storage, Security, HTTP API, Combat model, Monster lookup
  providers, Statblock pipeline, Testing. The pages describe the current behaviour only: no task
  IDs, dates or change history. Statements were checked against the code.
- `README.md`: a short overview (what it is, features, quick start, links into `wiki/` and to TODO,
  HISTORY and HANDOVER).
- `DEPLOYMENT.md` moved unchanged to `docs/DEPLOYMENT.md`, so the root holds only the README and the
  process files.
- Frozen and unchanged: `docs/User-Guide.md`, `docs/Technical-Documentation.md`,
  `docs/Systemd-Deployment.md`, `docs/DEPLOYMENT.md`. Older handover and history sections keep
  their links to them.

## Convention from now on

- User and technical documentation changes go into the matching `wiki/` page(s), describing the
  current behaviour without change history. The README is updated only when the overview, quick
  start or wiki page list changes.
- Handover sections, history entries, TODO, HISTORY and HANDOVER continue in `docs/` and the root as
  before; they record the changes.
- See [maintenance rules](040-maintenance-rules.md#documentation-in-wiki---2026-12-04).

## Evidence

- Link check: every wiki link resolves to a wiki page and heading anchor (GitHub slug rules); every
  README link resolves to a file. No tests reference the README or the moved file.
- Documentation only, `[skip ci]`; no code, tests or workflows changed.
