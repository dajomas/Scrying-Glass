# 150 - Deployment, configuration and version

[Back to SPEC index](../../SPEC.md) · Status: Reviewed · Last reviewed: 2026-12-31

## Purpose and scope

Running Scrying Glass: requirements, launchers, listeners and ports, configuration, the preflight check,
service deployment and the version number. Backups and upgrades are in 100.

## Requirements

**SG-SPEC-150-001** - Scrying Glass must run on Python 3.10 or newer with the packages in `requirements.txt`
(FastAPI, Uvicorn, PyYAML, python-multipart) and a working standard-library `sqlite3`; one process per
storage directory.
- Source: original behaviour (2026-10-17 Python 3.10)
- Verified by: `tests/test_launcher_python310.py`, `tests/test_deployment_preflight.py`
- Documented in: [Installation](../../wiki/Installation.md#requirements)

**SG-SPEC-150-002** - `run.sh`, `run.ps1` and `run.bat` must create or reuse a virtual environment with a
Python of at least 3.10, install the dependencies (only again when they change) and start the server with
`config.yaml`.
- Source: original behaviour
- Verified by: `tests/test_launcher_python310.py`, `tests/test_launcher_runtime_82860c4.py`
- Documented in: [Installation](../../wiki/Installation.md#the-launcher-scripts)

**SG-SPEC-150-003** - The server must start three listeners on one bind address: Admin (default 3000), Client
Display (default 3100) and statblock viewer (default 3200); the ports must be valid, different and free,
checked before start with a clear message.
- Source: original behaviour; 2026-10-19 (client port 3100); port-in-use message task
- Verified by: `tests/test_port_check.py`
- Documented in: [Configuration](../../wiki/Configuration.md#network-and-storage)

**SG-SPEC-150-004** - Configuration must come from a YAML file (display defaults, lookup providers, statblock
limits, first-start accounts, integration limit), with `--bind` and the three port options overriding it.
- Source: original behaviour
- Verified by: `tests/test_spec_units.py::ConfigurationTests`, `tests/test_spec_requirements.py::ServerOptionTests`, `tests/test_fivetools_source_configuration.py`
- Documented in: [Configuration](../../wiki/Configuration.md)

**SG-SPEC-150-005** - `deployment/check.py` must check the interpreter, `sqlite3`, the runtime packages and that
the server imports and builds its routes, without starting listeners, opening storage or signing in.
- Source: original behaviour
- Verified by: `tests/test_deployment_preflight.py`
- Documented in: [Installation](../../wiki/Installation.md#install-and-start)

**SG-SPEC-150-006** - A systemd deployment must be documented (service user, storage and configuration paths,
unit file).
- Source: original behaviour
- Verified by: documentation only
- Documented in: [Systemd deployment](../../wiki/Systemd-Deployment.md)

**SG-SPEC-150-007** - The version (`python/scrying_glass_version.py`, semantic versioning, starting at 3.0.0)
must be shown next to the name in the Admin, Client Display, statblock viewer and sign-in page, and
reported by the integration API. The minor number goes up for a feature or behaviour change, the patch
number for a fix; the major number only on the user's word; documentation- and test-only commits keep it.
- Source: user request 2026-12-17 (handover 990)
- Verified by: `tests/test_version.py`
- Documented in: [Home](../../wiki/Home.md), CLAUDE_INSTRUCTIONS.md
- Release tags are the bare version on the `main` merge commit (`tools/merge.sh`, handover 1000).

## Deliberately not built

- Several worker processes or replicas per storage directory.
- TLS in the server (use a reverse proxy).
- Starting through an external `uvicorn module:app` command (it skips storage initialization).
