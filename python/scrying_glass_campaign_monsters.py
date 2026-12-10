"""The monsters of every battle setup in the active campaign, and their Markdown export.

Rooms are the saved battle setups. The active setup is read from the live tracker; an
encounter that is not saved as a setup is listed as its own room. Name, species, AC, HP and
initiative bonus always come from the tracker, never from a statblock snapshot (as in the
statblock viewer). Callers authorize the campaign first and hold the operation lock.
"""
import re
from urllib.parse import urlsplit

from .scrying_glass_statblock_contract import StatblockAPIError

UNSAVED = 'Current encounter (not saved as a setup)'


def _snapshots(state):
    from .scrying_glass_statblock_loading import PrivateEncounterState
    return state._statblocks if isinstance(state, PrivateEncounterState) else {}


def _live_private(context):
    """Statblocks of the live encounter, read from storage when the state carries none."""
    from .scrying_glass_statblock_encounters import PRIVATE_KEY, PrivateEncounterStorage
    from .scrying_glass_statblock_loading import PrivateEncounterState
    state = context.STATE
    if isinstance(state, PrivateEncounterState):
        return state._statblocks
    storage = context.STORAGE
    connection = getattr(storage, 'connection', None)
    if connection is None:
        return {}
    reference = context.active_setup_reference()
    if reference is not None:
        row = connection.execute('SELECT encounter_id FROM battle_setups WHERE campaign_id=? AND name=?',
                                 (reference['campaign_id'], reference['name'])).fetchone()
    else:
        row = connection.execute('SELECT runtime_encounter_id FROM application_state WHERE id=1').fetchone()
    if row is None or row[0] is None:
        return {}
    return PrivateEncounterStorage(storage).load(row[0])[PRIVATE_KEY]


def collect(context, campaign):
    """[{setup, active, monsters: [(monster, snapshot or None)]}] in setup-name order."""
    from .scrying_glass_statblock_loading import load_setup_private
    reference = context.active_setup_reference()
    active = reference['name'] if reference and str(reference.get('campaign_id')) == str(campaign) else None
    live = [item for item in context.STATE.get('monsters', []) if isinstance(item, dict)]
    rooms = []
    for name in context.STORAGE.list_setups(campaign):
        if name == active:
            private, monsters = _live_private(context), live
        else:
            state = load_setup_private(context.STORAGE, campaign, name)
            private = _snapshots(state)
            monsters = [item for item in state.get('monsters', []) if isinstance(item, dict)]
        rooms.append({'setup': name, 'active': name == active,
                      'monsters': [(item, private.get(item.get('id'))) for item in monsters]})
    if active is None and live:
        private = _live_private(context)
        rooms.insert(0, {'setup': None, 'active': True,
                         'monsters': [(item, private.get(item.get('id'))) for item in live]})
    return rooms


def live_values(monster):
    return {'name': monster.get('name'), 'species': monster.get('monster_species'), 'ac': monster.get('ac'),
            'hp': monster.get('hp'), 'max_hp': monster.get('max_hp'),
            'initiative_bonus': monster.get('initiative_bonus')}


def campaign_name(context, campaign):
    return (context.read_campaigns().get('campaigns', {}).get(str(campaign)) or {}).get('name')


def listing(context, campaign):
    rooms = []
    for room in collect(context, campaign):
        rooms.append({'setup': room['setup'], 'label': room['setup'] if room['setup'] is not None else UNSAVED,
                      'active': room['active'],
                      'monsters': [{'monster_id': item.get('id'), 'name': item.get('name'),
                                    'species': item.get('monster_species'), 'hp': item.get('hp'),
                                    'max_hp': item.get('max_hp'), 'ac': item.get('ac'),
                                    'statblock': snapshot['completeness'] if snapshot else 'missing'}
                                   for item, snapshot in room['monsters']]})
    return {'campaign_id': str(campaign), 'campaign_name': campaign_name(context, campaign), 'rooms': rooms}


def statblock(context, campaign, setup, monster_id):
    """One monster's live values and statblock; setup None means the unsaved encounter."""
    for room in collect(context, campaign):
        if room['setup'] != setup:
            continue
        for item, snapshot in room['monsters']:
            if item.get('id') == monster_id:
                result = {'setup': setup, 'monster_id': monster_id, 'live': live_values(item),
                          'status': snapshot['completeness'] if snapshot else 'missing'}
                if snapshot:
                    result['statblock'] = snapshot
                return result
    raise StatblockAPIError(404, 'monster_not_found', 'Monster not found in this campaign.')


