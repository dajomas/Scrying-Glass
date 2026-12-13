"""SG-TODO-037: undo one applied Battle actions row.

When a batch is applied, each row gets a receipt kept in memory: the target as it was before the
row and a digest of the target as the row left it. Undoing a row puts the target back, but only
while it is still exactly as the row left it; rows that also changed other creatures (for example
concentration effects removed when the target went down) get no receipt. Receipts are bound to the
campaign and setup, used once, and lost on restart; at most RECEIPT_LIMIT are kept.
"""
import copy
import hashlib
import json
import secrets
from collections import OrderedDict

from .scrying_glass_activity_details import hp_note, snapshot, statistics_note, statistics_snapshot
from .scrying_glass_turn_rules import can_take_turn

RECEIPT_LIMIT = 500
LABELS = {'damage': 'Damage', 'heal': 'Heal', 'miss': 'Miss', 'buff': 'Buff', 'debuff': 'Debuff',
          'temp-hp': 'Temporary HP (keep higher)', 'temp-hp-replace': 'Temporary HP (replace)',
          'reduce-stat': 'Statistics reduction', 'increase-max-hp': 'Increase Max HP'}
STAT_LABELS = {'max_hp': 'Max HP', 'strength': 'STR', 'dexterity': 'DEX', 'constitution': 'CON',
               'intelligence': 'INT', 'wisdom': 'WIS', 'charisma': 'CHA'}
NOT_UNDOABLE = 'This row also changed other creatures (for example concentration effects); use Undo instead.'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode('utf-8')).hexdigest()


def _others(context, ident):
    return digest([item for item in context.entities() if item.get('id') != ident])


def _receipts(context):
    receipts = getattr(context, 'battle_row_receipts', None)
    if receipts is None:
        receipts = context.battle_row_receipts = OrderedDict()
    return receipts


def _scope(context):
    reference = context.active_setup_reference()
    return str(context.active_campaign()), reference['name'] if reference else None


def label(source, target, action, amount, stat):
    text = LABELS.get(action, action)
    if action == 'reduce-stat' and stat:
        text += ' ' + STAT_LABELS.get(stat, stat)
    if amount is not None:
        text += f' {amount}'
    return f"{text} to {target['name']} from {source['name']}"


class RowRecorder:
    """Wraps the application of one row and produces its receipt for the response."""

    def __init__(self, context, target):
        self.context, self.target = context, target
        self.before = copy.deepcopy(target)
        self.others = _others(context, target['id'])

    def finish(self, source, action, amount, stat, critical=False):
        text = label(source, self.target, action, amount, stat) + (' (critical hit)' if critical and action == 'damage' else '')
        if _others(self.context, self.target['id']) != self.others:
            return {'undoable': False, 'label': text, 'reason': NOT_UNDOABLE}
        token = secrets.token_urlsafe(24)
        receipts = _receipts(self.context)
        receipts[token] = {'scope': _scope(self.context), 'target_id': self.target['id'], 'label': text,
                           'action': action, 'before': self.before, 'digest': digest(self.target)}
        while len(receipts) > RECEIPT_LIMIT:
            receipts.popitem(last=False)
        return {'undoable': True, 'label': text, 'token': token}


def undo_row(context, token):
    """Put the row's target back as it was before the row; refuse when it changed since."""
    if type(token) is not str or not token:
        raise context.HTTPException(422, 'A row token is required')
    receipts = _receipts(context)
    receipt = receipts.get(token)
    if receipt is None:
        raise context.HTTPException(410, 'This row can no longer be undone (already undone, too old, '
                                         'or the server was restarted).')
    if receipt['scope'] != _scope(context):
        raise context.HTTPException(409, 'The campaign or setup changed; this row can no longer be undone.')
    target = context.entity(receipt['target_id'])
    if target is None:
        raise context.HTTPException(409, 'The target no longer exists; this row can no longer be undone.')
    if digest(target) != receipt['digest']:
        raise context.HTTPException(409, f"{target['name']} changed after this row was applied; a row can only "
                                         'be undone while its target is exactly as the row left it.')
    after = copy.deepcopy(target)
    context.remember_turn_successors()
    target.clear()
    target.update(copy.deepcopy(receipt['before']))
    context.clean_order()
    if can_take_turn(target):
        context.insert_into_battle_order(target)
    if receipt['action'] in ('reduce-stat', 'increase-max-hp'):
        change = statistics_note(target, statistics_snapshot(after))
    elif snapshot(after) != snapshot(target):
        change = hp_note(target, snapshot(after))
    else:
        change = f"{target['name']}: no change"
    context.features.log('row-undone', target, None, note=f"Undo of {receipt['label']}; {change}")
    del receipts[token]
    return {'undone': receipt['label'], 'target_id': target['id']}
