"""SG-TODO-046: a battle setup's display name, the name as the DM typed it.

A setup is stored and found by its slug (`setup_slug`: lowercase, runs of other characters become
`-`, at most 80 characters), which stays its key in URLs, bundles and the integration API. The
display name keeps the typed spelling ("04 Silent Room!") for the Admin. It is stored only when it
differs from the slug, in its own table keyed by the setup's ID, so it follows renames and moves
and goes with the setup when it is deleted. Without one, the slug is the display name.

The table is created on first use, without changing the schema version.
"""
from __future__ import annotations

import re

LIMIT = 100
SCHEMA = """CREATE TABLE IF NOT EXISTS setup_display_names (
 setup_id INTEGER PRIMARY KEY REFERENCES battle_setups(id) ON DELETE CASCADE,
 display_name TEXT NOT NULL)"""


def ensure(storage):
    """Create the table when missing. Checked every time: a creation inside a transaction that is
    rolled back afterwards must not be remembered."""
    connection = getattr(storage, 'connection', None)
    if connection is None:
        return
    if connection.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='setup_display_names'").fetchone():
        return
    with storage.transaction():
        connection.execute(SCHEMA)


def clean(value):
    """The display name for typed text: trimmed, whitespace runs as one space, no control characters."""
    if not isinstance(value, str):
        return None
    text = re.sub(r'\s+', ' ', ''.join(char for char in value if char.isprintable() or char.isspace())).strip()
    return text[:LIMIT].rstrip() or None


def _slug(text):
    from .scrying_glass_tools import setup_slug
    try:
        return setup_slug(text)
    except Exception:
        return None


def _setup_id(storage, campaign, name):
    row = storage.connection.execute('SELECT id FROM battle_setups WHERE campaign_id=? AND name=?',
                                     (int(campaign), name)).fetchone()
    return row[0] if row else None


def set_display_name(storage, campaign, name, typed):
    """Remember how a setup's name was typed (nothing when it is the slug itself)."""
    if getattr(storage, 'connection', None) is None:
        return
    ensure(storage)
    ident = _setup_id(storage, campaign, name)
    if ident is None:
        return
    display = clean(typed)
    if display is not None and _slug(display) != name:
        display = None  # a display name always spells its own setup name
    if display is None or display == name:
        storage.connection.execute('DELETE FROM setup_display_names WHERE setup_id=?', (ident,))
    else:
        storage.connection.execute('INSERT INTO setup_display_names(setup_id,display_name) VALUES (?,?) '
                                   'ON CONFLICT(setup_id) DO UPDATE SET display_name=excluded.display_name',
                                   (ident, display))


def display_names(storage, campaign):
    """{slug: display name} of a campaign's setups that have one."""
    if getattr(storage, 'connection', None) is None:
        return {}
    ensure(storage)
    rows = storage.connection.execute(
        'SELECT s.name,d.display_name FROM setup_display_names d JOIN battle_setups s ON s.id=d.setup_id '
        'WHERE s.campaign_id=?', (int(campaign),))
    return {row[0]: row[1] for row in rows}


def display_name(storage, campaign, name):
    if name is None:
        return None
    return display_names(storage, campaign).get(name, name)
