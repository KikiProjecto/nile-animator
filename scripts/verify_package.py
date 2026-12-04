#!/usr/bin/env python3
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_DIRS = {'.git', 'node_modules', '.venv', 'venv', '__pycache__',
                  '.pytest_cache', '.mypy_cache', '.ruff_cache', 'uv-cache'}
FORBIDDEN_NAMES = {'.env', '.env.local', '.env.production', 'service.json',
                   'service-state.json', 'state.json', 'cookies.json',
                   'session.json', '.npmrc', '.pypirc', 'id_rsa', 'id_ed25519',
                   '.service.lock'}
FORBIDDEN_SUFFIXES = {'.pyc', '.pyo', '.pid', '.pt', '.pth', '.onnx',
                      '.safetensors', '.gguf', '.ckpt'}
ARCHIVE_ALLOW = Path('references/nile/.openbot-memory/creative-direction-20261202/upstream')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def contained(root, value):
    path = Path(value)
    if path.is_absolute() or '..' in path.parts:
        raise ValueError(f'Unsafe manifest path: {value}')
    result = root / path
    if not result.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'Manifest path escapes package: {value}')
    return result


def verify(root=ROOT):
    root = Path(root).resolve()
    errors, counts = [], {'source_files': 0, 'skills': 0, 'package_files': 0,
                           'authored_markdown_links': 0, 'scanned_files': 0}
    manifests = root / 'manifests'
    data_cache = {}
    for name, key in [('source-files.json', 'files'), ('skills.json', 'skills'),
                      ('package-files.json', 'files')]:
        file = manifests / name
        if name == 'package-files.json' and not file.exists():
            continue
        try:
            data = json.loads(file.read_text())
            entries = data[key]
            if not isinstance(entries, list):
                raise ValueError(f'{key} must be a list')
            data_cache[name] = data
        except (OSError, ValueError, KeyError) as e:
            errors.append(f'{name}: {e}')
            continue
        seen = set()
        for entry in entries:
            try:
                value = entry['path']
                if value in seen:
                    raise ValueError(f'Duplicate manifest path: {value}')
                seen.add(value)
                path = contained(root, value)
                if not path.is_file():
                    raise ValueError(f'Missing file: {value}')
                if entry.get('bytes') is not None and path.stat().st_size != entry['bytes']:
                    raise ValueError(f'Size mismatch: {value}')
                if sha(path) != entry['sha256']:
                    raise ValueError(f'Hash mismatch: {value}')
                count_key = {'source-files.json': 'source_files', 'skills.json': 'skills',
                             'package-files.json': 'package_files'}[name]
                counts[count_key] += 1
            except (OSError, ValueError, KeyError, TypeError) as e:
                errors.append(f'{name}: {e}')
        if name == 'skills.json':
            slugs = [s.get('slug') for s in entries]
            if len(slugs) != len(set(slugs)):
                errors.append('skills.json: duplicate skill slug')
            if data.get('named_entries') != len(entries):
                errors.append('skills.json: named_entries does not match skill list')
            actual = {p.parent.name for p in (root / 'references/nile/.agents/skills').glob('*/SKILL.md')}
            if actual != set(slugs):
                errors.append('skills.json: catalog differs from bundled named skill entrypoints')
    for path in root.rglob('*'):
        relative = path.relative_to(root)
        parts = relative.parts
        if parts[0] == '.git':
            continue
        if path.is_symlink():
            errors.append(f'Symlink: {relative}')
            continue
        if path.is_dir():
            if path.name in FORBIDDEN_DIRS:
                errors.append(f'Forbidden dependency/cache directory: {relative}')
            if '.openbot-memory' in parts and not (
                    relative == ARCHIVE_ALLOW or relative.is_relative_to(ARCHIVE_ALLOW)
                    or ARCHIVE_ALLOW.is_relative_to(relative)):
                errors.append(f'Private history/archive directory: {relative}')
            continue
        if not path.is_file():
            continue
        counts['scanned_files'] += 1
        if (path.name in FORBIDDEN_NAMES or path.name.startswith('.env.')
                and path.name not in {'.env.example', '.env.example.reference'} or path.suffix.lower() in FORBIDDEN_SUFFIXES):
            errors.append(f'Forbidden configuration/state/weight file: {relative}')
        if re.fullmatch(r'[0-9a-f]{64}\.lock', path.name):
            errors.append(f'Local narration process lock: {relative}')
        if '.openbot-memory' in parts and not relative.is_relative_to(ARCHIVE_ALLOW):
            errors.append(f'Private history/archive file: {relative}')
        try:
            with path.open('rb') as f:
                magic = f.read(4)
            if magic.startswith((b'\x7fELF', b'MZ')) or magic in {
                    b'\xcf\xfa\xed\xfe', b'\xfe\xed\xfa\xcf', b'\xca\xfe\xba\xbe', b'\xca\xfe\xba\xbf'}:
                errors.append(f'Native executable binary: {relative}')
        except OSError as e:
            errors.append(f'Cannot inspect {relative}: {e}')
    exclusions = root / 'manifests/external-files.json'
    if exclusions.is_file():
        try:
            for entry in json.loads(exclusions.read_text())['excluded']:
                if 'destination' not in entry:
                    continue
                path = contained(root, entry['destination'])
                if path.exists() or path.is_symlink():
                    errors.append(f"Excluded payload remains: {entry['destination']}")
        except (OSError, ValueError, KeyError, TypeError) as e:
            errors.append(f'external-files.json: {e}')
    authored = [root / 'SKILL.md', root / 'README.md'] + list((root / 'docs').glob('*.md'))
    for path in authored:
        if not path.is_file():
            errors.append(f'Missing authored document: {path.relative_to(root)}')
            continue
        text = path.read_text()
        text = re.sub(r'```.*?```', '', text, flags=re.S)
        for target in re.findall(r'!?\[[^\]]*\]\(([^\n]+?)\)', text):
            target = target.strip()
            if target.startswith('<'):
                target = target[1:target.find('>')]
            else:
                target = target.split(' ', 1)[0]
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            destination = (path.parent / unquote(parsed.path)).resolve()
            counts['authored_markdown_links'] += 1
            if not destination.is_relative_to(root) or not destination.exists():
                errors.append(f'Broken or escaping authored link: {path.relative_to(root)} -> {target}')
    try:
        skill = (root / 'SKILL.md').read_text()
        match = re.match(r'^---\s*\n(.*?)\n---\s*\n', skill, re.S)
        if not match:
            errors.append('SKILL.md: YAML frontmatter missing')
        else:
            header = match.group(1)
            if not re.search(r'^name:\s*nile-animator\s*$', header, re.M):
                errors.append('SKILL.md: expected name nile-animator')
            if not re.search(r'^description:\s*\S.+$', header, re.M):
                errors.append('SKILL.md: nonempty description required')
    except OSError as e:
        errors.append(f'SKILL.md: {e}')
    package_data = data_cache.get('package-files.json')
    if package_data:
        listed = {x['path'] for x in package_data['files']}
        ignored = set(package_data.get('excluded', [])) | {'manifests/package-files.json'}
        actual = {p.relative_to(root).as_posix() for p in root.rglob('*')
                  if p.is_file() and p.relative_to(root).parts[0] != '.git'}
        extras = actual - listed - ignored
        if extras:
            errors.extend(f'Unmanifested package file: {x}' for x in sorted(extras))
    return {'status': 'passed' if not errors else 'failed', 'counts': counts,
            'errors': errors,
            'limits': 'Structural integrity only; renderer/provider readiness and media rights require separate checks.'}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--root', type=Path, default=ROOT)
    p.add_argument('--report', type=Path)
    a = p.parse_args()
    report = verify(a.root)
    text = json.dumps(report, indent=2) + '\n'
    if a.report:
        with a.report.open('x') as f:
            f.write(text)
    print(text, end='')
    if report['status'] != 'passed':
        sys.exit(1)


if __name__ == '__main__':
    main()
