# Scrying Glass

Scrying Glass is a self-hosted encounter manager for tabletop role-playing games. The game
master runs the battle in an Admin interface; players watch a separate Client Display on a
screen or TV; and a GM-only statblock viewer shows the full statblocks of the monsters in
battle. All three are served by one Python process and stay in sync through WebSockets.

It is a GM-assisted tracker, not a rules engine: the GM rolls dice, decides saves,
mitigation, concentration checks and reactions, and enters the results. Scrying Glass keeps
track of HP, temporary HP, death saves, effects, initiative, turns and rounds, and shows the
players what they are allowed to see.

The version (for example **v3.0.0**) is shown next to the name at the top left of the Admin, the
Client Display, the statblock viewer and the sign-in page, and reported by the
[integration API](Integration-API)'s `whoami` as `server_version`. The minor number goes up with
every new feature or change, the patch number with every fix.

## Getting started

- [Installation](Installation) - requirements, installing and starting the server
- [Configuration](Configuration) - the configuration file and command-line options
- [Accounts and access](Accounts-and-Access) - users, roles, campaign ownership and viewers

## Running a game

- [Campaigns and setups](Campaigns-and-Setups) - campaigns, battle setups, backgrounds and lairs
- [Characters](Characters) - the campaign's characters, HP tracking and CSV import
- [Monsters](Monsters) - adding monsters, source lookup, images and imports
- [Statblocks](Statblocks) - the statblock viewer and choosing statblocks
- [Initiative and turns](Initiative-and-Turns) - joining battle, initiative, ties, turns and rounds
- [Battle actions](Battle-Actions) - damage, healing, reactions, temporary HP and statistics
- [Health and death saves](Health-and-Death-Saves) - life states and the death-save rules
- [Effects and concentration](Effects-and-Concentration) - conditions, durations and concentration
- [Lair actions](Lair-Actions) - the encounter's lair and its actions
- [Client Display](Client-Display) - what the players see
- [Activity log](Activity-Log) - the log, its details and exports
- [Campaign insights](Campaign-Insights) - recap, awards, party, encounter and XP reports from the activity logs
- [Undo, checkpoints and bundles](Undo-Checkpoints-and-Bundles) - recovery and campaign export
- [Troubleshooting](Troubleshooting) - common problems and what to check

## Operating a server

- [Systemd deployment](Systemd-Deployment) - running Scrying Glass as a Linux service
- [Backup and upgrade](Backup-and-Upgrade) - backups, upgrades, rollback and recovery

## Technical documentation

- [Architecture](Architecture) - processes, modules, start-up and the front end
- [Data and storage](Data-and-Storage) - the SQLite model, schema upgrades and transactions
- [Security](Security) - authentication, sessions, campaign scope and exposure
- [HTTP API](HTTP-API) - routes per listener, request contracts and WebSockets
- [Combat model](Combat-Model) - health, turns, effects, lairs and attack statistics
- [Monster lookup providers](Monster-Lookup-Providers) - D&D Beyond, 5e.tools and Open5e
- [Statblock pipeline](Statblock-Pipeline) - discovery, preparation workers and snapshots
- [Testing](Testing) - unit, browser and end-to-end tests and CI
