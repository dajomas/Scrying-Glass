# Systemd deployment

This page sets Scrying Glass up as a systemd service on Linux, running as its own unprivileged
user. See [Backup and upgrade](Backup-and-Upgrade) for backups, upgrades and recovery.

## Layout

| Path | Contents |
|---|---|
| `/opt/scrying-glass` | Code, templates, static files and the virtual environment (read-only) |
| `/etc/scrying-glass/config.yaml` | Configuration (readable by the service group only) |
| `/var/lib/scrying-glass` | Database, uploaded images and migration backups (writable) |
| `/etc/systemd/system/scrying-glass.service` | The service unit |

Requirements: systemd, Git, Python 3.10 or newer with a working `sqlite3` from your distribution
(it cannot be installed with pip) and util-linux `prlimit` for statblocks. Run one process per
storage directory. Restrict network access to the ports (default 3000, 3100 and 3200; treat the
statblock port like the Admin port) before the first start.

## Account and installation

Skip `useradd` when the account exists; check the nologin path on your system.

```bash
sudo useradd --system --user-group --home-dir /var/lib/scrying-glass --create-home --shell /usr/sbin/nologin scryingglass
sudo install -d -o scryingglass -g scryingglass -m 0750 /var/lib/scrying-glass
sudo install -d -o root -g scryingglass -m 0750 /etc/scrying-glass
sudo git clone https://github.com/dajomas/Scrying-Glass.git /opt/scrying-glass
cd /opt/scrying-glass
sudo git checkout main
sudo python3 -m venv /opt/scrying-glass/.venv
sudo /opt/scrying-glass/.venv/bin/python -m pip install --upgrade pip
sudo /opt/scrying-glass/.venv/bin/python -m pip install -r requirements.txt
sudo chown -R root:root /opt/scrying-glass
sudo chmod -R a=rX,u+w /opt/scrying-glass
sudo cp config.example.yaml /etc/scrying-glass/config.yaml
sudo editor /etc/scrying-glass/config.yaml
sudo chown root:scryingglass /etc/scrying-glass/config.yaml
sudo chmod 0640 /etc/scrying-glass/config.yaml
```

Create the virtual environment at its final path; a moved environment does not work. The service
uses this environment's Python directly, not the launcher scripts or their `~/dnd` environment.
Check its version:

```bash
sudo /opt/scrying-glass/.venv/bin/python -c "import sys, sqlite3; print(sys.version); print('SQLite:', sqlite3.sqlite_version); assert sys.version_info >= (3, 10)"
```

To change the Python version later, stop the service, back up, and recreate the environment at
the same path with the new interpreter; then reinstall the requirements and run the checks again.
Installing another Python on the system does not change an existing environment.

## Configuration and preflight

Set `storage_dir: "/var/lib/scrying-glass"` and the network settings (see
[Configuration](Configuration)). When the service is only reached through a local reverse proxy,
bind to `127.0.0.1`.

```bash
cd /opt/scrying-glass
sudo /opt/scrying-glass/.venv/bin/python deployment/check.py --runtime
sudo -u scryingglass /opt/scrying-glass/.venv/bin/python -B -c "import scrying_glass_server"
sudo -u scryingglass test -r /etc/scrying-glass/config.yaml
sudo -u scryingglass test -w /var/lib/scrying-glass
```

These checks do not open the storage or start the listeners. To try a real start in the
foreground (only when nothing else uses the ports or the storage), run the following and stop it
before starting the service:

```bash
sudo -u scryingglass /opt/scrying-glass/.venv/bin/python -u -B /opt/scrying-glass/scrying_glass_server.py --config /etc/scrying-glass/config.yaml
```

## Unit file

`/etc/systemd/system/scrying-glass.service`:

```ini
[Unit]
Description=Scrying Glass tabletop encounter manager
Wants=network-online.target
After=network-online.target

[Service]
Type=simple
User=scryingglass
Group=scryingglass
WorkingDirectory=/opt/scrying-glass
ExecStart=/opt/scrying-glass/.venv/bin/python -u -B /opt/scrying-glass/scrying_glass_server.py --config /etc/scrying-glass/config.yaml
Restart=on-failure
RestartSec=5
UMask=0027
NoNewPrivileges=true
PrivateTmp=true
ProtectHome=true
ProtectSystem=strict
ReadWritePaths=/var/lib/scrying-glass
RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6
CapabilityBoundingSet=
AmbientCapabilities=

[Install]
WantedBy=multi-user.target
```

- SQLite needs write access to the storage directory, not just the database file, for its journal
  and backup files.
- `-B` prevents bytecode files in the read-only code directory; `-u` writes start-up output at once.
- `ProtectHome` means the installation must not live in a home directory.
- Statblock workers lower their own resource limits with `prlimit`, which needs no capabilities,
  so this hardening allows it.

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now scrying-glass.service
sudo systemctl status scrying-glass.service
sudo journalctl -u scrying-glass.service -n 100 --no-pager
```

## First start

The first start prints a generated superadmin password; it ends up in the journal, so protect
access to the journal. Sign in to `/users`, change the password and create regular admin and
client accounts. When an older configuration with `security.users` was imported, its first admin
may have become superadmin with its existing password. Then check campaign ownership, viewer
grants, both sign-ins, saving and loading, uploads, a restart and the Client Display connection
through the real network or proxy.

## Network and proxy

Do not expose the HTTP ports directly to the internet. Prefer a trusted LAN or VPN, with HTTPS
through a reverse proxy. The proxy must pass WebSocket upgrades and long-lived connections, and
keep Host, Origin and scheme consistent, because Scrying Glass checks that requests come from its
own origin. Cookies are not marked Secure; review that before any public exposure. Uploaded images
under `/media` are served without a session check. See [Security](Security).

## Troubleshooting

```bash
sudo journalctl -u scrying-glass.service -n 200 --no-pager
sudo ss -lptn 'sport = :3000'
sudo ss -lptn 'sport = :3100'
sudo ss -lptn 'sport = :3200'
sudo systemctl cat scrying-glass.service
```

| Failure | Check |
|---|---|
| Missing dependency | The `ExecStart` interpreter and its installed packages |
| Missing module, HTML or static file | A complete source tree of one revision |
| SQLite permission or read-only error | Directory write access and `ReadWritePaths` |
| Cannot read the configuration | Group, mode 0640 and access to its parent directory |
| Port in use | An old service or a foreground instance |
| No start-up password shown | The protected journal, or accounts that were imported |
| No campaigns | Campaign ownership; the data is usually not lost |
| Viewer denied | Grants for that exact campaign and the user's role |
| Requests refused as cross-origin | The proxy's Host, Origin and scheme |
| Client Display out of date | Session, grants, WebSocket proxying, browser reload |
| Statblocks not available | `prlimit` at `/usr/bin/prlimit` or `/bin/prlimit` |
