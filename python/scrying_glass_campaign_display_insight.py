"""SG-TODO-043: a Campaign insights card shown full screen on the Client Display.

The Admin renders the card as a PNG (the same image as Download PNG) and uploads it; it is stored
as the campaign attributes `display_insight` (`/media/<name>.png`) and `display_insight_title` (the
view's name). Every Client Display of that campaign shows the image until the Admin hides it,
during a battle or not. Players get only the image, never the insights data. Replacing or hiding
the card deletes the previous image file.
"""
import re

KEY = 'display_insight'
TITLE = 'display_insight_title'
OWN_FILE = re.compile(r'^/media/([0-9a-f]{32}\.png)$')
TITLES = {'Campaign recap', 'Session awards', 'Party performance', 'Encounter report', 'Foes defeated and XP'}


def get(meta):
    """{'image', 'title'} from a campaign's metadata, or None."""
    image = meta.get(KEY) if isinstance(meta, dict) else None
    if not isinstance(image, str) or not OWN_FILE.match(image):
        return None
    title = meta.get(TITLE)
    return {'image': image, 'title': title if isinstance(title, str) else 'Campaign insights'}


def _remove_file(context, image):
    match = OWN_FILE.match(image or '')
    if match:
        path = context.UPLOAD_DIR / match.group(1)
        try:
            path.unlink()
        except FileNotFoundError:
            pass


def put(context, campaign, image, title):
    """Show `image` (a saved upload) on the campaign's displays, replacing any shown card."""
    if not OWN_FILE.match(image or ''):
        _remove_file(context, image)
        raise context.HTTPException(422, 'The insights card must be a PNG image')
    data = context.read_campaigns()
    meta = data['campaigns'].get(str(campaign))
    if meta is None:
        _remove_file(context, image)
        raise context.HTTPException(404, 'Campaign not found')
    previous = meta.get(KEY)
    meta[KEY] = image
    meta[TITLE] = title if title in TITLES else 'Campaign insights'
    context.write_campaigns(data)
    if previous != image:
        _remove_file(context, previous)
    return get(meta)


def clear(context, campaign):
    """Hide the card on the campaign's displays."""
    data = context.read_campaigns()
    meta = data['campaigns'].get(str(campaign))
    if meta is None:
        raise context.HTTPException(404, 'Campaign not found')
    previous = meta.pop(KEY, None)
    meta.pop(TITLE, None)
    context.write_campaigns(data)
    _remove_file(context, previous)
