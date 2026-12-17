# Configuration

Scrying Glass reads a YAML file given with `--config` (the launchers use `config.yaml`).
Start from `config.example.yaml`. Missing keys take their defaults. On an upgrade, keep your
existing configuration; do not replace it with the example.

## Network and storage

```yaml
network:
  bind: "0.0.0.0"
  admin_port: 3000
  client_port: 3100
  statblock_port: 3200
storage_dir: "./scrying-glass-data"
```

- `bind` is the address all three listeners use. Bind to `127.0.0.1` when the server is
  only reached through a local reverse proxy.
- The three ports must be valid, different and free. The server checks them before it
  opens the database and stops with a plain message when one is taken.
- `storage_dir` holds the SQLite database `scrying-glass.sqlite3`, uploaded images and
  migration backups. A relative path is resolved from the working directory; use an
  absolute path for services. When `storage_dir` is left at its default, that directory does
  not exist and a `./monster-display-data` directory does, the server uses that directory
  and prints a message; rename it or set `storage_dir` to silence the message.

## Display defaults

```yaml
display:
  background: "radial-gradient(circle at 50% 15%, #16273d, #080b14 70%)"
  entry_direction: "from_bottom"   # from_bottom or from_top
  exit_direction: "to_bottom"      # to_bottom or to_top
  monster_width_percent: 45
  default_monster_color: "#842029"
  default_character_color: "#1f4e79"
```

These are fallbacks for the Client Display. Settings saved with a battle setup (background,
font size) take precedence.

## Monster lookup providers

```yaml
display:
  dndbeyond_image_lookup: true
  fivetools_fallback: true
  fivetools_sources: ["MM", "XMM", "PHB", "XPHB", "DMG", "XDMG"]
  fivetools_data_base_url: "https://5e.tools/data/bestiary"
  fivetools_image_base_url: "https://5e.tools/img"
  open5e_lookup: true
  open5e_base_url: "https://api.open5e.com/v2"
```

- `dndbeyond_image_lookup` enables D&D Beyond (public pages only).
- `fivetools_fallback` enables 5e.tools. `fivetools_sources` lists the 5e.tools books to
  search, in presentation order. Leaving the key out uses the six defaults shown; an
  explicit list replaces them; `[]` disables 5e.tools data requests. Source IDs are
  case-sensitive, duplicates are searched once and at most 32 entries are allowed. A
  configured book missing from the 5e.tools index makes the search incomplete.
- `open5e_lookup` enables Open5e; `open5e_base_url` must be an HTTPS URL.

A superadmin can switch each provider on or off on the User management page. Saved switches
override these three keys for every admin until they are changed again. With all three off,
no lookup requests are made. See [Monster lookup providers](Monster-Lookup-Providers).

## Statblock limits

```yaml
statblocks:
  limits:
    preparation_seconds: 10
    worker_memory_bytes: 268435456
    # ... see config.example.yaml for the full list and defaults
```

All values are optional positive integers; unknown keys are refused at start-up. Lowered
limits apply to new preparations. See [Statblock pipeline](Statblock-Pipeline#limits).

## Accounts

Accounts live in the database, not in the configuration. A new installation prints a
generated superadmin password once. A `security.users` list (username, role and password or
`scrypt$` hash per entry) is imported on the first start only; when it has no superadmin, its
first admin becomes one. After that the list is ignored, so it cannot be used to reset
passwords. To recover access, see [Backup and upgrade](Backup-and-Upgrade#offline-superadmin-recovery).

## Integration API

`security.integration_failure_limit` (default 10) is how many failed campaign-token authentications
one address may make within a minute before it gets 429 until that minute has passed. See
[Integration API](Integration-API#security).

## Command-line options

| Option | Overrides |
|---|---|
| `--config PATH` | the configuration file |
| `--bind ADDRESS` | `network.bind` |
| `--admin-port N` | `network.admin_port` |
| `--client-port N` | `network.client_port` |
| `--statblock-port N` | `network.statblock_port` |
| `--storage-dir PATH` | `storage_dir` |
