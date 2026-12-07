#!/usr/bin/env python3
"""Preserve the complete shorts kit, scaffold locally, and run explicit local checks."""
import argparse
from contextlib import ExitStack, contextmanager, redirect_stderr
import ctypes
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import secrets
import selectors
import shutil
import signal
import stat
import subprocess
import sys
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_SHA256 = 'e743fd9a8c5d0126d7717a8abeb13798836972ce9fe666008098d5a3d73bb856'
FILE_COUNT = 71
PAYLOAD_BYTES = 781758
CHECK_OUTPUT_LIMIT = 1024 * 1024
CHECK_TIMEOUT = 120
PROCESS_GROUPS_SUPPORTED = os.name == 'posix' and hasattr(os, 'killpg')
SCOPE = 'Logic/framing gates only; neither light tier nor a finished rendered film is certified.'


def relative(value):
    if not isinstance(value, str) or not value or '\\' in value or ':' in value:
        raise ValueError(f'Unsafe relative path: {value!r}')
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in ('', '.', '..') for part in value.split('/')):
        raise ValueError(f'Unsafe relative path: {value!r}')
    return path


def no_links(path):
    path = Path(os.path.abspath(path))
    for parent in [*reversed(path.parents), path]:
        if parent.is_symlink():
            raise ValueError(f'Unsupported symlink path: {parent}')
    return path


def read_json(path, limit=131072):
    if not path.is_file() or path.stat().st_size > limit:
        raise ValueError(f'Missing or oversized JSON file: {path}')
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(65536), b''):
            value.update(block)
    return value.hexdigest()


def verify_resources():
    resource = no_links(ROOT / 'resources/animated-shorts-kit')
    catalog = no_links(resource / 'manifest.json')
    data = read_json(catalog)
    if (not isinstance(data, dict) or data.get('schema_version') != 1
            or data.get('archive_sha256') != ARCHIVE_SHA256
            or data.get('file_count') != FILE_COUNT or data.get('payload_bytes') != PAYLOAD_BYTES
            or not isinstance(data.get('files'), list) or len(data['files']) != FILE_COUNT):
        raise ValueError('Animated Shorts manifest identity/count mismatch')
    source = no_links(resource / 'source')
    expected = set()
    total = 0
    for row in data['files']:
        if not isinstance(row, dict):
            raise ValueError('Invalid Animated Shorts inventory row')
        name = relative(row.get('path')).as_posix()
        if name in expected:
            raise ValueError(f'Duplicate Animated Shorts path: {name}')
        expected.add(name)
        size, checksum = row.get('bytes'), row.get('sha256')
        if (type(size) is not int or size < 0 or size > PAYLOAD_BYTES
                or not isinstance(checksum, str) or not re.fullmatch(r'[0-9a-f]{64}', checksum)):
            raise ValueError(f'Invalid Animated Shorts integrity record: {name}')
        path = no_links(source / name)
        if not path.is_file():
            raise ValueError(f'Animated Shorts regular file missing: {name}')
        if path.stat().st_size != size or sha(path) != checksum:
            raise ValueError(f'Animated Shorts integrity mismatch: {name}')
        total += size
    actual = set()
    nodes = 0
    for parent, directories, files in os.walk(source, followlinks=False):
        for name in [*directories, *files]:
            nodes += 1
            if nodes > 512:
                raise ValueError('Animated Shorts inventory exceeds expected bounds')
            path = Path(parent) / name
            mode = path.lstat().st_mode
            if stat.S_ISREG(mode):
                actual.add(path.relative_to(source).as_posix())
            elif not stat.S_ISDIR(mode):
                raise ValueError(f'Animated Shorts symlink/nonregular node: {path}')
    if actual != expected or total != PAYLOAD_BYTES:
        raise ValueError('Animated Shorts inventory/byte total mismatch; missing or unexpected files')
    return data


