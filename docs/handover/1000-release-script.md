# 1000 - Release script tools/merge.sh

[Back to handover index](../../HANDOVER.md)

## Request

User request 2026-12-24: check the user's `tools/merge.sh` (from Looking Glass) for Scrying Glass:
run `tools/cleanup.sh`, tag the version on `features/claude` and push it, merge `features/claude`
into `features/development` and that into `main` (both with `[skip ci]` merge messages), push both,
and move the `latest` tag to `main`.

## Changes to the script

- Tag and `latest` messages said "Looking Glass"; now "Scrying Glass".
- Tags are the bare version (`3.0.0`, no "v"), as the user tagged `main`.
- A release without a version bump: allowed when only documentation, tests or test results changed
  since the version's tag (no new tag; the version rule in CLAUDE_INSTRUCTIONS.md); stopped, with the
  changed files listed, when anything else changed.
- `git fetch --tags --force`: `latest` moves with every release, so a local copy can be stale and a
  plain fetch would refuse it.
- `features/development` and `main` are checked out from `origin` explicitly when they are not local
  yet; `git checkout <branch>` alone fails when two remotes have that branch.

## Verification

Run in a throwaway repository with a bare remote (2026-12-24): first release with a second remote
present (tag `3.0.0`, merges, `latest` on `main`); a docs-only release (no tag, `latest` moved); a code
change without a bump (stopped at the checks, nothing changed); a bump to 3.1.0 after another clone
moved `latest` (released, `3.1.0`). The cleanup step's "did not match any files" lines for missing
result folders are harmless.

## Tags on main (2026-12-24)

The user's first run tagged `3.1.0` on `features/claude`. Version tags belong on `main`: the script
now merges first and tags the `main` merge commit (`latest` still moves to `main`). The user re-tags
with the commands from the chat: every version tag removed and set again on the `main` commits (the
1.x points are direct commits on `main` from before it received merges; `3.1.0` is `e1e5da29ca`).
Tested again in a throwaway repository: a release tags the `main` merge commit, a docs-only release adds
no tag, and a code change without a bump stops at the checks.
