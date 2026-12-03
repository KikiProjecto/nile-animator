#!/usr/bin/env python3
"""Restore checked source fixtures omitted by the Skills CLI's copy filter."""
import argparse
import base64
import hashlib
import json
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
COMPAT = 'manifests/skills-copy-compat.json'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def target(root, name):
    relative = PurePosixPath(name)
    if (relative.is_absolute() or '..' in relative.parts or '\\' in name or ':' in name
            or relative.as_posix() != name or relative.name != 'metadata.json'):
        raise ValueError('Unsafe compatibility fixture path')
    path = root.joinpath(*relative.parts)
    if not path.resolve().is_relative_to(root.resolve()) or path.is_symlink():
        raise ValueError('Compatibility fixture path escapes the installed package')
    return path


def build(root=ROOT):
    root = Path(root)
    source = json.loads((root / 'manifests/source-files.json').read_text())['files']
    records = []
    for entry in source:
        if PurePosixPath(entry['path']).name != 'metadata.json':
            continue
        data = target(root, entry['path']).read_bytes()
        if digest(data) != entry['sha256']:
            raise ValueError('Source fixture changed; do not build a compatibility payload')
        records.append({'path': entry['path'], 'sha256': entry['sha256'], 'bytes': len(data),
                        'base64': base64.b64encode(data).decode('ascii')})
    value = {'schema_version': 1,
             'reason': 'Skills CLI excludes metadata.json; restore byte-identical source fixtures',
             'files': sorted(records, key=lambda item: item['path'])}
    (root / COMPAT).write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    return {'status': 'built', 'fixtures': len(records)}


def complete(root=ROOT):
    root = Path(root)
    package = json.loads((root / 'manifests/package-files.json').read_text())['files']
    expected = {entry['path']: entry for entry in package}
    encoded = (root / COMPAT).read_bytes()
    if COMPAT not in expected or digest(encoded) != expected[COMPAT]['sha256']:
        raise ValueError('Compatibility payload differs from the sealed package')
    records = json.loads(encoded)['files']
    needed = {name for name in expected if PurePosixPath(name).name == 'metadata.json'}
    if len(records) != len(needed) or {row['path'] for row in records} != needed:
        raise ValueError('Compatibility payload does not match the complete source fixture inventory')
    pending = []
    for entry in records:
        path = target(root, entry['path'])
        data = base64.b64decode(entry['base64'], validate=True)
        if len(data) != entry['bytes'] or digest(data) != expected[entry['path']]['sha256']:
            raise ValueError('Compatibility fixture differs from the sealed source hash')
        if path.exists():
            if not path.is_file() or digest(path.read_bytes()) != digest(data):
                raise ValueError(f'Existing fixture differs; preserving it: {entry["path"]}')
        else:
            pending.append((path, data))
    # Validate the whole payload before restoring anything, and never overwrite.
    for path, data in pending:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as output:
            output.write(data)
    return {'status': 'complete', 'restored': len(pending), 'checked': len(records)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--build', action='store_true', help='Maintainer: rebuild payload before sealing')
    arguments = parser.parse_args()
    try:
        print(json.dumps(build() if arguments.build else complete(), indent=2))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f'{error}\n')
