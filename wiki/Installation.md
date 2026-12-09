# Installation

## Requirements

- Python 3.10 or newer, with venv, pip and a working standard-library `sqlite3`.
- The runtime packages in `requirements.txt`: FastAPI, Uvicorn, PyYAML and
  python-multipart.
- A modern browser for the Admin, Client Display and statblock viewer.
- For statblocks on Linux: util-linux `prlimit` at `/usr/bin/prlimit` or `/bin/prlimit`.
  On Windows a Job Object is used and nothing extra is needed. On other platforms, or
  when the limits cannot be enforced, statblock preparation reports that it is not
  available; the rest of the tracker works.

Run exactly one Scrying Glass process per storage directory; multiple workers or replicas
are not supported. Node and Playwright are only needed to run the tests.

On Windows, use Python 3.14 or older for the environment: some dependencies (such as
PyYAML) have no wheels for newer versions yet, so pip would try to compile them.

## Install and start

From a checkout of the repository on Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python deployment/check.py --runtime
cp config.example.yaml config.yaml
.venv/bin/python scrying_glass_server.py --config config.yaml
```

In Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe deployment/check.py --runtime
Copy-Item config.example.yaml config.yaml
.\.venv\Scripts\python.exe scrying_glass_server.py --config config.yaml
```

Edit `config.yaml` before the first start (see [Configuration](Configuration)). Always start
the server with `scrying_glass_server.py`; starting it through an external
`uvicorn module:app` command skips its storage initialization.

`deployment/check.py` is a preflight check. It checks the interpreter, `sqlite3`, the
installed runtime packages and that the server can be imported and its routes built. It does
not start listeners, open the storage or sign anyone in.

## The launcher scripts

`run.sh` (Linux), `run.ps1` (PowerShell) and `run.bat` (Windows command prompt) create or
reuse a virtual environment, install the dependencies and start the server with
`config.yaml` from the repository folder.

- Linux uses `~/dnd`. For a new environment it tries `python3`, then `python3.14` down to
  `python3.10`, then `python`, and takes the first one that is 3.10 or newer. It records the
  installed dependencies and only runs pip again when they change.
- Windows uses `%USERPROFILE%\dnd`. For a new environment it tries `py -3`, then `python`.
  It installs the dependencies on every start.
- An existing environment older than Python 3.10 is refused, not replaced. Back up any
  files in it and recreate it with a newer Python. Installing a newer Python on the system
  does not upgrade an existing environment.
- Every launcher checks that `sqlite3` works before installing packages.

Do not delete campaign storage to fix an interpreter problem; the environment and the
storage directory are separate.

## First start

On a fresh installation the server prints a randomly generated superadmin password once.
Sign in at `http://SERVER:3000/` with that account, which takes you to User management,
and change the password at once. Then create a regular admin account to run battles and,
if needed, client accounts for viewers. See [Accounts and access](Accounts-and-Access).

| Interface | Default address | Who can use it |
|---|---|---|
| Battle Admin | `http://SERVER:3000/` | regular admins |
| User management | `http://SERVER:3000/users` | superadmins |
| Client Display | `http://SERVER:3100/display` | clients with a grant, admins, superadmins |
| Statblock viewer | `http://SERVER:3200/` | the regular admin who owns the active campaign |

Keep these ports on a trusted network; see [Security](Security#exposure). For running
Scrying Glass as a service, see [Systemd deployment](Systemd-Deployment).

## After changing the code

The Admin page is assembled from HTML fragments when the server starts, so restart the
server after updating Python or HTML files, and reload open browser tabs so they load the
matching scripts and styles. See [Backup and upgrade](Backup-and-Upgrade).
