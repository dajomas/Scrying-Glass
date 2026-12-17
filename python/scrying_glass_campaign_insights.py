"""SG-TODO-043: Campaign insights built from the activity logs of every encounter of a campaign.

Views: campaign recap, session awards, party performance, encounter reports, and foes defeated and
XP (SG-TODO-044, `scrying_glass_campaign_foes`). Heroes are the campaign's characters; every other
combatant (monsters, the lair) is on the foes' side. A session is a calendar day (server local
time) of the entries.

Counting rules (the DM is assumed to use the Critical hit checkbox and the Miss action):
- An attack by a hero is a `damage` row on a foe (a hit) or a `miss` row; hit rate = hits / attacks.
- Damage dealt: `damage` rows by a hero on a foe. Damage taken: `damage` rows on a hero.
- Healing given: `heal` rows by a hero.
- Downed: a hero's logged state changing to `down`; recovered: from `down`/`stable` back to `alive`.
- Death saves: `death-save-failure` rows (damage at 0 HP) and the death-save counters in the
  `combat-features` notes ("Death-save successes 0 → 1").
Callers authorize the campaign first and hold the operation lock.
"""
import re

from .scrying_glass_campaign_foes import _encounters, _session, overview as foes_overview

SAVES = re.compile(r'Death-save (successes|failures) (\d+) → (\d+)')
MOMENT_LIMIT = 12


def _amount(entry):
    value = entry.get('amount')
    return value if type(value) is int and value > 0 else 0


def _round(entry):
    value = entry.get('round')
    return value if type(value) is int and value >= 1 else None


class _Campaign:
    def __init__(self, context, campaign):
        self.encounters = _encounters(context, campaign)
        roster = getattr(context.STORAGE, 'load_characters', None)
        people = list(roster(str(campaign)) or []) if roster is not None else []
        people += [item for _, _, characters, _, _ in self.encounters for item in characters]
        self.heroes = {}
        for item in people:
            if isinstance(item, dict) and isinstance(item.get('id'), str) and item['id'] not in self.heroes:
                self.heroes[item['id']] = {'id': item['id'], 'name': item.get('name') or item['id'],
                                           'color': item.get('color') if isinstance(item.get('color'), str) else None}
        self.entries = []
        for setup, _, _, _, entries in self.encounters:
            ordered = sorted((entry for entry in entries if isinstance(entry, dict)),
                             key=lambda entry: str(entry.get('timestamp', '')))
            for entry in ordered:
                self.entries.append({**entry, 'setup': setup, 'session': _session(entry.get('timestamp'))})
        for entry in self.entries:  # heroes that only appear in the logs (removed later)
            for side in ('active', 'target'):
                ident = entry.get(f'{side}_combatant_id')
                if ident in self.heroes and not self.heroes[ident]['name']:
                    self.heroes[ident]['name'] = entry.get(f'{side}_combatant') or ident

    def hero(self, ident):
        return ident in self.heroes

    def attack(self, entry):
        """'hit', 'miss' or None for a hero's attack row."""
        if not self.hero(entry.get('active_combatant_id')):
            return None
        if entry.get('action') == 'miss':
            return 'miss'
        if entry.get('action') == 'damage' and _amount(entry) and not self.hero(entry.get('target_combatant_id')):
            return 'hit'
        return None


def _transitions(campaign, entries):
    """Yield (entry, hero id, old state, new state) for every logged change of a hero's state."""
    last = {}
    for entry in entries:
        for side in ('active', 'target'):
            ident, state = entry.get(f'{side}_combatant_id'), entry.get(f'{side}_combatant_state')
            if not campaign.hero(ident) or state not in ('alive', 'down', 'stable', 'dead'):
                continue
            old = last.get(ident)
            if old is not None and old != state:
                yield entry, ident, old, state
            last[ident] = state


def _saves(campaign, entries):
    """{hero id: [successes, failures]} from the death-save rows and counter notes."""
    result = {}
    for entry in entries:
        ident = entry.get('target_combatant_id')
        if not campaign.hero(ident):
            continue
        counts = result.setdefault(ident, [0, 0])
        if entry.get('action') == 'death-save-failure':
            counts[1] += _amount(entry)
        elif entry.get('action') == 'combat-features':
            for kind, old, new in SAVES.findall(str(entry.get('note') or '')):
                if int(new) > int(old):
                    counts[0 if kind == 'successes' else 1] += int(new) - int(old)
    return result


