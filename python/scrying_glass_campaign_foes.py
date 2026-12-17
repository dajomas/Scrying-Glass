"""SG-TODO-044: foes defeated and their XP, for the whole party of a campaign.

A foe is a monster of one of the campaign's encounters (the saved setups, plus the live encounter
when it is not saved as a setup). It counts as defeated when the last state the activity log
records for it is dead, and, while it is still in its encounter, it is dead there now; so a kill
that was undone, or a creature revived and left alive, does not count. Each creature counts once
however often it died; its defeat time is the start of that last dead stretch. Sessions are the
calendar days (server local time) of the defeats.

XP comes from the Challenge line of the monster's statblock snapshot (5e.tools, Open5e, D&D Beyond,
or a Tetra-cube .monster file, whose line carries the XP from the challenge-rating table), or from
that table when the line has a challenge rating but no XP. When the monster owns the encounter's
lair (`owns_lair`, set in the lair settings) and the line has a lair XP, the lair XP counts.
SG-TODO-045: overcoming a foe earns XP as well as killing it. A foe that was not killed counts when
its latest Captured or Turned entry stands: Captured (sent out of a running battle alive), or
Turned (set as an ally during a battle) while it is still an ally. Its time is that entry's; `how`
says killed, captured or turned. A creature still counts once: a death, else its overcoming.

Callers authorize the campaign first and hold the operation lock.
"""
import re
from datetime import datetime

from .scrying_glass_fivetools_jsvalues import XP_CHART

CHALLENGE_KEYS = {'challenge', 'cr', 'challenge_rating'}
CR = re.compile(r'^\s*(?:CR\s*)?(\d+(?:/\d+)?)\b', re.I)
# An XP number: plain digits, or groups of three separated by a comma, dot or (no-break) space,
# so "18,000", "18.000" and "18 000" all read as 18000.
AMOUNT = r'(\d{1,3}(?:[,.\u00a0\u202f ]\d{3})+|\d+)'
XP_BEFORE = re.compile(r'\bXP\s*' + AMOUNT, re.I)
XP_AFTER = re.compile(AMOUNT + r'\s*XP\b', re.I)
LAIR = re.compile(r'or\s+' + AMOUNT + r'\s*(?:XP\s+)?(?:when\s+encountered\s+)?in\s+(?:its\s+)?lair', re.I)
OWNS_LAIR = 'owns_lair'


def _number(text):
    try:
        return int(re.sub(r'[,.\u00a0\u202f ]', '', text))
    except (AttributeError, ValueError):
        return None


def challenge(snapshot):
    """{'cr', 'xp', 'xp_lair', 'source'} from a statblock snapshot; values None when unknown."""
    result = {'cr': None, 'xp': None, 'xp_lair': None, 'source': None}
    if not isinstance(snapshot, dict):
        return result
    result['source'] = snapshot.get('source_label') if isinstance(snapshot.get('source_label'), str) else None
    rows = [row for row in snapshot.get('facts', []) if isinstance(row, dict) and row.get('definition_id') is None]
    row = next((row for row in rows if str(row.get('key', '')).casefold() in CHALLENGE_KEYS
                or str(row.get('label', '')).casefold().startswith('challenge')), None)
    text = row.get('display_text') if row else None
    if not isinstance(text, str):
        return result
    match = CR.match(text)
    if match:
        result['cr'] = match.group(1)
    lair = LAIR.search(text)
    if lair:
        result['xp_lair'] = _number(lair.group(1))
        text = text[:lair.start()]
    xp = XP_BEFORE.search(text) or XP_AFTER.search(text)
    result['xp'] = _number(xp.group(1)) if xp else XP_CHART.get(result['cr'])
    return result


def _encounters(context, campaign):
    """[(setup name or None, monsters, character ids, statblock snapshots, log entries)]."""
    from .scrying_glass_campaign_monsters import _live_private
    from .scrying_glass_statblock_loading import PrivateEncounterState, load_setup_private
    campaign = str(campaign)
    try:
        live = str(context.active_campaign()) == campaign
    except context.HTTPException:
        live = False
    reference = context.active_setup_reference() if live else None
    active = reference['name'] if reference and str(reference.get('campaign_id')) == campaign else None
    items = lambda state, key: [item for item in (state or {}).get(key, []) if isinstance(item, dict)]
    result = []
    if live and active is None:
        result.append((None, items(context.STATE, 'monsters'), items(context.STATE, 'characters'),
                       _live_private(context), items(context.STATE, 'activity_log')))
    for name in context.STORAGE.list_setups(campaign):
        if name == active:
            result.append((name, items(context.STATE, 'monsters'), items(context.STATE, 'characters'),
                           _live_private(context), items(context.STATE, 'activity_log')))
            continue
        state = load_setup_private(context.STORAGE, campaign, name)
        private = state._statblocks if isinstance(state, PrivateEncounterState) else {}
        result.append((name, items(state, 'monsters'), items(state, 'characters'), private,
                       items(state, 'activity_log')))
    return result


def _session(timestamp):
    try:
        moment = datetime.fromisoformat(str(timestamp).replace('Z', '+00:00'))
    except ValueError:
        return None
    if moment.tzinfo is not None:
        moment = moment.astimezone()
    return moment.date().isoformat()


