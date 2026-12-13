"""SG-TODO-039: a campaign background shown on the Client Display while no battle is running.

Stored as the campaign attribute `idle_background` (campaigns_attributes; removed with the
campaign): a colour, a CSS background value or `url("/media/...")` of an uploaded image, like a
setup background. Shown when the battle round is 0: before Start battle and after End battle.
"""
KEY = 'idle_background'
LIMIT = 4096


def get(context, campaign):
    value = context.read_campaigns().get('campaigns', {}).get(str(campaign), {}).get(KEY)
    return value if isinstance(value, str) and value.strip() else None


def validate(value):
    """A stripped background value of 1-4,096 characters, or None to remove it."""
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError('The background must be text')
    value = value.strip()
    if not value:
        return None
    if len(value) > LIMIT:
        raise ValueError('The background is longer than 4,096 characters')
    return value


def put(context, campaign, value):
    data = context.read_campaigns()
    meta = data['campaigns'].get(str(campaign))
    if meta is None:
        raise context.HTTPException(404, 'Campaign not found')
    if value is None:
        meta.pop(KEY, None)
    else:
        meta[KEY] = value
    context.write_campaigns(data)