def party(campaign, entries, foes):
    """Per-hero performance rows for the given entries (and the foes defeated among them)."""
    rows = {ident: {'id': ident, 'name': hero['name'], 'color': hero['color'], 'dealt': 0, 'taken': 0,
                    'healing': 0, 'hits': 0, 'misses': 0, 'critical': 0, 'foes': 0, 'xp': 0, 'downed': 0,
                    'death_saves': [0, 0]} for ident, hero in campaign.heroes.items()}
    for entry in entries:
        actor, target, action = entry.get('active_combatant_id'), entry.get('target_combatant_id'), entry.get('action')
        kind = campaign.attack(entry)
        if kind == 'hit':
            rows[actor]['hits'] += 1
            rows[actor]['dealt'] += _amount(entry)
            rows[actor]['critical'] += entry.get('critical') is True
        elif kind == 'miss':
            rows[actor]['misses'] += 1
        if action == 'damage' and target in rows:
            rows[target]['taken'] += _amount(entry)
        if action == 'heal' and actor in rows:
            rows[actor]['healing'] += _amount(entry)
    for _, ident, old, new in _transitions(campaign, entries):
        rows[ident]['downed'] += new == 'down' and old == 'alive'
    for ident, counts in _saves(campaign, entries).items():
        rows[ident]['death_saves'] = counts
    for foe in foes:
        if foe.get('defeated_by_id') in rows:
            rows[foe['defeated_by_id']]['foes'] += 1
            rows[foe['defeated_by_id']]['xp'] += foe['xp'] or 0
    result = list(rows.values())
    for row in result:
        attacks = row['hits'] + row['misses']
        row['attacks'] = attacks
        row['hit_rate'] = round(row['hits'] / attacks, 4) if attacks else None
    return result


def _biggest(campaign, entries):
    best = None
    for entry in entries:
        if campaign.attack(entry) == 'hit' and (best is None or _amount(entry) > _amount(best)):
            best = entry
    if best is None:
        return None
    return {'amount': _amount(best), 'hero': best.get('active_combatant'), 'hero_id': best.get('active_combatant_id'),
            'target': best.get('target_combatant'), 'critical': best.get('critical') is True,
            'round': _round(best), 'session': best['session'], 'setup': best['setup']}


def _closest_call(campaign, entries):
    """The hero who survived with the most death-save failures (latest on a tie)."""
    failures, best, healer = {}, None, {}
    for entry in entries:
        ident = entry.get('target_combatant_id')
        if campaign.hero(ident):
            if entry.get('action') == 'death-save-failure':
                failures[ident] = failures.get(ident, 0) + _amount(entry)
            for kind, old, new in SAVES.findall(str(entry.get('note') or '')):
                if kind == 'failures':
                    failures[ident] = int(new)
            if entry.get('target_combatant_state') == 'alive' and failures.get(ident):
                count = min(3, failures[ident])
                if count < 3 and (best is None or count >= best['failures']):
                    rescuer = entry.get('active_combatant') if entry.get('action') == 'heal' else None
                    best = {'hero': entry.get('target_combatant'), 'hero_id': ident, 'failures': count,
                            'rescuer': rescuer if entry.get('active_combatant_id') != ident else None,
                            'session': entry['session'], 'setup': entry['setup'], 'round': _round(entry)}
                failures[ident] = 0
            if entry.get('target_combatant_state') == 'dead':
                failures[ident] = 0
    return best


def recap(campaign, entries, foes, rows):
    hits = sum(row['hits'] for row in rows)
    attacks = sum(row['attacks'] for row in rows)
    dealt = sum(row['dealt'] for row in rows)
    final = {}
    for _, ident, _, new in _transitions(campaign, entries):
        final[ident] = new
    return {
        'sessions': sorted({entry['session'] for entry in entries if entry['session']}),
        'encounters': len({entry['setup'] for entry in entries}),
        'heroes': len(campaign.heroes),
        'dealt': dealt, 'healing': sum(row['healing'] for row in rows),
        'foes': len(foes), 'xp': sum(foe['xp'] or 0 for foe in foes),
        'hits': hits, 'misses': sum(row['misses'] for row in rows), 'critical': sum(row['critical'] for row in rows),
        'hit_rate': round(hits / attacks, 4) if attacks else None,
        'downed': sum(row['downed'] for row in rows),
        'lost': sum(state == 'dead' for state in final.values()),
        'biggest': _biggest(campaign, entries),
        'share': [{'id': row['id'], 'name': row['name'], 'color': row['color'], 'dealt': row['dealt'],
                   'share': round(row['dealt'] / dealt, 4) if dealt else 0}
                  for row in sorted(rows, key=lambda row: -row['dealt']) if row['dealt']],
        'closest_call': _closest_call(campaign, entries),
    }


