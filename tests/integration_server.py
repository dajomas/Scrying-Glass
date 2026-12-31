"""A real Scrying Glass server process for the integration API tests (SG-TODO-045).

The server runs with a throwaway storage directory and fixed accounts; requests use the standard
library only. Cookies are kept per Browser; the integration client sends only a Bearer token.
"""
import json
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACCOUNTS = {
    'root': ('superadmin', 'super-pass-123'),
    'dm': ('admin', 'dm-pass-12345'),
    'other': ('admin', 'other-pass-123'),
    'viewer': ('client', 'viewer-pass-123'),
}


def free_ports(count):
    sockets = []
    try:
        for _ in range(count):
            sock = socket.socket()
            sockets.append(sock)
            sock.bind(('127.0.0.1', 0))
        return [sock.getsockname()[1] for sock in sockets]
    finally:
        for sock in sockets:
            sock.close()


class Server:
    def __init__(self, failure_limit=1000, extra_args=()):
        self.temp = tempfile.TemporaryDirectory(prefix='scrying-integration-')
        self.directory = Path(self.temp.name)
        self.ports = free_ports(3)
        self.admin = f'http://127.0.0.1:{self.ports[0]}'
        self.client = f'http://127.0.0.1:{self.ports[1]}'
        self.statblocks = f'http://127.0.0.1:{self.ports[2]}'
        users = '\n'.join(f'    - {{username: {name}, role: {role}, password: "{password}"}}'
                          for name, (role, password) in ACCOUNTS.items())
        self.config = self.directory / 'config.yaml'
        self.config.write_text(
            'network: {bind: "127.0.0.1", admin_port: %d, client_port: %d, statblock_port: %d}\n'
            'storage_dir: "%s"\n'
            'display: {dndbeyond_image_lookup: false, fivetools_fallback: false, open5e_lookup: false}\n'
            'security:\n%s  users:\n%s\n'
            % (*self.ports, (self.directory / 'data').as_posix(),
               f'  integration_failure_limit: {failure_limit}\n' if failure_limit else '', users),
            encoding='utf-8')
        self.log_path = self.directory / 'server.log'
        self.process = None
        self.extra_args = list(extra_args)

    def start(self, timeout=40):
        with self.log_path.open('ab') as log:
            self.process = subprocess.Popen([sys.executable, str(ROOT / 'scrying_glass_server.py'),
                                             '--config', str(self.config), *self.extra_args],
                                            cwd=self.directory, stdout=log, stderr=subprocess.STDOUT)
        deadline = time.monotonic() + timeout
        for port in self.ports:
            while True:
                if self.process.poll() is not None:
                    raise RuntimeError('Server exited early:\n' + self.log())
                try:
                    socket.create_connection(('127.0.0.1', port), timeout=0.5).close()
                    break
                except OSError:
                    if time.monotonic() > deadline:
                        raise RuntimeError('Server did not start:\n' + self.log())
                    time.sleep(0.1)
        return self

    def stop(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(10)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(10)
        self.temp.cleanup()

    def log(self):
        return self.log_path.read_text(encoding='utf-8', errors='replace') if self.log_path.exists() else ''


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Response:
    def __init__(self, status, headers, body):
        self.status, self.headers, self.body = status, headers, body

    @property
    def json(self):
        return json.loads(self.body)


class Browser:
    """Cookie-carrying client for the Admin (same-origin headers), never following redirects."""

    def __init__(self, base, cookies=True):
        self.base = base
        self.jar = CookieJar()
        handlers = [NoRedirect()] + ([urllib.request.HTTPCookieProcessor(self.jar)] if cookies else [])
        self.opener = urllib.request.build_opener(*handlers)

    def request(self, method, path, *, body=None, form=None, headers=None, raw=None):
        data, sent = None, {'Accept': 'application/json'}
        if form is not None:
            data = urllib.parse.urlencode(form).encode()
            sent['Content-Type'] = 'application/x-www-form-urlencoded'
        elif body is not None:
            data = json.dumps(body).encode()
            sent['Content-Type'] = 'application/json'
        elif raw is not None:
            data = raw
            sent['Content-Type'] = 'application/json'
        if method != 'GET':
            sent['Origin'] = self.base
        sent.update(headers or {})
        request = urllib.request.Request(self.base + path, data=data, method=method, headers=sent)
        try:
            with self.opener.open(request, timeout=30) as response:
                return Response(response.status, response.headers, response.read())
        except urllib.error.HTTPError as error:
            return Response(error.code, error.headers, error.read())

    def login(self, name):
        response = self.request('POST', '/login', form={'username': name, 'password': ACCOUNTS[name][1]})
        assert response.status == 303, (response.status, response.body)
        return response


class Integration:
    """The integration API with a Bearer token and no cookies."""

    def __init__(self, base, token):
        self.browser = Browser(base, cookies=False)
        self.token = token

    def request(self, method, path, body=None, *, headers=None, raw=None):
        sent = {} if self.token is None else {'Authorization': f'Bearer {self.token}'}
        sent.update(headers or {})
        return self.browser.request(method, '/api/integration/v1' + path, body=body, headers=sent, raw=raw)

    def get(self, path, **kwargs):
        return self.request('GET', path, **kwargs)

    def post(self, path, body=None, **kwargs):
        if body is None and kwargs.get('raw') is None:
            body = {}
        return self.request('POST', path, body, **kwargs)
