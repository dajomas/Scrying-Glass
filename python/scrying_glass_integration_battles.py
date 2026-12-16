"""SG-TODO-045: battles, as Looking Glass sees them: records at battle end and the battle history.

A battle runs from a `battle-start` entry to a `battle-end` entry of an encounter's activity log
(or to a `battle-interrupted` entry, logged when Reset all clears a running battle). When a
battle ends, Scrying Glass stores a record of it (`integration_battles`): setup name, outcome,
end time, rounds and its foes with their final states. Battles without a record (fought before
this feature, or whose record no longer matches the log) are worked out from the log and marked
`estimated`.

Foes: the monsters (not characters, not the lair) that took part: in battle when it ended, or
named in a log entry of the battle (acting, targeted, a turn, Fled, Captured, Turned). Each foe
has a final state:

- `defeated`: dead when the battle ended;
- `captured`: sent out of the battle alive with Leave battle, answered "Captured";
- `fled`: sent out alive with Leave battle, answered "Fled" (or left without an answer: `left`);
- `turned`: set as an ally during the battle (Set ally), alive;
- `standing`: still in the battle and alive.

A foe that is an ally when the battle ends (and was not turned) is not counted. Outcome:
`cleared` when at least one foe took part and every foe that is still hostile at the end is
defeated or captured (turned foes are overcome); `ended` otherwise; `interrupted` when Reset all
stopped it; `running` while it runs. An undone battle start or end changes the log, and so the
history, the same way.
"""
from __future__ import annotations

import json
import logging

LOG = logging.getLogger('scrying_glass.integration')
DEPARTURES = ('fled', 'captured')
OVERCOME = ('defeated', 'captured')


def running(state):
    value = (state or {}).get('battle_round')
    return type(value) is int and value >= 1


def _alive(monster):
    from .scrying_glass_combatant import combatant_state
    return combatant_state(monster) != 'dead'


# ---------------------------------------------------------------- logging during a battle

def note_monster_change(context, before, after, departure=None):
    """Log Fled/Captured when a living foe leaves a running battle, and Turned when one becomes an ally."""
    features = getattr(context, 'features', None)
    if features is None or not running(context.STATE) or before.get('kind') == 'lair':
        return
    if before.get('active') and not after.get('active') and _alive(after) and not before.get('ally'):
        if departure in DEPARTURES:
            features.log(departure, after, note='Left the battle: ' + departure)
    if not before.get('ally') and after.get('ally') is True and _alive(after):
        features.log('turned', after, note='Became an ally during the battle')


def _last_start(entries):
    for entry in reversed(entries):
        if isinstance(entry, dict) and entry.get('action') == 'battle-start':
            return entry
    return None


def _setup_name(context):
    reference = context.active_setup_reference()
    return reference.get('name') if reference else None


def battle_started(context):
    """After the battle-start entry: the event for the feed. Never raises."""
    try:
        _battle_started(context)
    except Exception:
        LOG.exception('Could not record the battle start for the integration API')


def _battle_started(context):
    from .scrying_glass_integration import event_for_current_campaign
    start = _last_start(context.STATE.get('activity_log', []))
    if start is not None:
        event_for_current_campaign(context, 'battle-started', {
            'battle_id': start['id'], 'setup': _setup_name(context), 'started_at': start.get('timestamp')})


def battle_finished(context, outcome):
    """After the battle-end (or battle-interrupted) entry: store the record and send the event. Never raises."""
    try:
        _battle_finished(context, outcome)
    except Exception:
        LOG.exception('Could not record the battle end for the integration API')


def _battle_finished(context, outcome):
    from .scrying_glass_integration import _db, event_for_current_campaign
    from .scrying_glass_campaign_monsters import _live_private
    entries = [entry for entry in context.STATE.get('activity_log', []) if isinstance(entry, dict)]
    start = _last_start(entries)
    end = entries[-1] if entries else None
    if start is None or end is None or end.get('action') not in ('battle-end', 'battle-interrupted'):
        return
    try:
        campaign = context.active_campaign()
    except Exception:
        return
    battle = entries[entries.index(start):]
    foes = foes_of(context, context.STATE.get('monsters', []), _live_private(context), battle, live=True)
    if outcome != 'interrupted':
        outcome = decide(foes)
    rounds = context.STATE.get('battle_round') if type(context.STATE.get('battle_round')) is int else None
    setup = _setup_name(context)
    try:
        _db(context).execute(
            'INSERT INTO integration_battles(campaign_id,battle_id,end_entry_id,setup_name,outcome,ended_at,rounds,foes) '
            'VALUES (?,?,?,?,?,?,?,?) ON CONFLICT(campaign_id,battle_id) DO UPDATE SET end_entry_id=excluded.end_entry_id,'
            'setup_name=excluded.setup_name,outcome=excluded.outcome,ended_at=excluded.ended_at,rounds=excluded.rounds,'
            'foes=excluded.foes',
            (int(campaign), start['id'], end['id'], setup, outcome, end.get('timestamp'), rounds,
             json.dumps(foes, ensure_ascii=False)))
    except Exception:
        LOG.exception('Could not store the battle record of %s', start.get('id'))
    event_for_current_campaign(context, 'battle-ended', {
        'battle_id': start['id'], 'setup': setup, 'outcome': outcome, 'ended_at': end.get('timestamp')})


