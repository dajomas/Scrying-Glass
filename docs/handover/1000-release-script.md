# 1000 - Release script tools/merge.sh

[Back to handover index](../../HANDOVER.md)

## Request

User request 2026-12-24: check the user's `tools/merge.sh` (from Looking Glass) for Scrying Glass:
run `tools/cleanup.sh`, tag the version on `features/claude` and push it, merge `features/claude`
into `features/development` and that into `main` (both with `[skip ci]` merge messages), push both,
and move the `latest` tag to `main`.

## Changes to the script

- Tag and `latest` messages said "Looking Glass"; now "Scrying Glass".
- Tags are `v<version>` (`v3.0.0`), as in the proposed tag list for `main`.
- A release without a version bump: allowed when only documentation, tests or test results changed
  since the version's tag (no new tag; the version rule in CLAUDE_INSTRUCTIONS.md); stopped, with the
  changed files listed, when anything else changed.
- `git fetch --tags --force`: `latest` moves with every release, so a local copy can be stale and a
  plain fetch would refuse it.
- `features/development` and `main` are checked out from `origin` explicitly when they are not local
  yet; `git checkout <branch>` alone fails when two remotes have that branch.

## Verification

Run in a throwaway repository with a bare remote (2026-12-24): first release with a second remote
present (tag `v3.0.0`, merges, `latest` on `main`); a docs-only release (no tag, `latest` moved); a code
change without a bump (stopped at the checks, nothing changed); a bump to 3.1.0 after another clone
moved `latest` (released, `v3.1.0`). The cleanup step's "did not match any files" lines for missing
result folders are harmless.
