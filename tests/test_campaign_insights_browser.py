"""SG-TODO-043: the Campaign insights modal in a browser (views, controls, PNG download, Show and
Hide on display) and the card on the Client Display.

Requires Playwright and its Chromium browser. The modal is served from a stub origin; the data is
the real insights of the two-session campaign in test_campaign_insights.
"""
import json
import struct
import unittest
import zlib
from pathlib import Path
from playwright.sync_api import sync_playwright

import test_campaign_insights as fixture
from python.scrying_glass_campaign_insights import insights

ROOT = Path(__file__).resolve().parents[1]


def campaign_data():
    class Data(fixture.InsightsFixture, unittest.TestCase):
        def runTest(self):
            pass
    case = Data()
    case.setUp()
    try:
        data = insights(case.c, case.campaign)
    finally:
        case.tearDown()
    data['campaign_name'] = 'Ashen Vale'
    return data


class InsightsPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = campaign_data()
        cls.p = sync_playwright().start()
        cls.browser = cls.p.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.p.stop()

    def open(self, status=200, body=None, campaign={'id': '1', 'name': 'Ashen Vale'}):
        modal = (ROOT / 'templates/admin/155_campaign_insights_modal.html').read_text(encoding='utf-8')
        html = ('<!doctype html><html><body><button id="openCampaignInsights" type="button">Campaign insights</button>'
                + modal + '</body></html>')
        context = self.browser.new_context(accept_downloads=True)
        self.addCleanup(context.close)
        page = context.new_page()
        self.requests = []

        def serve(route):
            request = route.request
            if request.url == 'http://insights.test/':
                return route.fulfill(body=html, content_type='text/html')
            if '/display-insight' in request.url:
                self.requests.append((request.method, request.url, request.post_data_buffer))
                posted = request.post_data_buffer or b''
                title = next((name for name in ('Campaign recap', 'Session awards', 'Party performance',
                                                'Encounter report', 'Foes defeated and XP') if name.encode() in posted), None)
                shown = {'image': '/media/' + 'a' * 32 + '.png', 'title': title} if request.method == 'POST' else None
                return route.fulfill(content_type='application/json',
                                     body=json.dumps({'campaign_id': '1', 'display_insight': shown}))
            if '/api/' in request.url:
                self.requests.append((request.method, request.url, None))
                return route.fulfill(status=status, content_type='application/json',
                                     body=json.dumps(self.data if body is None else body))
            return route.fulfill(status=404, body='')
        page.route('**/*', serve)
        page.goto('http://insights.test/')
        page.evaluate('campaign => { window.activeCampaign = () => campaign; }', campaign)
        page.add_script_tag(content=(ROOT / 'static/campaign-insights.js').read_text(encoding='utf-8'))
        page.click('#openCampaignInsights')
        return page

    def card_text(self, page, view):
        return page.locator(f'#{view}Card svg').text_content()

    def test_recap_is_the_first_view(self):
        page = self.open()
        page.wait_for_selector('#recapCard svg')
        self.assertEqual(self.requests[0], ('GET', 'http://insights.test/api/campaigns/1/insights', None))
        self.assertTrue(page.locator('#campaignInsightsModal').is_visible())
        text = self.card_text(page, 'recap')
        for part in ('Ashen Vale', 'Sessions 1–2 · 2 encounters · 3 heroes', '128', '1,300 XP earned', '70%',
                     '7 hits (2 critical) · 3 misses', 'Borin → Ogre', 'Cara held on at 0 HP with one failed death save'):
            self.assertIn(part, text)
        self.assertEqual(page.locator('#recapTab').get_attribute('aria-selected'), 'true')
        self.assertTrue(page.locator('#recapCard svg').get_attribute('aria-label').startswith('Campaign recap. 128 damage dealt'))

    def test_tabs_and_session_choice(self):
        page = self.open()
        page.wait_for_selector('#recapCard svg')
        page.click('#awardsTab')
        self.assertTrue(page.locator('#awardsView').is_visible())
        self.assertFalse(page.locator('#recapView').is_visible())
        self.assertIn('ASHEN VALE · ALL SESSIONS', self.card_text(page, 'awards'))
        self.assertIn('Ilse', self.card_text(page, 'awards'))
        self.assertEqual(page.locator('#awardsSession option').all_text_contents(),
                         ['All sessions', 'Session 2 · Dec 11, 2026', 'Session 1 · Dec 10, 2026'])
        page.select_option('#awardsSession', '2026-12-10')
        self.assertIn('SESSION 1 · DEC 10, 2026', self.card_text(page, 'awards'))
        self.assertIn('20 damage', self.card_text(page, 'awards'))
        page.click('#partyTab')
        text = self.card_text(page, 'party')
        self.assertIn('Damage dealt per session', text)
        self.assertIn('100% 4/4', text)
        page.select_option('#partySession', '2026-12-11')
        self.assertNotIn('Damage dealt per session', self.card_text(page, 'party'))

    def test_party_charts_side_by_side(self):
        page = self.open()
        page.wait_for_selector('#recapCard svg')
        page.click('#partyTab')
        info = page.evaluate("""() => {
            const svg = document.querySelector('#partyCard svg');
            const texts = [...svg.querySelectorAll('text')];
            const title = name => { const box = texts.find(node => node.textContent === name).getBBox(); return {x: box.x, y: box.y}; };
            const fills = [...svg.querySelectorAll('rect[fill^="url(#party-"]')].map(node => node.getAttribute('fill'));
            const keys = texts.filter(node => ['Critical hits', 'Hits', 'Misses'].includes(node.textContent))
                .map(node => [node.textContent, Math.round(node.getBBox().x)]);
            return {sessions: title('Damage dealt per session'), hits: title('Hits and misses'), fills, keys,
                    values: texts.filter(node => node.getAttribute('font-size') === '16' && / \\/ \\d+$/.test(node.textContent))
                        .map(node => node.textContent)};
        }""")
        self.assertAlmostEqual(info['sessions']['y'], info['hits']['y'], delta=1)  # one row, two charts
        self.assertGreater(info['hits']['x'], 550)                                   # right half
        self.assertEqual(info['values'], ['4 (1 crit) / 0', '3 (1 crit) / 3'])     # Borin, Ilse (Cara has no attacks)
        self.assertEqual(info['fills'][:3], ['url(#party-critical-0)', 'url(#party-critical-1)', 'url(#party-miss-1)'])
        self.assertEqual([name for name, _ in sorted(info['keys'], key=lambda key: key[1])], ['Critical hits', 'Hits', 'Misses'])
        page.select_option('#partySession', '2026-12-11')  # one session: Hits and misses alone, full width
        text = self.card_text(page, 'party')
        self.assertNotIn('Damage dealt per session', text)
        self.assertIn('Hits and misses', text)

    def test_encounter_choice(self):
        page = self.open()
        page.wait_for_selector('#recapCard svg')
        page.click('#encounterTab')
        self.assertEqual(page.locator('#encounterSetup option').all_text_contents(),
                         ['Crypt · Session 1', 'Bridge · Session 2'])
        text = self.card_text(page, 'encounter')
        for part in ('4 rounds', '69 / 26', '3 of 3', 'Borin defeats Ghast, the last foe', 'Who hit whom'):
            self.assertIn(part, text)
        page.select_option('#encounterSetup', '1')
        self.assertIn('Bridge', self.card_text(page, 'encounter'))
        self.assertIn('1 of 1', self.card_text(page, 'encounter'))

    def test_png_download(self):
        page = self.open()
        page.wait_for_selector('#recapCard svg')
        page.click('#foesTab')
        self.assertIn('1,300', self.card_text(page, 'foes'))
        with page.expect_download() as download:
            page.click('#foesDownload')
        self.assertEqual(download.value.suggested_filename, 'ashen-vale-foes.png')
        content = Path(download.value.path()).read_bytes()
        self.assertTrue(content.startswith(b'\x89PNG\r\n\x1a\n'))
        width = int.from_bytes(content[16:20], 'big')
        self.assertEqual(width, 2400)  # twice the 1200-pixel card
        self.assertEqual(page.locator('#insightsStatus').text_content(), 'Downloaded ashen-vale-foes.png.')

    def posts(self):
        # A beacon to /display-insight/hide is a take-off, like DELETE.
        return [('DELETE' if url.endswith('/hide') else method, body)
                for method, url, body in self.requests if '/display-insight' in url]

    def wait_display(self, page, text):
        page.wait_for_function("t => document.getElementById('insightsDisplayState').textContent === t", arg=text)

    def test_the_display_follows_the_modal(self):
        page = self.open()
        self.wait_display(page, "Shown on the players' display: Campaign recap.")  # opening shows the first card
        method, body = self.posts()[-1]
        self.assertEqual(method, 'POST')
        self.assertIn(b'filename="ashen-vale-recap.png"', body)
        self.assertIn(b'\x89PNG\r\n\x1a\n', body)
        page.click('#partyTab')
        self.wait_display(page, "Shown on the players' display: Party performance.")
        self.assertIn(b'Party performance', self.posts()[-1][1])
        page.select_option('#partySession', '2026-12-11')  # a new session choice is sent too
        page.wait_for_timeout(600)
        self.assertEqual(len([m for m, _ in self.posts() if m == 'POST']), 3)
        self.assertFalse(page.locator('#recapShow').count() or page.locator('#insightsHide').count())  # no buttons

    def test_quick_clicks_send_only_the_last_card(self):
        page = self.open()
        self.wait_display(page, "Shown on the players' display: Campaign recap.")
        before = len(self.posts())
        for tab in ('#awardsTab', '#partyTab', '#encounterTab', '#foesTab'):
            page.click(tab)
        self.wait_display(page, "Shown on the players' display: Foes defeated and XP.")
        page.wait_for_timeout(400)
        self.assertEqual(len(self.posts()) - before, 1)

    def test_closing_the_modal_takes_the_card_off(self):
        page = self.open()
        self.wait_display(page, "Shown on the players' display: Campaign recap.")
        page.click('#closeCampaignInsights')
        page.wait_for_timeout(300)
        self.assertEqual(self.posts()[-1][0], 'DELETE')

    def test_leaving_the_admin_page_takes_the_card_off(self):
        # pagehide fires on closing and reloading; the e2e test covers a real reload and close (the
        # stub here cannot intercept a request sent while the page unloads).
        page = self.open()
        self.wait_display(page, "Shown on the players' display: Campaign recap.")
        page.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide'))")
        page.wait_for_timeout(300)
        self.assertEqual(self.requests[-1][:2], ('POST', 'http://insights.test/api/campaigns/1/display-insight/hide'))

    def test_leaving_without_a_card_sends_nothing(self):
        page = self.open(campaign=None)
        page.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide'))")
        page.wait_for_timeout(200)
        self.assertEqual(self.posts(), [])

    def test_closing_during_an_upload_takes_the_late_card_off(self):
        page = self.open()
        self.wait_display(page, "Shown on the players' display: Campaign recap.")
        page.click('#partyTab')
        page.keyboard.press('Escape')  # before the party card is sent
        page.wait_for_timeout(800)
        self.assertEqual(self.posts()[-1][0], 'DELETE')

    def test_close_and_reopen(self):
        page = self.open()
        page.wait_for_selector('#recapCard svg')
        page.keyboard.press('Escape')
        self.assertFalse(page.locator('#campaignInsightsModal').is_visible())
        self.assertEqual(page.evaluate('document.activeElement.id'), 'openCampaignInsights')
        page.click('#openCampaignInsights')
        page.wait_for_selector('#recapCard svg')
        page.click('#closeCampaignInsights')
        self.assertFalse(page.locator('#campaignInsightsModal').is_visible())

    def test_no_active_campaign(self):
        page = self.open(campaign=None)
        self.assertEqual(page.locator('#insightsStatus').text_content(), 'There is no active campaign.')
        page.wait_for_timeout(400)
        self.assertEqual(self.requests, [])

    def test_refusal_is_shown(self):
        page = self.open(status=403, body={'detail': 'This campaign is not assigned to you'})
        page.wait_for_function("document.getElementById('insightsStatus').textContent.includes('could not')")
        self.assertEqual(page.locator('#insightsStatus').text_content(),
                         'Campaign insights could not be loaded: This campaign is not assigned to you')
        self.assertFalse(page.locator('#insightsViews').is_visible())

    def test_empty_campaign(self):
        empty = {**self.data, 'sessions': [], 'encounters': [], 'per_session': {}, 'party': [],
                 'awards': {'heaviest': None, 'medic': None, 'sharpshooter': None, 'cursed': None},
                 'recap': {**self.data['recap'], 'sessions': [], 'encounters': 0, 'biggest': None, 'share': [],
                           'closest_call': None, 'hit_rate': None},
                 'foes': {**self.data['foes'], 'defeated': 0, 'xp': 0, 'xp_unknown': 0, 'kinds': 0, 'creatures': [],
                          'sessions': [], 'foes': []}}
        page = self.open(body=empty)
        page.wait_for_selector('#recapCard svg')
        self.assertIn('No sessions yet', self.card_text(page, 'recap'))
        page.click('#awardsTab')
        self.assertIn('Nobody yet', self.card_text(page, 'awards'))
        page.click('#encounterTab')
        self.assertTrue(page.locator('#encounterEmpty').is_visible())
        page.click('#foesTab')
        self.assertIn('No foes defeated yet.', self.card_text(page, 'foes'))

    def test_long_names_fit(self):
        long = json.loads(json.dumps(self.data).replace('Borin', 'Dwayne \\"the stalk\\" Johanson')
                          .replace('Ilse', 'Johannes de Doper van Oud-Beijerland'))
        page = self.open(body=long)
        page.wait_for_selector('#recapCard svg')
        page.click('#partyTab')
        # Every table cell stays left of the next column: no text box overlaps another in its row.
        overlaps = page.evaluate('''() => {
            const texts = [...document.querySelectorAll('#partyCard svg text')].map(node => node.getBBox());
            let count = 0;
            for (const a of texts) for (const b of texts)
                if (a !== b && Math.abs(a.y - b.y) < 4 && a.x < b.x && a.x + a.width > b.x + 1) count += 1;
            return count;
        }''')
        self.assertEqual(overlaps, 0)
        text = self.card_text(page, 'party')
        self.assertIn('Dwayne "the stalk" Johanson', text)  # fits in full
        page.click('#awardsTab')
        shortened = page.locator('#awardsCard svg text', has_text='Johannes de Doper van').first
        self.assertTrue(shortened.evaluate("node => node.firstChild.textContent.endsWith('…')"))
        self.assertEqual(shortened.locator('title').text_content(), 'Johannes de Doper van Oud-Beijerland')


