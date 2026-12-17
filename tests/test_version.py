"""The Scrying Glass version is shown next to the name in every view."""
import re
import unittest

from python.scrying_glass_version import VERSION, brand


class VersionTests(unittest.TestCase):
    def test_semantic_version(self):
        self.assertRegex(VERSION, r'^\d+\.\d+\.\d+$')
        self.assertGreaterEqual(tuple(map(int, VERSION.split('.'))), (3, 0, 0))

    def test_every_view_shows_it_next_to_the_name(self):
        from web_html.admin_html import ADMIN_HTML
        from web_html.client_html import CLIENT_HTML
        from web_html.login_html import LOGIN
        from web_html.statblock_html import STATBLOCK_HTML
        for name, page in (('admin', ADMIN_HTML), ('client', CLIENT_HTML), ('statblocks', STATBLOCK_HTML),
                           ('login', LOGIN)):
            self.assertNotIn('{{SG_VERSION}}', page, name)
            self.assertRegex(page, r'Scrying Glass <span class="sg-version"[^>]*>v' + re.escape(VERSION) + '</span>',
                             name)

    def test_brand_replaces_every_placeholder(self):
        self.assertEqual(brand('{{SG_VERSION}}/{{SG_VERSION}}'), f'{VERSION}/{VERSION}')


if __name__ == '__main__':
    unittest.main()