def awards(campaign, entries, rows):
    """Heaviest blow, field medic, sharpshooter (at least 3 attacks) and cursed dice."""
    result = {'heaviest': _biggest(campaign, entries), 'medic': None, 'sharpshooter': None, 'cursed': None}
    medic = max((row for row in rows if row['healing']), key=lambda row: row['healing'], default=None)
    if medic:
        raised = sum(1 for entry, ident, old, new in _transitions(campaign, entries)
                     if old in ('down', 'stable') and new == 'alive' and entry.get('action') == 'heal'
                     and entry.get('active_combatant_id') == medic['id'] and ident != medic['id'])
        result['medic'] = {'hero': medic['name'], 'hero_id': medic['id'], 'healing': medic['healing'], 'raised': raised}
    shooters = [row for row in rows if row['attacks'] >= 3]
    shooter = max(shooters, key=lambda row: (row['hit_rate'], row['hits']), default=None)
    if shooter:
        result['sharpshooter'] = {'hero': shooter['name'], 'hero_id': shooter['id'], 'hit_rate': shooter['hit_rate'],
                                  'hits': shooter['hits'], 'attacks': shooter['attacks']}
    streak, best = {}, None
    for entry in entries:
        kind = campaign.attack(entry)
        if kind is None:
            continue
        ident = entry['active_combatant_id']
        streak[ident] = streak.get(ident, 0) + 1 if kind == 'miss' else 0
        if streak[ident] >= 2 and (best is None or streak[ident] > best['misses']):
            best = {'hero': campaign.heroes[ident]['name'], 'hero_id': ident, 'misses': streak[ident]}
    result['cursed'] = best
    return result


def _moments(campaign, entries, foes, last_foe):
    moments = []
    for entry, ident, old, new in _transitions(campaign, entries):
        name = campaign.heroes[ident]['name']
        by = entry.get('active_combatant') if entry.get('active_combatant_id') != ident else None
        if new == 'down':
            text = f"{by} downs {name}" if by else f"{name} goes down"
        elif new == 'dead':
            text = f"{name} dies"
        elif new == 'stable':
            text = f"{name} is stable"
        elif old in ('down', 'stable'):
            text = f"{by} heals {name}: back on their feet" if by and entry.get('action') == 'heal' else f"{name} is back on their feet"
        else:
            continue
        moments.append((entry, text))
    for entry in entries:
        if entry.get('action') == 'death-save-failure' and campaign.hero(entry.get('target_combatant_id')):
            moments.append((entry, f"{entry.get('target_combatant')} takes a hit at 0 HP: a failed death save"))
    killing = {foe['monster_id']: foe for foe in foes}
    for entry in entries:
        foe = killing.get(entry.get('target_combatant_id'))
        if foe and entry.get('timestamp') == foe['defeated_at'] and entry.get('target_combatant_state') == 'dead':
            if foe is last_foe:
                text = f"{entry.get('active_combatant')} defeats {foe['name']}, the last foe"
            elif entry.get('critical') is True:
                text = f"{entry.get('active_combatant')} slays {foe['name']} with a {_amount(entry)}-point critical hit"
            else:
                continue
            moments.append((entry, text))
    moments.sort(key=lambda item: str(item[0].get('timestamp', '')))
    return [{'round': _round(entry), 'text': text} for entry, text in moments]


