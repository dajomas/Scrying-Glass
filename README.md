# Scrying Glass

Scrying Glass is a self-hosted encounter manager for tabletop role-playing games. The game master
runs the battle in an Admin interface; players follow it on a separate Client Display; and a GM-only
statblock viewer shows the full statblocks of the monsters in battle. All three are served by one
Python process with SQLite storage and stay in sync through WebSockets.

It is a GM-assisted tracker, not a rules engine: the GM rolls dice and decides saves, mitigation and
reactions; Scrying Glass keeps track of HP, temporary HP, death saves, effects, initiative, turns and
rounds, and shows the players only what they may see.

## Features

- Campaigns with a shared character roster and named battle setups; accounts with superadmin,
  admin and client roles, campaign ownership and per-campaign viewer access.
- Monsters entered by hand, from CSV or `.monster` files, or looked up in D&D Beyond (public pages),
  5e.tools and Open5e, with a choice of statistics and images per source.
- Initiative with individual or shared monster rolls, tie resolution, turns and rounds.
- Battle actions and reactions: damage, healing, temporary HP, death saves, statistics reductions and
  Max HP increases, with optional HP tracking per character.
- Effects with durations and concentration, lair actions, undo, checkpoints and campaign bundles.
- An activity log with JSON and CSV export, per-setup backgrounds and display settings.
- A statblock viewer with live tracker values and statblocks from D&D Beyond, 5e.tools, Open5e or
  `.monster` files.

## Quick start

Requires Python 3.10 or newer with a working `sqlite3`.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python deployment/check.py --runtime
cp config.example.yaml config.yaml
.venv/bin/python scrying_glass_server.py --config config.yaml
```

Or use the launcher: `./run.sh` on Linux, `.\run.ps1` or `run.bat` on Windows.

The first start prints a generated superadmin password. Sign in at `http://SERVER:3000/`, change the
password and create a regular admin to run battles. The Client Display is at
`http://SERVER:3100/display` and the statblock viewer at `http://SERVER:3200/`. Keep these ports on a
trusted network.

## Documentation

The documentation is in [`wiki/`](wiki/Home.md), laid out for the repository's GitHub Wiki:

- [Installation](wiki/Installation.md), [Configuration](wiki/Configuration.md) and
  [Accounts and access](wiki/Accounts-and-Access.md)
- Using Scrying Glass: [Campaigns and setups](wiki/Campaigns-and-Setups.md),
  [Characters](wiki/Characters.md), [Monsters](wiki/Monsters.md), [Statblocks](wiki/Statblocks.md),
  [Initiative and turns](wiki/Initiative-and-Turns.md), [Battle actions](wiki/Battle-Actions.md) and
  more
- Operations: [Systemd deployment](wiki/Systemd-Deployment.md) and
  [Backup and upgrade](wiki/Backup-and-Upgrade.md)
- Technical: [Architecture](wiki/Architecture.md), [Data and storage](wiki/Data-and-Storage.md),
  [Security](wiki/Security.md), [HTTP API](wiki/HTTP-API.md) and [Testing](wiki/Testing.md)

Development records are kept separately: open work in [TODO](TODO.md), completed work in
[HISTORY](HISTORY.md) and delivery notes in [HANDOVER](HANDOVER.md).
