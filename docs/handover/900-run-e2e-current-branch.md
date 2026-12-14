# 900 - run_e2e.sh pushes to the checked-out branch

[Back to HANDOVER index](../../HANDOVER.md) · [890 - Critical hits and the battle round in the activity log](890-log-critical-hits-and-rounds.md)

User request, no TODO ID, 2026-12-14 on `features/claude`: "update the run_e2e.sh script to
simple use the current branch and don't expect a specific branch".

## Behaviour

- `tools/run_e2e.sh` pushes the results commit to the branch that is checked out. `E2E_BRANCH`
  and the `features/perplexity-021` default are gone; `E2E_REMOTE` stays.
- Before the run (push mode only) it stops with a message when no branch is checked out
  (detached HEAD), when the branch does not exist on the remote, when the index has staged
  changes or when the branch is behind the remote. `--no-push` skips these checks.

## Tests

- `tests/test_run_e2e_push.py`: three new tests take the branch check from the script and run it
  in throwaway repositories: any branch name is used, a branch missing on the remote and a
  detached HEAD are refused. The existing push-loop tests are unchanged.

## Evidence

- Local, 2026-12-14: `bash -n tools/run_e2e.sh` OK; `tests.test_run_e2e_push` 6 tests pass. The
  full script was not run here (it installs packages, and network installs are off in this
  workspace).
- No CI run (pushed as `2e19241` with `[skip ci]` at the user's request); the new tests ran in CI
  with the next code commit, `983456f` (CI 49252053241, green).
- The user's next run, e2e 20261214T092200Z, pushed its results commit `306a31c` to the checked-out
  branch `features/claude` without `E2E_BRANCH`.
- Delivered and verified 2026-12-14.