def encounter(campaign, setup, monsters, entries, foes):
    rounds = [value for value in (_round(entry) for entry in entries) if value]
    times = [entry.get('timestamp') for entry in entries if entry.get('timestamp')]
    minutes = None
    if len(times) >= 2:
        from datetime import datetime
        try:
            start, end = (datetime.fromisoformat(str(value).replace('Z', '+00:00')) for value in (times[0], times[-1]))
            minutes = max(0, round((end - start).total_seconds() / 60))
        except ValueError:
            minutes = None
    dealt = sum(_amount(entry) for entry in entries if campaign.attack(entry) == 'hit')
    taken = sum(_amount(entry) for entry in entries
                if entry.get('action') == 'damage' and campaign.hero(entry.get('target_combatant_id')))
    present = {item.get('id') for item in monsters}
    total = len(present | {foe['monster_id'] for foe in foes})
    last_foe = foes[-1] if foes and len(foes) == total else None
    downed, final = [], {}
    for _, ident, old, new in _transitions(campaign, entries):
        final[ident] = new
        if new == 'down' and ident not in downed:
            downed.append(ident)
    race, party_total, foes_total = [], 0, 0
    for number in range(1, max(rounds) + 1 if rounds else 1):
        party_total += sum(_amount(entry) for entry in entries if _round(entry) == number and campaign.attack(entry) == 'hit')
        foes_total += sum(_amount(entry) for entry in entries if _round(entry) == number and entry.get('action') == 'damage'
                          and campaign.hero(entry.get('target_combatant_id')))
        race.append({'round': number, 'party': party_total, 'foes': foes_total})
    kinds, matrix = [], {}
    names = {item.get('id'): item.get('monster_species') or item.get('name') for item in monsters}
    for entry in entries:
        if campaign.attack(entry) != 'hit':
            continue
        target = entry.get('target_combatant_id')
        kind = names.get(target) or entry.get('target_combatant') or str(target)
        if kind not in kinds:
            kinds.append(kind)
        cell = matrix.setdefault(entry['active_combatant_id'], {})
        cell[kind] = cell.get(kind, 0) + _amount(entry)
    moments = _moments(campaign, entries, foes, last_foe)
    return {
        'setup': setup, 'sessions': sorted({entry['session'] for entry in entries if entry['session']}),
        'rounds': max(rounds) if rounds else 0, 'minutes': minutes, 'dealt': dealt, 'taken': taken,
        'foes': len(foes), 'foes_total': total, 'xp': sum(foe['xp'] or 0 for foe in foes),
        'last_foe': {'name': last_foe['name'], 'by': last_foe['defeated_by']} if last_foe else None,
        'downed': [{'name': campaign.heroes[ident]['name'], 'recovered': final.get(ident) in ('alive', 'stable')}
                   for ident in downed],
        'race': race, 'moments': moments[:MOMENT_LIMIT], 'more_moments': max(0, len(moments) - MOMENT_LIMIT),
        'kinds': kinds,
        'who_hit_whom': [{'hero': campaign.heroes[ident]['name'], 'hero_id': ident,
                          'damage': [cells.get(kind, 0) for kind in kinds], 'total': sum(cells.values())}
                         for ident, cells in matrix.items()],
    }


def insights(context, campaign):
    from .scrying_glass_setup_display_names import display_names
    """Everything the Campaign insights page shows, for one campaign."""
    data = _Campaign(context, campaign)
    foes_data = foes_overview(context, campaign)
    foes = foes_data['foes']
    entries = data.entries
    sessions = sorted({entry['session'] for entry in entries if entry['session']})
    rows = party(data, entries, foes)
    per_session = {}
    for session in sessions:
        chosen = [entry for entry in entries if entry['session'] == session]
        chosen_foes = [foe for foe in foes if foe['session'] == session]
        session_rows = party(data, chosen, chosen_foes)
        per_session[session] = {'party': session_rows, 'awards': awards(data, chosen, session_rows)}
    reports = []
    for setup, monsters, _, _, _ in data.encounters:
        chosen = [entry for entry in entries if entry['setup'] == setup]
        if chosen:
            reports.append(encounter(data, setup, monsters, chosen, [foe for foe in foes if foe['setup'] == setup]))
    reports.sort(key=lambda report: (report['sessions'][:1] or [''], str(report['setup'] or '')))
    return {
        'campaign_id': foes_data['campaign_id'], 'campaign_name': foes_data['campaign_name'],
        'heroes': list(data.heroes.values()), 'sessions': sessions,
        'recap': recap(data, entries, foes, rows),
        'party': rows, 'awards': awards(data, entries, rows), 'per_session': per_session,
        'encounters': reports, 'foes': foes_data,
        'setup_display_names': display_names(context.STORAGE, campaign),  # SG-TODO-046
    }
