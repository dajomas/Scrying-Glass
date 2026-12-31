"""Requirements from SPEC.md that had no test: outbound requests, bundle size, configuration.

Each test names the requirement it verifies (SG-SPEC-<area>-<number>).
"""
import ast
import json
import re
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PROVIDER_HOSTS = {'www.dndbeyond.com', 'dndbeyond.com', '5e.tools', 'api.open5e.com'}
# The modules that may make outbound requests: the three providers, images from them, the
# statblock fetcher, and the server module (which wires the fetchers to the services).
NETWORK_MODULES = {'scrying_glass_dndbeyond.py', 'scrying_glass_fivetools.py', 'scrying_glass_fivetools_fetch.py',
                   'scrying_glass_open5e.py', 'scrying_glass_service_images.py', 'scrying_glass_statblock_sources.py',
                   'scrying_glass_server.py'}


def network_imports(path):
    tree = ast.parse(path.read_text(encoding='utf-8'))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module in ('urllib.request', 'http.client', 'requests', 'httpx',
                                                               'aiohttp', 'socket'):
            names.add(node.module)
        elif isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names
                         if alias.name in ('urllib.request', 'http.client', 'requests', 'httpx', 'aiohttp'))
    return names


class OutboundRequestTests(unittest.TestCase):
    """SG-SPEC-010-013: outbound requests go only to D&D Beyond, 5e.tools and Open5e, bounded and without
    credentials (switching providers off is tested in test_lookup_provider_settings)."""

    def test_only_the_provider_modules_make_requests(self):
        modules = [*sorted((ROOT / 'python').glob('*.py')), ROOT / 'scrying_glass_server.py']
        users = {path.name for path in modules if network_imports(path)}
        self.assertLessEqual(users, NETWORK_MODULES, users - NETWORK_MODULES)

    def test_default_endpoints_are_the_three_providers_over_https(self):
        from python.scrying_glass_init import DEFAULT_CONFIG
        display = DEFAULT_CONFIG['display']
        for key in ('fivetools_data_base_url', 'fivetools_image_base_url', 'open5e_base_url'):
            parts = urlsplit(display[key])
            self.assertEqual(parts.scheme, 'https', key)
            self.assertIn(parts.hostname, PROVIDER_HOSTS, key)
        for path in NETWORK_MODULES:
            text = (ROOT / ('' if path == 'scrying_glass_server.py' else 'python') / path).read_text(encoding='utf-8')
            for url in re.findall(r'https?://[A-Za-z0-9.-]+', text):
                self.assertIn(urlsplit(url).hostname, PROVIDER_HOSTS | {'localhost'}, (path, url))

    def test_requests_carry_no_credentials(self):
        for path in NETWORK_MODULES:
            text = (ROOT / ('' if path == 'scrying_glass_server.py' else 'python') / path).read_text(encoding='utf-8')
            self.assertNotRegex(text, r"['\"](Authorization|Cookie|Proxy-Authorization)['\"]\s*:", path)

    def test_every_urlopen_has_a_timeout(self):
        for path in NETWORK_MODULES:
            text = (ROOT / ('' if path == 'scrying_glass_server.py' else 'python') / path).read_text(encoding='utf-8')
            for call in re.findall(r'urlopen\([^)]*\)', text):
                self.assertIn('timeout=', call, (path, call))

    def test_the_statblock_fetcher_refuses_other_hosts_and_credentials(self):
        from python.scrying_glass_statblock_sources import ProviderFetcher, SourceError
        fetch = ProviderFetcher({'5e.tools'})
        for url in ('https://evil.example/data.json', 'http://5e.tools/data.json',
                    'https://user:secret@5e.tools/data.json'):
            with self.assertRaises(SourceError, msg=url):
                fetch(url, deadline=time.monotonic() + 5)


class BundleSizeTests(unittest.TestCase):
    def test_100_009_bundle_file_limit(self):
        """SG-SPEC-100-009: a bundle file over the limit (100 MiB) is refused with 413 before it is read."""
        from python import scrying_glass_campaign_bundle as bundles

        class Refused(Exception):
            def __init__(self, status, detail):
                super().__init__(detail)
                self.status_code = status
        context = SimpleNamespace(HTTPException=Refused)
        self.assertEqual(bundles.BUNDLE_LIMIT, 100 * 1024 * 1024)
        with patch.object(bundles, 'BUNDLE_LIMIT', 1024):
            with self.assertRaises(Refused) as caught:
                bundles.import_bundle(context, b'x' * 1025)
        self.assertEqual(caught.exception.status_code, 413)
        self.assertEqual((bundles.EXPANDED_LIMIT, bundles.MANIFEST_LIMIT), (100 * 1024 * 1024, 10 * 1024 * 1024))


class ConfigurationTests(unittest.TestCase):
    """SG-SPEC-150-004: configuration from YAML (or JSON) merged over the defaults, validated; the
    command-line options override it (tested against the server in test_spec_server_options)."""

    def load(self, text, suffix='.yaml'):
        from python.scrying_glass_init import load_config
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ('config' + suffix)
            path.write_text(text, encoding='utf-8')
            return load_config(path)

    def test_defaults_without_a_file(self):
        from python.scrying_glass_init import load_config
        config = load_config(None)
        self.assertEqual(config['network'], {'bind': '0.0.0.0', 'admin_port': 3000, 'client_port': 3100,
                                             'statblock_port': 3200})

    def test_yaml_and_json_merge_over_the_defaults(self):
        config = self.load('network: {admin_port: 4000}\ndisplay: {open5e_lookup: false}\n')
        self.assertEqual((config['network']['admin_port'], config['network']['client_port']), (4000, 3100))
        self.assertIs(config['display']['open5e_lookup'], False)
        self.assertTrue(config['display']['fivetools_fallback'])
        self.assertEqual(self.load(json.dumps({'network': {'client_port': 4100}}), '.json')['network']['client_port'], 4100)

    def test_invalid_configuration_is_refused(self):
        for text in ('- a list\n', 'display: 5\n', 'display: {open5e_lookup: maybe}\n'):
            with self.assertRaises(ValueError, msg=text):
                self.load(text)


if __name__ == '__main__':
    unittest.main()
