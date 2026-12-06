#!/usr/bin/env python3
"""Start the local API and dashboard; stop only processes this launcher owns."""
import argparse
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


def available(port):
    with socket.socket() as sock:
        try:
            sock.bind(('127.0.0.1', port))
        except OSError as exc:
            raise RuntimeError(f'Port {port} is occupied. Choose another port; existing services are left running.') from exc


def ready(url, process, timeout=60):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f'Service exited with code {process.returncode}: {url}')
        try:
            with urlopen(url, timeout=1) as response:
                if response.status == 200:
                    return
        except OSError:
            pass
        time.sleep(0.25)
    raise RuntimeError(f'Service did not become ready: {url}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--api-port', type=int, default=8011)
    parser.add_argument('--web-port', type=int, default=3000)
    parser.add_argument('--smoke', action='store_true', help='Verify the running proxy, then stop both services')
    args = parser.parse_args()
    children = []
    try:
        if args.api_port == args.web_port or not all(1 <= p <= 65535 for p in (args.api_port, args.web_port)):
            raise RuntimeError('Choose two different ports between 1 and 65535.')
        python = ROOT / '.venv/bin/python'
        npm = shutil.which('npm')
        if not python.exists() or not npm or not (ROOT / 'frontend/node_modules/next').exists():
            raise RuntimeError('Install the Python and frontend dependencies first; see frontend/README.md.')
        for port in (args.api_port, args.web_port):
            available(port)
        api_url = f'http://127.0.0.1:{args.api_port}'
        web_url = f'http://127.0.0.1:{args.web_port}'
        api = subprocess.Popen([str(python), '-m', 'uvicorn', 'backend.app.main:app', '--host', '127.0.0.1', '--port', str(args.api_port)], cwd=ROOT)
        children.append(api)
        ready(api_url + '/api/v1/health', api)
        env = dict(os.environ, GRID_ACCORD_API_URL=api_url)
        web = subprocess.Popen([npm, 'run', 'dev', '--', '--port', str(args.web_port)], cwd=ROOT / 'frontend', env=env)
        children.append(web)
        ready(web_url + '/api/v1/health', web)
        print(f'\nGrid Accord ready: {web_url}\nPress Ctrl+C to stop both services.', flush=True)
        if args.smoke:
            subprocess.run([str(python), str(ROOT / 'scripts/smoke_demo.py'), '--url', web_url], cwd=ROOT, check=True)
        else:
            while all(p.poll() is None for p in children):
                time.sleep(0.5)
            raise RuntimeError('A demo service stopped unexpectedly.')
        return 0
    except KeyboardInterrupt:
        return 0
    except (RuntimeError, subprocess.CalledProcessError) as exc:
        print(f'Demo failed: {exc}', file=sys.stderr)
        return 1
    finally:
        for child in reversed(children):
            if child.poll() is None:
                child.terminate()
        for child in reversed(children):
            try:
                child.wait(timeout=8)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


if __name__ == '__main__':
    sys.exit(main())