def png(width, height):
    """A plain grey PNG of the given size."""
    chunk = lambda kind, data: struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    rows = b''.join(b'\x00' + b'\x80' * width for _ in range(height))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 0, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))


class DisplayInsightTests(unittest.TestCase):
    """The Client Display shows the card the Admin chose, full screen, until it is hidden."""

    def test_overlay_follows_the_state(self):
        html = (ROOT / 'web_html/client_html.py').read_text(encoding='utf-8')
        overlay = html[html.index('<div id="displayInsight"'):html.index('</div>', html.index('<div id="displayInsight"')) + 6]
        css = (ROOT / 'static/display-insight.css').read_text(encoding='utf-8')
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            tall = png(1200, 2400)  # a card taller than the screen
            page.route('**/*', lambda route: route.fulfill(body=tall, content_type='image/png')
                       if '/media/' in route.request.url else route.fulfill(body='<!doctype html>', content_type='text/html'))
            page.goto('http://display.test/')
            page.set_content(f'<style>{css}</style><main>battle</main>{overlay}')
            page.add_script_tag(content=(ROOT / 'static/display-insight.js').read_text(encoding='utf-8'))
            render = 'state => window.renderDisplayInsight(state)'
            image = '/media/' + 'b' * 32 + '.png'
            page.evaluate(render, {'display': {'insight': {'image': image, 'title': 'Campaign recap'}}})
            self.assertTrue(page.locator('#displayInsight').is_visible())
            self.assertEqual(page.locator('#displayInsightImage').get_attribute('src'), image)
            self.assertEqual(page.locator('#displayInsightImage').get_attribute('alt'), 'Campaign insights: Campaign recap')
            box = page.locator('#displayInsight').bounding_box()
            viewport = page.viewport_size
            self.assertEqual((box['width'], box['height']), (viewport['width'], viewport['height']))
            page.wait_for_function("document.getElementById('displayInsightImage').complete")
            picture = page.locator('#displayInsightImage').bounding_box()
            self.assertGreater(picture['height'], 0)
            self.assertLessEqual(picture['y'] + picture['height'], viewport['height'])  # never cropped
            self.assertLessEqual(picture['x'] + picture['width'], viewport['width'])
            page.evaluate(render, {'display': {'insight': {'image': 'https://example.test/x.png', 'title': 'X'}}})
            self.assertFalse(page.locator('#displayInsight').is_visible())  # only the campaign's own PNGs
            page.evaluate(render, {'display': {}})
            self.assertFalse(page.locator('#displayInsight').is_visible())
            self.assertIsNone(page.locator('#displayInsightImage').get_attribute('src'))
            browser.close()


if __name__ == '__main__':
    unittest.main()
