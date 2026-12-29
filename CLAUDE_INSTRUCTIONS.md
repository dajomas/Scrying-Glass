# Claude project instructions — Scrying Glass

Standing instructions the user gave Claude for work on this repository. Read
this file together with `PERPLEXITY_INSTRUCTIONS.md` before planning or
preparing changes. Where the two differ, the instructions below take
precedence for Claude's work. New generic instructions from the user are added
here, dated.

## Specification - 2026-12-29

`SPEC.md` indexes the requirements per feature area in `docs/spec/NNN-<area>.md`
(`SG-SPEC-<area>-<number>`; each with source, tests and wiki page; never reused, withdrawn ones stay
marked **Withdrawn**). A change in behaviour adds or updates its requirements in the same commit, and
a TODO item names the requirement IDs it adds or changes. Areas are written one at a time; an area
is **Draft** until the user has reviewed it.

## Version number - 2026-12-17

Scrying Glass shows its version next to its name in the Admin, the Client Display, the statblock
viewer and the sign-in page (`python/scrying_glass_version.py`, `VERSION`). It started at 3.0.0.
Every code commit that changes what Scrying Glass does raises it: the minor number for a feature or
a behaviour change (3.0.0 → 3.1.0), the patch number for a fix only (3.1.0 → 3.1.1). The major
number changes only when the user says so. Documentation-only and test-only commits keep it. Name
the new version in the commit message, the handover and the report to the user.

## Pushing without approval - 2026-12-15

This replaces the approval step of the 2026-11-20 delivery instructions below
(and of section 8 of `PERPLEXITY_INSTRUCTIONS.md`), as in the Looking Glass
project: Claude pushes to `features/claude` without asking first, once the
local checks pass. Everything else stays: `git fetch` and fast-forward onto CI
publish and e2e results commits before pushing, `[skip ci]` on
documentation-only commits, CI on code commits, and the user handles merges.
After each push Claude tells the user the commit, what changed and the CI
result, and suggests e2e and live tests after code changes; recording their
results in the docs is pushed the same way.

## Commit messages - 2026-12-10

Commit messages end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
and never contain a `Claude-Session:` line.

## Repository and branch - 2026-11-17

- Repository: `dajomas/Scrying-Glass`.
- Claude's working branch: `features/claude-statblock`, started from
  `features/perplexity-statblock` (commit `1e78d75`).
- Before planning, read `PERPLEXITY_INSTRUCTIONS.md`, `HANDOVER.md`,
  `TODO.md` and the linked `docs/handover/` and `docs/todo/` sections needed to
  decide which TODO items are open and ready.
- Follow `PERPLEXITY_INSTRUCTIONS.md`, except where this file says otherwise.

## Branch - 2026-11-21

Until the user says otherwise, Claude works on and pushes to the branch
`features/claude` (created by the user from the merged `features/claude-statblock`
work). The rest of the 2026-11-20 delivery instructions below is unchanged.

## Delivery - 2026-11-20

This replaces the 2026-11-17 delivery instructions below:

- Claude delivers by pushing to GitHub.
- For now, Claude pushes to the branch `features/claude-statblock` (superseded
  by the branch instruction of 2026-11-21: `features/claude`).
- When Claude pushes to GitHub, no zip archive and no `Patch/` folder are
  provided.
- The approval workflow in section 8 of `PERPLEXITY_INSTRUCTIONS.md` stays in
  force: before every push, Claude shows the exact files, content and commit
  message, and pushes only after the user approves them. (Superseded
  2026-12-15: Claude pushes without asking; see above.)

## Delivery - 2026-11-17 (superseded 2026-11-20)

Superseded by the 2026-11-20 delivery instructions above. Until the user said
otherwise, this replaced delivery by GitHub push:

- Claude does not push to GitHub.
- For every implementation, Claude provides a zip archive with all new and
  changed files at their repository-relative paths.
- Claude writes the Git commit message to a file in the `Patch/`
  subdirectory whose name ends in `COMMIT_MESSAGE.txt`.
- `Patch/` is excluded from Git by `.gitignore`; it is delivery material only.
- The archive contains the new and changed files only, not the complete
  handover and TODO folders that section 6 of `PERPLEXITY_INSTRUCTIONS.md`
  describes.

## SG-TODO-022 staged delivery - 2026-11-17

The user agreed to deliver the rest of SG-TODO-022 in five larger stages,
each a single zip, with CI/e2e results reviewed by the user before the next
stage builds on it:

| Stage | Scope |
|---|---|
| A | All of 022.04: complete 5e.tools adapter, reference collection and normalization |
| B | 022.05-022.07: Open5e, D&D Beyond and `.monster` adapters |
| C | 022.08-022.09: discover/prepare/apply APIs and the protected 3200 listener |
| D | 022.10-022.12: viewer tiles, statblocks, keyboard/accessibility, live sync |
| E | 022.13-022.14: individual and bulk import in the Admin |

022.15 (integrated verification) and 022.16 (user acceptance) follow as the
final correction round.

## Commit messages - 2026-11-17

- Add `[skip ci]` to every commit message for SG-TODO-022 deliveries until the
  very last code delivery. The last code delivery omits it so CI runs.
- Documentation-only commits always carry `[skip ci]`
  (`PERPLEXITY_INSTRUCTIONS.md` section 5).

## Recording instructions - 2026-11-17

Save any and all generic instructions the user gives Claude in this file.

## Stage B decisions - 2026-11-17

- Offer Open5e records from every document, including other game systems such as
  Advanced 5th Edition, labelled with their document and game system.
- The Open5e adapter may make one extra cached request per document for its
  licence and publisher.
- Add user-supplied example files (such as `.monster` files) to `monsters_examples/`.

## Stage D decisions - 2026-11-17

- Automatic original-source statblock loading runs only while a permitted statblock viewer
  is connected, and only for monsters in the battle.
- When the monster species changes and a new statblock is chosen from any valid source,
  the new statblock is shown. When only the species changes and the statblock stays, the
  new species is substituted in the saved statblock (shown through species placeholders).
  A discarded automatic load is retried from the same retained tracker source.
