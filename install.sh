#!/bin/sh
set -eu

if ! command -v python3 >/dev/null 2>&1; then
    printf '%s\n' 'Nile Animator compact installation requires Python 3.10 or newer.' >&2
    exit 1
fi
nile_install_cwd=$(pwd -P)
nile_install_tmp=$(mktemp -d "${TMPDIR:-/tmp}/nile-animator-lite.XXXXXXXX")
trap 'rm -rf -- "$nile_install_tmp"' 0
trap 'exit 1' 1 2 3 15
python3 -B - "$nile_install_tmp" "$nile_install_cwd" "$@" <<'PY'
import hashlib
import os
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import subprocess
import sys
import tarfile
import urllib.error
import urllib.parse
import urllib.request

MAX_DOWNLOAD = 16 * 1024 * 1024
MAX_EXPANDED = 48 * 1024 * 1024
MAX_MEMBERS = 12000
RELEASE = 'https://github.com/KikiProjecto/nile-animator/releases/latest/download/nile-animator-compact.tar.gz'
HELP = '''Usage: sh install.sh [--archive FILE.tar.gz] [--directory PARENT]
                    [--target HOST] [--scope user|project] [--project PATH]
                    [--release-url HTTPS_URL] [--dry-run]

By default downloads nile-animator-compact.tar.gz and its .sha256 file from
KikiProjecto/nile-animator's latest GitHub release. The release must be published.
--archive uses a local compact package without downloading.
--release-url selects a versioned archive or mirror with an adjacent .sha256.
The package is verified before install and existing skills are never overwritten.
Requires Python 3.10 or newer. No git, sudo, renderer, model or service is used.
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


def fetch(url, output, limit):
    with urllib.request.urlopen(url, timeout=90) as incoming, output.open('xb') as saved:
        return copy_limited(incoming, saved, limit, 'Release download')


def parse_options(args, caller_cwd):
    archive = None
    release = RELEASE
    forwarded = []
    index = 0
    path_options = {'--directory', '--project'}
    scalar_options = {'--target', '--scope'}
    while index < len(args):
        arg = args[index]
        if arg in ('--help', '-h'):
            print(HELP, end='')
            return None
        if arg == '--archive':
            if index + 1 == len(args):
                raise ValueError('--archive requires a path')
            index += 1
            archive = (caller_cwd / Path(args[index]).expanduser()).resolve()
        elif arg.startswith('--archive='):
            archive = (caller_cwd / Path(arg.partition('=')[2]).expanduser()).resolve()
        elif arg == '--release-url' or arg.startswith('--release-url='):
            if arg == '--release-url':
                if index + 1 == len(args):
                    raise ValueError('--release-url requires a URL')
                index += 1
                release = args[index]
            else:
                release = arg.partition('=')[2]
            parsed = urllib.parse.urlsplit(release)
            local_http = parsed.scheme == 'http' and parsed.hostname in ('127.0.0.1', '::1', 'localhost')
            if (not (parsed.scheme == 'https' or local_http) or not parsed.hostname
                    or parsed.username or parsed.password or parsed.query or parsed.fragment):
                raise ValueError('Release URL requires HTTPS (or loopback HTTP), without credentials, query or fragment')
        elif arg in path_options:
            if index + 1 == len(args):
                raise ValueError(f'{arg} requires a path')
            index += 1
            value = (caller_cwd / Path(args[index]).expanduser()).resolve()
            forwarded.extend([arg, str(value)])
        elif any(arg.startswith(option + '=') for option in path_options):
            option, _, value = arg.partition('=')
            forwarded.extend([option, str((caller_cwd / Path(value).expanduser()).resolve())])
        elif arg in scalar_options:
            if index + 1 == len(args):
                raise ValueError(f'{arg} requires a value')
            index += 1
            forwarded.extend([arg, args[index]])
        elif arg in ('--dry-run',):
            forwarded.append(arg)
        else:
            raise ValueError(f'Unknown installer option: {arg}')
        index += 1
    return archive, forwarded, release


def checked_members(archive):
    members = []
    root = None
    seen = set()
    expanded = 0
    for item in archive:
        if len(members) >= MAX_MEMBERS:
            raise ValueError('Compact archive exceeds its file-count limit')
        name = item.name.rstrip('/')
        parts = name.split('/')
        if (not name or '\\' in name or PurePosixPath(name).is_absolute()
                or PureWindowsPath(name).drive
                or any(part in ('', '.', '..') or ':' in part for part in parts)
                or any(ord(character) < 32 for character in name)):
            raise ValueError('Unsafe compact archive path')
        if not (item.isdir() or item.isfile()):
            raise ValueError('Compact archive links and special files are not allowed')
        if root is None:
            root = parts[0]
        elif parts[0] != root:
            raise ValueError('Compact archive must contain one root directory')
        relative = PurePosixPath(*parts[1:])
        if relative in seen:
            raise ValueError('Compact archive contains duplicate paths')
        seen.add(relative)
        expanded += item.size
        if item.size < 0 or expanded > MAX_EXPANDED:
            raise ValueError('Expanded compact archive exceeds its size limit')
        members.append((item, parts[1:]))
    if not members or root != 'nile-animator':
        raise ValueError('Compact archive root must be nile-animator/')
    return members


def extract(archive_path, target):
    target.mkdir()
    with tarfile.open(archive_path, mode='r:*') as archive:
        members = checked_members(archive)
        for item, parts in members:
            if not parts:
                continue
            destination = target.joinpath(*parts)
            if item.isdir():
                destination.mkdir(parents=True, exist_ok=True)
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            incoming = archive.extractfile(item)
            if incoming is None:
                raise ValueError('Cannot read compact archive member')
            with incoming, destination.open('xb') as saved:
                size = copy_limited(incoming, saved, item.size, 'Compact archive member')
            if size != item.size:
                raise ValueError('Truncated compact archive member')
            destination.chmod(0o755 if item.mode & 0o111 else 0o644)


def main():
    if sys.version_info < (3, 10):
        raise ValueError('Python 3.10 or newer is required')
    temp = Path(sys.argv[1])
    caller_cwd = Path(sys.argv[2])
    options = parse_options(sys.argv[3:], caller_cwd)
    if options is None:
        return 0
    archive_arg, forwarded, release = options
    archive_path = temp / 'nile-animator-compact.tar.gz'
    if archive_arg is not None:
        with archive_arg.open('rb') as incoming, archive_path.open('xb') as saved:
            copy_limited(incoming, saved, MAX_DOWNLOAD, 'Compact archive')
    else:
        sidecar_path = temp / 'nile-animator-compact.tar.gz.sha256'
        fetch(release, archive_path, MAX_DOWNLOAD)
        fetch(release + '.sha256', sidecar_path, 1024)
        match = re.match(r'^([0-9a-fA-F]{64})(?:\s+.*)?$', sidecar_path.read_text().strip())
        if not match:
            raise ValueError('Release checksum sidecar is malformed')
        if hashlib.sha256(archive_path.read_bytes()).hexdigest() != match.group(1).lower():
            raise ValueError('Compact release checksum does not match')
    extracted = temp / 'extract'
    extract(archive_path, extracted)
    package = extracted
    verifier = package / 'scripts/verify_compact.py'
    installer = package / 'scripts/install.py'
    if not verifier.is_file() or not installer.is_file():
        raise ValueError('Compact archive is missing installation helpers')
    print('Verifying compact skill', flush=True)
    result = subprocess.run([sys.executable, '-B', str(verifier)], cwd=package)
    if result.returncode:
        return result.returncode
    return subprocess.run([sys.executable, '-B', str(installer), *forwarded], cwd=package).returncode


try:
    sys.exit(main())
except (OSError, ValueError, EOFError, tarfile.TarError, urllib.error.URLError) as error:
    print(f'Nile Animator compact install failed: {error}', file=sys.stderr)
    sys.exit(2)
PY
