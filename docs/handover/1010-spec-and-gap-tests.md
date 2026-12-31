# 1010 - SPEC and the tests it was missing

[Back to handover index](../../HANDOVER.md)

## Requests

User requests 2026-12-29 and 2026-12-31: create a SPEC index and per-area requirement files; then,
after the user reviewed all areas, add the missing tests and complete the partial ones.

## Delivered

- `SPEC.md` and `docs/spec/010…150`: 198 requirements in 15 areas (`SG-SPEC-<area>-<number>`), each with
  source, tests and wiki page; convention in CLAUDE_INSTRUCTIONS.md ("Specification"). All areas
  **Reviewed** by the user (2026-12-31).
- `tests/test_spec_requirements.py` (real server process): New/Save/Load refused outside the active
  campaign (030-001); monster changes saved into the loaded setup (030-005); background files kept when a
  setup is deleted (030-009); setup IDs through rename, save, copy and move (030-013); `-2`, `-3` on a
  taken name (030-015); effect links on import (030-018) and on copy (030-019); character CSV import
  (040-012); Undo and restore only add log entries (090-005); every bundle import limit and content
  check (100-009); `--client-port` overriding the configuration (150-004).
- `tests/test_spec_units.py`: outbound requests only from the provider modules, to the provider hosts,
  over HTTPS, with timeouts and without credentials; the statblock fetcher refusing other hosts
  (010-013); the 100 MiB bundle file limit (100-009); configuration defaults, merging and validation
  (150-004).
- `tests/integration_server.py`: `extra_args` for command-line options.
- Corrections found by the tests (behaviour kept, documents fixed): import keeps links to the campaign's
  characters and lair (SG-SPEC-030-018, wiki Campaigns and setups); a negative HP in a character CSV is
  stored as 0, a negative maximum is refused (SG-SPEC-040-012, wiki Characters). Monster Display JSON
  import (100-012) and setup IDs after a move were already tested in `tests/test_sqlite_storage.py`.

No behaviour changed, so the version stays.

## Verification

Local, 2026-12-31: full Python suite 2,569 tests OK (3 skipped), with the browser tests on Chrome; all
JS tests pass. CI 52942504224 (`229d7cf4`) success.