def verify_compat(catalog=None):
    catalog = verify_resources() if catalog is None else catalog
    resource = no_links(ROOT / 'resources/animated-shorts-kit')
    overlay = no_links(resource / 'runtime-compat')
    manifest = no_links(overlay / 'manifest.json')
    data = read_json(manifest)
    names = {'package.json', 'package-lock.json', 'tsconfig.json'}
    if (not isinstance(data, dict) or data.get('schema_version') != 1
            or data.get('id') != 'react18-types-ts7'
            or data.get('source_archive_sha256') != ARCHIVE_SHA256
            or not isinstance(data.get('files'), dict) or set(data['files']) != names):
        raise ValueError('Animated Shorts compatibility manifest identity/inventory mismatch')
    originals = {row['path']: row for row in catalog['files']}
    for name in sorted(names):
        row = data['files'][name]
        original_path = 'code/' + name
        if (not isinstance(row, dict) or row.get('original_path') != original_path
                or original_path not in originals
                or row.get('original_sha256') != originals[original_path]['sha256']
                or sha(no_links(resource / 'source' / original_path)) != row['original_sha256']):
            raise ValueError(f'Animated Shorts compatibility original binding mismatch: {name}')
        size, checksum = row.get('bytes'), row.get('sha256')
        if (type(size) is not int or size < 0 or size > PAYLOAD_BYTES
                or not isinstance(checksum, str) or not re.fullmatch(r'[0-9a-f]{64}', checksum)):
            raise ValueError(f'Invalid Animated Shorts compatibility integrity record: {name}')
        path = no_links(overlay / name)
        if not path.is_file() or path.stat().st_size != size or sha(path) != checksum:
            raise ValueError(f'Animated Shorts compatibility integrity mismatch: {name}')
    actual = set()
    for path in overlay.iterdir():
        if path.is_symlink() or not path.is_file():
            raise ValueError('Animated Shorts compatibility inventory contains nonregular nodes')
        actual.add(path.name)
    if actual != names | {'manifest.json'}:
        raise ValueError('Animated Shorts compatibility inventory has unexpected files')
    return {**data, 'manifest_sha256': sha(manifest)}


def story_name(value):
    if (not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}', value)
            or value in ('01_example', '_template')):
        raise ValueError('Story must be a fresh 1–64 character alphanumeric/underscore/hyphen name')
    return value


def project_path(value):
    path = no_links(Path(value).expanduser())
    root = ROOT.resolve()
    if path == root or path.is_relative_to(root):
        raise ValueError('Keep working projects outside the installed skill')
    return path


@contextmanager
def directory_handle(parts, base=None, create=False):
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as opened:
        handle = os.open('/', flags) if base is None else os.dup(base)
        opened.callback(os.close, handle)
        for part in parts:
            if create:
                try:
                    os.mkdir(part, dir_fd=handle)
                except FileExistsError:
                    if not stat.S_ISDIR(os.stat(part, dir_fd=handle, follow_symlinks=False).st_mode):
                        raise ValueError(f'Project parent is not a directory: {part}')
            handle = os.open(part, flags, dir_fd=handle)
            opened.callback(os.close, handle)
        yield handle


def atomic_publication():
    if (sys.platform != 'linux' or not hasattr(os, 'O_NOFOLLOW')
            or not Path('/proc/self/fd').is_dir()):
        raise ValueError('Safe scaffolding requires Linux directory handles and renameat2')
    publish = getattr(ctypes.CDLL(None, use_errno=True), 'renameat2', None)
    if publish is None:
        raise ValueError('Safe scaffolding requires renameat2 support')
    publish.argtypes = (ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint)
    publish.restype = ctypes.c_int
    return publish


