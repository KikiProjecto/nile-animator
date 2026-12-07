#!/usr/bin/env python3
"""Verify or copy the complete Stickman reference without running upstream code."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import stat
import sys

import animated_shorts as portable

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_SHA256 = 'b7a7629fc865c39922b118bb941baa3c7ec7f92f0f02d32727cf5de48d4a7bc9'
GUIDE_SHA256 = '5388ceb68d62d30d51cb8538ec33ea5975cb6ba6e1cf9937efd77ad62df928b2'
MANIFEST_SHA256 = '5636f602933942963ed8bc2295f00ed0cafbf6f7fa81bb42022e1bbe127e2449'
EMBEDDED_MANIFEST_SHA256 = 'da6c4bb886c537ce14df1e51d67d7cf5e86bed98039505628660cb8705f17223'
GRAPHICS_SHA256 = 'c9f49c57c2176a1a384ebfad07d2092196c41142f56a11374b5623e60abce747'
RESOURCE = 'resources/stickman-whatif-studio'
ORIGINAL_COUNT, ORIGINAL_BYTES = 6, 247587
EMBEDDED_COUNT, EMBEDDED_BYTES = 16, 205926
QUALITY_TEMPLATE = '''# Quality review — not checked

Read [GRAPHICS_QUALITY.md](GRAPHICS_QUALITY.md) before production.
Record renderer/version, actual technique, style, asset IDs and input hashes.

| Shot / frames | Asset IDs / shadow receivers | Contact / materials / acting | Evidence paths / hash | Reviewer | Result / defects |
| --- | --- | --- | --- | --- | --- |
| Add each shot | Add every visible physical asset | not checked | No rendered evidence | Unassigned | not checked |

No production render, listening review or final-film approval exists yet.
'''


def inventory(folder, rows, count, total):
    if not isinstance(rows, list) or len(rows) != count:
        raise ValueError('Stickman inventory count mismatch')
    expected = set()
    sizes = 0
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError('Invalid Stickman inventory row')
        name = portable.relative(row.get('path')).as_posix()
        if name in expected:
            raise ValueError('Duplicate Stickman inventory path')
        expected.add(name)
        size, checksum = row.get('bytes'), row.get('sha256')
        if (type(size) is not int or not 0 <= size <= total
                or not isinstance(checksum, str) or not re.fullmatch(r'[0-9a-f]{64}', checksum)):
            raise ValueError('Invalid Stickman integrity record')
        path = portable.no_links(folder / name)
        if (not path.is_file() or not stat.S_ISREG(path.lstat().st_mode) or path.stat().st_size != size
                or portable.sha(path) != checksum):
            raise ValueError(f'Stickman integrity mismatch: {name}')
        sizes += size
    actual = set()
    for number, path in enumerate(folder.rglob('*'), 1):
        if number > 128:
            raise ValueError('Stickman inventory exceeds bounds')
        mode = path.lstat().st_mode
        if stat.S_ISREG(mode):
            actual.add(path.relative_to(folder).as_posix())
        elif not stat.S_ISDIR(mode):
            raise ValueError('Stickman inventory contains a linked or special node')
    if sizes != total or actual != expected:
        raise ValueError('Stickman inventory missing files, unexpected files or incorrect byte total')


def pinned_manifest(resource, name, checksum):
    path = portable.no_links(resource / name)
    if (not stat.S_ISREG(path.lstat().st_mode) or path.stat().st_size > 65536
            or portable.sha(path) != checksum):
        raise ValueError(f'Stickman manifest identity mismatch: {name}')
    manifest = portable.read_json(path, limit=65536)
    if not isinstance(manifest, dict):
        raise ValueError(f'Stickman manifest must be an object: {name}')
    return manifest


def verify_resources(resource=None):
    graphics = portable.no_links(ROOT / 'GRAPHICS_QUALITY.md')
    if not graphics.is_file() or portable.sha(graphics) != GRAPHICS_SHA256:
        raise ValueError('Mandatory graphics quality contract missing or changed')
    resource = portable.no_links(ROOT / RESOURCE if resource is None else resource)
    original = pinned_manifest(resource, 'manifest.json', MANIFEST_SHA256)
    embedded = pinned_manifest(resource, 'embedded-manifest.json', EMBEDDED_MANIFEST_SHA256)
    if (original.get('schema_version') != 1 or original.get('id') != 'stickman-whatif-studio'
            or original.get('archive_sha256') != ARCHIVE_SHA256 or original.get('license') != 'MIT'
            or original.get('guide_sha256') != GUIDE_SHA256
            or original.get('file_count') != ORIGINAL_COUNT or original.get('payload_bytes') != ORIGINAL_BYTES
            or embedded.get('schema_version') != 1 or embedded.get('guide_sha256') != GUIDE_SHA256
            or embedded.get('file_count') != EMBEDDED_COUNT or embedded.get('payload_bytes') != EMBEDDED_BYTES
            or not isinstance(embedded.get('files'), dict)):
        raise ValueError('Stickman manifest identity/count mismatch')
    inventory(portable.no_links(resource / 'source'), original.get('files'), ORIGINAL_COUNT, ORIGINAL_BYTES)
    derived = []
    for name, row in embedded['files'].items():
        if not isinstance(row, dict):
            raise ValueError('Invalid Stickman embedded inventory row')
        derived.append(dict(row, path=name))
    inventory(portable.no_links(resource / 'embedded'), derived, EMBEDDED_COUNT, EMBEDDED_BYTES)
    guide = (resource / 'source/stickman_guide.md').read_bytes()
    if hashlib.sha256(guide).hexdigest() != GUIDE_SHA256:
        raise ValueError('Stickman guide hash mismatch')
    lines = guide.split(b'\n')
    for row in derived:
        name, line = row['path'], row.get('guide_start_line')
        if (type(line) is not int or not 1 <= line < len(lines) - 1
                or lines[line - 1] != f'`{name}`'.encode()
                or not re.fullmatch(rb'```[A-Za-z0-9_-]*', lines[line])):
            raise ValueError(f'Stickman guide filename/fence binding mismatch: {name}')
        try:
            end = lines.index(b'```', line + 1)
        except ValueError:
            raise ValueError(f'Stickman guide closing fence missing: {name}') from None
        body = b'\n'.join(lines[line + 1:end]) + b'\n'
        if body != (resource / 'embedded' / name).read_bytes():
            raise ValueError(f'Stickman guide body binding mismatch: {name}')
    return {'originals': original, 'embedded': embedded}


def project_path(value):
    path = portable.no_links(Path(value).expanduser())
    if path == ROOT.resolve() or path.is_relative_to(ROOT.resolve()):
        raise ValueError('Keep working projects outside the installed skill')
    return path


def scaffold(project):
    catalogs = verify_resources()
    destination = project_path(project)
    resource = ROOT / RESOURCE
    with portable.fresh_project(destination) as staged:
        for folder, rows, prefix in [
                ('source', catalogs['originals']['files'], 'originals'),
                ('embedded', [dict(row, path=name) for name, row in catalogs['embedded']['files'].items()], '')]:
            for row in rows:
                target = staged / prefix / row['path']
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(resource / folder / row['path'], target)
                if target.stat().st_size != row['bytes'] or portable.sha(target) != row['sha256']:
                    raise ValueError(f'Stickman source changed during copy: {row["path"]}')
                target.chmod(0o644)
        for name in ['manifest.json', 'embedded-manifest.json']:
            target = staged / 'inventories' / name
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(resource / name, target)
            expected = MANIFEST_SHA256 if name == 'manifest.json' else EMBEDDED_MANIFEST_SHA256
            if portable.sha(target) != expected:
                raise ValueError(f'Stickman manifest changed during copy: {name}')
        shutil.copyfile(ROOT / 'GRAPHICS_QUALITY.md', staged / 'GRAPHICS_QUALITY.md')
        if portable.sha(staged / 'GRAPHICS_QUALITY.md') != GRAPHICS_SHA256:
            raise ValueError('Graphics quality contract changed during copy')
        (staged / 'quality-review.md').write_text(QUALITY_TEMPLATE, encoding='utf-8')
        (staged / 'NILE-STICKMAN.json').write_text(json.dumps({
            'schema_version': 1, 'archive_sha256': ARCHIVE_SHA256,
            'original_files': ORIGINAL_COUNT, 'embedded_files': EMBEDDED_COUNT,
            'manifest_sha256': MANIFEST_SHA256, 'embedded_manifest_sha256': EMBEDDED_MANIFEST_SHA256,
            'graphics_contract_sha256': GRAPHICS_SHA256,
            'license': 'MIT', 'executed': False,
        }, indent=2) + '\n', encoding='utf-8')
        (staged / 'README-NILE.md').write_text(
            '# Nile Stickman What-If working project\n\n'
            'All six ZIP originals remain in originals/; all sixteen exact fenced files are '
            'editable under kit/ and examples/. Inventories retain hashes and guide line numbers. '
            'The two rate_prep.py variants are deliberately separate. The supplied MIT notice '
            'is originals/LICENSE. No film has been produced.\n\n'
            'Read [GRAPHICS_QUALITY.md](GRAPHICS_QUALITY.md) before planning, building, delegating '
            'or reviewing animation. Fill quality-review.md with each shot and asset: individual '
            'shadows/contact, materials, acting, evidence hashes/ranges and honest results. '
            'It starts as not checked; missing proof blocks final acceptance.\n\n'
            'Current user instructions and Nile govern this reference. Keep the requested '
            'duration, normal natural voice, measured captions, appropriate full soundtrack, '
            'proof shots and final-file checks. Do not force 55–66 seconds, accelerate narration '
            'to 200–225 WPM or impose continuous camera motion/no-SFX defaults.\n\n'
            'No guide was activated as CLAUDE.md or AGENTS.md. No setup, imports of upstream '
            'code, installs, downloads, renders, speech regeneration or publication were run. '
            'Review kit/setup.py and kit/voice.py before any separately authorized runtime use. '
            'Setup downloads tools/models; voice regenerates takes with an uncapped speed factor. '
            'Historical proof/rating claims remain unverified here. The source records a flash '
            'at 7.53s, cast14 beard trouble and the voice bug; gate/make_gate.py is absent. '
            'Read Nile docs/STICKMAN-WHATIF.md for the complete production boundaries.\n', encoding='utf-8')
    return {'status': 'scaffolded', 'project': str(destination), 'original_files': ORIGINAL_COUNT,
            'embedded_files': EMBEDDED_COUNT, 'executed': False, 'installed': False, 'rendered': False,
            'graphics_contract_sha256': GRAPHICS_SHA256, 'quality_status': 'not checked'}


def doctor(project=None):
    verify_resources()
    destination = project_path(project) if project is not None else None
    if destination is not None:
        marker = portable.read_json(portable.no_links(destination / 'NILE-STICKMAN.json'))
        if (not isinstance(marker, dict) or type(marker.get('schema_version')) is not int
                or marker.get('schema_version') != 1 or marker.get('archive_sha256') != ARCHIVE_SHA256
                or marker.get('original_files') != ORIGINAL_COUNT or marker.get('embedded_files') != EMBEDDED_COUNT
                or marker.get('manifest_sha256') != MANIFEST_SHA256
                or marker.get('embedded_manifest_sha256') != EMBEDDED_MANIFEST_SHA256
                or marker.get('graphics_contract_sha256') != GRAPHICS_SHA256):
            raise ValueError('Project metadata does not identify the complete Stickman kit')
        for name in ['kit/studio.py', 'kit/voice.py', 'kit/render.py', 'originals/LICENSE']:
            if not stat.S_ISREG(portable.no_links(destination / name).lstat().st_mode):
                raise ValueError(f'Project file is missing or nonregular: {name}')
        graphics = portable.no_links(destination / 'GRAPHICS_QUALITY.md')
        if not graphics.is_file() or portable.sha(graphics) != GRAPHICS_SHA256:
            raise ValueError('Project graphics quality contract missing or changed')
    return {'status': 'inspected', 'project': str(destination) if destination else None,
            'python': sys.executable, 'tools': {name: shutil.which(name) for name in ['blender', 'ffmpeg', 'ffprobe']},
            'runtime_verified': False, 'executed': False, 'installed': False,
            'scope': 'PATH discovery and metadata only; no version probe, upstream import, model or renderer check.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('verify')
    commands.add_parser('scaffold').add_argument('project')
    commands.add_parser('doctor').add_argument('project', nargs='?')
    args = parser.parse_args(argv)
    try:
        if args.command == 'verify':
            verify_resources()
            result = {'status': 'verified', 'archive_sha256': ARCHIVE_SHA256,
                      'original_files': ORIGINAL_COUNT, 'original_bytes': ORIGINAL_BYTES,
                      'embedded_files': EMBEDDED_COUNT, 'embedded_bytes': EMBEDDED_BYTES, 'executed': False}
        elif args.command == 'scaffold':
            result = scaffold(args.project)
        else:
            result = doctor(args.project)
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f'{error}\n')


if __name__ == '__main__':
    sys.exit(main())