# ---------------------------------------------------------------- foes and outcome

def foes_of(context, monsters, private, battle, *, live, characters=None):
    """The foes of one battle (its log entries, start first) with their final states.

    live: the monsters' current states are the battle's end states (at battle end, or while it
    runs); otherwise the states come from the log alone.
    """
    from .scrying_glass_campaign_foes import challenge, OWNS_LAIR
    present = {item.get('id'): item for item in monsters if isinstance(item, dict)}
    if characters is None:
        characters = {item.get('id') for item in context.STATE.get('characters', []) if isinstance(item, dict)}
    order, seen = [], set()

    def add(ident):
        if isinstance(ident, str) and ident not in seen and ident not in characters and not ident.startswith('lair'):
            seen.add(ident)
            order.append(ident)
    if live:
        for item in present.values():
            if item.get('active') and item.get('kind') != 'lair':
                add(item.get('id'))
    for entry in battle:
        for side in ('active', 'target'):
            ident = entry.get(f'{side}_combatant_id')
            if ident in present or not live:
                add(ident)
    result = []
    for ident in order:
        monster = present.get(ident)
        if monster is None and live:
            continue
        mine = [entry for entry in battle if entry.get('target_combatant_id') == ident]
        names = [entry.get('target_combatant') for entry in mine if entry.get('target_combatant')]
        names += [entry.get('active_combatant') for entry in battle
                  if entry.get('active_combatant_id') == ident and entry.get('active_combatant')]
        if monster is None and not names:
            continue  # only ids: a character or the lair of another encounter
        departures = [entry['action'] for entry in mine if entry.get('action') in (*DEPARTURES, 'turned')]
        logged = [entry.get('target_combatant_state') for entry in mine if entry.get('target_combatant_state')]
        if live and monster is not None:
            dead = not _alive(monster)
            in_battle = bool(monster.get('active'))
            ally = monster.get('ally') is True
        else:
            dead = bool(logged) and logged[-1] == 'dead'
            in_battle = not any(action in DEPARTURES for action in departures)
            ally = 'turned' in departures
        turned = 'turned' in departures and ally
        if ally and not turned:
            continue  # an ally all along
        if dead:
            state = 'defeated'
        elif turned:
            state = 'turned'
        elif departures and departures[-1] in DEPARTURES and not in_battle:
            state = departures[-1]
        elif not in_battle:
            state = 'left'
        else:
            state = 'standing'
        facts = challenge(private.get(ident)) if monster is not None else challenge(None)
        lair = bool(monster and monster.get(OWNS_LAIR) is True and type(facts['xp_lair']) is int)
        result.append({'id': ident, 'name': (monster or {}).get('name') or (names[-1] if names else ident),
                       'species': (monster or {}).get('monster_species') or None, 'state': state,
                       'defeated': state in OVERCOME, 'xp': facts['xp_lair'] if lair else facts['xp']})
    return result


def decide(foes):
    if not foes:
        return 'ended'
    hostile = [foe for foe in foes if foe['state'] != 'turned']
    return 'cleared' if all(foe['state'] in OVERCOME for foe in hostile) else 'ended'


# ---------------------------------------------------------------- history