# -- Markdown -------------------------------------------------------------------------------------
ESCAPE = re.compile(r'([\\`*_\[\]<>|#])')
ABILITIES = ('str', 'dex', 'con', 'int', 'wis', 'cha')
SPEED = {'speed', 'attribute_speed'}
FOOTER = re.compile(r'^(footer_|environment$|creature_sets$)')
ORDER = ('saving_throws', 'skills', 'tools', 'gear', 'vulnerable', 'damage_vulnerabilities', 'resist',
         'resistances', 'damage_resistances', 'immune', 'immunities', 'damage_immunities', 'conditionImmune',
         'condition_immunities', 'senses', 'languages', 'cr', 'challenge', 'proficiency_bonus')
SAVE_PART = re.compile(r'^([A-Za-z]{3})[A-Za-z]*\s+([+\-−]\d+)$')


def escape(value):
    """Plain text for Markdown: no markup, links or HTML from imported content."""
    return ESCAPE.sub(r'\\\1', re.sub(r'\s+', ' ', str(value)))


def safe_url(value):
    if type(value) is not str:
        return None
    try:
        parts = urlsplit(value)
    except ValueError:
        return None
    if parts.scheme != 'https' or not parts.netloc or parts.username or parts.password:
        return None
    return value.replace(' ', '%20').replace('(', '%28').replace(')', '%29')


def plain(value):
    return '—' if value is None or value == '' else str(value)


def signed(value):
    if type(value) is not int:
        return '—'
    return '+%d' % value if value >= 0 else '−%d' % -value


class _Snapshot:
    def __init__(self, snapshot, live):
        self.live = live
        self.children = {}
        for node in snapshot.get('nodes', []):
            self.children.setdefault((node.get('definition_id'), node.get('parent_local_id')), []).append(node)
        for rows in self.children.values():
            rows.sort(key=lambda row: row['position'])
        self.definitions = {item['local_id']: item for item in snapshot.get('definitions', [])}
        self.snapshot = snapshot

    def owned(self, key, owner):
        return sorted((row for row in self.snapshot.get(key, []) if row.get('definition_id') == owner),
                      key=lambda row: row['position'])

    def kids(self, owner, parent):
        return self.children.get((owner, parent), [])

    def inline(self, owner, node):
        """One inline node (and its children) as Markdown text."""
        kind = node['kind']
        inner = lambda: ''.join(self.inline(owner, child) for child in self.kids(owner, node['local_id']))
        if kind == 'text':
            return escape(node.get('text') or '')
        if kind == 'line_break':
            return '  \n'
        if kind in ('emphasis', 'strong'):
            text = inner().strip()
            mark = '*' if kind == 'emphasis' else '**'
            return mark + text + mark if text else ''
        if kind == 'link':
            text = inner() or escape(node.get('text') or node.get('label') or '')
            url = safe_url(node.get('url'))
            return '[%s](%s)' % (text or escape(url), url) if url else text
        if kind == 'species_placeholder':
            return escape(self.live.get('species') or node.get('text') or '')
        if kind == 'reference':
            target = self.definitions.get(node.get('target_definition_local_id'))
            return escape(node.get('label') or node.get('text') or (target or {}).get('name') or '')
        if kind in ('paragraph', 'list_item', 'cell'):
            return self.blocks_inline(owner, node)
        return escape(node.get('text') or node.get('label') or '')

    def blocks_inline(self, owner, node):
        """Children of a paragraph, list item or cell on one line (blocks separated by spaces)."""
        parts = []
        for child in self.kids(owner, node['local_id']):
            if child['kind'] in ('list', 'table', 'section', 'entry'):
                parts.append(' '.join(line.strip() for line in self.block(owner, child, 6)))
            else:
                parts.append(self.inline(owner, child))
        return ''.join(parts).strip()

    def block(self, owner, node, level):
        """A block node as Markdown lines."""
        kind = node['kind']
        if kind == 'section':
            lines = []
            if node.get('label'):
                title = escape(node['label']) + (' (not enabled)' if node.get('enabled') is False else '')
                lines += ['#' * min(level, 6) + ' ' + title, '']
            for child in self.kids(owner, node['local_id']):
                lines += self.block(owner, child, level + 1)
            return lines
        if kind == 'entry':
            children = self.kids(owner, node['local_id'])
            label = node.get('label')
            head = ''
            if label:
                head = '**' + escape(re.sub(r'\.?$', '.', label.strip())) + '**'
                if node.get('enabled') is False:
                    head += ' *(not enabled)*'
            lines = []
            rest = children
            if head and children and children[0]['kind'] == 'paragraph':
                lines += [(head + ' ' + self.blocks_inline(owner, children[0])).strip(), '']
                rest = children[1:]
            elif head:
                lines += [head, '']
            for child in rest:
                lines += self.block(owner, child, level)
            return lines
        if kind == 'paragraph':
            text = self.blocks_inline(owner, node)
            return [text, ''] if text else []
        if kind == 'list':
            lines = []
            for number, item in enumerate(self.kids(owner, node['local_id']), 1):
                marker = '%d.' % number if node.get('ordered') else '-'
                lines.append('%s %s' % (marker, self.blocks_inline(owner, item)))
            return lines + [''] if lines else []
        if kind == 'table':
            rows = [[self.blocks_inline(owner, cell).replace('\n', ' ')
                     for cell in self.kids(owner, row['local_id'])] for row in self.kids(owner, node['local_id'])]
            rows = [row for row in rows if row]
            if not rows:
                return []
            width = max(len(row) for row in rows)
            rows = [row + [''] * (width - len(row)) for row in rows]
            lines = ['*' + escape(node['label']) + '*', ''] if node.get('label') else []
            lines.append('| ' + ' | '.join(rows[0]) + ' |')
            lines.append('|' + '---|' * width)
            lines += ['| ' + ' | '.join(row) + ' |' for row in rows[1:]]
            return lines + ['']
        text = self.inline(owner, node)
        return [text, ''] if text else []

    def nodes(self, owner, level):
        lines = []
        for node in self.kids(owner, None):
            lines += self.block(owner, node, level)
        return lines


