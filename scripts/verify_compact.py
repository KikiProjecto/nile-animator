#!/usr/bin/env python3
"""Verify bounded file integrity and expected indexes for a compact Nile install."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path('manifests/compact-files.json')
MAX_EXPANDED = 48 * 1024 * 1024
MAX_ENTRIES = 12000
MAX_MANIFEST = 4 * 1024 * 1024
MAX_TEXT = 4 * 1024 * 1024
MAX_DEPTH = 64
READ_CHUNK = 1024 * 1024
SAFE_DESCRIPTOR_ACCESS = (bool(getattr(os, 'O_NOFOLLOW', 0)) and os.open in os.supports_dir_fd
                          and os.stat in os.supports_dir_fd and os.scandir in os.supports_fd)
TRUSTED_COMPANIONS = {}


def trusted_companion(name):
    """Load the invoking verifier's code, never code from the candidate root."""
    if name in TRUSTED_COMPANIONS:
        return TRUSTED_COMPANIONS[name]
    folder = Path(__file__).resolve().parent
    spec = importlib.util.spec_from_file_location('nile_verified_' + name, folder / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(folder))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.remove(str(folder))
    TRUSTED_COMPANIONS[name] = module
    return module


def identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_size,
            info.st_mtime_ns, info.st_ctime_ns)


def relative_name(value):
    if not isinstance(value, str) or not value or len(value) > 4096 or '\x00' in value:
        raise ValueError('Invalid package path type or length')
    relative = PurePosixPath(value)
    if (relative.is_absolute() or not relative.parts or '..' in relative.parts
            or '\\' in value or ':' in value or relative.parts[0] == '.git'
            or value != relative.as_posix() or value == '.'):
        raise ValueError(f'Unsafe package path: {value[:160]}')
    return relative


def contained(root, value):
    return Path(root).joinpath(*relative_name(value).parts)


