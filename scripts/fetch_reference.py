#!/usr/bin/env python3
"""Capture a named public GitHub source revision; do not execute upstream code."""
import argparse
from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import tarfile
import tempfile
import urllib.request

SKIP = {'.git', 'node_modules', '.venv', 'venv', '__pycache__', '.next', 'target',
        'dist', 'build', 'site-packages', '.cache'}
MEDIA = {'.mp4', '.mov', '.webm', '.mkv', '.mp3', '.wav', '.ogg', '.flac', '.aac',
         '.m4a', '.gif', '.zip', '.tar', '.gz', '.xz', '.7z', '.pt', '.pth',
         '.safetensors', '.onnx', '.gguf', '.ckpt', '.exe', '.dll', '.so', '.dylib'}
MAX_DOWNLOAD_BYTES = 250 * 1024 * 1024
MAX_EXPANDED_BYTES = 512 * 1024 * 1024
MAX_MEMBERS = 50_000


class BoundedReader:
    """Bound actual gzip expansion, including tar padding and extended headers."""
    def __init__(self, source):
        self.source = source
        self.remaining = MAX_EXPANDED_BYTES

    def read(self, size=-1):
        size = self.remaining + 1 if size < 0 else min(size, self.remaining + 1)
        data = self.source.read(size)
        self.remaining -= len(data)
        if self.remaining < 0:
            raise ValueError('Source archive exceeds expanded-byte limit')
        return data

def capture(repo, commit, output):
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', repo):
        raise ValueError('Expected owner/repository')
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('Use a verified full 40-character source commit')
    if output.exists():
        raise ValueError('Preserve the previous snapshot; select a fresh output')
    url = f'https://codeload.github.com/{repo}/tar.gz/{commit}'
    with urllib.request.urlopen(url, timeout=90) as response:
        archive = response.read(MAX_DOWNLOAD_BYTES + 1)
    if len(archive) > MAX_DOWNLOAD_BYTES:
        raise ValueError('Source archive exceeds 250 MiB; use a narrower reviewed source route')
    records, omitted = [], []
    # Rejected archives never leave a partial published source snapshot.
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.nile-source-', dir=output.parent) as directory:
        staged = Path(directory) / 'source'
        staged.mkdir()
        with gzip.GzipFile(fileobj=io.BytesIO(archive)) as expanded:
            reader = BoundedReader(expanded)
            with tarfile.open(fileobj=reader, mode='r|') as tar:
                records, omitted = extract_source(tar, staged)
            # Consume the trailer too, so trailing expansion cannot evade the cap.
            while reader.read(64 * 1024):
                pass
        manifest = {'repository': repo, 'commit': commit, 'url': f'https://github.com/{repo}',
                    'captured_at': datetime.now(timezone.utc).isoformat(),
                    'archive_url': url, 'archive_sha256': hashlib.sha256(archive).hexdigest(),
                    'files': records, 'omitted': omitted,
                    'scope': 'Pinned code/documentation reference; no upstream code executed or runtime installed'}
        with (staged / 'SNAPSHOT.json').open('x') as f:
            f.write(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
        shutil.copytree(staged, output)
    return {'repository': repo, 'commit': commit, 'files': len(records),
            'bytes': sum(x['bytes'] for x in records), 'omitted': len(omitted), 'output': str(output)}


def extract_source(tar, output):
    records, omitted = [], []
    expanded_size = 0
    for count, item in enumerate(tar, 1):
        if count > MAX_MEMBERS:
            raise ValueError('Source archive exceeds member-count limit')
        expanded_size += item.size
        if item.size < 0 or expanded_size > MAX_EXPANDED_BYTES:
            raise ValueError('Source archive exceeds expanded-byte limit')
        parts = PurePosixPath(item.name).parts
        if PurePosixPath(item.name).is_absolute() or '..' in parts or '\\' in item.name or ':' in item.name:
            raise ValueError('Unsafe source archive path')
        if len(parts) < 2:
            continue
        relative = PurePosixPath(*parts[1:])
        if relative.is_absolute() or '..' in relative.parts:
            raise ValueError('Unsafe source archive path')
        if item.isdir():
            continue
        reason = None
        if not item.isfile():
            reason = 'Archive link or special file; inspect explicitly before use'
        elif any(x in SKIP for x in relative.parts):
            reason = 'Generated dependency, cache or build tree'
        elif relative.suffix.lower() in MEDIA:
            reason = 'Media, model, archive or platform runtime not bundled'
        elif item.size > 5 * 1024 * 1024:
            reason = 'File exceeds source-reference size limit; inspect asset separately'
        elif relative.name == '.env' or relative.name.startswith('.env.') and relative.name != '.env.example':
            reason = 'Configuration not needed by the portable source reference'
        if reason:
            omitted.append({'path': str(relative), 'bytes': item.size, 'reason': reason})
            continue
        incoming = tar.extractfile(item)
        if incoming is None:
            continue
        data = incoming.read()
        if data.startswith((b'\x7fELF', b'MZ', b'\xcf\xfa\xed\xfe', b'\xca\xfe\xba\xbe', b'\xca\xfe\xba\xbf')):
            omitted.append({'path': str(relative), 'bytes': item.size, 'reason': 'Native executable'})
            continue
        target = output.joinpath(*relative.parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('xb') as f:
            f.write(data)
        target.chmod(0o755 if item.mode & 0o111 else 0o644)
        records.append({'path': str(relative), 'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)})
    return records, omitted

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', required=True)
    p.add_argument('--commit', required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    try:
        print(json.dumps(capture(a.repo, a.commit, a.output.expanduser().resolve()), indent=2))
    except (OSError, ValueError, tarfile.TarError) as e:
        p.exit(2, f'{e}\n')

if __name__ == '__main__':
    main()