@contextmanager
def fresh_project(destination):
    publish = atomic_publication()
    with directory_handle(destination.parent.parts[1:], create=True) as parent:
        try:
            os.stat(destination.name, dir_fd=parent, follow_symlinks=False)
        except FileNotFoundError:
            staging = '.nile-shorts-' + secrets.token_hex(16)
        else:
            raise ValueError('Project already exists; choose a fresh path')
        os.mkdir(staging, mode=0o700, dir_fd=parent)
        with directory_handle((staging,), base=parent) as project:
            # Descriptor paths stay on the private directory if its name is replaced.
            yield Path('/proc/self/fd') / str(project)
            held = os.fstat(project)
            named = os.stat(staging, dir_fd=parent, follow_symlinks=False)
            if (held.st_dev, held.st_ino) != (named.st_dev, named.st_ino):
                raise ValueError('Staging directory changed; private copy retained')
            with directory_handle(destination.parent.parts[1:]) as current_parent:
                current, original = os.fstat(current_parent), os.fstat(parent)
                if (current.st_dev, current.st_ino) != (original.st_dev, original.st_ino):
                    raise ValueError('Project parent changed; private copy retained')
            if publish(parent, os.fsencode(staging), parent, os.fsencode(destination.name), 1):
                raise OSError(ctypes.get_errno(), 'Project publication refused; private copy retained',
                              str(destination))
            with directory_handle(destination.parts[1:]) as final:
                actual = os.fstat(final)
                if (held.st_dev, held.st_ino) != (actual.st_dev, actual.st_ino):
                    raise ValueError('Destination changed during project publication')


def scaffold(project, story='02_my_short', compat=False):
    story = story_name(story)
    catalog = verify_resources()
    compatibility = verify_compat(catalog) if compat else None
    destination = project_path(project)
    if destination.exists():
        raise ValueError('Project already exists; choose a fresh path')
    source = ROOT / 'resources/animated-shorts-kit/source'
    with fresh_project(destination) as staged:
        for row in catalog['files']:
            original = source / row['path']
            target = staged / row['path']
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, target)
            if target.stat().st_size != row['bytes'] or sha(target) != row['sha256']:
                raise ValueError(f'Animated Shorts source changed during copy: {row["path"]}')
            target.chmod(0o755 if original.stat().st_mode & 0o111 else 0o644)
        shutil.copytree(staged / 'code/src/videos/_template', staged / 'code/src/videos' / story)
        applied = None
        if compatibility:
            changed = []
            for name, row in sorted(compatibility['files'].items()):
                backup = staged / 'NILE-ORIGINALS/code' / name
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(staged / 'code' / name, backup)
                replacement = staged / 'code' / name
                shutil.copyfile(ROOT / 'resources/animated-shorts-kit/runtime-compat' / name,
                                replacement)
                if replacement.stat().st_size != row['bytes'] or sha(replacement) != row['sha256']:
                    raise ValueError(f'Animated Shorts compatibility changed during copy: {name}')
                changed.append({'path': 'code/' + name, 'sha256': row['sha256'],
                                'original_sha256': row['original_sha256'],
                                'backup_path': 'NILE-ORIGINALS/code/' + name})
            applied = {'id': compatibility['id'], 'manifest_sha256': compatibility['manifest_sha256'],
                       'files': changed}
        (staged / 'NILE-SHORTS.json').write_text(json.dumps({
            'schema_version': 1, 'archive_sha256': ARCHIVE_SHA256, 'original_files': FILE_COUNT,
            'original_payload_bytes': PAYLOAD_BYTES, 'story': story,
            'purpose': 'Editable local starter; placeholder unvoiced 5-second preview, not a finished film',
            'rights': 'User-provided material; no licence or publication grant supplied',
            'compat_applied': compatibility is not None, 'compat_overlay': applied,
        }, indent=2) + '\n', encoding='utf-8')
        (staged / 'README-NILE.md').write_text(
            '# Nile Animated Shorts working project\n\n'
            'All 71 originals are retained; the new story is copied from the template.\n'
            'Default scaffolding keeps every original file unchanged. Only explicit --compat '
            'replaces package.json, package-lock.json and tsconfig.json in the working code copy.\n'
            'With --compat, those three originals remain in NILE-ORIGINALS/code/ and the reviewed '
            'overlay identity, manifest hash and backup paths are recorded in NILE-SHORTS.json. '
            'Pinned package resources remain unchanged.\n'
            'Current user constraints and Nile instructions override every upstream default.\n'
            'This is a placeholder unvoiced 5-second preview, not a finished film.\n'
            'User-provided provenance supplies no licence or publication grant.\n'
            'No dependencies, browser, model, service, uploader or installation was run.\n'
            f'Edit `code/src/videos/{story}/`; retain measured voice timing and the requested duration.\n'
            'Use Nile animated-shorts doctor/check with this project path. Missing dependencies require '
            'a separate reviewed runtime setup; do not run the bundled launchers implicitly.\n'
            'Lite/Full rendering uses VIDEO and REMOTION_LOOK environment variables; gates do not '
            'certify the final rendered light tier, audio, or film.\n', encoding='utf-8')
    return {'status': 'scaffolded', 'project': str(destination), 'story': story,
            'original_files': FILE_COUNT, 'original_payload_bytes': PAYLOAD_BYTES,
            'compat_applied': compatibility is not None,
            'compat_id': compatibility['id'] if compatibility else None,
            'rendered': False, 'installed': False}