class BoundedTree:
    """Keep traversal rooted at no-follow directory descriptors, not resolved aliases."""
    def __init__(self, root):
        if not SAFE_DESCRIPTOR_ACCESS:
            raise ValueError('Safe compact verification requires no-follow directory descriptors on this platform')
        self.root = Path(os.path.abspath(os.fspath(root)))
        self.directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
        self.file_flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
        self.fd = self.open_absolute_root()
        self.root_identity = identity(os.fstat(self.fd))[:2]

    def close(self):
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None

    def open_absolute_root(self):
        fd = os.open(self.root.anchor, self.directory_flags)
        try:
            for part in self.root.parts[1:]:
                before = os.stat(part, dir_fd=fd, follow_symlinks=False)
                if not stat.S_ISDIR(before.st_mode):
                    raise ValueError('Compact root has a symlink or non-directory ancestor')
                next_fd = os.open(part, self.directory_flags, dir_fd=fd)
                if identity(os.fstat(next_fd))[:2] != identity(before)[:2]:
                    os.close(next_fd)
                    raise ValueError('Compact root ancestor changed during verification')
                os.close(fd)
                fd = next_fd
            return fd
        except BaseException:
            os.close(fd)
            raise

    def parent(self, name):
        parts = relative_name(name).parts
        fd = os.dup(self.fd)
        try:
            for part in parts[:-1]:
                before = os.stat(part, dir_fd=fd, follow_symlinks=False)
                if not stat.S_ISDIR(before.st_mode):
                    raise ValueError(f'Symlink or non-directory ancestor: {name[:160]}')
                next_fd = os.open(part, self.directory_flags, dir_fd=fd)
                if identity(os.fstat(next_fd))[:2] != identity(before)[:2]:
                    os.close(next_fd)
                    raise ValueError('Package directory changed during verification')
                os.close(fd)
                fd = next_fd
            return fd, parts[-1]
        except BaseException:
            os.close(fd)
            raise

    def read(self, name, *, limit, expected=None, hash_only=False):
        parent, leaf = self.parent(name)
        fd = None
        try:
            before = os.stat(leaf, dir_fd=parent, follow_symlinks=False)
            if not stat.S_ISREG(before.st_mode):
                raise ValueError(f'Expected a regular file without symlinks: {name[:160]}')
            if before.st_size > limit:
                raise ValueError(f'File exceeds byte limit before opening: {name[:160]}')
            if expected is not None and identity(before) != identity(expected):
                raise ValueError(f'File changed before reading: {name[:160]}')
            fd = os.open(leaf, self.file_flags, dir_fd=parent)
            opened = os.fstat(fd)
            if not stat.S_ISREG(opened.st_mode) or identity(opened) != identity(before):
                raise ValueError(f'File changed while opening: {name[:160]}')
            size = before.st_size
            remaining = size
            chunks = []
            value = hashlib.sha256()
            while remaining:
                block = os.read(fd, min(READ_CHUNK, remaining))
                if not block:
                    raise ValueError(f'File shrank while reading: {name[:160]}')
                remaining -= len(block)
                if hash_only:
                    value.update(block)
                else:
                    chunks.append(block)
            if os.read(fd, 1):
                raise ValueError(f'File grew while reading: {name[:160]}')
            if (identity(os.fstat(fd)) != identity(before)
                    or identity(os.stat(leaf, dir_fd=parent, follow_symlinks=False)) != identity(before)):
                raise ValueError(f'File changed during reading: {name[:160]}')
            return value.hexdigest() if hash_only else b''.join(chunks)
        finally:
            if fd is not None:
                os.close(fd)
            os.close(parent)

    def preflight(self):
        files, directories = {}, {}
        count = total = 0

        def walk(fd, prefix='', depth=0):
            nonlocal count, total
            if depth > MAX_DEPTH:
                raise ValueError('Compact package exceeds its directory-depth limit')
            with os.scandir(fd) as entries:
                for entry in entries:
                    if not prefix and entry.name == '.git':
                        continue
                    name = prefix + entry.name
                    count += 1
                    if count > MAX_ENTRIES:
                        raise ValueError('Compact package exceeds its filesystem-entry limit')
                    if entry.name == '.git':
                        raise ValueError(f'Nested .git is not allowed: {name[:160]}')
                    info = os.stat(entry.name, dir_fd=fd, follow_symlinks=False)
                    if stat.S_ISDIR(info.st_mode):
                        child = os.open(entry.name, self.directory_flags, dir_fd=fd)
                        try:
                            if identity(os.fstat(child))[:2] != identity(info)[:2]:
                                raise ValueError('Package directory changed during preflight')
                            directories[name] = identity(info)
                            walk(child, name + '/', depth + 1)
                        finally:
                            os.close(child)
                    elif stat.S_ISREG(info.st_mode):
                        total += info.st_size
                        if total > MAX_EXPANDED:
                            raise ValueError('Compact package exceeds its expanded-byte limit')
                        files[name] = info
                    else:
                        raise ValueError(f'Expected regular file or directory, not symlink/special node: {name[:160]}')
        walk(self.fd)
        return files, directories

    def unchanged(self, files, directories):
        current_fd = self.open_absolute_root()
        try:
            if identity(os.fstat(current_fd))[:2] != self.root_identity:
                raise ValueError('Compact root changed during verification')
        finally:
            os.close(current_fd)
        after_files, after_directories = self.preflight()
        if ({name: identity(info) for name, info in after_files.items()}
                != {name: identity(info) for name, info in files.items()}
                or after_directories != directories):
            raise ValueError('Compact tree changed during verification')


def digest(path, expected_size=None, *, access=None, expected=None):
    own = access is None
    if own:
        path = Path(os.path.abspath(os.fspath(path)))
        access = BoundedTree(path.parent)
        name = path.name
    else:
        name = Path(path).relative_to(access.root).as_posix()
    try:
        return access.read(name, limit=MAX_EXPANDED if expected_size is None else expected_size,
                           expected=expected, hash_only=True)
    finally:
        if own:
            access.close()


def failure(error, files=0, size=0):
    return {'status': 'failed', 'errors': [str(error)[:512]], 'files': files, 'bytes': size}


