#!/usr/bin/env python3
"""Verify file integrity and expected indexes for a compact Nile install."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path('manifests/compact-files.json')
MAX_EXPANDED = 48 * 1024 * 1024
MAX_ENTRIES = 12000


def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()


def contained(root, value):
    relative = Path(value)
    if (not relative.parts or relative.is_absolute() or '..' in relative.parts
            or '\\' in value or ':' in value or relative.parts[0] == '.git'):
        raise ValueError(f'Unsafe package path: {value}')
    path = root / relative
    if not path.resolve().is_relative_to(root):
        raise ValueError(f'Package path escapes root: {value}')
    return path


def verify(root=ROOT):
    root = Path(root).resolve()
    errors = []
    manifest_path = root / MANIFEST
    try:
        data = json.loads(manifest_path.read_text())
        files = data['files']
    except (OSError, ValueError, KeyError, TypeError) as error:
        return {'status': 'failed', 'errors': [f'compact-files.json: {error}'], 'files': 0, 'bytes': 0}

    seen = set()
    total_bytes = 0
    try:
        if manifest_path.is_symlink():
            raise ValueError('compact-files.json must not be a symlink')
        if data['file_count'] != len(files):
            errors.append('Manifest file_count does not match its file list')
        if data['skill_count'] != 504 or data['blender_method_count'] != 366:
            errors.append('Manifest entrypoint counts do not match expected catalogs')
    except (KeyError, TypeError, OSError, ValueError) as error:
        errors.append(f'compact-files.json: {error}')
    for item in files:
        try:
            name = item['path']
            if name in seen:
                raise ValueError('duplicate manifest path')
            seen.add(name)
            path = contained(root, name)
            if path.is_symlink() or not path.is_file():
                raise ValueError('missing file or symlink')
            if path.stat().st_size != item['bytes']:
                raise ValueError('size mismatch')
            if digest(path) != item['sha256']:
                raise ValueError('hash mismatch')
            total_bytes += item['bytes']
        except (KeyError, TypeError, OSError, ValueError) as error:
            errors.append(f'{item.get("path", "<missing path>")}: {error}')

    actual = set()
    entry_count = 0
    actual_bytes = 0
    for current, directories, names in os.walk(root, followlinks=False):
        directory = Path(current)
        if directory == root:
            directories[:] = [name for name in directories if name != '.git']
            names = [name for name in names if name != '.git']
        for name in directories + names:
            path = directory / name
            entry_count += 1
            if path.is_symlink():
                errors.append(f'Symlink is not allowed: {path.relative_to(root)}')
            elif path.is_file():
                actual_bytes += path.stat().st_size
                if path != manifest_path:
                    actual.add(path.relative_to(root).as_posix())
    if entry_count > MAX_ENTRIES:
        errors.append('Compact package exceeds its filesystem-entry limit')
    if actual_bytes > MAX_EXPANDED:
        errors.append('Compact package exceeds its expanded-byte limit')
    if data.get('expanded_bytes') != total_bytes:
        errors.append('Manifest expanded_bytes does not match its file list')
    extras = actual - seen
    missing = seen - actual
    errors.extend(f'Unmanifested file: {name}' for name in sorted(extras))
    errors.extend(f'Missing file: {name}' for name in sorted(missing))

    try:
        skills = json.loads((root / 'manifests/skills.json').read_text())
        skill_rows = skills['skills']
        skill_paths = {row['path'] for row in skill_rows}
        skill_files = {path.relative_to(root).as_posix()
                       for path in (root / 'references/nile/.agents/skills').glob('*/SKILL.md')}
        if len(skill_rows) != skills['named_entries'] or len({r['slug'] for r in skill_rows}) != len(skill_rows):
            errors.append('Skill catalog count or slug uniqueness failed')
        if skill_paths != skill_files or len(skill_rows) != 504:
            errors.append('Expected 504 skill entrypoints in the compact bundle')
        for row in skill_rows:
            path = contained(root, row['path'])
            if not path.is_file() or digest(path) != row['sha256']:
                errors.append(f'Skill hash mismatch: {row.get("slug", "?")}')
    except (OSError, ValueError, KeyError, TypeError) as error:
        errors.append(f'skills.json: {error}')

    try:
        methods = json.loads((root / 'manifests/blender-methods.json').read_text())['methods']
        if len(methods) != 366 or len({row['id'] for row in methods}) != len(methods):
            errors.append('Expected 366 unique Blender method entrypoints')
        for row in methods:
            path = contained(root, row['path'])
            if not path.is_file() or digest(path) != row['sha256']:
                errors.append(f'Blender method hash mismatch: {row.get("id", "?")}')
    except (OSError, ValueError, KeyError, TypeError) as error:
        errors.append(f'blender-methods.json: {error}')

    for rel in ['SKILL.md', 'README.md', *[p.relative_to(root).as_posix()
              for p in (root / 'docs').glob('*.md')]]:
        path = root / rel
        if not path.is_file():
            errors.append(f'Missing authored file: {rel}')
            continue
        text = re.sub(r'```.*?```', '', path.read_text(encoding='utf-8'), flags=re.S)
        for target in re.findall(r'!?.*?\]\(([^)]+)\)', text):
            target = target.strip()
            if target.startswith('<') and '>' in target:
                target = target[1:target.index('>')]
            else:
                target = target.split(' ', 1)[0]
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            destination = (path.parent / unquote(parsed.path)).resolve()
            if not destination.is_relative_to(root) or not destination.exists():
                errors.append(f'Broken authored link: {rel} -> {target}')

    front = (root / 'SKILL.md').read_text(encoding='utf-8')
    if not re.search(r'^name:\s*nile-animator\s*$', front, re.M):
        errors.append('SKILL.md must declare name nile-animator')
    result = {'status': 'passed' if not errors else 'failed', 'files': len(files),
              'bytes': total_bytes, 'skills': 504, 'blender_methods': 366,
              'errors': errors}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    result = verify(args.root)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(result['status'] != 'passed')


if __name__ == '__main__':
    sys.exit(main())
