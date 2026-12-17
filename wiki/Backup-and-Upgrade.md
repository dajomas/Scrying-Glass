# Backup and upgrade

## What to back up

The storage directory holds everything: the SQLite database `scrying-glass.sqlite3` (accounts,
campaigns, rosters, setups, the running encounter, statblocks, logs and recovery data), uploaded
images and migration backups. Back up the whole directory together with the configuration and,
for services, the unit file. Backups contain password hashes and private GM data; store them
safely and keep a copy on another machine.

Stop the server for a consistent copy. Systemd example:

```bash
sudo systemctl stop scrying-glass.service
stamp=$(date +%F-%H%M%S)
sudo install -d -m 0700 /root/scrying-glass-backups
sudo tar -C / -czf "/root/scrying-glass-backups/scrying-glass-${stamp}.tar.gz" var/lib/scrying-glass etc/scrying-glass etc/systemd/system/scrying-glass.service
sudo git -C /opt/scrying-glass rev-parse HEAD | sudo tee "/root/scrying-glass-backups/revision-${stamp}.txt" >/dev/null
sudo systemctl start scrying-glass.service
```

The automatic backups made before a schema upgrade contain the database only, not images or the
configuration. [Campaign bundles](Undo-Checkpoints-and-Bundles#campaign-bundles) leave out
accounts, other campaigns and recovery history. Neither replaces a full backup.

## Upgrade

The version shown next to the name at the top left of every page tells you which version is
running; compare it before and after an upgrade.

1. Record the current Git revision, the Python and package versions, the configuration, the unit
   file and the storage path.
2. Stop the server and make a full backup; check that it can be restored.
3. Select the new revision deliberately; keep the configuration and storage as they are.
4. Install the requirements in the environment and run the preflight check.
5. Start the server, read the start-up log, and reload every open
   Admin, Client Display and statblock viewer tab.
6. Check the main workflows on the real installation: sign-in, the encounter, a battle action, the
   Client Display.

Systemd example:

```bash
sudo systemctl stop scrying-glass.service
cd /opt/scrying-glass
sudo git status --short
sudo git fetch origin
# Replace TARGET_COMMIT with the revision you want:
sudo git checkout --detach TARGET_COMMIT
sudo /opt/scrying-glass/.venv/bin/python -m pip install -r requirements.txt
sudo /opt/scrying-glass/.venv/bin/python deployment/check.py --runtime
sudo -u scryingglass /opt/scrying-glass/.venv/bin/python -B -c "import scrying_glass_server"
sudo systemctl start scrying-glass.service
sudo journalctl -u scrying-glass.service -n 100 --no-pager
```

A detached checkout is not updated by `git pull`. `systemctl daemon-reload` is only needed when the
unit file changes. Deploy `scrying_glass_server.py`, `python/`, `web_html/`, `templates/` and the
complete `static/` folder of the same revision together, and keep the `__init__.py` files.

## Schema upgrades

On start, an older database is backed up and upgraded to the current schema (see
[Data and storage](Data-and-Storage#schema-and-upgrades)). Older code cannot open a newer database.
Never change `PRAGMA user_version` by hand.

Storage from Monster Display (JSON files) is imported on the first start with that storage
directory; the JSON files are left unchanged and are no longer used afterwards.

## Rollback

Stop the server and keep the failed storage for investigation. Restore the previous code together
with the matching full backup of storage, images and configuration, into an empty storage
directory rather than over leftover SQLite files. Changes made after the backup are lost. A
code-only rollback after a schema upgrade does not work.

```bash
sudo chown -R scryingglass:scryingglass /var/lib/scrying-glass
sudo chown root:scryingglass /etc/scrying-glass/config.yaml
sudo chmod 0640 /etc/scrying-glass/config.yaml
```

## Offline superadmin recovery

When no superadmin can sign in, stop the server, back up, and set a new password for an existing
account directly in the database:

```bash
sudo systemctl stop scrying-glass.service
cd /opt/scrying-glass
sudo -u scryingglass /opt/scrying-glass/.venv/bin/python -B
```

```python
import sqlite3
from getpass import getpass
from python.scrying_glass_init import password_hash
username = input("Existing username: ")
password = getpass("New password: ")
assert 8 <= len(password) <= 1024
db = sqlite3.connect("/var/lib/scrying-glass/scrying-glass.sqlite3")
try:
    with db:
        row = db.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
        if row is None:
            raise ValueError("Existing user not found")
        db.execute("UPDATE users SET password_hash = ?, role = ? WHERE id = ?", (password_hash(password), "superadmin", row[0]))
finally:
    db.close()
```

Exit Python and start the server. When the account's role changed, review campaign ownership.
The configuration cannot be used to reset passwords.
