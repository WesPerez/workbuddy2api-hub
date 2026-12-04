#!/usr/bin/env python3
"""Start the installed archive on loopback with empty, isolated state."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

runtime = Path(sys.argv[1]).resolve()
expected = sys.argv[2]
assert json.loads((runtime / 'release.json').read_text())['commit'] == expected
with tempfile.TemporaryDirectory(prefix='workbuddy-http-') as temporary:
    state = Path(temporary)
    (state / 'accounts').mkdir()
    with socket.socket() as listener:
        listener.bind(('127.0.0.1', 0))
        port = listener.getsockname()[1]
    env = {'PATH': os.environ['PATH'], 'HOME': str(state), 'USERPROFILE': str(state),
           'PYTHONDONTWRITEBYTECODE': '1', 'WB_DATA_DIR': str(state),
           'ACCOUNTS_DIR': str(state / 'accounts'), 'WB_PROXY_USAGE_DIR': str(state / 'usage')}
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    def get(path):
        try:
            response = opener.open(f'http://127.0.0.1:{port}{path}', timeout=2)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            return response.status, response.headers.get_content_type(), response.read()
    with (state / 'service.log').open('w+') as log:
        process = subprocess.Popen([sys.executable, '-B', str(runtime / 'wb_proxy.py'),
            '--host', '127.0.0.1', '--port', str(port), '--api-key', 'ci-isolated-key',
            '--panel-password', 'ci-isolated-password', '--accounts-dir', str(state / 'accounts'),
            '--usage-dir', str(state / 'usage')], cwd=state, env=env, stdout=log, stderr=log)
        try:
            deadline = time.monotonic() + 20
            while True:
                assert process.poll() is None, 'Packaged service exited before readiness'
                try:
                    status, _, raw = get('/healthz')
                    if status == 200:
                        break
                except (OSError, urllib.error.URLError):
                    pass
                if time.monotonic() >= deadline:
                    raise AssertionError('Packaged service did not become ready')
                time.sleep(0.1)
            health = json.loads(raw)
            assert health['ok'] and health['commit'] == expected, health
            status, ctype, page = get('/')
            assert status == 200 and ctype == 'text/html' and b'<html' in page.lower()
            assert get('/accounts')[0] == 401
            assert get('/v1/models')[0] == 401
            status, _, raw = get('/health')
            assert status == 200 and json.loads(raw)['accounts'] == 0
            print('Packaged runtime: exact SHA, health, dashboard and authentication passed')
        except BaseException:
            log.seek(0)
            print(log.read()[-12000:], file=sys.stderr)
            raise
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
