#!/usr/bin/env python3
"""Stage/check a portable pinned CPU Kokoro runtime; downloads require explicit flags."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'references/nile/tools/kokoro-fastapi'

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for data in iter(lambda: f.read(1024 * 1024), b''):
            h.update(data)
    return h.hexdigest()

def assets():
    return json.loads((ROOT / 'manifests/kokoro-assets.json').read_text())

def pinned_source_files():
    prefix = 'references/nile/tools/kokoro-fastapi/'
    records = json.loads((ROOT / 'manifests/source-files.json').read_text())['files']
    selected = [x for x in records if x['path'].startswith(prefix)]
    index = []
    for entry in selected:
        relative = entry['path'][len(prefix):]
        path = Path(relative)
        if not relative or '\\' in relative or path.is_absolute() or '..' in path.parts:
            raise ValueError('Unsafe pinned Kokoro source path')
        index.append({'path': 'source/' + relative, 'sha256': entry['sha256']})
    if not index or len({x['path'] for x in index}) != len(index):
        raise ValueError('Missing or duplicate pinned Kokoro source records')
    return sorted(index, key=lambda x: x['path'])

def stage(runtime):
    if runtime.exists() or runtime.is_relative_to(ROOT):
        raise ValueError('Choose a fresh runtime directory outside the installed skill')
    # Validate each captured source file before staging; no checkout metadata needed.
    index = pinned_source_files()
    actual_files = {'source/' + x.relative_to(SOURCE).as_posix()
                    for x in SOURCE.rglob('*') if x.is_file()}
    if (any(x.is_symlink() for x in SOURCE.rglob('*'))
            or actual_files != {x['path'] for x in index}
            or any(sha(SOURCE / x['path'][len('source/'):]) != x['sha256'] for x in index)):
        raise ValueError('Pinned bundled Kokoro source integrity failed')
    runtime.mkdir(parents=True)
    shutil.copytree(SOURCE, runtime / 'source')
    specification = {'source_commit': assets()['source_commit'], 'source_files': index,
                     'loopback': '127.0.0.1:8880', 'tuning': False, 'voice_saving': False}
    (runtime / 'runtime.json').write_text(json.dumps(specification, indent=2) + '\n')
    return {'status': 'staged', 'runtime': str(runtime),
            'next': 'Follow docs/AUDIO.md: uv frozen CPU sync, explicit asset fetch/check, foreground serve'}

def fetch_one(url, target, expected):
    if target.exists():
        if sha(target) != expected:
            raise ValueError(f'Existing asset differs; preserving it: {target}')
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(target.name + '.download')
    if temp.exists():
        raise ValueError(f'Earlier incomplete download preserved: {temp}')
    try:
        with urllib.request.urlopen(url, timeout=60) as response, temp.open('xb') as output:
            shutil.copyfileobj(response, output)
        if sha(temp) != expected:
            raise ValueError(f'Download hash mismatch: {target.name}; rejected')
        # Exclusive final creation preserves a concurrently created file.
        with target.open('xb') as output, temp.open('rb') as incoming:
            shutil.copyfileobj(incoming, output)
    finally:
        temp.unlink(missing_ok=True)

def verify(runtime):
    data = json.loads((runtime / 'runtime.json').read_text())
    specification = assets()
    index = pinned_source_files()
    # The staged receipt is evidence, never the authority for executable source.
    if (data.get('source_commit') != specification['source_commit']
            or sorted(data.get('source_files', []), key=lambda x: x['path']) != index):
        raise ValueError('Staged source receipt differs from pinned package manifest')
    source = runtime / 'source'
    if source.is_symlink() or any(x.is_symlink() for x in source.rglob('*')):
        raise ValueError('Staged source contains a symlink; inspect before running')
    for entry in index:
        if sha(runtime / entry['path']) != entry['sha256']:
            raise ValueError(f'Staged source changed: {entry["path"]}')
    identities = {}
    for item in specification['model'] + specification['voices']:
        p = runtime / item['path']
        if not p.is_file() or sha(p) != item['sha256']:
            raise ValueError(f'Asset missing or changed: {p}')
        identities[item['path']] = item['sha256']
    expected_files = {x['path'] for x in index} | {
        x['path'] for x in specification['voices']}
    actual_files = {x.relative_to(runtime).as_posix() for x in source.rglob('*')
                    if x.is_file() and '__pycache__' not in x.parts}
    if actual_files != expected_files:
        raise ValueError('Staged source contains extra or missing files; inspect before running')
    fingerprint = {'source': specification['source_commit'], 'source_files': index,
                   'assets': identities, 'launcher_sha256': sha(Path(__file__).resolve()),
                   'loopback': '127.0.0.1:8880', 'tuning': False, 'voice_saving': False}
    identity = hashlib.sha256(json.dumps(fingerprint, sort_keys=True).encode()).hexdigest()
    return {'status': 'verified', 'runtime': str(runtime), 'engine_id': identity,
            'source_commit': specification['source_commit'], 'assets': identities,
            'limits': 'File identities only; process, inference and listening require separate checks'}

def serve(runtime):
    verify(runtime)
    source = runtime / 'source'
    if (source / '.env').exists():
        raise ValueError('Unreviewed source .env present; refusing to launch')
    python = runtime / ('venv/Scripts/python.exe' if os.name == 'nt' else 'venv/bin/python')
    if not python.is_file():
        raise ValueError('CPU Python environment missing; run the frozen uv command in docs/AUDIO.md')
    # Retain process/OS necessities, never capture or print the environment.
    env = os.environ.copy()
    # Remove inherited application settings that could silently change this route.
    import ast
    tree = ast.parse((source / 'api/src/core/config.py').read_text())
    settings = next(x for x in tree.body if isinstance(x, ast.ClassDef) and x.name == 'Settings')
    names = {x.target.id.upper() for x in settings.body if isinstance(x, ast.AnnAssign) and isinstance(x.target, ast.Name)}
    env = {k: v for k, v in env.items() if k.upper() not in names}
    env.update({'HOST': '127.0.0.1', 'PORT': '8880', 'USE_GPU': 'false', 'DEVICE_TYPE': 'cpu',
                'MODEL_DIR': str(runtime / 'models'), 'VOICES_DIR': str(source / 'api/src/voices/v1_0'),
                'WEB_PLAYER_PATH': str(source / 'web'), 'TEMP_FILE_DIR': str(runtime / 'temp_audio'),
                'HF_HOME': str(runtime / 'huggingface'), 'HF_HUB_OFFLINE': '1',
                'HF_HUB_DISABLE_TELEMETRY': '1', 'DO_NOT_TRACK': '1',
                'ENABLE_INNO_TUNER': 'false', 'ALLOW_LOCAL_VOICE_SAVING': 'false',
                'ENABLE_DEBUG_ENDPOINTS': 'false', 'ALLOW_DEV_UNLOAD': 'false',
                'ENABLE_WEBSOCKET_TTS': 'false', 'CORS_ENABLED': 'false',
                'OMP_NUM_THREADS': '4', 'MKL_NUM_THREADS': '4',
                'PYTHONPATH': str(source) + os.pathsep + str(source / 'api')})
    for folder in ['temp_audio', 'huggingface']:
        (runtime / folder).mkdir(exist_ok=True)
    return subprocess.call([str(python), '-m', 'uvicorn', 'api.src.main:app', '--host', '127.0.0.1',
                            '--port', '8880', '--workers', '1'], cwd=source, env=env)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--runtime', type=Path, required=True)
    p.add_argument('--stage', action='store_true')
    p.add_argument('--fetch-model', action='store_true')
    p.add_argument('--fetch-voices', action='store_true')
    p.add_argument('--check', action='store_true')
    p.add_argument('--serve', action='store_true')
    a = p.parse_args(); runtime = a.runtime.expanduser().resolve()
    if a.stage and any([a.fetch_model, a.fetch_voices, a.check, a.serve]):
        p.error('Stage is separate from download, verification or serving')
    try:
        if a.stage:
            result = stage(runtime)
        elif not any([a.fetch_model, a.fetch_voices, a.check, a.serve]):
            result = {'status': 'plan', 'runtime': str(runtime), 'steps': ['stage', 'uv frozen CPU sync', 'fetch-model/fetch-voices', 'check', 'serve']}
        else:
            if not (runtime / 'runtime.json').is_file():
                raise ValueError('Stage this runtime first')
            for key, enabled in [('model', a.fetch_model), ('voices', a.fetch_voices)]:
                if enabled:
                    for item in assets()[key]:
                        fetch_one(item['url'], runtime / item['path'], item['sha256'])
            result = verify(runtime)
            if a.serve:
                sys.exit(serve(runtime))
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, KeyError) as e:
        p.exit(2, f'{e}\n')

if __name__ == '__main__':
    main()
