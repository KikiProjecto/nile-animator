#!/bin/sh
set -eu

if ! command -v python3 >/dev/null 2>&1; then
    printf '%s\n' 'Nile Animator installation requires Python 3.10 or newer.' >&2
    exit 1
fi

nile_installer_tmp=$(mktemp -d "${TMPDIR:-/tmp}/nile-animator.XXXXXXXX")
trap 'rm -rf -- "$nile_installer_tmp"' 0
trap 'exit 1' 1 2 3 15

python3 -B - "$nile_installer_tmp" "$@" <<'PY'
import gzip
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import subprocess
import sys
import tarfile
import urllib.error
import urllib.parse
import urllib.request

MAX_DOWNLOAD = 1024 * 1024 * 1024
MAX_EXPANDED = 2 * 1024 * 1024 * 1024
MAX_MEMBERS = 100000
HELP = '''Usage: sh install.sh [--ref REF] [--archive FILE.tar.gz] [install options]

Download KikiProjecto/nile-animator, check its package, then copy the skill.
The source ref defaults to NILE_ANIMATOR_REF, or main when unset.
--archive uses a local source archive without downloading anything.

Install options are forwarded unchanged to scripts/install.py:
  --directory PARENT     Install at PARENT/nile-animator
  --target HOST          generic, codex, claude, gemini or opencode
  --scope SCOPE          user or project
  --project PATH         Required for project scope
  --dry-run              Check the package and print the intended destination
  --help                 Show this help without downloading anything

Requires Python 3.10 or newer. Never overwrites an existing skill.
No git, sudo, dependency installation, models or services are invoked.
'''


def copy_limited(incoming, output, limit, label):
    total = 0
    while True:
        block = incoming.read(min(1024 * 1024, limit - total + 1))
        if not block:
            return total
        total += len(block)
        if total > limit:
            raise ValueError(f'{label} exceeds its {limit}-byte limit')
        output.write(block)


def options(args):
    ref = os.environ.get('NILE_ANIMATOR_REF', 'main')
    archive = None
    forwarded = []
    index = 0
    while index < len(args):
        value = args[index]
        if value in ('--help', '-h'):
            print(HELP, end='')
            return None
        if value == '--':
            forwarded.extend(args[index + 1:])
            break
        if value in ('--ref', '--archive'):
            if index + 1 >= len(args):
                raise ValueError(f'{value} requires a value')
            index += 1
            selected = args[index]
            if value == '--ref':
                ref = selected
            else:
                archive = selected
        elif value.startswith('--ref='):
            ref = value.partition('=')[2]
        elif value.startswith('--archive='):
            archive = value.partition('=')[2]
        else:
            forwarded.append(value)
        index += 1
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._/-]{0,199}', ref):
        raise ValueError('Use a nonempty source ref with letters, digits, dots, dashes, underscores or slashes')
    if archive == '':
        raise ValueError('--archive requires a local source archive')
    return ref, archive, forwarded


def checked_members(archive):
    members = []
    root = None
    seen = set()
    expanded = 0
    for item in archive:
        if len(members) >= MAX_MEMBERS:
            raise ValueError('Source archive exceeds its member-count limit')
        name = item.name.rstrip('/')
        parts = name.split('/')
        if (not name or '\\' in name or PurePosixPath(name).is_absolute()
                or PureWindowsPath(name).drive
                or any(part in ('', '.', '..') or ':' in part for part in parts)
                or any(ord(character) < 32 for character in name)):
            raise ValueError('Unsafe source archive path')
        if not (item.isdir() or item.isfile()):
            raise ValueError('Source archive links or special files are not allowed')
        if root is None:
            root = parts[0]
        elif parts[0] != root:
            raise ValueError('Source archive must contain exactly one root directory')
        if len(parts) == 1 and not item.isdir():
            raise ValueError('Source archive root must be a directory')
        relative = PurePosixPath(*parts[1:])
        if relative in seen:
            raise ValueError('Source archive contains duplicate paths')
        seen.add(relative)
        expanded += item.size
        if item.size < 0 or expanded > MAX_EXPANDED:
            raise ValueError('Expanded source archive exceeds its size limit')
        members.append((item, parts[1:]))
    if not members:
        raise ValueError('Source archive is empty')
    return members


def extract(archive_path, destination):
    destination.mkdir()
    with tarfile.open(archive_path, mode='r:') as archive:
        members = checked_members(archive)
        for item, parts in members:
            if not parts:
                continue
            target = destination.joinpath(*parts)
            if item.isdir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            incoming = archive.extractfile(item)
            if incoming is None:
                raise ValueError('Cannot read source archive member')
            with incoming, target.open('xb') as output:
                size = copy_limited(incoming, output, item.size, 'Source archive member')
            if size != item.size:
                raise ValueError('Truncated source archive member')
            target.chmod(0o755 if item.mode & 0o111 else 0o644)


def main():
    if sys.version_info < (3, 10):
        raise ValueError('Python 3.10 or newer is required')
    selected = options(sys.argv[2:])
    if selected is None:
        return 0
    ref, local_archive, forwarded = selected
    temporary = Path(sys.argv[1])
    compressed = temporary / 'source.tar.gz'
    if local_archive is not None:
        with Path(local_archive).expanduser().open('rb') as incoming, compressed.open('xb') as output:
            copy_limited(incoming, output, MAX_DOWNLOAD, 'Compressed source archive')
    else:
        url = 'https://codeload.github.com/KikiProjecto/nile-animator/tar.gz/' + urllib.parse.quote(ref, safe='')
        print(f'Downloading Nile Animator ref {ref}', flush=True)
        with urllib.request.urlopen(url, timeout=90) as incoming, compressed.open('xb') as output:
            copy_limited(incoming, output, MAX_DOWNLOAD, 'Compressed source archive')
    raw_archive = temporary / 'source.tar'
    with gzip.open(compressed, 'rb') as incoming, raw_archive.open('xb') as output:
        copy_limited(incoming, output, MAX_EXPANDED, 'Expanded source archive')
    source = temporary / 'source'
    extract(raw_archive, source)
    verifier = source / 'scripts/verify_package.py'
    installer = source / 'scripts/install.py'
    if not verifier.is_file() or not installer.is_file():
        raise ValueError('Source archive is missing Nile Animator installation helpers')
    print('Checking the downloaded package', flush=True)
    result = subprocess.run([sys.executable, '-B', str(verifier)], cwd=source)
    if result.returncode:
        return result.returncode
    return subprocess.run([sys.executable, '-B', str(installer), *forwarded]).returncode


try:
    sys.exit(main())
except (OSError, ValueError, EOFError, tarfile.TarError, urllib.error.URLError) as error:
    print(f'Nile Animator installation failed: {error}', file=sys.stderr)
    sys.exit(2)
PY