def _defeat(entries, ident):
    """Timestamp at which the creature's last dead stretch began, or None when it ends alive."""
    states = [entry for entry in entries
              if entry.get('target_combatant_id') == ident and entry.get('target_combatant_state')]
    states.sort(key=lambda entry: str(entry.get('timestamp', '')))
    if not states or states[-1]['target_combatant_state'] != 'dead':
        return None, None, None
    start = len(states) - 1
    while start > 0 and states[start - 1]['target_combatant_state'] == 'dead':
        start -= 1
    return states[start].get('timestamp'), states[-1].get('target_combatant'), states[start]


def foes(context, campaign):
    from .scrying_glass_combatant import combatant_state
    encounters = _encounters(context, campaign)
    characters = {item.get('id') for _, _, people, _, _ in encounters for item in people}
    roster = getattr(context.STORAGE, 'load_characters', None)
    if roster is not None:
        characters |= {item.get('id') for item in roster(str(campaign)) or [] if isinstance(item, dict)}
    result = []
    for setup, monsters, _, private, entries in encounters:
        present = {item.get('id'): item for item in monsters}
        targets = list(dict.fromkeys(entry.get('target_combatant_id') for entry in entries
                                     if entry.get('target_combatant_id')))
        for ident in targets:
            monster = present.get(ident)
            if monster is None and (ident in characters or str(ident).startswith('lair-')):
                continue
            how = 'killed'
            when, logged_name, killing = (None, None, None)
            if monster is None or combatant_state(monster) == 'dead':
                when, logged_name, killing = _defeat(entries, ident)
            if when is None:
                overcome = [entry for entry in entries if entry.get('target_combatant_id') == ident
                            and entry.get('action') in ('captured', 'turned')]
                overcome.sort(key=lambda entry: str(entry.get('timestamp', '')))
                if not overcome:
                    continue
                killing = overcome[-1]
                if killing['action'] == 'turned' and monster is not None and monster.get('ally') is not True:
                    continue  # turned back into a foe
                if monster is not None and combatant_state(monster) == 'dead':
                    continue  # dead without a logged death: not counted, as before
                how, when, logged_name = killing['action'], killing.get('timestamp'), killing.get('target_combatant')
            facts = challenge(private.get(ident)) if monster is not None else challenge(None)
            lair = bool(monster and monster.get(OWNS_LAIR) is True and type(facts['xp_lair']) is int)
            result.append({
                'setup': setup, 'monster_id': ident,
                'name': (monster or {}).get('name') or logged_name or ident,
                'species': (monster or {}).get('monster_species') or None,
                'source': facts['source'], 'cr': facts['cr'],
                'xp': facts['xp_lair'] if lair else facts['xp'], 'lair_xp': lair,
                'defeated_at': when, 'session': _session(when), 'how': how,
                # SG-TODO-043: who dealt the defeating blow, and in which round.
                'defeated_by_id': killing.get('active_combatant_id'), 'defeated_by': killing.get('active_combatant'),
                'round': killing.get('round') if type(killing.get('round')) is int else None,
            })
    result.sort(key=lambda foe: str(foe['defeated_at']))
    return result


def overview(context, campaign):
    """Foes defeated per kind of creature, per session, and in total (whole party)."""
    from .scrying_glass_campaign_monsters import campaign_name
    defeated = foes(context, campaign)
    kinds = {}
    for foe in defeated:
        creature = foe['species'] or foe['name']
        key = (creature.casefold(), foe['source'] or '', foe['cr'] or '', foe['xp'], foe['lair_xp'])
        kind = kinds.setdefault(key, {'creature': creature, 'source': foe['source'], 'cr': foe['cr'],
                                      'xp_each': foe['xp'], 'lair_xp': foe['lair_xp'], 'defeated': 0,
                                      'captured': 0, 'turned': 0,
                                      'xp_total': None if foe['xp'] is None else 0})
        kind['defeated'] += 1
        if foe.get('how') in ('captured', 'turned'):
            kind[foe['how']] += 1
        if foe['xp'] is not None:
            kind['xp_total'] += foe['xp']
    rows = sorted(kinds.values(), key=lambda kind: (kind['xp_each'] is None, kind['creature'].casefold(),
                                                     kind['xp_each'] or 0))
    sessions = {}
    for foe in defeated:
        session = sessions.setdefault(foe['session'], {'session': foe['session'], 'defeated': 0, 'xp': 0})
        session['defeated'] += 1
        session['xp'] += foe['xp'] or 0
    return {
        'campaign_id': str(campaign), 'campaign_name': campaign_name(context, campaign),
        'defeated': len(defeated), 'xp': sum(foe['xp'] or 0 for foe in defeated),
        'captured': sum(foe.get('how') == 'captured' for foe in defeated),
        'turned': sum(foe.get('how') == 'turned' for foe in defeated),
        'xp_unknown': sum(foe['xp'] is None for foe in defeated),
        'kinds': len({kind['creature'].casefold() for kind in rows}),
        'creatures': rows,
        'sessions': sorted(sessions.values(), key=lambda session: str(session['session'])),
        'foes': defeated,
    }
