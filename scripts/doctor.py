#!/usr/bin/env python3
"""Read-only local animation preflight. No installation, network or account access."""
import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess

def check(command, args):
    exe = shutil.which(command)
    if not exe:
        return {'available': False}
    try:
        r = subprocess.run([exe, *args], capture_output=True, text=True, timeout=20)
        lines = (r.stdout + r.stderr).splitlines()
        return {'available': r.returncode == 0, 'path': exe, 'version': lines[:2]}
    except (OSError, subprocess.TimeoutExpired) as e:
        return {'available': False, 'path': exe, 'error': type(e).__name__}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project', type=Path, default=Path.cwd())
    p.add_argument('--require', nargs='*', default=[])
    a = p.parse_args()
    tools = {n: check(n, args) for n, args in {
        'python3': ['--version'], 'node': ['--version'], 'npm': ['--version'],
        'ffmpeg': ['-version'], 'ffprobe': ['-version'], 'blender': ['--version'],
        'godot': ['--version'], 'cargo': ['--version'],
    }.items()}
    browsers = [str(Path(v).expanduser()) for k in ['NILE_BROWSER', 'PLAYWRIGHT_CHROME', 'CHROME_PATH']
                if (v := os.environ.get(k)) and Path(v).expanduser().is_file()]
    for name in ['chromium', 'chromium-browser', 'google-chrome', 'chrome', 'firefox']:
        if path := shutil.which(name):
            browsers.append(path)
    for cache in [Path.home() / '.cache/ms-playwright', Path.home() / 'Library/Caches/ms-playwright']:
        for pattern in ['chromium*/chrome-linux*/chrome', 'chromium*/chrome-headless-shell-linux*/chrome-headless-shell']:
            browsers.extend(str(p) for p in cache.glob(pattern) if p.is_file())
    packages = {}
    for file in [a.project / 'package.json', a.project / 'package-lock.json']:
        if file.is_file():
            data = json.loads(file.read_text())
            packages[file.name] = data.get('dependencies', data.get('packages', {}).get('', {}))
    free = shutil.disk_usage(a.project if a.project.exists() else Path.cwd()).free
    print(json.dumps({'platform': platform.platform(), 'tools': tools, 'browser_candidates': browsers,
                      'project_packages': packages, 'free_bytes': free,
                      'limits': 'Presence/version only; no GPU, rendering, listening, provider or project acceptance check.'}, indent=2))
    missing = [x for x in a.require if not tools.get(x, {}).get('available')]
    if missing:
        p.exit(1, 'Missing required tools: ' + ', '.join(missing) + '\n')

if __name__ == '__main__':
    main()