def project_info(project, story=None):
    project = project_path(project)
    marker = read_json(no_links(project / 'NILE-SHORTS.json'))
    if (not isinstance(marker, dict) or marker.get('schema_version') != 1
            or marker.get('archive_sha256') != ARCHIVE_SHA256
            or marker.get('original_files') != FILE_COUNT
            or marker.get('original_payload_bytes') != PAYLOAD_BYTES):
        raise ValueError('Project marker does not identify this complete Animated Shorts kit')
    story = story_name(marker.get('story') if story is None else story)
    code = no_links(project / 'code')
    for name in ['package.json', 'package-lock.json', 'remotion.config.ts', 'src/index.ts',
                 'src/Root.tsx', 'src/engine/check/gates.ts',
                 f'src/videos/{story}/tsconfig.json', f'src/videos/{story}/timeline.ts']:
        if not no_links(code / name).is_file():
            raise ValueError(f'Project file is missing: {name}')
    return project, code, story


def local_tool(modules, name):
    package = modules / name
    metadata = package / 'package.json'
    if not metadata.exists():
        return None
    modules = no_links(modules).resolve()
    if not metadata.resolve().is_relative_to(modules):
        raise ValueError(f'Local dependency escapes node_modules: {name}')
    data = read_json(metadata)
    if not isinstance(data, dict):
        raise ValueError(f'Local dependency metadata must be an object: {name}')
    value = data.get('bin')
    value = value.get(name) if isinstance(value, dict) else value
    if not isinstance(value, str):
        raise ValueError(f'Local dependency has no {name} executable')
    path = package.joinpath(*relative(value.removeprefix('./')).parts).resolve()
    if not path.is_relative_to(modules) or path.suffix not in ('.js', '.mjs', '.cjs'):
        raise ValueError(f'Unsafe local dependency executable: {name}')
    if not path.is_file():
        return None
    return str(path)


def doctor(project, story=None):
    project, code, story = project_info(project, story)
    node = shutil.which('node')
    modules = no_links(code / 'node_modules')
    tsx = local_tool(modules, 'tsx')
    three = modules / 'three/package.json'
    three_present = three.is_file()
    if three_present:
        if not three.resolve().is_relative_to(modules.resolve()):
            raise ValueError('Local dependency escapes node_modules: three')
        if not isinstance(read_json(three), dict):
            raise ValueError('Local dependency metadata must be an object: three')
    missing = [name for name, found in [('node', node), ('tsx', tsx), ('three', three_present)]
               if not found]
    return {'status': 'ready' if not missing else 'missing-prerequisites', 'ready': not missing,
            'project': str(project), 'story': story, 'node': node, 'tsx': tsx,
            'missing': missing, 'installed': False, 'scope': SCOPE}


