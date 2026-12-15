"""SG-TODO-040: export the activity logs of every setup of a campaign in one file.

One combined file (CSV or JSON) with a Setup column, grouped per setup: an encounter that is not
saved as a setup first (setup null / empty), then the saved setups in name order; entries in time
order within a setup. The active setup's log is read from the live tracker. The CSV uses the same
formula guard as the per-setup export.
"""
import csv
import io
import json
import re

FIELDS = ('id', 'timestamp', 'round', 'active_combatant_id', 'active_combatant', 'active_combatant_state',
          'target_combatant_id', 'target_combatant', 'target_combatant_state', 'action', 'amount', 'critical', 'note')
FORMULA_PREFIXES = ('=', '+', '-', '@', '\t', '\r', '\n', '＝', '＋', '－', '＠')


def spreadsheet_safe(value):
    return f"'{value}" if isinstance(value, str) and value.startswith(FORMULA_PREFIXES) else value


def collect(context, campaign):
    """[(setup name or None, entries)] for the campaign, in export order."""
    campaign = str(campaign)
    try:
        active_campaign = str(context.active_campaign())
    except context.HTTPException:
        active_campaign = None
    live = campaign == active_campaign
    reference = context.active_setup_reference() if live else None
    active = reference['name'] if reference and str(reference.get('campaign_id')) == campaign else None
    current = [entry for entry in context.STATE.get('activity_log', []) if isinstance(entry, dict)] if live else []
    groups = []
    if live and active is None and current:
        groups.append((None, current))
    for name in context.STORAGE.list_setups(campaign):
        if name == active:
            entries = current
        else:
            entries = [entry for entry in (context.STORAGE.load_setup(campaign, name) or {}).get('activity_log', [])
                       if isinstance(entry, dict)]
        groups.append((name, entries))
    return [(name, sorted(entries, key=lambda entry: str(entry.get('timestamp', ''))))
            for name, entries in groups]


def rows(context, campaign):
    return [{'setup': name, **entry} for name, entries in collect(context, campaign) for entry in entries]


def json_text(context, campaign):
    return json.dumps(rows(context, campaign), indent=2, ensure_ascii=False)


def csv_text(context, campaign):
    output = io.StringIO(newline='')
    names = ('setup',) + FIELDS
    writer = csv.DictWriter(output, fieldnames=names, extrasaction='ignore')
    writer.writeheader()
    for row in rows(context, campaign):
        writer.writerow({field: spreadsheet_safe(row.get(field) if row.get(field) is not None else '')
                         for field in names})
    return output.getvalue()


def file_name(context, campaign, extension):
    name = (context.read_campaigns().get('campaigns', {}).get(str(campaign)) or {}).get('name') or ''
    slug = re.sub(r'[^A-Za-z0-9]+', '-', name).strip('-').lower()[:60]
    return f"{slug or 'campaign-' + str(campaign)}-activity-logs.{extension}"