def verify(root=ROOT):
    access = None
    files = []
    total_bytes = 0
    try:
        access = BoundedTree(root)
        root = access.root
        raw = access.read(MANIFEST.as_posix(), limit=MAX_MANIFEST)
        data = json.loads(raw)
        if not isinstance(data, dict) or not isinstance(data.get('files'), list):
            raise ValueError('compact-files.json must contain an object and files list')
        files = data['files']
        if len(files) > MAX_ENTRIES:
            raise ValueError('Compact manifest exceeds its file-entry limit')
        if type(data.get('file_count')) is not int or data['file_count'] != len(files):
            raise ValueError('Manifest file_count does not match its file list')
        if data.get('skill_count') != 504 or data.get('blender_method_count') != 366:
            raise ValueError('Manifest entrypoint counts do not match expected catalogs')
        seen = set()
        for item in files:
            if not isinstance(item, dict):
                raise ValueError('Compact manifest file row must be an object')
            name = relative_name(item.get('path')).as_posix()
            if name == MANIFEST.as_posix() or name in seen:
                raise ValueError('Duplicate or self-referencing compact manifest path')
            seen.add(name)
            if type(item.get('bytes')) is not int or not 0 <= item['bytes'] <= MAX_EXPANDED:
                raise ValueError(f'Invalid declared file bytes: {name[:160]}')
            if not isinstance(item.get('sha256'), str) or not re.fullmatch(r'[0-9a-f]{64}', item['sha256']):
                raise ValueError(f'Invalid SHA-256 field: {name[:160]}')
            total_bytes += item['bytes']
            if total_bytes > MAX_EXPANDED:
                raise ValueError('Compact manifest exceeds its declared expanded-byte limit')
        if type(data.get('expanded_bytes')) is not int or data['expanded_bytes'] != total_bytes:
            raise ValueError('Manifest expanded_bytes does not match its file list')
        actual, directories = access.preflight()
        actual_payload = set(actual) - {MANIFEST.as_posix()}
        if actual_payload != seen:
            extras = actual_payload - seen
            missing = seen - actual_payload
            problem = ('Unmanifested file: ' + min(extras)) if extras else ('Missing file: ' + min(missing))
            raise ValueError(problem[:240])
        if (actual[MANIFEST.as_posix()].st_size != len(raw)
                or access.read(MANIFEST.as_posix(), limit=MAX_MANIFEST,
                               expected=actual[MANIFEST.as_posix()]) != raw):
            raise ValueError('Compact manifest changed after its bounded read')
        verified = {}
        for item in files:
            name = item['path']
            if actual[name].st_size != item['bytes']:
                raise ValueError(f'Size mismatch: {name[:160]}')
            value = digest(root / name, item['bytes'], access=access, expected=actual[name])
            if value != item['sha256']:
                raise ValueError(f'Hash mismatch: {name[:160]}')
            verified[name] = value

        graphics = 'GRAPHICS_QUALITY.md'
        wrapper = '.agents/skills/nile-graphics-quality/SKILL.md'
        if (verified.get(graphics) != 'c9f49c57c2176a1a384ebfad07d2092196c41142f56a11374b5623e60abce747'
                or wrapper not in actual_payload):
            raise ValueError('Mandatory graphics quality contract or skill wrapper missing/changed')

        logical_verified = dict(verified)
        theo_ids, theo_wrapper_paths = [], []
        packed_index = 'resources/packed-library/index.json'
        if packed_index in actual_payload:
            packed_module = trusted_companion('packed_resources')
            library = packed_module.PackedLibrary(root, packed_index)
            library.verify()
            for name, row in library.files.items():
                if not name.startswith(('references/', 'resources/theo-catalog/')):
                    raise ValueError('Unexpected packed logical namespace')
                if name in actual_payload:
                    raise ValueError('Ambiguous physical and packed reference: ' + name)
                logical_verified[name] = row['sha256']
            if (verified.get(packed_index) != 'd461208a2a671ea620777d83e8b57c646157acfc2feb6e8ad450d22cd01372e1'
                    or len(library.files) != 3398 or library.logical_bytes != 46599420):
                raise ValueError('Complete packed reference inventory identity mismatch')
            theo = trusted_companion('theo_catalog')
            theo_catalog = theo.Catalog(root, library)
            theo_catalog.verify()
            theo_ids = list(theo_catalog.resources)
            for name in ['scripts/packed_resources.py', 'scripts/theo_catalog.py',
                         'docs/THEO-CATALOG.md', 'docs/PACKED-REFERENCES.md']:
                if name not in actual_payload:
                    raise ValueError('Missing complete catalog component: ' + name)
        elif 'resources/theo-catalog/registry.json' in actual_payload or 'docs/THEO-CATALOG.md' in actual_payload:
            raise ValueError('Complete packed library is missing')

        def text(name):
            if name not in actual_payload:
                raise ValueError(f'Missing authored or catalog file: {name}')
            return access.read(name, limit=MAX_TEXT, expected=actual[name]).decode('utf-8')

        def catalog(name):
            value = json.loads(text(name))
            if not isinstance(value, dict):
                raise ValueError(f'Catalog must be an object: {name}')
            return value

        def indexed(row, prefix=''):
            if not isinstance(row, dict):
                raise ValueError('Catalog file row must be an object')
            name = relative_name(str(PurePosixPath(prefix) / row['path']) if prefix else row['path']).as_posix()
            if logical_verified.get(name) != row['sha256']:
                raise ValueError(f'Catalog hash mismatch: {name[:160]}')
            return name

        skills = catalog('manifests/skills.json')
        skill_rows = skills['skills']
        if (not isinstance(skill_rows, list) or len(skill_rows) != 504
                or skills['named_entries'] != 504
                or len({row['slug'] for row in skill_rows}) != 504):
            raise ValueError('Expected 504 unique skill entrypoints in the compact bundle')
        skill_paths = {indexed(row) for row in skill_rows}
        skill_files = {name for name in actual_payload
                       if re.fullmatch(r'references/nile/\.agents/skills/[^/]+/SKILL\.md', name)}
        if skill_paths != skill_files:
            raise ValueError('Skill catalog paths do not match bundled skill entrypoints')
        methods = catalog('manifests/blender-methods.json')['methods']
        if not isinstance(methods, list) or len(methods) != 366 or len({row['id'] for row in methods}) != 366:
            raise ValueError('Expected 366 unique Blender method entrypoints')
        for row in methods:
            indexed(row)
        if theo_ids:
            extra = catalog('manifests/theo-skills.json')
            extra_rows = extra.get('skills')
            expected_wrappers = {'theo-skills', *('theo-' + name for name in theo_ids)}
            if (extra.get('schema_version') != 1 or extra.get('named_entries') != 21
                    or not isinstance(extra_rows, list) or len(extra_rows) != 21
                    or {row.get('slug') for row in extra_rows} != expected_wrappers
                    or expected_wrappers.intersection({row['slug'] for row in skill_rows})):
                raise ValueError('Expected all 21 distinct physical Theo wrappers')
            for row in extra_rows:
                name = indexed(row)
                if name != '.agents/skills/' + row['slug'] + '/SKILL.md':
                    raise ValueError('Invalid Theo wrapper path')
                if not re.search(r'^name:\s*' + re.escape(row['slug']) + r'\s*$', text(name), re.M):
                    raise ValueError('Invalid Theo wrapper frontmatter')
                if 'GRAPHICS_QUALITY.md' not in text(name):
                    raise ValueError('Missing Theo graphics quality route')
                theo_wrapper_paths.append(name)
        for entrypoint in ['SKILL.md', 'AGENTS.md', wrapper]:
            if graphics not in text(entrypoint):
                raise ValueError(f'Missing mandatory graphics quality route: {entrypoint}')
        authored = ['SKILL.md', 'README.md', 'AGENTS.md', graphics, wrapper, *theo_wrapper_paths, *sorted(name for name in actual_payload
                    if re.fullmatch(r'docs/[^/]+\.md', name))]
        for name in authored:
            body = re.sub(r'```.*?```', '', text(name), flags=re.S)
            for target in re.findall(r'!?.*?\]\(([^)]+)\)', body):
                target = target.strip()
                target = target[1:target.index('>')] if target.startswith('<') and '>' in target else target.split(' ', 1)[0]
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue
                destination = Path(os.path.abspath(root / Path(name).parent / unquote(parsed.path)))
                if not destination.is_relative_to(root):
                    raise ValueError(f'Broken authored link: {name} -> {target[:160]}')
                relative = destination.relative_to(root).as_posix()
                if relative not in actual and relative not in logical_verified and relative not in directories and relative != '.':
                    raise ValueError(f'Broken authored link: {name} -> {target[:160]}')
        front = text('SKILL.md')
        route = catalog('manifests/install-route.json')
        if (route['supported_methods'] != ['npx-skills'] or route['cli_package'] != 'skills'
                or route['custom_installer'] is not False
                or route.get('native_cli') != 'scripts/nile_cli.py'
                or route.get('native_launcher') != 'bin/nile-animator'):
            raise ValueError('Expected the single npx Skills CLI installation route')
        for name in ['scripts/nile_cli.py', 'scripts/update_fetch.py', 'bin/nile-animator', 'docs/CLI.md']:
            if name not in actual_payload:
                raise ValueError(f'Missing native CLI component: {name}')
        for name in ['install.sh', 'scripts/install.py']:
            if name in actual:
                raise ValueError(f'Retired custom installer is present: {name}')
        for manifest, prefix in [('SOURCES.json', 'resources/rickstyle/upstream'), ('RUNTIME.json', '')]:
            rows = catalog('resources/rickstyle/' + manifest)['files']
            if not isinstance(rows, list) or len(rows) > MAX_ENTRIES:
                raise ValueError('Invalid Rickstyle file catalog')
            for row in rows:
                indexed(row, prefix)
        shorts = 'resources/animated-shorts-kit/'
        if any(name.startswith(shorts) for name in actual_payload):
            kit = catalog(shorts + 'manifest.json')
            rows = kit['files']
            if (kit.get('schema_version') != 1 or not isinstance(rows, list)
                    or kit.get('archive_sha256') != 'e743fd9a8c5d0126d7717a8abeb13798836972ce9fe666008098d5a3d73bb856'
                    or kit.get('file_count') != 71 or len(rows) != 71
                    or kit.get('payload_bytes') != 781758
                    or kit.get('redistribution_license') != 'not supplied'):
                raise ValueError('Invalid Animated Shorts source inventory')
            source_paths = set()
            for row in rows:
                name = indexed(row, shorts + 'source')
                if name in source_paths or row.get('bytes') != actual[name].st_size:
                    raise ValueError(f'Animated Shorts source inventory mismatch: {name}')
                source_paths.add(name)
            actual_sources = {name for name in actual_payload if name.startswith(shorts + 'source/')}
            if (source_paths != actual_sources
                    or sum(actual[name].st_size for name in source_paths) != 781758):
                raise ValueError('Animated Shorts source inventory is incomplete or has extra files')
            for name in ['scripts/animated_shorts.py', 'docs/ANIMATED-SHORTS.md', shorts + 'NOTICE.md']:
                if name not in actual_payload:
                    raise ValueError(f'Missing Animated Shorts integration: {name}')
            overlay_prefix = shorts + 'runtime-compat/'
            if any(name.startswith(overlay_prefix) for name in actual_payload):
                overlay = catalog(overlay_prefix + 'manifest.json')
                variants = overlay['files']
                if (overlay.get('schema_version') != 1 or overlay.get('id') != 'react18-types-ts7'
                        or overlay.get('source_archive_sha256') != kit['archive_sha256']
                        or not isinstance(variants, dict)
                        or set(variants) != {'package.json', 'package-lock.json', 'tsconfig.json'}):
                    raise ValueError('Invalid Animated Shorts compatibility inventory')
                originals = {row['path']: row['sha256'] for row in rows}
                expected_overlay = {overlay_prefix + 'manifest.json'}
                for filename, row in variants.items():
                    name = indexed(dict(row, path=filename), overlay_prefix)
                    if (row.get('original_path') != 'code/' + filename
                            or row.get('original_sha256') != originals.get('code/' + filename)
                            or row.get('bytes') != actual[name].st_size):
                        raise ValueError(f'Animated Shorts compatibility original binding mismatch: {name}')
                    expected_overlay.add(name)
                if expected_overlay != {name for name in actual_payload if name.startswith(overlay_prefix)}:
                    raise ValueError('Animated Shorts compatibility inventory mismatch')
        stickman = 'resources/stickman-whatif-studio/'
        if any(name.startswith(stickman) for name in actual_payload):
            for name, checksum in {
                    'manifest.json': '5636f602933942963ed8bc2295f00ed0cafbf6f7fa81bb42022e1bbe127e2449',
                    'embedded-manifest.json': 'da6c4bb886c537ce14df1e51d67d7cf5e86bed98039505628660cb8705f17223'}.items():
                if verified.get(stickman + name) != checksum:
                    raise ValueError(f'Stickman pinned manifest mismatch: {name}')
            original = catalog(stickman + 'manifest.json')
            embedded = catalog(stickman + 'embedded-manifest.json')
            expected_resource = {stickman + name for name in ['manifest.json', 'embedded-manifest.json', 'NOTICE.md']}
            for folder, rows, count, size in [
                    ('source', original['files'], 6, 247587),
                    ('embedded', [dict(row, path=name) for name, row in embedded['files'].items()], 16, 205926)]:
                paths = set()
                for row in rows:
                    name = indexed(row, stickman + folder)
                    if name in paths or row.get('bytes') != actual[name].st_size:
                        raise ValueError('Stickman inventory size/duplicate mismatch')
                    paths.add(name)
                if len(paths) != count or sum(row['bytes'] for row in rows) != size:
                    raise ValueError('Stickman complete inventory mismatch')
                expected_resource.update(paths)
            if expected_resource != {name for name in actual_payload if name.startswith(stickman)}:
                raise ValueError('Stickman inventory missing files or has unexpected files')
            guide_name = stickman + 'source/stickman_guide.md'
            lines = access.read(guide_name, limit=300000, expected=actual[guide_name]).split(b'\n')
            for name, row in embedded['files'].items():
                line = row['guide_start_line']
                if (type(line) is not int or not 1 <= line < len(lines) - 1
                        or lines[line - 1] != f'`{name}`'.encode()
                        or not re.fullmatch(rb'```[A-Za-z0-9_-]*', lines[line])):
                    raise ValueError('Stickman guide filename/fence binding mismatch')
                end = lines.index(b'```', line + 1)
                body = b'\n'.join(lines[line + 1:end]) + b'\n'
                derived_name = stickman + 'embedded/' + name
                if body != access.read(derived_name, limit=300000, expected=actual[derived_name]):
                    raise ValueError('Stickman guide body binding mismatch')
            for name in ['scripts/stickman_whatif.py', 'docs/STICKMAN-WHATIF.md', stickman + 'NOTICE.md']:
                if name not in actual_payload:
                    raise ValueError(f'Missing Stickman integration: {name}')
        if not re.search(r'^name:\s*nile-animator\s*$', front, re.M):
            raise ValueError('SKILL.md must declare name nile-animator')
        access.unchanged(actual, directories)
        return {'status': 'passed', 'files': len(files), 'bytes': total_bytes,
                'skills': 504, 'blender_methods': 366, 'errors': []}
    except (OSError, ValueError, KeyError, TypeError, UnicodeError, RecursionError) as error:
        return failure(error, len(files), total_bytes)
    finally:
        if access is not None:
            access.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    args = parser.parse_args()
    result = verify(args.root)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(result['status'] != 'passed')


if __name__ == '__main__':
    sys.exit(main())
