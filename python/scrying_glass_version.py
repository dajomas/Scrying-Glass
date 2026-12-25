"""The Scrying Glass version, shown next to the name in the Admin, the Client Display and the
statblock viewer, and reported by the integration API.

Semantic versioning: the minor number goes up for every released feature or behaviour change, the
patch number for a fix only; the major number only when the user says so (see
CLAUDE_INSTRUCTIONS.md, "Version number"). Documentation-only commits do not change it.
"""

VERSION = '3.1.2'


def brand(html):
    """Put the version into a page's `{{SG_VERSION}}` placeholders."""
    return html.replace('{{SG_VERSION}}', VERSION)
