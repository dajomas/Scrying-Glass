# Testing

## Test dependencies

`requirements-test.txt` adds `httpx2`, Playwright and pytest to the runtime requirements; the test
environment needs Python 3.11 or newer (CI uses 3.14). The JavaScript tests need Node (CI uses 22),
and the browser tests need Playwright's Chromium:

```bash
python -m pip install -r requirements-test.txt
python -m playwright install chromium
```

## Running the tests

Run everything from the repository root with the root and `tests/` on `PYTHONPATH`:

```bash
export PYTHONPATH="$PWD:$PWD/tests"
python -m unittest discover -s tests -p 'test_*.py'     # Python suite, including browser fixtures
python -m pytest -q tests/test_battle_reactions.py      # pytest modules
node --test tests/battle-action-apply.test.cjs           # one JavaScript test file
python tests/audit_connection_lifetime.py               # SQLite connection audit
```

- **Python tests** (`tests/test_*.py`) cover the storage, rules, services and HTTP handlers. Some run
  handlers directly or with substitutes instead of real HTTP authentication.
- **Browser fixtures** load the real Admin, Client or statblock pages in Playwright Chromium with
  intercepted HTTP, and check layout, keyboard behaviour and accessibility.
- **JavaScript tests** (`tests/*.test.cjs`, `*.test.js`) run parts of the front-end scripts in a Node
  VM with a mocked DOM. Tests that need part of `static/admin.js` take the lines between two marker
  lines through `tests/admin-source.cjs` (and `tests/admin_source.py` for Python); a marker must occur
  once and start a line.
- **The connection audit** runs each test module and reports SQLite connections that were not
  closed explicitly.

`tools/runlocaltests.sh` runs the same groups as CI on the committed HEAD in a disposable checkout
(`--suite all|syntax|python|pytest|javascript|standalone`, `--no-publish` to keep the results local).

## End-to-end tests

The Playwright suite in `e2e/` runs against a real local server in Chromium and Firefox. It covers
sign-in and access, campaigns and setups, rosters and initiative, combat, the Client Display,
feedback and connection handling, screen widths, dialog focus, axe accessibility scans (zero
violations required), keeping the Admin view after a reload, and the statblock import and viewer
pages. The lookup providers are switched off there; statblock rendering is covered by browser
fixtures.

```bash
tools/run_e2e.sh            # run, then commit and push the results
tools/run_e2e.sh --no-push  # run only
```

`run_e2e.sh` creates `.venv-e2e` with `e2e/requirements.txt`, checks on dnf-based systems (Rocky,
AlmaLinux, RHEL, Fedora) that the required system packages are installed and prints the `dnf install`
command for missing ones, and checks that both browsers start. It prints one line per test
(`Now running test ###/###: <description> [browser] ... SUCCESS|FAILED|XFAIL`) and writes the results to
`e2e-results/<timestamp>/` (`summary.md`, `junit.xml`, `report.html` and `pytest.log`), keeping only the
latest folder. It
then commits that folder with `[skip ci]` and pushes it to the branch that is checked out, on
`E2E_REMOTE` (default `origin`). Pushing needs a checked-out branch that exists on the remote and is
not behind it. When another commit reached the branch
during the run, it rebases the results commit and pushes again, up to three times; it stops and keeps
the commit locally when the new commits touch `e2e-results/` or the rebase fails.

Other settings: `E2E_VENV`, `E2E_HEADED=1` (show the browsers) and `E2E_SKIP_DEPS_CHECK=1`. The
end-to-end suite is not part of CI.

## Continuous integration

**Branch tests** (`.github/workflows/tests.yml`) runs on pushes to the feature branches it lists and on
manual dispatch; a commit message with `[skip ci]` skips it. Its `tests` job provisions Chromium,
checks Python syntax and the server import, runs the Python suite, the pytest modules, the JavaScript
tests and the standalone browser checks; its `connection-audit` job runs the connection audit.

**Publish CI results** (`.github/workflows/publish-ci-results.yml`) runs after Branch tests completes
and commits the run's logs and artifacts to the branch as `ci-results-<run>-attempt-<n>/` with a
`[skip ci]` commit. It runs `tools/publish_ci_results.sh` from the `main` branch.
`tools/getworkflow.sh` downloads the same evidence for a given run by hand.

## Other checks

- `deployment/check.py --runtime`: the installation preflight (see [Installation](Installation#install-and-start)).
- `tests/test_launcher*.py`: the launcher scripts' interpreter selection, with mocked commands.
- `tools/fivetools_oracle/`: compares the 5e.tools port with the pinned 5e.tools JavaScript runtime
  (`compare.py copies|versions|items`; needs a checkout of the 5e.tools source and Node).
- `tools/check_open5e_live.py`: checks the live Open5e API contract.
