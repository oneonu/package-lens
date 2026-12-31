"""Loopback-only interface for the Package Lens auditor."""
import json
import secrets
import sys
import tempfile
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

from package_lens import audit
from replay import build_pair
from examples import archive, sample

MAX = 128 * 1024 * 1024


def example():
    return archive(sample('Assets/Kit/Editor/Loader.cs', b'const string p="Assets/Private/Level.unity";')
                   + sample('Assets/Kit/Lamp.prefab', b'm: {guid: ' + b'c'*32 + b'}', 'b'*32)
                   + sample('Assets/Scratch/Notes.txt', b'Work in progress', 'd'*32)
                   + sample('Assets/Kit/Glow.mat', b'%YAML 1.1\nm: {guid: ' + b'c'*32 + b'}', 'e'*32))


def inspect(data, root):
    root = root.strip().rstrip('/')
    if root and (root.split('/')[0] != 'Assets' or any(
            part in ('', '.', '..') for part in root.split('/')) or '\\' in root):
        raise ValueError('Enter a folder like Assets/Kit or leave it blank.')
    with tempfile.TemporaryDirectory() as folder:
        package = Path(folder) / 'input.unitypackage'
        package.write_bytes(data)
        return audit(package, [root] if root else [])


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_data(self, status, data, mime='application/json'):
        self.send_response(status)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('Content-Security-Policy', "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'")
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def valid(self, suffixes):
        return (self.headers.get('Host') == self.server.host and
                self.path in [self.server.prefix + s for s in suffixes])

    def do_GET(self):
        if not self.valid(['']):
            return self.send_error(404)
        self.send_data(200, Path(__file__).with_name('interface.html').read_bytes(), 'text/html')

    def do_POST(self):
        if not self.valid(['scan', 'demo', 'pair']) or self.headers.get('Origin') != 'http://' + self.server.host:
            return self.send_error(403)
        try:
            size = int(self.headers.get('Content-Length', '-1'))
            if not 0 <= size <= MAX:
                raise ValueError('Use the CLI for files over 128 MiB.')
            if self.path.endswith('/pair'):
                if size > 200:
                    raise ValueError('Invalid request.')
                spec = json.loads(self.rfile.read(size))
                pair = build_pair(spec['kind'], spec['count'])
                return self.send_data(200, pair, 'application/zip')
            data = example() if self.path.endswith('/demo') else self.rfile.read(size)
            result = inspect(data, unquote(self.headers.get('X-Root', '')))
        except Exception as exc:
            message = str(exc) if type(exc) is ValueError else 'Cannot read this export. Check the archive format.'
            return self.send_data(400, json.dumps({'error': message}).encode())
        self.send_data(200, json.dumps(result).encode())


def make_server():
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    server.host = '127.0.0.1:' + str(server.server_port)
    server.prefix = '/' + secrets.token_urlsafe(24) + '/'
    return server


def serve():
    with make_server() as server:
        url = 'http://' + server.host + server.prefix
        print(url, flush=True)
        print('Press Ctrl+C to stop Package Lens.')
        if '--editor' not in sys.argv:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    serve()