def run_gates(command, code, env):
    if not PROCESS_GROUPS_SUPPORTED:
        raise ValueError('Explicit checks require POSIX process-group cleanup; use dry-run on this platform')
    output = {'stdout': bytearray(), 'stderr': bytearray()}
    total = 0
    deadline = time.monotonic() + CHECK_TIMEOUT
    with subprocess.Popen(command, cwd=code, env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, bufsize=0, start_new_session=True) as process:
        try:
            with selectors.DefaultSelector() as readable:
                readable.register(process.stdout, selectors.EVENT_READ, 'stdout')
                readable.register(process.stderr, selectors.EVENT_READ, 'stderr')
                while readable.get_map() or process.poll() is None:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise subprocess.TimeoutExpired(command, CHECK_TIMEOUT)
                    for key, _ in readable.select(min(remaining, 0.1)):
                        block = os.read(key.fd, 65536)
                        if not block:
                            readable.unregister(key.fileobj)
                            continue
                        total += len(block)
                        if total > CHECK_OUTPUT_LIMIT:
                            raise ValueError(f'Gate output exceeded {CHECK_OUTPUT_LIMIT} bytes')
                        output[key.data].extend(block)
            return subprocess.CompletedProcess(
                command, process.wait(), output['stdout'].decode('utf-8', errors='replace'),
                output['stderr'].decode('utf-8', errors='replace'))
        finally:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                process.wait()


def check(project, story='02_my_short', light='lite', dry_run=False):
    if light not in ('lite', 'full'):
        raise ValueError('Light must be lite or full')
    info = doctor(project, story)
    code = Path(info['project']) / 'code'
    environment = {'VIDEO': info['story'], 'REMOTION_LOOK': light}
    command = None if info['missing'] else [info['node'], info['tsx'], '--tsconfig',
        str(code / 'src/videos' / info['story'] / 'tsconfig.json'),
        str(code / 'src/engine/check/gates.ts')]
    result = {'status': 'dry-run', 'command': command, 'cwd': str(code), 'env': environment,
              'missing': info['missing'], 'scope': SCOPE, 'installed': False}
    if dry_run:
        return result
    if info['missing']:
        raise ValueError('Missing local runtime: ' + ', '.join(info['missing'])
                         + '; no installation attempted. Arrange a reviewed runtime setup first.')
    env = os.environ.copy()
    env.update(environment)
    env['DO_NOT_TRACK'] = '1'
    completed = run_gates(command, code, env)
    result.update(status='passed' if completed.returncode == 0 else 'failed',
                  returncode=completed.returncode, stdout=completed.stdout, stderr=completed.stderr)
    return result


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    argv = [value for value in argv if value != '--json']
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('verify')
    create = sub.add_parser('scaffold')
    create.add_argument('project', type=Path)
    create.add_argument('--story', default='02_my_short')
    create.add_argument('--compat', action='store_true',
                        help='Apply reviewed three-file working-copy overlay with original backups')
    diagnose = sub.add_parser('doctor')
    diagnose.add_argument('project', type=Path)
    diagnose.add_argument('--story')
    gates = sub.add_parser('check')
    gates.add_argument('project', type=Path)
    gates.add_argument('--story', default='02_my_short')
    gates.add_argument('--light', choices=['lite', 'full'], default='lite')
    gates.add_argument('--dry-run', action='store_true')
    try:
        with redirect_stderr(io.StringIO()):
            args = parser.parse_args(argv)
        if args.command == 'verify':
            data = verify_resources()
            result = {'status': 'verified', 'file_count': len(data['files']),
                      'payload_bytes': data['payload_bytes'], 'archive_sha256': data['archive_sha256']}
        elif args.command == 'scaffold':
            result = scaffold(args.project, args.story, args.compat)
        elif args.command == 'doctor':
            result = doctor(args.project, args.story)
        else:
            result = check(args.project, args.story, args.light, args.dry_run)
        print(json.dumps(result, indent=2))
        return result.get('returncode', 0) or (1 if result.get('ready') is False else 0)
    except SystemExit as error:
        status = int(error.code or 0)
        if status:
            print(json.dumps({'status': 'error', 'error': 'Invalid arguments; see --help'}, indent=2))
        return status
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as error:
        print(json.dumps({'status': 'error', 'error': str(error)}, indent=2))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