def _saves(row):
    if row is None:
        return {}
    out = {}
    for part in str(row.get('display_text', '')).split(','):
        match = SAVE_PART.match(part.strip())
        if not match or match[1].lower() not in ABILITIES:
            return None
        out[match[1].lower()] = match[2]
    return out


def _abilities(rows, saves):
    out = []
    for key in ABILITIES:
        row = next((fact for fact in rows if fact.get('key') == key), None)
        if row is None:
            return None
        text = str(row.get('display_text', ''))
        score = row.get('integer_value') if type(row.get('integer_value')) is int else None
        mod_match = re.search(r'\(([+\-−]\d+)\)', text)
        save_match = re.search(r'save\s+([+\-−]\d+)', text, re.IGNORECASE)
        mod = mod_match[1] if mod_match else (None if score is None else signed((score - 10) // 2))
        save = save_match[1] if save_match else ((saves or {}).get(key) or mod or '')
        out.append((key.upper(), text if score is None else str(score), (mod or '').replace('-', '−'),
                    save.replace('-', '−')))
    return out


def _facts(rows):
    return ['**%s** %s  ' % (escape(row.get('label', '')), escape(row.get('display_text', ''))) for row in rows]


def _sources(rows):
    lines = []
    for row in rows:
        label = escape(' · '.join(str(row[key]) for key in ('provider', 'source_code', 'edition', 'file_name')
                                  if row.get(key)))
        url = safe_url(row.get('source_url'))
        line = '- ' + ('[%s](%s)' % (label or escape(url), url) if url else label)
        if row.get('role') and row['role'] != 'selected':
            line += ' (%s)' % escape(row['role'])
        lines.append(line)
        for credit in row.get('credits', []):
            text = escape(credit.get('attribution', ''))
            if credit.get('license_name'):
                licence = safe_url(credit.get('license_url'))
                name = escape(credit['license_name'])
                text += ' — ' + ('[%s](%s)' % (name, licence) if licence else name)
            if credit.get('publisher'):
                text += ' — ' + escape(credit['publisher'])
            lines.append('  - ' + text)
    return lines


def statblock_markdown(snapshot, live, level=4):
    """A statblock as Markdown, headed at `level`; text only, in the statblock viewer's order."""
    view = _Snapshot(snapshot, live)
    lines = []
    subtitle = ' — '.join(escape(part) for part in (live.get('species'), snapshot.get('subtitle')) if part)
    if subtitle:
        lines += ['*' + subtitle + '*', '']
    if snapshot.get('completeness') == 'partial':
        lines += ['> Partial statblock: some source content could not be resolved. See Warnings.', '']
    rows = view.owned('facts', None)
    speed = next((row for row in rows if row.get('key') in SPEED), None)
    save_row = next((row for row in rows if row.get('key') == 'saving_throws'), None)
    saves = _saves(save_row)
    abilities = _abilities(rows, saves)
    used = {id(speed)} if speed else set()
    if abilities:
        used |= {id(row) for row in rows if row.get('key') in ABILITIES}
        if save_row is not None and saves is not None:
            used.add(id(save_row))
    rest = [row for row in rows if id(row) not in used]
    footer = [row for row in rest if FOOTER.match(str(row.get('key', '')))]
    rank = lambda row: ORDER.index(row['key']) if row.get('key') in ORDER else len(ORDER)
    properties = sorted((row for row in rest if row not in footer), key=rank)
    lines += ['**Armor Class** %s  ' % escape(plain(live.get('ac'))),
              '**Hit Points** %s / %s  ' % (escape(plain(live.get('hp'))), escape(plain(live.get('max_hp')))),
              '**Initiative** %s  ' % signed(live.get('initiative_bonus'))]
    if speed:
        lines.append('**%s** %s  ' % (escape(speed.get('label', '')), escape(speed.get('display_text', ''))))
    lines.append('')
    if abilities:
        lines += ['| | Score | Mod | Save |', '|---|---|---|---|']
        lines += ['| %s | %s | %s | %s |' % (name, escape(score), mod, save) for name, score, mod, save in abilities]
        lines.append('')
    if properties:
        lines += _facts(properties) + ['']
    lines += view.nodes(None, level)
    if footer:
        lines += _facts(footer) + ['']
    warnings = view.owned('warnings', None)
    if warnings:
        lines += ['**Warnings**', ''] + ['- ' + escape(row.get('message', '')) for row in warnings] + ['']
    definitions = sorted(view.definitions.values(), key=lambda row: row['position'])
    if definitions:
        lines += ['#' * min(level, 6) + ' References', '']
        for definition in definitions:
            name = escape(definition.get('name', '')) + (' (%s)' % escape(definition['kind'])
                                                         if definition.get('kind') else '')
            lines += ['#' * min(level + 1, 6) + ' ' + name, '']
            facts = view.owned('facts', definition['local_id'])
            if facts:
                lines += _facts(facts) + ['']
            lines += view.nodes(definition['local_id'], level + 2)
            notes = view.owned('warnings', definition['local_id'])
            if notes:
                lines += ['- ' + escape(row.get('message', '')) for row in notes] + ['']
            origin = _sources(view.owned('provenance', definition['local_id']))
            if origin:
                lines += ['Source:', ''] + origin + ['']
    credits = _sources(view.owned('provenance', None))
    if credits:
        lines += ['#' * min(level, 6) + ' Source and credits', ''] + credits + ['']
    return lines


def campaign_markdown(context, campaign, generated):
    """The whole campaign: per room a summary table, then each monster with its statblock."""
    title = campaign_name(context, campaign) or 'Campaign %s' % campaign
    lines = ['# %s — monsters' % escape(title), '', 'Exported %s from Scrying Glass. Name, species, AC, HP and '
             'initiative bonus are the tracker values at the time of export.' % generated, '']
    rooms = collect(context, campaign)
    if not any(room['monsters'] for room in rooms):
        return '\n'.join(lines + ['No monsters in this campaign.', ''])
    for room in rooms:
        if not room['monsters']:
            continue
        label = room['setup'] if room['setup'] is not None else UNSAVED
        lines += ['## Room: %s%s' % (escape(label), ' (active)' if room['active'] and room['setup'] else ''), '',
                  '| Name | Species | HP | AC | Statblock |', '|---|---|---|---|---|']
        for item, snapshot in room['monsters']:
            lines.append('| %s | %s | %s / %s | %s | %s |' % (
                escape(plain(item.get('name'))), escape(plain(item.get('monster_species'))),
                escape(plain(item.get('hp'))), escape(plain(item.get('max_hp'))), escape(plain(item.get('ac'))),
                'partial' if snapshot and snapshot['completeness'] == 'partial' else 'yes' if snapshot else 'no'))
        lines.append('')
        for item, snapshot in room['monsters']:
            live = live_values(item)
            lines += ['### %s' % escape(plain(item.get('name'))), '']
            if snapshot:
                lines += statblock_markdown(snapshot, live, level=4)
            else:
                lines += ['*%s*' % escape(plain(live['species'])), '',
                          '**Armor Class** %s  ' % escape(plain(live['ac'])),
                          '**Hit Points** %s / %s  ' % (escape(plain(live['hp'])), escape(plain(live['max_hp']))),
                          '**Initiative** %s  ' % signed(live['initiative_bonus']), '',
                          '*No statblock loaded.*', '']
    while lines and lines[-1] == '':
        lines.pop()
    return '\n'.join(lines) + '\n'


def file_name(name, campaign):
    slug = re.sub(r'[^A-Za-z0-9]+', '-', name or '').strip('-').lower()[:60]
    return '%s-monsters.md' % (slug or 'campaign-%s' % campaign)