def battle_spans(ordered):
    """[(start entry, end entry or None, the battle's entries)] from a log in time order.

    The log is append-only: Undo and a checkpoint restore add entries and remove none. An Undo of
    Battle end (or of a Reset all that interrupted a battle) reopens that battle; an Undo of
    Battle start drops it. A battle start while another is open leaves that one without an end.
    """
    spans, current = [], None
    for index, entry in enumerate(ordered):
        action = entry.get('action')
        if action == 'battle-start':
            if current is not None:
                spans.append((current[0], None, ordered[current[1]:index]))
            current = (entry, index)
        elif action in ('battle-end', 'battle-interrupted'):
            if current is not None:
                spans.append((current[0], entry, ordered[current[1]:index + 1]))
                current = None
        elif action == 'undo':
            note = entry.get('note')
            undone = {'Battle end': 'battle-end', 'Reset all': 'battle-interrupted'}.get(note)
            if undone and current is None and spans and spans[-1][1] is not None and spans[-1][1].get('action') == undone:
                start, _, _ = spans.pop()
                current = (start, ordered.index(start))
            elif note == 'Battle start' and current is not None:
                current = None
    if current is not None:
        spans.append((current[0], None, ordered[current[1]:]))
    return spans


def history(context, campaign):
    """(battles newest first, notes) for a campaign. Callers authorize and hold the lock."""
    from .scrying_glass_campaign_foes import _encounters
    from .scrying_glass_integration import _db
    db = _db(context)
    records = {row['battle_id']: row for row in db.execute('SELECT * FROM integration_battles WHERE campaign_id=?',
                                                           (int(campaign),))}
    try:
        live_campaign = str(context.active_campaign()) == str(campaign)
    except Exception:
        live_campaign = False
    reference = context.active_setup_reference() if live_campaign else None
    active = reference.get('name') if reference and str(reference.get('campaign_id')) == str(campaign) else None
    ids = {row['name']: str(row['id']) for row in db.execute('SELECT id,name FROM battle_setups WHERE campaign_id=?',
                                                             (int(campaign),))}
    from .scrying_glass_setup_display_names import display_names
    typed = display_names(context.STORAGE, campaign)
    roster = getattr(context.STORAGE, 'load_characters', None)
    heroes = {item.get('id') for item in (roster(str(campaign)) or []) if isinstance(item, dict)} if roster else set()
    battles, seen = [], set()
    for setup, monsters, people, private, entries in _encounters(context, campaign):
        characters = heroes | {item.get('id') for item in people}
        is_live = live_campaign and setup == active
        ordered = sorted((entry for entry in entries if isinstance(entry, dict)),
                         key=lambda entry: str(entry.get('timestamp', '')))
        spans = battle_spans(ordered)
        for number, (start, end, battle) in enumerate(spans):
            seen.add(start['id'])
            record = records.get(start['id'])
            last = number + 1 == len(spans)
            item = {'battle_id': start['id'], 'setup': setup, 'current_setup': setup,
                    'current_setup_display_name': typed.get(setup, setup) if setup else None,
                    'setup_id': ids.get(setup) if setup else None, 'started_at': start.get('timestamp'),
                    'ended_at': end.get('timestamp') if end else None, 'estimated': False}
            if end is None and last and (setup == active if live_campaign else False) and running(context.STATE):
                item.update(outcome='running', rounds=context.STATE.get('battle_round'),
                            foes=foes_of(context, monsters, private, battle, live=True, characters=characters))
            elif record is not None and end is not None and record['end_entry_id'] == end.get('id'):
                item.update(setup=record['setup_name'] or setup, outcome=record['outcome'], rounds=record['rounds'],
                            foes=json.loads(record['foes']))
            else:
                rounds = [entry.get('round') for entry in battle if type(entry.get('round')) is int]
                use_live = is_live and last and end is not None
                foes = foes_of(context, monsters, private, battle, live=use_live, characters=characters)
                if end is None:
                    outcome = 'interrupted'
                elif end.get('action') == 'battle-interrupted':
                    outcome = 'interrupted'
                else:
                    outcome = decide(foes)
                item.update(outcome=outcome, rounds=max(rounds) if rounds else None, foes=foes, estimated=True)
            battles.append(item)
    battles.sort(key=lambda item: (str(item['started_at'] or ''), item['battle_id']), reverse=True)
    notes = []
    missing = [battle_id for battle_id in records if battle_id not in seen]
    if missing:
        notes.append(f'{len(missing)} recorded battle(s) of this campaign are no longer in its activity logs '
                     '(a log was cleared, a setup was deleted, or the battle start was undone).')
    if any(item['estimated'] for item in battles):
        notes.append('Battles marked "estimated" were fought before Scrying Glass recorded battle results, or '
                     'their log changed after the battle; their foes and outcome are worked out from the activity log.')
    return battles, notes
